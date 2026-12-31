from __future__ import annotations

import json
from dataclasses import dataclass, field, fields, is_dataclass
from pathlib import Path

from transformer import (
    AtomicBlock,
    BinOp,
    Block,
    ConstDecl,
    ConstRef,
    ContextCall,
    TryContextCall,
    IfStmt,
    MatchCondArm,
    MatchDefaultArm,
    MatchStmt,
    MatchValueArm,
    MsgRead,
    Program,
    RepeatTimes,
    RepeatUntil,
    SyncStmt,
    UnaryOp,
    resolve_constants,
)


@dataclass(frozen=True)
class LayoutError:
    block: str
    message: str


class ProgramLayoutError(Exception):
    def __init__(self, errors: list[LayoutError]) -> None:
        self.errors = errors
        super().__init__("\n".join(f"[{e.block}] {e.message}" for e in errors))


@dataclass
class SharedBlock:
    """Gedeeld blok (bijv. arena[4]), benaderbaar door CPU0 en CONTEXT-aliases."""

    name: str
    owner_block: str
    size: int
    header_words: int = 0
    pool_id: int = 0


@dataclass
class BlockLayout:
    """Frame-relatieve PRIVATE-layout voor één proces/blok (slot wordt runtime toegewezen)."""

    block_name: str
    kind: str  # "CPU0" | "CONTEXT"
    params: list[str] = field(default_factory=list)
    param_aliases: dict[str, str] = field(default_factory=dict)  # param -> gedeeld bloknaam
    offsets: dict[str, int] = field(default_factory=dict)
    sizes: dict[str, int] = field(default_factory=dict)
    frame_size: int = 0


@dataclass
class BlockBinding:
    caller_block: str
    context_name: str
    param_name: str | None
    arg_tag: str  # "VAL" | "BLOCK"
    arg_name: str
    target_kind: str  # "SHARED_BLOCK" | "VAL"


@dataclass
class ProgramLayout:
    pool_limit: int
    memory_limits: dict[str, int]
    private_slot_limit: int
    shared_used: int
    constants: dict[str, int]
    shared_blocks: dict[str, SharedBlock]
    blocks: dict[str, BlockLayout]
    block_bindings: list[BlockBinding]
    fp_scale: int | None = None


def _eval_const_expr_layout(expr: object, env: dict[str, int]) -> int:
    if isinstance(expr, bool):
        raise ValueError("Bool is geen geldige constante")
    if isinstance(expr, int):
        return expr
    if isinstance(expr, ConstRef):
        if expr.name in env:
            return env[expr.name]
        raise KeyError(f"Onbekende constante '{expr.name}'")
    if isinstance(expr, UnaryOp) and expr.op == "-":
        return -_eval_const_expr_layout(expr.operand, env)
    if isinstance(expr, BinOp):
        a = _eval_const_expr_layout(expr.left, env)
        b = _eval_const_expr_layout(expr.right, env)
        if expr.op == "+":
            return a + b
        if expr.op == "-":
            return a - b
        if expr.op == "*":
            return a * b
        if expr.op == "/":
            if b == 0:
                raise ZeroDivisionError("Deling door nul in CONST-expressie")
            return int(a / b)
        if expr.op == "%":
            if b == 0:
                raise ZeroDivisionError("Modulo door nul in CONST-expressie")
            return a % b
    raise ValueError(f"Kan CONST-expressie niet evalueren: {expr!r}")


def extract_constants(program: Program) -> dict[str, int]:
    """Evalueert alle MAP CONST-declaraties naar een vaste naam->int tabel."""
    env: dict[str, int] = {}
    pending: list[ConstDecl] = list(program.map_config.consts or [])
    while pending:
        progressed = False
        next_pending: list[ConstDecl] = []
        for decl in pending:
            try:
                env[decl.name] = _eval_const_expr_layout(decl.expr, env)
                progressed = True
            except KeyError:
                next_pending.append(decl)
        if not progressed:
            names = ", ".join(d.name for d in next_pending)
            raise ValueError(f"Ongeldige of circulaire CONST-definities: {names}")
        pending = next_pending
    return env


def _collect_bindings(
    caller: str,
    stmts: list[object],
    out: list[ContextCall | TryContextCall],
) -> None:
    for st in stmts:
        if isinstance(st, (ContextCall, TryContextCall)):
            out.append(st)
            if isinstance(st, TryContextCall):
                _collect_bindings(caller, st.exception_body, out)
        elif isinstance(st, MsgRead):
            _collect_bindings(caller, st.body, out)
        elif isinstance(st, SyncStmt):
            _collect_bindings(caller, st.body, out)
        elif isinstance(st, AtomicBlock):
            _collect_bindings(caller, st.body, out)
        elif isinstance(st, IfStmt):
            _collect_bindings(caller, st.then_body, out)
            _collect_bindings(caller, st.else_body, out)
        elif isinstance(st, RepeatTimes):
            _collect_bindings(caller, st.body, out)
        elif isinstance(st, RepeatUntil):
            _collect_bindings(caller, st.body, out)
        elif isinstance(st, MatchStmt):
            for arm in st.arms:
                if isinstance(arm, (MatchDefaultArm, MatchCondArm, MatchValueArm)):
                    _collect_bindings(caller, arm.body, out)


def compute_layout(
    program: Program,
    *,
    align: int = 1,
    header_per_block: int = 0,
    already_resolved: bool = True,
    strict: bool = True,
) -> ProgramLayout:
    if align <= 0:
        raise ValueError("align moet >= 1 zijn")
    if header_per_block < 0:
        raise ValueError("header_per_block moet >= 0 zijn")

    resolved = program if already_resolved else resolve_constants(program)
    errors: list[LayoutError] = []

    mem_limits = {
        entry.section: entry.size
        for entry in (resolved.map_config.memory or [])
    }
    pool_limit = resolved.map_config.pool or 0
    private_slot_limit = mem_limits.get("PRIVATE", 0)
    shared_limit = mem_limits.get("SHARED")

    constants = extract_constants(resolved)

    def align_up(value: int) -> int:
        return ((value + align - 1) // align) * align

    context_blocks: dict[str, Block] = {
        b.name: b for b in resolved.blocks if b.kind == "CONTEXT" and b.name
    }

    shared_blocks: dict[str, SharedBlock] = {}
    block_layouts: dict[str, BlockLayout] = {}
    calls_by_block: list[tuple[str, list[ContextCall | TryContextCall]]] = []

    shared_cursor = 0
    pool_counter = 0

    for block in resolved.blocks:
        bname = block.name or block.kind
        bl = BlockLayout(
            block_name=bname,
            kind=block.kind,
            params=list(block.params),
        )
        frame_cursor = 0

        if block.declare:
            for decl in block.declare.vars:
                if decl.kind == "scalar":
                    frame_cursor = align_up(frame_cursor)
                    bl.offsets[decl.name] = frame_cursor
                    bl.sizes[decl.name] = 1
                    frame_cursor += 1
                elif decl.kind == "block":
                    raw_sz = decl.array_size if isinstance(decl.array_size, int) else 0
                    if raw_sz <= 0:
                        errors.append(
                            LayoutError(bname, f"Ongeldige blokgrootte voor '{decl.name}'")
                        )
                        continue
                    total_sz = header_per_block + raw_sz
                    shared_cursor = align_up(shared_cursor)
                    if decl.name in shared_blocks:
                        errors.append(
                            LayoutError(bname, f"Dubbel gedeeld blok '{decl.name}'")
                        )
                        continue
                    shared_blocks[decl.name] = SharedBlock(
                        name=decl.name,
                        owner_block=bname,
                        size=total_sz,
                        header_words=header_per_block,
                        pool_id=pool_counter,
                    )
                    pool_counter += 1
                    shared_cursor += total_sz
                else:
                    errors.append(
                        LayoutError(bname, f"Onbekend decl-type '{decl.kind}'")
                    )

        bl.frame_size = frame_cursor
        if "PRIVATE" in mem_limits and frame_cursor > private_slot_limit:
            errors.append(
                LayoutError(
                    bname,
                    f"PRIVATE-frame overschrijdt slotlimiet: {frame_cursor} > {private_slot_limit}",
                )
            )
        block_layouts[bname] = bl

        calls: list[ContextCall | TryContextCall] = []
        _collect_bindings(bname, block.stmts, calls)
        calls_by_block.append((bname, calls))

    if shared_limit is not None and shared_cursor > shared_limit:
        errors.append(
            LayoutError("SHARED", f"SHARED overschreden: {shared_cursor} > {shared_limit}")
        )

    if pool_limit <= 0:
        errors.append(LayoutError("POOL", "POOL moet een positief geheel getal zijn"))
    elif len(shared_blocks) > pool_limit:
        errors.append(
            LayoutError(
                "POOL",
                f"Aantal gedeelde blokken ({len(shared_blocks)}) overschrijdt POOL ({pool_limit})",
            )
        )

    bindings: list[BlockBinding] = []
    for caller, calls in calls_by_block:
        for call in calls:
            ctx = context_blocks.get(call.name)
            param_name = ctx.params[0] if ctx and ctx.params else None
            if call.arg.tag == "BLOCK":
                if call.arg.name not in shared_blocks:
                    errors.append(
                        LayoutError(
                            caller,
                            f"BLOCK:{call.arg.name} is geen bekend gedeeld blok",
                        )
                    )
                if ctx and param_name:
                    prev = block_layouts[ctx.name].param_aliases.get(param_name)
                    if prev is not None and prev != call.arg.name:
                        errors.append(
                            LayoutError(
                                ctx.name,
                                f"Parameter '{param_name}' heeft conflicterende aliases: {prev} vs {call.arg.name}",
                            )
                        )
                    block_layouts[ctx.name].param_aliases[param_name] = call.arg.name
                bindings.append(
                    BlockBinding(
                        caller_block=caller,
                        context_name=call.name,
                        param_name=param_name,
                        arg_tag="BLOCK",
                        arg_name=call.arg.name,
                        target_kind="SHARED_BLOCK",
                    )
                )
            else:
                bindings.append(
                    BlockBinding(
                        caller_block=caller,
                        context_name=call.name,
                        param_name=param_name,
                        arg_tag=call.arg.tag,
                        arg_name=call.arg.name,
                        target_kind="VAL",
                    )
                )

    if strict and errors:
        raise ProgramLayoutError(errors)

    return ProgramLayout(
        pool_limit=pool_limit,
        memory_limits=mem_limits,
        private_slot_limit=private_slot_limit,
        shared_used=shared_cursor,
        constants=constants,
        shared_blocks=shared_blocks,
        blocks=block_layouts,
        block_bindings=bindings,
        fp_scale=resolved.map_config.scale,
    )


def _serialize_layout(obj: object) -> object:
    if is_dataclass(obj) and not isinstance(obj, type):
        out: dict[str, object] = {"$type": type(obj).__name__}
        for f in fields(obj):
            out[f.name] = _serialize_layout(getattr(obj, f.name))
        return out
    if isinstance(obj, list):
        return [_serialize_layout(x) for x in obj]
    if isinstance(obj, tuple):
        return [_serialize_layout(x) for x in obj]
    if isinstance(obj, dict):
        return {str(k): _serialize_layout(v) for k, v in obj.items()}
    return obj


def layout_to_json(layout: ProgramLayout) -> str:
    return json.dumps(_serialize_layout(layout), indent=2)


def write_layout_json(layout: ProgramLayout, out_path: str | Path) -> Path:
    path = Path(out_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(layout_to_json(layout) + "\n", encoding="utf-8")
    return path


def format_layout_text(layout: ProgramLayout) -> str:
    lines: list[str] = []
    mem = ", ".join(f"{k}={v}" for k, v in layout.memory_limits.items())
    lines.append(
        f"POOL={layout.pool_limit} | {mem} | SHARED_USED={layout.shared_used} | PRIVATE_SLOT_LIMIT={layout.private_slot_limit}"
    )
    lines.append("RUNTIME_SLOT: per proces (main/CONTEXT) pas bij laden/starten toegewezen")

    if layout.constants:
        consts = ", ".join(f"{k}={v}" for k, v in layout.constants.items())
        lines.append(f"CONST: {consts}")

    lines.append("")
    if layout.shared_blocks:
        lines.append("SHARED_BLOCKS (gedeelde arena's / aliases):")
        lines.append("  naam         owner   pool_id  size  header")
        for sb in layout.shared_blocks.values():
            lines.append(
                f"  {sb.name:<12} {sb.owner_block:<7} {sb.pool_id:>7}  {sb.size:>4}  {sb.header_words:>6}"
            )
    else:
        lines.append("SHARED_BLOCKS: (geen)")

    for name, bl in layout.blocks.items():
        params = f"({', '.join(bl.params)})" if bl.params else ""
        lines.append("")
        lines.append(f"[{bl.kind}] {name}{params}  private_frame_size={bl.frame_size}")
        if bl.param_aliases:
            aliases = ", ".join(f"{p} -> SHARED:{target}" for p, target in bl.param_aliases.items())
            lines.append(f"  aliases: {aliases}")
        if not bl.offsets:
            lines.append("  (geen PRIVATE-declaraties)")
            continue
        lines.append("  symbool      offset  size")
        for sym, off in bl.offsets.items():
            sz = bl.sizes.get(sym, 0)
            lines.append(f"  {sym:<12} {off:>6}  {sz:>4}")

    lines.append("")
    if layout.block_bindings:
        lines.append("BINDINGS:")
        for b in layout.block_bindings:
            p = f"{b.param_name}=" if b.param_name else ""
            lines.append(
                f"  {b.caller_block} -> {b.context_name} ({p}{b.arg_tag}:{b.arg_name} [{b.target_kind}])"
            )
    else:
        lines.append("BINDINGS: (geen)")

    return "\n".join(lines)


def write_layout_text(layout: ProgramLayout, out_path: str | Path) -> Path:
    path = Path(out_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(format_layout_text(layout) + "\n", encoding="utf-8")
    return path