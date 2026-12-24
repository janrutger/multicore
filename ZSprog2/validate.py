from dataclasses import dataclass, field
from transformer import (
    Program,
    Block,
    StructDef,
    VarDecl,
    ContextCall,
    Assign,
    IndexAssign,
    FieldAssign,
    FieldIndexAssign,
    FieldRead,
    FieldIndexRead,
    IndexRead,
    KeyRead,
    NewExpr,
    HeapInit,
    Free,
    AtomicBlock,
    IfStmt,
    RepeatTimes,
    RepeatUntil,
    MatchStmt,
    MatchValueArm,
    MatchCondArm,
    MatchDefaultArm,
    SyncStmt,
    BinOp,
    UnaryOp,
    ToFp,
    FromFp,
    MulFp,
    DivFp,
    Alloc,
    Poke,
    PrtcStmt,
    PlotStmt,
    MsgRead,
    MsgWrite,
)

VALID_STRUCT_FIELD_TYPES = {"PTR", "VAL", "BLOCK"}
INDEXABLE_STRUCT_FIELD_TYPES = {"PTR", "BLOCK"}
MAX_MSG_PAYLOAD = 4


@dataclass
class ContextContract:
    tag: str
    struct_name: str | None = None
    fields_used: set[str] = field(default_factory=set)
    indexed_fields_used: set[str] = field(default_factory=set)


@dataclass
class BlockContract:
    block_name: str
    indexed_reads: int = 0
    indexed_writes: int = 0
    used_in_atomic: bool = False


@dataclass
class ValContract:
    mutated_locally: bool = False


@dataclass
class ValidationResult:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    contracts: dict[str, ContextContract] = field(default_factory=dict)
    block_contracts: dict[str, BlockContract] = field(default_factory=dict)
    val_contracts: dict[str, ValContract] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return not self.errors


def validate_program(program: Program) -> ValidationResult:
    res = ValidationResult()

    # 1. Verzamel structs, vars en CONTEXT-blokken
    structs: dict[str, StructDef] = {}
    blocks_by_name: dict[str, Block] = {}
    cpu0: Block | None = None

    for block in program.blocks:
        if block.kind == "CPU0":
            cpu0 = block
        elif block.kind == "CONTEXT" and block.name:
            if block.name in blocks_by_name:
                res.errors.append(f"Dubbele CONTEXT-definitie: '{block.name}'")
            blocks_by_name[block.name] = block

        if block.declare:
            seen_names: set[str] = set()
            for s in block.declare.structs:
                if s.name in structs:
                    res.errors.append(f"Dubbele STRUCT-definitie: '{s.name}'")
                structs[s.name] = s
                _validate_struct_fields(s, res)
            for v in block.declare.vars:
                if v.name in seen_names:
                    res.errors.append(f"Dubbele declaratie '{v.name}' in {block.name or block.kind}")
                seen_names.add(v.name)
                if v.kind == "block" and not isinstance(v.array_size, int):
                    res.errors.append(f"Blok '{v.name}' mist een oplosbare integer-grootte")
                elif v.kind == "block" and v.array_size <= 0:
                    res.errors.append(f"Blok '{v.name}' moet grootte > 0 hebben")

    if cpu0 is None:
        res.errors.append("Programma mist een CPU0-blok")
        return res

    # 2. MAP-basischecks
    if program.map_config.pool is not None and program.map_config.pool <= 0:
        res.errors.append("POOL moet groter zijn dan 0")
    for mem in program.map_config.memory or []:
        if mem.size <= 0:
            res.errors.append(f"MEMORY-segment {mem.section} moet grootte > 0 hebben")

    # 3. Leid variabele-types in CPU0 af (vooral struct-types via NEW)
    cpu0_vars: dict[str, VarDecl] = {}
    if cpu0.declare:
        for v in cpu0.declare.vars:
            cpu0_vars[v.name] = v
    var_struct_types: dict[str, str] = {}
    pointer_vars: set[str] = set()
    block_sizes: dict[str, int] = {
        name: v.array_size
        for name, v in cpu0_vars.items()
        if v.kind == "block" and isinstance(v.array_size, int)
    }
    block_names: set[str] = set(block_sizes.keys())

    def infer_cpu0_stmts(stmts: list[object]) -> None:
        for stmt in stmts:
            if isinstance(stmt, Assign):
                if stmt.target not in cpu0_vars:
                    res.errors.append(
                        f"Toewijzing aan onbekende variabele '{stmt.target}' (ontbreekt in DECLARE)"
                    )
                elif isinstance(stmt.value, NewExpr):
                    if stmt.value.struct_name not in structs:
                        res.errors.append(f"Onbekende STRUCT '{stmt.value.struct_name}' in NEW")
                    else:
                        var_struct_types[stmt.target] = stmt.value.struct_name
                        pointer_vars.add(stmt.target)
                elif isinstance(stmt.value, Alloc):
                    pointer_vars.add(stmt.target)
                    var_struct_types.pop(stmt.target, None)
                elif isinstance(stmt.value, int) and stmt.value == 0:
                    pointer_vars.discard(stmt.target)
                    var_struct_types.pop(stmt.target, None)
                else:
                    _check_cpu0_expr(stmt.value, structs, var_struct_types, res)
            elif isinstance(stmt, FieldAssign):
                _check_cpu0_field(
                    stmt.target, stmt.field, structs, var_struct_types, res, indexed=False
                )
                _check_cpu0_expr(stmt.value, structs, var_struct_types, res)
            elif isinstance(stmt, FieldIndexAssign):
                _check_cpu0_field(
                    stmt.target, stmt.field, structs, var_struct_types, res, indexed=True
                )
                _check_cpu0_expr(stmt.index, structs, var_struct_types, res)
                _check_cpu0_expr(stmt.value, structs, var_struct_types, res)
            elif isinstance(stmt, IndexAssign):
                _check_cpu0_expr(stmt.index, structs, var_struct_types, res)
                _check_cpu0_expr(stmt.value, structs, var_struct_types, res)
            elif isinstance(stmt, ContextCall):
                ctx_name = stmt.name
                tag = stmt.arg.tag
                arg_name = stmt.arg.name
                inferred_struct = var_struct_types.get(arg_name) if tag == "PTR" else None

                contract = res.contracts.get(ctx_name)
                if contract is None:
                    res.contracts[ctx_name] = ContextContract(tag=tag, struct_name=inferred_struct)
                else:
                    if contract.tag != tag:
                        res.errors.append(
                            f"CONTEXT '{ctx_name}' heeft botsende tags: '{contract.tag}' vs '{tag}'"
                        )
                    if tag == "PTR" and contract.struct_name and inferred_struct:
                        if contract.struct_name != inferred_struct:
                            res.errors.append(
                                f"CONTEXT '{ctx_name}' verwacht PTR({contract.struct_name}), "
                                f"maar krijgt PTR({inferred_struct}) via '{arg_name}'"
                            )
                    elif tag == "PTR" and contract.struct_name is None and inferred_struct:
                        contract.struct_name = inferred_struct
            elif isinstance(stmt, HeapInit):
                if stmt.base not in block_names:
                    res.errors.append(f"HEAP-buffer '{stmt.base}' is geen gedeclareerd blok")
                elif not isinstance(stmt.size, int) or stmt.size <= 0:
                    res.errors.append(f"HEAP-grootte voor '{stmt.base}' is ongeldig")
                elif stmt.size > block_sizes[stmt.base]:
                    res.errors.append(
                        f"HEAP-grootte ({stmt.size}) voor '{stmt.base}' overschrijdt "
                        f"blokgrootte ({block_sizes[stmt.base]})"
                    )
                elif stmt.size < 8:
                    res.warnings.append(
                        f"HEAP-grootte ({stmt.size}) voor '{stmt.base}' is kleiner dan "
                        "aanbevolen minimum (8 woorden incl. 3-woorden header)"
                    )
            elif isinstance(stmt, Free):
                if isinstance(stmt.ptr, str):
                    if stmt.ptr in block_names:
                        res.errors.append(f"FREE op statisch blok '{stmt.ptr}' is niet toegestaan")
                    elif stmt.ptr not in cpu0_vars:
                        res.errors.append(f"FREE op onbekende variabele '{stmt.ptr}'")
                    elif stmt.ptr not in pointer_vars:
                        res.warnings.append(
                            f"FREE op '{stmt.ptr}' zonder voorafgaande ALLOC of NEW"
                        )
                elif isinstance(stmt.ptr, FieldRead):
                    _check_cpu0_field(
                        stmt.ptr.base, stmt.ptr.field, structs, var_struct_types, res, indexed=False
                    )
                    struct_name = var_struct_types.get(stmt.ptr.base)
                    struct_def = structs.get(struct_name) if struct_name else None
                    field_def = next(
                        (f for f in struct_def.fields if f.name == stmt.ptr.field), None
                    ) if struct_def else None
                    if field_def is not None:
                        ftype = getattr(field_def, "value_type", "VAL")
                        if ftype == "BLOCK":
                            res.errors.append(
                                f"CPU0: FREE op BLOCK-veld '{stmt.ptr.base}.{stmt.ptr.field}' is niet toegestaan"
                            )
                        elif ftype != "PTR":
                            res.warnings.append(
                                f"CPU0: FREE op '{stmt.ptr.base}.{stmt.ptr.field}' (type={ftype}) zonder PTR-annotatie"
                            )
                else:
                    res.errors.append("FREE vereist een pointer-variabele of struct-veld")
            elif isinstance(stmt, RepeatTimes):
                if not isinstance(stmt.count, int) or stmt.count < 0:
                    res.errors.append("REPEAT TIMES vereist een oplosbaar niet-negatief getal")
                infer_cpu0_stmts(stmt.body)
            elif isinstance(stmt, (SyncStmt, AtomicBlock)):
                infer_cpu0_stmts(stmt.body)
            elif isinstance(stmt, IfStmt):
                infer_cpu0_stmts(stmt.then_body)
                infer_cpu0_stmts(stmt.else_body)
            elif isinstance(stmt, RepeatUntil):
                infer_cpu0_stmts(stmt.body)
            elif isinstance(stmt, MatchStmt):
                for arm in stmt.arms:
                    infer_cpu0_stmts(arm.body)
            elif isinstance(stmt, MsgWrite):
                _validate_msg_tag(stmt.tag, "CPU0", res)
                _validate_msg_arity("WRITE", len(stmt.values), "CPU0", res)
                for v in stmt.values:
                    _check_cpu0_expr(v, structs, var_struct_types, res)
            elif isinstance(stmt, MsgRead):
                _validate_msg_tag(stmt.tag, "CPU0", res)
                _validate_msg_arity("READ", len(stmt.targets), "CPU0", res)
                for t in stmt.targets:
                    _check_cpu0_read_target(t, cpu0_vars, structs, var_struct_types, res)
                infer_cpu0_stmts(stmt.body)
            

    infer_cpu0_stmts(cpu0.stmts)

    # 4. Controleer alle CONTEXT-blokken tegen hun contract
    for name, ctx_block in blocks_by_name.items():
        contract = res.contracts.get(name)
        if contract is None:
            res.warnings.append(f"CONTEXT '{name}' wordt nergens aangeroepen")
            continue

        param_name = ctx_block.params[0] if ctx_block.params else None
        local_names = {v.name for v in (ctx_block.declare.vars if ctx_block.declare else [])}
        if param_name and param_name in local_names:
            res.errors.append(
                f"CONTEXT '{name}': parameter '{param_name}' conflicteert met lokale DECLARE"
            )

        def check_ctx_stmts(stmts: list[object]) -> None:
            for stmt in stmts:
                if isinstance(stmt, AtomicBlock):
                    if param_name and stmt.target == param_name and contract.tag == "VAL":
                        res.errors.append(
                            f"CONTEXT '{name}': ATOMIC op VAL-parameter '{param_name}' is ongeldig"
                        )
                    check_ctx_stmts(stmt.body)
                elif isinstance(stmt, FieldAssign):
                    _check_field(name, stmt.target, stmt.field, structs, contract, param_name, res, indexed=False)
                    _check_expr(name, stmt.value, structs, contract, param_name, res)
                elif isinstance(stmt, FieldIndexAssign):
                    _check_field(name, stmt.target, stmt.field, structs, contract, param_name, res, indexed=True)
                    _check_expr(name, stmt.index, structs, contract, param_name, res)
                    _check_expr(name, stmt.value, structs, contract, param_name, res)
                elif isinstance(stmt, IndexAssign):
                    _check_expr(name, stmt.index, structs, contract, param_name, res)
                    _check_expr(name, stmt.value, structs, contract, param_name, res)
                elif isinstance(stmt, Assign):
                    _check_expr(name, stmt.value, structs, contract, param_name, res)
                elif isinstance(stmt, Poke):
                    _check_expr(name, stmt.address, structs, contract, param_name, res)
                    _check_expr(name, stmt.value, structs, contract, param_name, res)
                elif isinstance(stmt, PrtcStmt):
                    res.errors.append(
                        f"CONTEXT '{name}': PRTC mag alleen in CPU0 gebruikt worden"
                    )
                    _check_expr(name, stmt.char_expr, structs, contract, param_name, res)
                elif isinstance(stmt, Free):
                    if isinstance(stmt.ptr, str) and param_name and stmt.ptr == param_name and contract.tag == "VAL":
                        res.errors.append(
                            f"CONTEXT '{name}': FREE op VAL-parameter '{param_name}' is ongeldig"
                        )
                    elif isinstance(stmt.ptr, FieldRead) and param_name and stmt.ptr.base == param_name and contract.struct_name:
                        struct_def = structs.get(contract.struct_name)
                        field_def = next(
                            (f for f in struct_def.fields if f.name == stmt.ptr.field), None
                        ) if struct_def else None
                        if field_def is not None and getattr(field_def, "value_type", "VAL") == "BLOCK":
                            res.errors.append(
                                f"CONTEXT '{name}': FREE op BLOCK-veld '{stmt.ptr.base}.{stmt.ptr.field}' is niet toegestaan"
                            )
                    _check_expr(name, stmt.ptr, structs, contract, param_name, res)
                elif isinstance(stmt, PlotStmt):
                    res.errors.append(
                        f"CONTEXT '{name}': PLOT mag alleen in CPU0 gebruikt worden"
                    )
                    _check_expr(name, stmt.x_expr, structs, contract, param_name, res)
                    _check_expr(name, stmt.y_expr, structs, contract, param_name, res)
                    _check_expr(name, stmt.color_expr, structs, contract, param_name, res)
                elif isinstance(stmt, RepeatTimes):
                    check_ctx_stmts(stmt.body)
                elif isinstance(stmt, RepeatUntil):
                    check_ctx_stmts(stmt.body)
                elif isinstance(stmt, IfStmt):
                    check_ctx_stmts(stmt.then_body)
                    check_ctx_stmts(stmt.else_body)
                elif isinstance(stmt, SyncStmt):
                    check_ctx_stmts(stmt.body)
                elif isinstance(stmt, MatchStmt):
                    _check_expr(name, stmt.target_expr, structs, contract, param_name, res)
                    for arm in stmt.arms:
                        if isinstance(arm, MatchValueArm):
                            _check_expr(name, arm.value_expr, structs, contract, param_name, res)
                        elif isinstance(arm, MatchCondArm):
                            _check_expr(name, arm.rhs_expr, structs, contract, param_name, res)
                        check_ctx_stmts(arm.body)
                elif isinstance(stmt, MsgRead):
                    res.errors.append(
                        f"CONTEXT '{name}': READ mag alleen in CPU0 gebruikt worden"
                    )
                    _validate_msg_tag(stmt.tag, f"CONTEXT '{name}'", res)
                    _validate_msg_arity("READ", len(stmt.targets), f"CONTEXT '{name}'", res)
                    check_ctx_stmts(stmt.body)
                elif isinstance(stmt, MsgWrite):
                    _validate_msg_tag(stmt.tag, f"CONTEXT '{name}'", res)
                    _validate_msg_arity("WRITE", len(stmt.values), f"CONTEXT '{name}'", res)
                    for v in stmt.values:
                        _check_expr(name, v, structs, contract, param_name, res)

        check_ctx_stmts(ctx_block.stmts)

    return res


def _validate_struct_fields(struct_def: StructDef, res: ValidationResult) -> None:
    seen_fields: set[str] = set()
    for f in struct_def.fields:
        if f.name in seen_fields:
            res.errors.append(f"Dubbel veld '{f.name}' in STRUCT '{struct_def.name}'")
        seen_fields.add(f.name)

        ftype = getattr(f, "value_type", "VAL")
        if ftype not in VALID_STRUCT_FIELD_TYPES:
            res.errors.append(
                f"STRUCT '{struct_def.name}': ongeldig veldtype '{ftype}' op '{f.name}'"
            )


def _check_struct_field_type(
    scope_label: str,
    target: str,
    field_name: str,
    struct_name: str | None,
    structs: dict[str, StructDef],
    res: ValidationResult,
    indexed: bool,
) -> None:
    if not struct_name:
        return
    struct_def = structs.get(struct_name)
    if not struct_def:
        return
    field_map = {f.name: f for f in struct_def.fields}
    field_def = field_map.get(field_name)
    if field_def is None:
        res.errors.append(
            f"{scope_label}: onbekend veld '{field_name}' op STRUCT '{struct_name}'"
        )
        return
    ftype = getattr(field_def, "value_type", "VAL")
    if indexed and ftype not in INDEXABLE_STRUCT_FIELD_TYPES:
        res.errors.append(
            f"{scope_label}: geïndexeerde toegang '{target}.{field_name}[...]' vereist PTR- of BLOCK-veld "
            f"(gevonden: {ftype})"
        )


def _check_cpu0_field(
    target: str,
    field_name: str,
    structs: dict[str, StructDef],
    var_struct_types: dict[str, str],
    res: ValidationResult,
    indexed: bool,
) -> None:
    struct_name = var_struct_types.get(target)
    if struct_name is None:
        return
    _check_struct_field_type(
        "CPU0", target, field_name, struct_name, structs, res, indexed=indexed
    )


def _check_cpu0_expr(
    expr: object,
    structs: dict[str, StructDef],
    var_struct_types: dict[str, str],
    res: ValidationResult,
) -> None:
    if isinstance(expr, KeyRead):
        return
    if isinstance(expr, FieldRead):
        _check_cpu0_field(expr.base, expr.field, structs, var_struct_types, res, indexed=False)
    elif isinstance(expr, FieldIndexRead):
        _check_cpu0_field(expr.base, expr.field, structs, var_struct_types, res, indexed=True)
        _check_cpu0_expr(expr.index, structs, var_struct_types, res)
    elif isinstance(expr, IndexRead):
        _check_cpu0_expr(expr.index, structs, var_struct_types, res)
    elif isinstance(expr, BinOp):
        _check_cpu0_expr(expr.left, structs, var_struct_types, res)
        _check_cpu0_expr(expr.right, structs, var_struct_types, res)
    elif isinstance(expr, UnaryOp):
        _check_cpu0_expr(expr.operand, structs, var_struct_types, res)
    elif isinstance(expr, (ToFp, FromFp)):
        _check_cpu0_expr(expr.value, structs, var_struct_types, res)
    elif isinstance(expr, (MulFp, DivFp)):
        _check_cpu0_expr(expr.left, structs, var_struct_types, res)
        _check_cpu0_expr(expr.right, structs, var_struct_types, res)
    elif isinstance(expr, Alloc):
        _check_cpu0_expr(expr.size, structs, var_struct_types, res)


def _check_field(
    ctx_name: str,
    target: str,
    field_name: str,
    structs: dict[str, StructDef],
    contract: ContextContract,
    param_name: str | None,
    res: ValidationResult,
    indexed: bool,
) -> None:
    if param_name and target == param_name:
        if contract.tag != "PTR":
            res.errors.append(
                f"CONTEXT '{ctx_name}': veldtoegang '{target}.{field_name}' vereist PTR-contract"
            )
            return
        _check_struct_field_type(
            f"CONTEXT '{ctx_name}'",
            target,
            field_name,
            contract.struct_name,
            structs,
            res,
            indexed=indexed,
        )
        contract.fields_used.add(field_name)
        if indexed:
            contract.indexed_fields_used.add(field_name)


def _check_expr(
    ctx_name: str,
    expr: object,
    structs: dict[str, StructDef],
    contract: ContextContract,
    param_name: str | None,
    res: ValidationResult,
) -> None:
    if isinstance(expr, KeyRead):
        res.errors.append(
            f"CONTEXT '{ctx_name}': KEY mag alleen in CPU0 gebruikt worden"
        )
    elif isinstance(expr, FieldRead):
        _check_field(ctx_name, expr.base, expr.field, structs, contract, param_name, res, indexed=False)
    elif isinstance(expr, FieldIndexRead):
        _check_field(ctx_name, expr.base, expr.field, structs, contract, param_name, res, indexed=True)
        _check_expr(ctx_name, expr.index, structs, contract, param_name, res)
    elif isinstance(expr, IndexRead):
        _check_expr(ctx_name, expr.index, structs, contract, param_name, res)
    elif isinstance(expr, BinOp):
        _check_expr(ctx_name, expr.left, structs, contract, param_name, res)
        _check_expr(ctx_name, expr.right, structs, contract, param_name, res)
    elif isinstance(expr, UnaryOp):
        _check_expr(ctx_name, expr.operand, structs, contract, param_name, res)
    elif isinstance(expr, (ToFp, FromFp)):
        _check_expr(ctx_name, expr.value, structs, contract, param_name, res)
    elif isinstance(expr, (MulFp, DivFp)):
        _check_expr(ctx_name, expr.left, structs, contract, param_name, res)
        _check_expr(ctx_name, expr.right, structs, contract, param_name, res)
    elif isinstance(expr, Alloc):
        _check_expr(ctx_name, expr.size, structs, contract, param_name, res)

def _validate_msg_tag(tag: object, scope_label: str, res: ValidationResult) -> None:
    if not isinstance(tag, int) or isinstance(tag, bool):
        res.errors.append(
            f"{scope_label}: bericht-tag moet een oplosbare integer of CONST zijn (gevonden: {tag!r})"
        )


def _validate_msg_arity(kind: str, count: int, scope_label: str, res: ValidationResult) -> None:
    if count > MAX_MSG_PAYLOAD:
        res.errors.append(
            f"{scope_label}: {kind} ondersteunt maximaal {MAX_MSG_PAYLOAD} waarden (gevonden: {count})"
        )


def _check_cpu0_read_target(
    target: object,
    cpu0_vars: dict[str, VarDecl],
    structs: dict[str, StructDef],
    var_struct_types: dict[str, str],
    res: ValidationResult,
) -> None:
    if not isinstance(target, tuple) or not target:
        res.errors.append("CPU0: ongeldig READ-doel")
        return
    kind = target[0]
    if kind == "var":
        if target[1] not in cpu0_vars:
            res.errors.append(f"CPU0: READ naar onbekende variabele '{target[1]}'")
    elif kind == "index":
        if target[1] not in cpu0_vars:
            res.errors.append(f"CPU0: READ naar onbekend blok/pointer '{target[1]}'")
        _check_cpu0_expr(target[2], structs, var_struct_types, res)
    elif kind == "field":
        _check_cpu0_field(target[1], target[2], structs, var_struct_types, res, indexed=False)
    elif kind == "field_index":
        _check_cpu0_field(target[1], target[2], structs, var_struct_types, res, indexed=True)
        _check_cpu0_expr(target[3], structs, var_struct_types, res)
