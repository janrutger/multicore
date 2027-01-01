from __future__ import annotations

from dataclasses import dataclass, field
from lark import Token, Transformer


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
class AddrExpr:
    target: str


@dataclass
class BindStmt:
    alias: str
    source_block: str
    source_index: object

@dataclass
class ToFpExpr:
    expr: object


@dataclass
class FromFpExpr:
    expr: object


@dataclass
class MulFpExpr:
    left: object
    right: object


@dataclass
class DivFpExpr:
    left: object
    right: object

@dataclass
class RndExpr:
    seed: str
    size: object  # int na resolve_constants


@dataclass
class VarDecl:
    name: str
    kind: str  # "scalar" | "block"
    init_expr: object | None = None
    array_size: object | None = None


@dataclass
class DeclareBlock:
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


# --- Atoms & Expressions ---
@dataclass
class ConstRef:
    name: str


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
class KeyRead:
    pass


@dataclass
class IndexRead:
    base: str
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
    tag: str  # "VAL" | "BLOCK"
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
class MsgWrite:
    tag: object  # int of str (CONST-naam, later opgelost)
    values: list[object]


@dataclass
class MsgRead:
    tag: object
    targets: list[object]
    body: list[object]

@dataclass
class TryContextCall:
    name: str
    arg: ContextArg
    retry_count: object | None = None
    exception_body: list[object] = field(default_factory=list)


_STMT_TYPES = (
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
    TryContextCall,
    Assign,
    IndexAssign,
    MsgWrite,
    MsgRead,
    BindStmt,
)


class SternV3Transformer(Transformer):
    def INT(self, tok: Token) -> int:
        return int(tok)

    def IDENT(self, tok: Token) -> str:
        return str(tok)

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

    def scale_stmt(self, items):
        return ("SCALE", int(items[0]))

    def to_fp(self, items):
        return ToFpExpr(items[0])

    def from_fp(self, items):
        return FromFpExpr(items[0])

    def mul_fp(self, items):
        return MulFpExpr(items[0], items[1])

    def div_fp(self, items):
        return DivFpExpr(items[0], items[1])

    def map_item(self, items):
        return items[0]

    def pool_stmt(self, items):
        return ("POOL", int(items[0]))

    def const_stmt(self, items):
        return ConstDecl(name=str(items[0]), expr=items[1])

    def memory_block(self, items):
        return list(items)

    def mem_entry(self, items):
        return MemoryEntry(section=str(items[0]).upper(), size=int(items[1]))

    def const_int(self, items):
        return int(items[0])

    def const_neg(self, items):
        return UnaryOp("-", items[0])

    def const_ident(self, items):
        return ConstRef(str(items[0]))

    def const_add(self, items):
        return BinOp("+", items[0], items[1])

    def const_sub(self, items):
        return BinOp("-", items[0], items[1])

    def const_mul(self, items):
        return BinOp("*", items[0], items[1])

    def const_div(self, items):
        return BinOp("/", items[0], items[1])

    def const_mod(self, items):
        return BinOp("%", items[0], items[1])

    def rnd_expr(self, items):
        return RndExpr(seed=str(items[0]), size=items[1])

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
                params.append(str(item))
        return Block(kind="CONTEXT", name=name, params=params, declare=declare, stmts=stmts)

    def declare_block(self, items):
        vars_ = [item for item in items if isinstance(item, VarDecl)]
        return DeclareBlock(vars=vars_)

    def decl_item(self, items):
        return items[0]

    def block_decl(self, items):
        return VarDecl(name=str(items[0]), kind="block", array_size=items[1])

    def scalar_decl(self, items):
        return VarDecl(name=str(items[0]), kind="scalar", init_expr=items[1])

    # --- Statements ---
    def block_body(self, items):
        return [item for item in items if isinstance(item, _STMT_TYPES)]

    def addr_expr(self, items):
        return AddrExpr(target=str(items[0]))

    def bind_stmt(self, items):
        return BindStmt(
            alias=str(items[0]),
            source_block=str(items[1]),
            source_index=items[2],
        )

    def msg_tag(self, items):
        val = items[0]
        if isinstance(val, int):
            return val
        if isinstance(val, Token) and val.type == "INT":
            return int(val)
        return str(val)

    def msg_atom_list(self, items):
        return list(items)

    def msg_target_list(self, items):
        return list(items)

    def write_stmt(self, items):
        tag = items[0]
        values = items[1] if len(items) > 1 else []
        return MsgWrite(tag=tag, values=values)

    def read_stmt(self, items):
        tag = items[0]
        targets: list[object] = []
        body: list[object] = []
        for item in items[1:]:
            if isinstance(item, list) and item and isinstance(item[0], tuple) and item[0][0] in ("var", "index"):
                targets = item
            elif isinstance(item, list):
                body = item
        return MsgRead(tag=tag, targets=targets, body=body)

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

    def retry_count(self, items):
        return items[0]

    def try_context_call(self, items):
        name = str(items[0])
        arg = items[1]
        retry_count = None
        exception_body: list[object] = []

        for item in items[2:]:
            if isinstance(item, list):
                exception_body = item
            else:
                retry_count = item

        return TryContextCall(
            name=name,
            arg=arg,
            retry_count=retry_count,
            exception_body=exception_body,
        )

    def var_lval(self, items):
        return ("var", str(items[0]))

    def index_lval(self, items):
        return ("index", str(items[0]), items[1])

    def assign_stmt(self, items):
        lval, rhs = items[0], items[1]
        kind = lval[0]
        if kind == "var":
            return Assign(target=lval[1], value=rhs)
        if kind == "index":
            return IndexAssign(target=lval[1], index=lval[2], value=rhs)
        raise ValueError(f"Onbekende lvalue: {lval!r}")

    # --- Atoms, Conditions & Expressions ---
    def neg_int(self, items):
        return -int(items[0])

    def int_atom(self, items):
        return int(items[0])

    def var_atom(self, items):
        return str(items[0])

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

    def key_expr(self, items):
        return KeyRead()

    def index_read(self, items):
        return IndexRead(base=str(items[0]), index=items[1])


def _eval_const_expr(expr: object, env: dict[str, int], seen: set[str]) -> int:
    if isinstance(expr, bool):
        raise ValueError("Bool is geen geldige constante")
    if isinstance(expr, int):
        return expr
    if isinstance(expr, ConstRef):
        if expr.name in env:
            return env[expr.name]
        raise KeyError(f"Onbekende constante '{expr.name}'")
    if isinstance(expr, UnaryOp) and expr.op == "-":
        return -_eval_const_expr(expr.operand, env, seen)
    if isinstance(expr, BinOp):
        a = _eval_const_expr(expr.left, env, seen)
        b = _eval_const_expr(expr.right, env, seen)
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


def resolve_constants(program: Program) -> Program:
    """Evalueert MAP CONST-declaraties en vult bekende constanten in waar toegestaan."""
    env: dict[str, int] = {}
    pending = list(program.map_config.consts or [])

    # Multi-pass voor voorwaartse/afhankelijke constanten, met cyclusdetectie
    while pending:
        progressed = False
        next_pending: list[ConstDecl] = []
        for decl in pending:
            try:
                val = _eval_const_expr(decl.expr, env, {decl.name})
                env[decl.name] = val
                progressed = True
            except KeyError:
                next_pending.append(decl)
        if not progressed:
            names = ", ".join(d.name for d in next_pending)
            raise ValueError(f"Ongeldige of circulaire CONST-definities: {names}")
        pending = next_pending

    def subst_expr(node: object) -> object:
        if isinstance(node, ConstRef):
            return env[node.name]
        if isinstance(node, str) and node in env:
            # Alleen als atom-ident een CONST is, pas in validate.py/emit.py onderscheiden
            return env[node]
        if isinstance(node, UnaryOp):
            return UnaryOp(node.op, subst_expr(node.operand))
        if isinstance(node, BinOp):
            return BinOp(node.op, subst_expr(node.left), subst_expr(node.right))
        if isinstance(node, IndexRead):
            return IndexRead(node.base, subst_expr(node.index))
        if isinstance(node, CondAtom):
            return CondAtom(node.op, subst_expr(node.left), subst_expr(node.right))
        if isinstance(node, Cond):
            return Cond([subst_expr(a) for a in node.atoms])
        if isinstance(node, ToFpExpr):
            return ToFpExpr(subst_expr(node.expr))
        if isinstance(node, FromFpExpr):
            return FromFpExpr(subst_expr(node.expr))
        if isinstance(node, MulFpExpr):
            return MulFpExpr(subst_expr(node.left), subst_expr(node.right))
        if isinstance(node, DivFpExpr):
            return DivFpExpr(subst_expr(node.left), subst_expr(node.right))
        if isinstance(node, RndExpr):
            sz = node.size
            if not isinstance(sz, int) or isinstance(sz, bool):
                sz = _eval_const_expr(sz, env, set())
            return RndExpr(seed=node.seed, size=sz)
            
        return node

    def subst_stmt(stmt: object) -> object:
        if isinstance(stmt, Assign):
            return Assign(stmt.target, subst_expr(stmt.value))
        if isinstance(stmt, IndexAssign):
            return IndexAssign(stmt.target, subst_expr(stmt.index), subst_expr(stmt.value))
        if isinstance(stmt, Poke):
            return Poke(subst_expr(stmt.address), subst_expr(stmt.value))
        if isinstance(stmt, TryContextCall):
            retry = stmt.retry_count
            if isinstance(retry, ConstRef):
                retry = _eval_const_expr(retry, env, set())
            elif isinstance(retry, str) and retry in env:
                retry = env[retry]
            return TryContextCall(
                name=stmt.name,
                arg=stmt.arg,
                retry_count=retry,
                exception_body=[subst_stmt(s) for s in stmt.exception_body],
            )
        if isinstance(stmt, PrtcStmt):
            return PrtcStmt(subst_expr(stmt.char_expr))
        if isinstance(stmt, PlotStmt):
            return PlotStmt(subst_expr(stmt.x_expr), subst_expr(stmt.y_expr), subst_expr(stmt.color_expr))
        if isinstance(stmt, BindStmt):
            src_idx = stmt.source_index
            if not isinstance(src_idx, int) or isinstance(src_idx, bool):
                src_idx = _eval_const_expr(src_idx, env, set())
            return BindStmt(
                alias=stmt.alias,
                source_block=stmt.source_block,
                source_index=src_idx,
            )
        if isinstance(stmt, MsgWrite):
            tag = env[stmt.tag] if isinstance(stmt.tag, str) and stmt.tag in env else stmt.tag
            return MsgWrite(tag, [subst_expr(v) for v in stmt.values])
        if isinstance(stmt, MsgRead):
            tag = env[stmt.tag] if isinstance(stmt.tag, str) and stmt.tag in env else stmt.tag
            targets = [
                ("index", t[1], subst_expr(t[2])) if isinstance(t, tuple) and t[0] == "index" else t
                for t in stmt.targets
            ]
            return MsgRead(tag, targets, [subst_stmt(s) for s in stmt.body])
        if isinstance(stmt, SyncStmt):
            return SyncStmt([subst_stmt(s) for s in stmt.body])
        if isinstance(stmt, AtomicBlock):
            return AtomicBlock(stmt.target, [subst_stmt(s) for s in stmt.body])
        if isinstance(stmt, IfStmt):
            return IfStmt(
                subst_expr(stmt.cond),
                [subst_stmt(s) for s in stmt.then_body],
                [subst_stmt(s) for s in stmt.else_body],
            )
        if isinstance(stmt, RepeatTimes):
            count = _eval_const_expr(stmt.count, env, set()) if not isinstance(stmt.count, int) else stmt.count
            return RepeatTimes(count, [subst_stmt(s) for s in stmt.body])
        if isinstance(stmt, RepeatUntil):
            return RepeatUntil(subst_expr(stmt.cond), [subst_stmt(s) for s in stmt.body])
        if isinstance(stmt, MatchStmt):
            arms = []
            for arm in stmt.arms:
                if isinstance(arm, MatchDefaultArm):
                    arms.append(MatchDefaultArm([subst_stmt(s) for s in arm.body]))
                elif isinstance(arm, MatchCondArm):
                    arms.append(MatchCondArm(arm.op, subst_expr(arm.rhs_expr), [subst_stmt(s) for s in arm.body]))
                elif isinstance(arm, MatchValueArm):
                    arms.append(MatchValueArm(subst_expr(arm.value_expr), [subst_stmt(s) for s in arm.body]))
            return MatchStmt(subst_expr(stmt.target_expr), arms)
        return stmt

    new_blocks: list[Block] = []
    for block in program.blocks:
        new_decl = None
        if block.declare:
            new_vars = []
            for v in block.declare.vars:
                arr_sz = (
                    _eval_const_expr(v.array_size, env, set())
                    if v.array_size is not None and not isinstance(v.array_size, int)
                    else v.array_size
                )
                init_val = (
                    _eval_const_expr(v.init_expr, env, set())
                    if v.init_expr is not None and not isinstance(v.init_expr, int)
                    else v.init_expr
                )
                new_vars.append(VarDecl(v.name, v.kind, init_expr=init_val, array_size=arr_sz))
            new_decl = DeclareBlock(vars=new_vars)
        new_stmts = [subst_stmt(s) for s in block.stmts]
        new_blocks.append(Block(block.kind, block.name, list(block.params), new_decl, new_stmts))

    return Program(map_config=program.map_config, blocks=new_blocks)