from __future__ import annotations

from dataclasses import dataclass

from transformer import (
    Assign,
    AtomicBlock,
    BinOp,
    Block,
    Cond,
    CondAtom,
    ContextCall,
    TryContextCall,
    IfStmt,
    IndexAssign,
    IndexRead,
    KeyRead,
    MatchCondArm,
    MatchDefaultArm,
    MatchStmt,
    MatchValueArm,
    MsgRead,
    MsgWrite,
    PlotStmt,
    Poke,
    Program,
    PrtcStmt,
    RepeatTimes,
    RepeatUntil,
    SyncStmt,
    UnaryOp,
    DivFpExpr,
    FromFpExpr,
    MulFpExpr,
    ToFpExpr,
    AddrExpr,
    BindStmt,
    RndExpr,
)


@dataclass(frozen=True)
class ValidationError:
    block: str
    message: str


class ProgramValidationError(Exception):
    def __init__(self, errors: list[ValidationError]) -> None:
        self.errors = errors
        summary = "\n".join(f"[{e.block}] {e.message}" for e in errors)
        super().__init__(summary)


def validate_program(program: Program, *, strict: bool = True) -> list[ValidationError]:
    errors: list[ValidationError] = []

    def err(block: str, msg: str) -> None:
        errors.append(ValidationError(block=block, message=msg))

    # 1. MAP & geheugenprofiel
    map_cfg = program.map_config
    const_names: set[str] = set()
    for c in map_cfg.consts or []:
        if c.name in const_names:
            err("MAP", f"Dubbele CONST '{c.name}'")
        const_names.add(c.name)

    mem_sizes: dict[str, int] = {}
    for entry in map_cfg.memory or []:
        if entry.section in mem_sizes:
            err("MAP", f"Dubbel MEMORY-segment '{entry.section}'")
        mem_sizes[entry.section] = entry.size

    if map_cfg.pool is None or map_cfg.pool <= 0:
        err("MAP", "POOL moet een positief geheel getal zijn")

    if map_cfg.scale is not None:
        if isinstance(map_cfg.scale, bool) or not isinstance(map_cfg.scale, int) or map_cfg.scale <= 0:
            err("MAP", "SCALE moet een positief geheel getal zijn")

    for req in ("PROGRAM", "SHARED", "PRIVATE"):
        if req not in mem_sizes:
            err("MAP", f"Ontbrekend MEMORY-segment '{req}'")

    # 2. Blokken & declaraties verzamelen
    context_blocks: dict[str, Block] = {}
    for block in program.blocks:
        if block.kind == "CONTEXT":
            if not block.name:
                err("CONTEXT", "CONTEXT zonder naam")
            elif block.name in context_blocks:
                err("CONTEXT", f"Dubbele CONTEXT '{block.name}'")
            else:
                context_blocks[block.name] = block

    # 3. Scope- en statement-checks per blok
    for block in program.blocks:
        bname = block.name or block.kind
        scalars: set[str] = set()
        blocks_decl: set[str] = set()
        params_set: set[str] = set(block.params)

        if block.declare:
            for decl in block.declare.vars:
                if decl.name in const_names:
                    err(bname, f"Declaratie '{decl.name}' botst met MAP CONST")
                if decl.name in scalars or decl.name in blocks_decl or decl.name in params_set:
                    err(bname, f"Dubbele declaratie '{decl.name}'")
                if decl.kind == "scalar":
                    scalars.add(decl.name)
                elif decl.kind == "block":
                    if block.kind != "CPU0":
                        err(bname, f"Gedeeld blok '{decl.name}' mag alleen in CPU0 gedeclareerd worden")
                    blocks_decl.add(decl.name)
                    if isinstance(decl.array_size, int) and decl.array_size <= 0:
                        err(bname, f"Blok '{decl.name}' moet grootte > 0 hebben")
                else:
                    err(bname, f"Onbekend decl-type '{decl.kind}' voor '{decl.name}'")

        # Schatting van PRIVATE-framegebruik (alleen scalars; shared blocks vallen onder SHARED/POOL)
        private_limit = mem_sizes.get("PRIVATE")
        if private_limit is not None:
            needed_private = len(scalars)
            if needed_private > private_limit:
                err(bname, f"Scalaire declaraties ({needed_private}) overschrijden PRIVATE ({private_limit})")

        declared_all = scalars | blocks_decl | params_set
        indexable_blocks = blocks_decl | params_set

        def check_ident_ref(ident: str, *, allow_block: bool = True, allow_const: bool = True) -> None:
            if ident in declared_all:
                if not allow_block and ident in blocks_decl:
                    err(bname, f"Blok '{ident}' kan hier niet als scalaire waarde gebruikt worden")
                return
            if ident in const_names:
                if not allow_const:
                    err(bname, f"CONST '{ident}' kan niet als target gebruikt worden")
                return
            err(bname, f"Onbekende identifier '{ident}'")

        def check_expr(node: object) -> None:
            if isinstance(node, int):
                return
            if isinstance(node, str):
                check_ident_ref(node, allow_block=False)
                return
            if isinstance(node, KeyRead):
                if block.kind != "CPU0":
                    err(bname, "KEY is alleen toegestaan in CPU0")
                return
            if isinstance(node, IndexRead):
                if node.base not in indexable_blocks:
                    err(bname, f"Indexering op niet-blok '{node.base}'")
                check_expr(node.index)
                return
            if isinstance(node, UnaryOp):
                check_expr(node.operand)
                return
            if isinstance(node, BinOp):
                check_expr(node.left)
                check_expr(node.right)
                return
            if isinstance(node, ToFpExpr):
                if map_cfg.scale is None:
                    err(bname, "TO_FP vereist SCALE in MAP")
                check_expr(node.expr)
                return
            if isinstance(node, FromFpExpr):
                if map_cfg.scale is None:
                    err(bname, "FROM_FP vereist SCALE in MAP")
                check_expr(node.expr)
                return
            if isinstance(node, MulFpExpr):
                if map_cfg.scale is None:
                    err(bname, "MUL vereist SCALE in MAP")
                check_expr(node.left)
                check_expr(node.right)
                return
            if isinstance(node, DivFpExpr):
                if map_cfg.scale is None:
                    err(bname, "DIV vereist SCALE in MAP")
                check_expr(node.left)
                check_expr(node.right)
                return
            if isinstance(node, AddrExpr):
                if block.kind != "CPU0" or node.target not in blocks_decl:
                    err(bname, f"ADDR vereist een CPU0-gedeeld blok, kreeg '{node.target}'")
                return
            if isinstance(node, RndExpr):
                if node.seed not in scalars:
                    err(bname, f"RND vereist een gedeclareerde scalaire PRIVATE seed-variabele, kreeg '{node.seed}'")
                if (
                    isinstance(node.size, bool)
                    or not isinstance(node.size, int)
                    or not (1 <= node.size <= 32)
                ):
                    err(bname, f"RND size moet een constante in 1..32 zijn (kreeg {node.size!r})")
                return

        def check_atom(node: object, *, allow_const: bool = True) -> None:
            if isinstance(node, int):
                return
            if isinstance(node, str):
                check_ident_ref(node, allow_block=True, allow_const=allow_const)
                return
            err(bname, f"Ongeldige atom op rand: {node!r}")

        program_limit = mem_sizes.get("PROGRAM")

        def check_poke_addr(addr_node: object) -> None:
            if isinstance(addr_node, bool):
                return
            if isinstance(addr_node, int):
                if addr_node < 0:
                    err(bname, f"POKE-adres mag niet negatief zijn ({addr_node})")
                elif program_limit is not None and addr_node < program_limit:
                    err(
                        bname,
                        f"POKE naar adres {addr_node} valt binnen read-only PROGRAM-geheugen (0..{program_limit - 1})",
                    )

        def check_cond(cond: Cond) -> None:
            for atom_cond in cond.atoms:
                if isinstance(atom_cond, CondAtom):
                    check_expr(atom_cond.left)
                    check_expr(atom_cond.right)

        def check_stmts(stmts: list[object]) -> None:
            for st in stmts:
                if isinstance(st, Assign):
                    if st.target in params_set:
                        err(bname, f"Context-parameter '{st.target}' kan niet als scalair target gebruikt worden")
                    check_ident_ref(st.target, allow_block=False, allow_const=False)
                    check_expr(st.value)
                elif isinstance(st, IndexAssign):
                    if st.target not in indexable_blocks:
                        err(bname, f"Index-assign op niet-blok '{st.target}'")
                    check_expr(st.index)
                    check_expr(st.value)
                elif isinstance(st, Poke):
                    check_atom(st.address)
                    check_poke_addr(st.address)
                    check_atom(st.value)
                elif isinstance(st, PrtcStmt):
                    check_atom(st.char_expr)
                elif isinstance(st, PlotStmt):
                    check_atom(st.x_expr)
                    check_atom(st.y_expr)
                    check_atom(st.color_expr)
                elif isinstance(st, MsgWrite):
                    if isinstance(st.tag, str) and st.tag not in const_names:
                        err(bname, f"Onbekende WRITE-tag '{st.tag}'")
                    for v in st.values:
                        check_atom(v)
                elif isinstance(st, MsgRead):
                    if isinstance(st.tag, str) and st.tag not in const_names:
                        err(bname, f"Onbekende READ-tag '{st.tag}'")
                    for t in st.targets:
                        if isinstance(t, tuple) and t[0] == "var":
                            if t[1] in params_set:
                                err(bname, f"Context-parameter '{t[1]}' kan niet als READ-target gebruikt worden")
                            check_ident_ref(t[1], allow_block=False, allow_const=False)
                        elif isinstance(t, tuple) and t[0] == "index":
                            if t[1] not in indexable_blocks:
                                err(bname, f"READ-target index op niet-blok '{t[1]}'")
                            check_expr(t[2])
                    check_stmts(st.body)
                elif isinstance(st, SyncStmt):
                    check_stmts(st.body)
                elif isinstance(st, AtomicBlock):
                    if st.target not in indexable_blocks:
                        err(bname, f"ATOMIC op onbekend blok '{st.target}'")
                    check_stmts(st.body)
                elif isinstance(st, IfStmt):
                    check_cond(st.cond)
                    check_stmts(st.then_body)
                    check_stmts(st.else_body)
                elif isinstance(st, RepeatTimes):
                    if isinstance(st.count, int) and st.count < 0:
                        err(bname, "REPEAT TIMES mag niet negatief zijn")
                    check_stmts(st.body)
                elif isinstance(st, RepeatUntil):
                    check_cond(st.cond)
                    check_stmts(st.body)
                elif isinstance(st, MatchStmt):
                    check_atom(st.target_expr)
                    seen_default = False
                    for arm in st.arms:
                        if isinstance(arm, MatchDefaultArm):
                            if seen_default:
                                err(bname, "Meerdere DEFAULT-armen in MATCH")
                            seen_default = True
                            check_stmts(arm.body)
                        elif isinstance(arm, MatchCondArm):
                            if seen_default:
                                err(bname, "Arm na DEFAULT in MATCH")
                            check_atom(arm.rhs_expr)
                            check_stmts(arm.body)
                        elif isinstance(arm, MatchValueArm):
                            if seen_default:
                                err(bname, "Arm na DEFAULT in MATCH")
                            check_atom(arm.value_expr)
                            check_stmts(arm.body)
                elif isinstance(st, TryContextCall):
                    target = context_blocks.get(st.name)
                    if target is None:
                        err(bname, f"Onbekende CONTEXT '{st.name}'")
                    else:
                        expected_params = len(target.params)
                        if expected_params != 1:
                            err(bname, f"CONTEXT '{st.name}' verwacht {expected_params} param(s)")
                    if st.arg.tag == "BLOCK":
                        if st.arg.name not in blocks_decl:
                            err(bname, f"BLOCK:{st.arg.name} is geen gedeclareerd blok")
                    elif st.arg.tag == "VAL":
                        check_ident_ref(st.arg.name, allow_block=False)
                    else:
                        err(bname, f"Onbekende CTX_TAG '{st.arg.tag}'")

                    if st.retry_count is not None:
                        if isinstance(st.retry_count, bool) or not isinstance(st.retry_count, int):
                            err(bname, f"RETRY moet een geheel getal of CONST zijn (kreeg {st.retry_count!r})")
                        elif st.retry_count < 1:
                            err(bname, f"RETRY moet >= 1 zijn (kreeg {st.retry_count})")

                    if st.retry_count is None and not st.exception_body:
                        err(bname, "TRY zonder RETRY en zonder EXCEPTION heeft geen fallback-gedrag")

                    check_stmts(st.exception_body)
                elif isinstance(st, ContextCall):
                    target = context_blocks.get(st.name)
                    if target is None:
                        err(bname, f"Onbekende CONTEXT '{st.name}'")
                    else:
                        expected_params = len(target.params)
                        if expected_params != 1:
                            err(bname, f"CONTEXT '{st.name}' verwacht {expected_params} param(s)")
                    if st.arg.tag == "BLOCK":
                        if st.arg.name not in blocks_decl:
                            err(bname, f"BLOCK:{st.arg.name} is geen gedeclareerd blok")
                    elif st.arg.tag == "VAL":
                        check_ident_ref(st.arg.name, allow_block=False)
                    else:
                        err(bname, f"Onbekende CTX_TAG '{st.arg.tag}'")
                elif isinstance(st, BindStmt):
                    if block.kind != "CONTEXT":
                        err(bname, "BIND is alleen toegestaan in een CONTEXT-blok")
                    if st.alias in const_names or st.alias in scalars or st.alias in blocks_decl or st.alias in params_set:
                        err(bname, f"BIND-alias '{st.alias}' botst met bestaande declaratie of parameter")
                    if st.source_block not in indexable_blocks:
                        err(bname, f"BIND-bron '{st.source_block}' is geen blok")
                    if isinstance(st.source_index, bool) or not isinstance(st.source_index, int):
                        err(bname, f"BIND-index voor '{st.source_block}' moet een constante integer zijn")
                    elif st.source_index < 0:
                        err(bname, f"BIND-index voor '{st.source_block}' mag niet negatief zijn")
                    indexable_blocks.add(st.alias)

        check_stmts(block.stmts)

    if strict and errors:
        raise ProgramValidationError(errors)
    return errors