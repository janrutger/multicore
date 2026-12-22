import re


def _is_label(line: str) -> bool:
    s = line.strip()
    return bool(s) and not s.startswith(";") and s.endswith(":")


def _strip_comment(line: str) -> tuple[str, str]:
    """Splitst een ASM-regel in (instructiedeel, optioneel commentaar)."""
    if ";" not in line:
        return line.strip(), ""
    code_part, comment_part = line.split(";", 1)
    return code_part.strip(), ";" + comment_part


def _parse_instr(code_part: str) -> tuple[str, list[str]] | None:
    """Geeft (MNEMONIC, [arg1, arg2, ...]) of None bij lege/label-regel."""
    if not code_part or code_part.endswith(":"):
        return None
    parts = re.split(r"[,\s]+", code_part.strip())
    mnemonic = parts[0].upper()
    args = [p.upper() for p in parts[1:] if p]
    return mnemonic, args


# Instructies die een basisblok breken of synchronisatie/I/O/control-flow uitvoeren.
# Bij al deze instructies wordt elke lokale optimalisatie-state direct gewist.
_BARRIER_MNEMS = {
    "JMP",
    "JMPT",
    "JMPF",
    "FAIL",
    "SUCCES",
    "ALLSYNC",
    "SYNC",
    "IOSYNC",
    "LOCK",
    "UNLOCK",
    "LOCKP",
    "UNLOCKP",
    "HALT",
    "AUTOCLOSE",
    "CONTEXT",
    "RCONTEXT",
    "OUT",
    "IN",
}

# Whitelist van instructies waarvan we 100% zeker weten welk register (args[0])
# eventueel wordt gewijzigd, zonder verborgen neveneffecten op andere registers.
_KNOWN_SAFE_REG_OPS = {
    "LDI",   # LDI dst, imm       -> wijzigt alleen dst
    "LD",    # LD dst, src        -> wijzigt alleen dst
    "LDM",   # LDM dst, addr      -> wijzigt alleen dst
    "LDX",   # LDX dst, offset    -> wijzigt alleen dst
    "STO",   # STO src, addr      -> wijzigt geen registers
    "STX",   # STX src, offset    -> wijzigt geen registers
    "INC",   # INC dst            -> wijzigt alleen dst
    "DEC",   # DEC dst            -> wijzigt alleen dst
    "ADD",   # ADD dst, src       -> wijzigt alleen dst
    "ADDI",  # ADDI dst, imm      -> wijzigt alleen dst
    "SUB",   # SUB dst, src       -> wijzigt alleen dst
    "SUBI",  # SUBI dst, imm      -> wijzigt alleen dst
    "MUL",   # MUL dst, src       -> wijzigt alleen dst
    "DIV",   # DIV dst, src       -> wijzigt alleen dst
    "MOD",   # MOD dst, src       -> wijzigt alleen dst
    "TSTE",  # TSTE a, b          -> wijzigt alleen flags
    "TSTG",  # TSTG a, b          -> wijzigt alleen flags
    "TSTZ",  # TSTZ a             -> wijzigt alleen flags
}

_WRITES_FIRST_REG = {
    "LDI",
    "LD",
    "LDM",
    "LDX",
    "INC",
    "DEC",
    "ADD",
    "ADDI",
    "SUB",
    "SUBI",
    "MUL",
    "DIV",
    "MOD",
}


def _pass_trivial_ld(lines: list[str], stats: dict[str, int]) -> list[str]:
    """Verwijdert `LD r r` (kopie van een register naar zichzelf)."""
    out: list[str] = []
    for line in lines:
        code, _ = _strip_comment(line)
        parsed = _parse_instr(code)
        if parsed and parsed[0] == "LD" and len(parsed[1]) == 2 and parsed[1][0] == parsed[1][1]:
            stats["trivial_ld"] += 1
            continue
        out.append(line)
    return out


def _pass_cached_ldi(lines: list[str], stats: dict[str, int]) -> list[str]:
    """
    Verwijdert `LDI r v` wanneer register `r` aantoonbaar al constante `v` bevat
    binnen hetzelfde basisblok. Bij elke onbekende instructie, label of barrière
    wordt de cache volledig gewist.
    """
    out: list[str] = []
    known_ldi: dict[str, str] = {}

    for line in lines:
        if _is_label(line):
            known_ldi.clear()
            out.append(line)
            continue

        code, _ = _strip_comment(line)
        parsed = _parse_instr(code)
        if not parsed:
            out.append(line)
            continue

        mnem, args = parsed
        if mnem in _BARRIER_MNEMS or mnem not in _KNOWN_SAFE_REG_OPS:
            known_ldi.clear()
            out.append(line)
            continue

        if mnem == "LDI" and len(args) == 2:
            reg, val = args[0], args[1]
            if known_ldi.get(reg) == val:
                stats["cached_ldi"] += 1
                continue
            known_ldi[reg] = val
            out.append(line)
            continue

        if args and mnem in _WRITES_FIRST_REG:
            known_ldi.pop(args[0], None)

        out.append(line)

    return out


def _pass_sto_then_same_ldm(lines: list[str], stats: dict[str, int]) -> list[str]:
    """
    Verwijdert `LDM r addr` wanneer dit direct volgt op `STO r addr`
    (strikt aangrenzend instructiepaar zonder label of tussenliggende instructies).
    """
    out: list[str] = []
    pending_sto: tuple[str, str] | None = None

    for line in lines:
        if _is_label(line):
            pending_sto = None
            out.append(line)
            continue

        code, _ = _strip_comment(line)
        parsed = _parse_instr(code)
        if not parsed:
            out.append(line)
            continue

        mnem, args = parsed
        if pending_sto and mnem == "LDM" and len(args) == 2:
            if args[0] == pending_sto[0] and args[1] == pending_sto[1]:
                stats["sto_ldm_same"] += 1
                pending_sto = None
                continue

        pending_sto = None
        if mnem == "STO" and len(args) == 2:
            pending_sto = (args[0], args[1])

        out.append(line)

    return out


def _pass_dead_sto_same_addr(lines: list[str], stats: dict[str, int]) -> list[str]:
    """
    Verwijdert een `STO r1 addr` als de direct volgende instructie (zonder label)
    een `STO r2 addr` naar exact hetzelfde adres is.
    """
    out: list[str] = []
    prev_sto_idx: int | None = None
    prev_sto_addr: str | None = None

    for line in lines:
        if _is_label(line):
            prev_sto_idx = None
            prev_sto_addr = None
            out.append(line)
            continue

        code, _ = _strip_comment(line)
        parsed = _parse_instr(code)
        if not parsed:
            out.append(line)
            continue

        mnem, args = parsed
        if mnem == "STO" and len(args) == 2:
            addr = args[1]
            if prev_sto_idx is not None and prev_sto_addr == addr:
                out[prev_sto_idx] = None
                stats["dead_sto_same_addr"] += 1
            out.append(line)
            prev_sto_idx = len(out) - 1
            prev_sto_addr = addr
        else:
            prev_sto_idx = None
            prev_sto_addr = None
            out.append(line)

    return [l for l in out if l is not None]

def _pass_zero_add_to_ld(lines: list[str], stats: dict[str, int]) -> list[str]:
    """Vervangt `LDI r 0` + `ADD r s` door `LD r s` (zonder label ertussen)."""
    out: list[str] = []
    pending_zero_reg: str | None = None
    pending_zero_line: str = ""

    for line in lines:
        if _is_label(line):
            if pending_zero_reg is not None:
                out.append(pending_zero_line)
                pending_zero_reg = None
                pending_zero_line = ""
            out.append(line)
            continue

        code, comment = _strip_comment(line)
        parsed = _parse_instr(code)
        if not parsed:
            if pending_zero_reg is not None:
                out.append(pending_zero_line)
                pending_zero_reg = None
                pending_zero_line = ""
            out.append(line)
            continue

        mnem, args = parsed
        if pending_zero_reg is not None:
            if mnem == "ADD" and len(args) == 2 and args[0] == pending_zero_reg:
                src_reg = args[1]
                indent = line[: len(line) - len(line.lstrip())]
                suffix = f" {comment}" if comment else ""
                out.append(f"{indent}LD {pending_zero_reg} {src_reg}{suffix}")
                stats["zero_add_to_ld"] += 1
                pending_zero_reg = None
                pending_zero_line = ""
                continue

            out.append(pending_zero_line)
            pending_zero_reg = None
            pending_zero_line = ""

        if mnem == "LDI" and len(args) == 2 and args[1] == "0":
            pending_zero_reg = args[0]
            pending_zero_line = line
            continue

        out.append(line)

    if pending_zero_reg is not None:
        out.append(pending_zero_line)

    return out




def optimize_asm(
    lines: list[str],
    enabled: bool = True,
    verbose: bool = False,
    max_passes: int = 2,
    disabled_passes: set[str] | None = None,
    log_removed: bool = False,
) -> tuple[list[str], dict[str, int]]:
    """Voert uitsluitend conservatieve, lokaal bewijsbare peephole-passes uit."""
    blocked = {p.lower() for p in (disabled_passes or set())}
    stats = {
        "input_lines": len(lines),
        "passes_run": 0,
        "trivial_ld": 0,
        "cached_ldi": 0,
        "zero_add_to_ld": 0,
        "sto_ldm_same": 0,
        "dead_sto_same_addr": 0,
        "removed_total": 0,
        "output_lines": len(lines),
    }

    if not enabled:
        return list(lines), stats

    cur = list(lines)
    passes = [
        ("trivial_ld", _pass_trivial_ld),
        ("cached_ldi", _pass_cached_ldi),
        ("sto_ldm_same", _pass_sto_then_same_ldm),
        ("zero_add_to_ld", _pass_zero_add_to_ld),
        ("dead_sto_same_addr", _pass_dead_sto_same_addr),
    ]

    for _ in range(max(1, max_passes)):
        before_len = len(cur)
        for name, pass_fn in passes:
            if name in blocked:
                continue
            cur = pass_fn(cur, stats)
        stats["passes_run"] += 1
        if len(cur) == before_len:
            break

    stats["removed_total"] = (
        stats["trivial_ld"]
        + stats["cached_ldi"]
        + stats["sto_ldm_same"]
        + stats["dead_sto_same_addr"]
        + stats["zero_add_to_ld"]
    )
    stats["output_lines"] = len(cur)

    if verbose:
        print(
            "[post_opt] "
            f"removed={stats['removed_total']} (passes={stats['passes_run']})\n"
            f"    LD r r: -{stats['trivial_ld']},\n"
            f"    cached LDI: -{stats['cached_ldi']},\n"
            f"    LDI r 0 + ADD: -{stats['zero_add_to_ld']},\n"
            f"    STO->LDM: -{stats['sto_ldm_same']},\n"
            f"    dead STO: -{stats['dead_sto_same_addr']}"
        )

    if log_removed:
        print(
            f"[post_opt] lines: {stats['input_lines']} -> {stats['output_lines']} "
            f"(removed={stats['removed_total']})"
        )

    return cur, stats