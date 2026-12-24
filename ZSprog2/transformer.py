from dataclasses import dataclass
from lark import Transformer, Token


@dataclass
class MemoryEntry:
    section: str
    size: int


@dataclass
class ConstDecl:
    name: str
    expr: object


@dataclass
class MapConfig:
    pool: int | None = None
    scale: int | None = None
    consts: list[ConstDecl] | None = None
    memory: list[MemoryEntry] | None = None


@dataclass
class StructField:
    name: str
    expr: object
    value_type: str = "VAL"  # "VAL" | "PTR" | "BLOCK"


@dataclass
class StructDef:
    name: str
    fields: list[StructField]


@dataclass
class VarDecl:
    name: str
    kind: str  # "scalar" | "block"
    init_expr: object | None = None
    array_size: object | None = None


@dataclass
class DeclareBlock:
    structs: list[StructDef]
    vars: list[VarDecl]


@dataclass
class Block:
    kind: str  # "CPU0" | "CONTEXT"
    name: str | None
    params: list[str]
    declare: DeclareBlock | None
    stmts: list[object]


@dataclass
class Program:
    map_config: MapConfig
    blocks: list[Block]


# --- Expressions ---
@dataclass
class BinOp:
    op: str
    left: object
    right: object


@dataclass
class UnaryOp:
    op: str
    operand: object


@dataclass
class NewExpr:
    struct_name: str


@dataclass
class BlockRef:
    name: str


@dataclass
class Alloc:
    size: object


@dataclass
class KeyRead:
    pass


@dataclass
class ToFp:
    value: object


@dataclass
class FromFp:
    value: object


@dataclass
class MulFp:
    left: object
    right: object


@dataclass
class DivFp:
    left: object
    right: object


@dataclass
class IndexRead:
    base: str
    index: object


@dataclass
class FieldRead:
    base: str
    field: str


@dataclass
class FieldIndexRead:
    base: str
    field: str
    index: object


# --- Conditions & Match ---
@dataclass
class CondAtom:
    op: str
    left: object
    right: object


@dataclass
class Cond:
    atoms: list[CondAtom]


@dataclass
class MatchValueArm:
    value_expr: object
    body: list[object]


@dataclass
class MatchCondArm:
    op: str
    rhs_expr: object
    body: list[object]


@dataclass
class MatchDefaultArm:
    body: list[object]


# --- Statements ---
@dataclass
class HeapInit:
    base: str
    size: object


@dataclass
class Free:
    ptr: object


@dataclass
class Poke:
    address: object
    value: object


@dataclass
class PrtcStmt:
    char_expr: object


@dataclass
class PlotStmt:
    x_expr: object
    y_expr: object
    color_expr: object


@dataclass
class SyncStmt:
    body: list[object]


@dataclass
class AtomicBlock:
    target: str
    body: list[object]


@dataclass
class IfStmt:
    cond: Cond
    then_body: list[object]
    else_body: list[object]


@dataclass
class RepeatTimes:
    count: object
    body: list[object]


@dataclass
class RepeatUntil:
    cond: Cond
    body: list[object]


@dataclass
class MatchStmt:
    target_expr: object
    arms: list[object]


@dataclass
class ContextArg:
    tag: str  # "VAL" | "BLOCK" | "PTR"
    name: str


@dataclass
class ContextCall:
    name: str
    arg: ContextArg


@dataclass
class Assign:
    target: str
    value: object


@dataclass
class IndexAssign:
    target: str
    index: object
    value: object


@dataclass
class FieldAssign:
    target: str
    field: str
    value: object


@dataclass
class FieldIndexAssign:
    target: str
    field: str
    index: object
    value: object

@dataclass
class MsgWrite:
    tag: object  # int of str (CONST-naam, later opgelost)
    values: list[object]


@dataclass
class MsgRead:
    tag: object
    targets: list[object]  # lvalue-tuples uit var_lval/index_lval/field_lval/field_index_lval
    body: list[object]


_STMT_TYPES = (
    HeapInit,
    Free,
    Poke,
    PrtcStmt,
    PlotStmt,
    SyncStmt,
    AtomicBlock,
    IfStmt,
    RepeatTimes,
    RepeatUntil,
    MatchStmt,
    ContextCall,
    Assign,
    IndexAssign,
    FieldAssign,
    FieldIndexAssign,
    MsgWrite,
    MsgRead,
)


class SternTransformer(Transformer):
    def start(self, items):
        return items[0]

    def program(self, items):
        map_cfg = items[0]
        cpu0 = items[1]
        contexts = list(items[2:])
        return Program(map_config=map_cfg, blocks=[cpu0, *contexts])

    # --- MAP ---
    def map_block(self, items):
        pool = None
        scale = None
        consts: list[ConstDecl] = []
        memory: list[MemoryEntry] = []
        for item in items:
            if isinstance(item, tuple) and item[0] == "POOL":
                pool = item[1]
            elif isinstance(item, tuple) and item[0] == "SCALE":
                scale = item[1]
            elif isinstance(item, ConstDecl):
                consts.append(item)
            elif isinstance(item, list):
                memory.extend(item)
        return MapConfig(pool=pool, scale=scale, consts=consts, memory=memory)

    def map_item(self, items):
        return items[0]

    def decl_item(self, items):
        return items[0]

    def pool_stmt(self, items):
        return ("POOL", int(items[0]))

    def scale_stmt(self, items):
        return ("SCALE", int(items[0]))

    def const_stmt(self, items):
        return ConstDecl(name=str(items[0]), expr=items[1])

    def memory_block(self, items):
        return list(items)

    def mem_entry(self, items):
        return MemoryEntry(section=str(items[0]).upper(), size=int(items[1]))

    # --- Blocks & Declarations ---
    def cpu0_block(self, items):
        declare = None
        stmts = []
        for item in items:
            if isinstance(item, DeclareBlock):
                declare = item
            elif isinstance(item, _STMT_TYPES):
                stmts.append(item)
        return Block(kind="CPU0", name="main", params=[], declare=declare, stmts=stmts)

    def context_block(self, items):
        name = str(items[0])
        params: list[str] = []
        declare = None
        stmts = []

        for item in items[1:]:
            if isinstance(item, DeclareBlock):
                declare = item
            elif isinstance(item, _STMT_TYPES):
                stmts.append(item)
            elif isinstance(item, (str, Token)) and not declare and not stmts:
                # Optionele parameter-IDENT uit CONTEXT name(param)
                params.append(str(item))

        return Block(kind="CONTEXT", name=name, params=params, declare=declare, stmts=stmts)

    def declare_block(self, items):
        structs: list[StructDef] = []
        vars_: list[VarDecl] = []
        for item in items:
            if isinstance(item, StructDef):
                structs.append(item)
            elif isinstance(item, VarDecl):
                vars_.append(item)
        return DeclareBlock(structs=structs, vars=vars_)

    def struct_def(self, items):
        return StructDef(name=str(items[0]), fields=list(items[1:]))

    def struct_field(self, items):
        name = str(items[0])
        expr = items[1]
        value_type = str(items[2]).upper() if len(items) > 2 else "VAL"
        return StructField(name=name, expr=expr, value_type=value_type)

    def block_decl(self, items):
        return VarDecl(name=str(items[0]), kind="block", array_size=items[1])

    def scalar_decl(self, items):
        return VarDecl(name=str(items[0]), kind="scalar", init_expr=items[1])

    # --- Statements ---
    def block_body(self, items):
        return [item for item in items if isinstance(item, _STMT_TYPES)]

    def heap_stmt(self, items):
        return HeapInit(base=str(items[0]), size=items[1])

    def free_stmt(self, items):
        return Free(ptr=items[0])

    def poke_stmt(self, items):
        return Poke(address=items[0], value=items[1])

    def prtc_stmt(self, items):
        return PrtcStmt(char_expr=items[0])

    def plot_stmt(self, items):
        return PlotStmt(x_expr=items[0], y_expr=items[1], color_expr=items[2])

    def sync_stmt(self, items):
        body = items[0] if items else []
        return SyncStmt(body=body)

    def atomic_stmt(self, items):
        return AtomicBlock(target=str(items[0]), body=items[1])

    def if_stmt(self, items):
        cond = items[0]
        then_body = items[1]
        else_body = items[2] if len(items) > 2 else []
        return IfStmt(cond=cond, then_body=then_body, else_body=else_body)

    def repeat_times_stmt(self, items):
        return RepeatTimes(count=items[0], body=items[1])

    def repeat_until_stmt(self, items):
        return RepeatUntil(cond=items[0], body=items[1])

    def match_stmt(self, items):
        return MatchStmt(target_expr=items[0], arms=list(items[1:]))

    def match_default(self, items):
        return MatchDefaultArm(body=items[0])

    def match_cond(self, items):
        return MatchCondArm(op=str(items[0]), rhs_expr=items[1], body=items[2])

    def match_value(self, items):
        return MatchValueArm(value_expr=items[0], body=items[1])

    def ctx_arg(self, items):
        return ContextArg(tag=str(items[0]).upper(), name=str(items[1]))

    def context_call(self, items):
        return ContextCall(name=str(items[0]), arg=items[1])

    def var_lval(self, items):
        return ("var", str(items[0]))

    def index_lval(self, items):
        return ("index", str(items[0]), items[1])

    def field_lval(self, items):
        return ("field", str(items[0]), str(items[1]))

    def field_index_lval(self, items):
        return ("field_index", str(items[0]), str(items[1]), items[2])

    def assign_stmt(self, items):
        lval, rhs = items[0], items[1]
        kind = lval[0]
        if kind == "var":
            return Assign(target=lval[1], value=rhs)
        if kind == "index":
            return IndexAssign(target=lval[1], index=lval[2], value=rhs)
        if kind == "field":
            return FieldAssign(target=lval[1], field=lval[2], value=rhs)
        if kind == "field_index":
            return FieldIndexAssign(target=lval[1], field=lval[2], index=lval[3], value=rhs)
        raise ValueError(f"Onbekende lvalue: {lval!r}")

    # --- Conditions & Expressions ---
    def cond_atom(self, items):
        return CondAtom(left=items[0], op=str(items[1]), right=items[2])

    def cond(self, items):
        return Cond(atoms=list(items))

    def add(self, items):
        return BinOp("+", items[0], items[1])

    def sub(self, items):
        return BinOp("-", items[0], items[1])

    def mul(self, items):
        return BinOp("*", items[0], items[1])

    def div(self, items):
        return BinOp("/", items[0], items[1])

    def mod(self, items):
        return BinOp("%", items[0], items[1])

    def neg(self, items):
        return UnaryOp("-", items[0])

    def new_expr(self, items):
        return NewExpr(struct_name=str(items[0]))

    def block_ref(self, items):
        return BlockRef(name=str(items[0]))

    def alloc_expr(self, items):
        return Alloc(size=items[0])

    def key_expr(self, _items):
        return KeyRead()

    def to_fp(self, items):
        return ToFp(value=items[0])

    def from_fp(self, items):
        return FromFp(value=items[0])

    def mul_fp(self, items):
        return MulFp(left=items[0], right=items[1])

    def div_fp(self, items):
        return DivFp(left=items[0], right=items[1])

    def field_index_read(self, items):
        return FieldIndexRead(base=str(items[0]), field=str(items[1]), index=items[2])

    def index_read(self, items):
        return IndexRead(base=str(items[0]), index=items[1])

    def field_read(self, items):
        return FieldRead(base=str(items[0]), field=str(items[1]))

    def INT(self, tok):
        return int(tok)

    def IDENT(self, tok):
        return str(tok)

    def msg_tag(self, items):
        return items[0]

    def msg_expr_list(self, items):
        return list(items)

    def msg_target_list(self, items):
        return list(items)

    def write_stmt(self, items):
        tag = items[0]
        values = items[1] if len(items) > 1 and items[1] is not None else []
        return MsgWrite(tag=tag, values=values)

    def read_stmt(self, items):
        if len(items) == 1:
            return MsgRead(tag=items[0], targets=[], body=[])
        if len(items) == 2:
            return MsgRead(tag=items[0], targets=[], body=items[1])
        return MsgRead(tag=items[0], targets=items[1], body=items[2])


def _eval_const_expr(expr, const_map: dict[str, int]):
    if isinstance(expr, int):
        return expr
    if isinstance(expr, str):
        return const_map.get(expr, expr)
    if isinstance(expr, UnaryOp) and expr.op == "-":
        val = _eval_const_expr(expr.operand, const_map)
        return -val if isinstance(val, int) else UnaryOp("-", val)
    if isinstance(expr, BinOp):
        left = _eval_const_expr(expr.left, const_map)
        right = _eval_const_expr(expr.right, const_map)
        if isinstance(left, int) and isinstance(right, int):
            if expr.op == "+":
                return left + right
            if expr.op == "-":
                return left - right
            if expr.op == "*":
                return left * right
            if expr.op == "/":
                return left // right if right else 0
            if expr.op == "%":
                return left % right if right else 0
        return BinOp(expr.op, left, right)
    if isinstance(expr, ToFp):
        return ToFp(_eval_const_expr(expr.value, const_map))
    if isinstance(expr, FromFp):
        return FromFp(_eval_const_expr(expr.value, const_map))
    if isinstance(expr, MulFp):
        return MulFp(
            _eval_const_expr(expr.left, const_map),
            _eval_const_expr(expr.right, const_map),
        )
    if isinstance(expr, DivFp):
        return DivFp(
            _eval_const_expr(expr.left, const_map),
            _eval_const_expr(expr.right, const_map),
        )
    return expr


def resolve_constants(program: Program) -> Program:
    const_map: dict[str, int] = {}
    for c in program.map_config.consts or []:
        val = _eval_const_expr(c.expr, const_map)
        if isinstance(val, int):
            const_map[c.name] = val
            c.expr = val

    for block in program.blocks:
        if block.declare:
            for s in block.declare.structs:
                for f in s.fields:
                    f.expr = _eval_const_expr(f.expr, const_map)
            for v in block.declare.vars:
                if v.init_expr is not None:
                    v.init_expr = _eval_const_expr(v.init_expr, const_map)
                if v.array_size is not None:
                    v.array_size = _eval_const_expr(v.array_size, const_map)
        _resolve_stmts(block.stmts, const_map)

    return program


def _resolve_stmts(stmts: list[object], const_map: dict[str, int]) -> None:
    for stmt in stmts:
        if isinstance(stmt, HeapInit):
            stmt.size = _eval_const_expr(stmt.size, const_map)
        elif isinstance(stmt, Free):
            stmt.ptr = _eval_const_expr(stmt.ptr, const_map)
        elif isinstance(stmt, Poke):
            stmt.address = _eval_const_expr(stmt.address, const_map)
            stmt.value = _eval_const_expr(stmt.value, const_map)
        elif isinstance(stmt, PrtcStmt):
            stmt.char_expr = _eval_const_expr(stmt.char_expr, const_map)
        elif isinstance(stmt, PlotStmt):
            stmt.x_expr = _eval_const_expr(stmt.x_expr, const_map)
            stmt.y_expr = _eval_const_expr(stmt.y_expr, const_map)
            stmt.color_expr = _eval_const_expr(stmt.color_expr, const_map)
        elif isinstance(stmt, Assign):
            stmt.value = _eval_const_expr(stmt.value, const_map)
        elif isinstance(stmt, IndexAssign):
            stmt.index = _eval_const_expr(stmt.index, const_map)
            stmt.value = _eval_const_expr(stmt.value, const_map)
        elif isinstance(stmt, FieldAssign):
            stmt.value = _eval_const_expr(stmt.value, const_map)
        elif isinstance(stmt, FieldIndexAssign):
            stmt.index = _eval_const_expr(stmt.index, const_map)
            stmt.value = _eval_const_expr(stmt.value, const_map)
        elif isinstance(stmt, RepeatTimes):
            stmt.count = _eval_const_expr(stmt.count, const_map)
            _resolve_stmts(stmt.body, const_map)
        elif isinstance(stmt, RepeatUntil):
            _resolve_cond(stmt.cond, const_map)
            _resolve_stmts(stmt.body, const_map)
        elif isinstance(stmt, IfStmt):
            _resolve_cond(stmt.cond, const_map)
            _resolve_stmts(stmt.then_body, const_map)
            _resolve_stmts(stmt.else_body, const_map)
        elif isinstance(stmt, MatchStmt):
            stmt.target_expr = _eval_const_expr(stmt.target_expr, const_map)
            for arm in stmt.arms:
                if isinstance(arm, (MatchValueArm, MatchDefaultArm)):
                    if isinstance(arm, MatchValueArm):
                        arm.value_expr = _eval_const_expr(arm.value_expr, const_map)
                    _resolve_stmts(arm.body, const_map)
                elif isinstance(arm, MatchCondArm):
                    arm.rhs_expr = _eval_const_expr(arm.rhs_expr, const_map)
                    _resolve_stmts(arm.body, const_map)
        elif isinstance(stmt, (SyncStmt, AtomicBlock)):
            _resolve_stmts(stmt.body, const_map)
        elif isinstance(stmt, MsgWrite):
            stmt.tag = _eval_const_expr(stmt.tag, const_map)
            stmt.values = [_eval_const_expr(v, const_map) for v in stmt.values]
        elif isinstance(stmt, MsgRead):
            stmt.tag = _eval_const_expr(stmt.tag, const_map)
            stmt.targets = [_resolve_lvalue(t, const_map) for t in stmt.targets]
            _resolve_stmts(stmt.body, const_map)


def _resolve_lvalue(lval, const_map: dict[str, int]):
    if not isinstance(lval, tuple) or not lval:
        return lval
    kind = lval[0]
    if kind == "index":
        return ("index", lval[1], _eval_const_expr(lval[2], const_map))
    if kind == "field_index":
        return ("field_index", lval[1], lval[2], _eval_const_expr(lval[3], const_map))
    return lval


def _resolve_cond(cond: Cond, const_map: dict[str, int]) -> None:
    for atom in cond.atoms:
        atom.left = _eval_const_expr(atom.left, const_map)
        atom.right = _eval_const_expr(atom.right, const_map)