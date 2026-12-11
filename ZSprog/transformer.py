from dataclasses import dataclass, field
from lark import Transformer, Discard


@dataclass
class MemoryEntry:
    section: str
    size: int


@dataclass
class MapConfig:
    uses: list[list[str]] = field(default_factory=list)
    memory: list[MemoryEntry] = field(default_factory=list)
    pool: int | None = None
    scale: int | None = None


@dataclass
class StructField:
    name: str
    expr: str | int


@dataclass
class StructDef:
    name: str
    fields: list[StructField] = field(default_factory=list)

@dataclass
class NewExpr:
    struct_name: str

@dataclass
class FieldIndexRead:
    base: str
    field: str
    index: object


@dataclass
class FieldIndexAssign:
    target: str
    field: str
    index: object
    value: object


@dataclass
class FieldRead:
    base: str
    field: str


@dataclass
class FieldAssign:
    target: str
    field: str
    value: object


@dataclass
class VarDecl:
    name: str
    target: str | int | None
    array_size: str | int | None = None


@dataclass
class Poke:
    address: object
    value: object


@dataclass
class ContextCall:
    name: str
    arg: str

@dataclass
class SyncStmt:
    body: list[object] = field(default_factory=list)


@dataclass
class HeapInit:
    base: object
    size: object


@dataclass
class Alloc:
    size: object


@dataclass
class Free:
    ptr: object


@dataclass
class IndexRead:
    base: str
    index: object


@dataclass
class IndexAssign:
    target: str
    index: object
    value: object


@dataclass
class BinOp:
    op: str
    left: object
    right: object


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
class Assign:
    target: str
    value: object


@dataclass
class Cond:
    op: str  # "==" | ">" | "<"
    left: object
    right: object


@dataclass
class IfStmt:
    cond: Cond
    then_body: list[object]
    else_body: list[object] = field(default_factory=list)


@dataclass
class RepeatTimes:
    count: object
    body: list[object]


@dataclass
class RepeatUntil:
    cond: Cond
    body: list[object]


@dataclass
class MatchValueArm:
    value_expr: object
    body: list[object]


@dataclass
class MatchCondArm:
    op: str  # "<" | ">"
    rhs_expr: object
    body: list[object]


@dataclass
class MatchDefaultArm:
    body: list[object]


@dataclass
class MatchStmt:
    target_expr: object
    arms: list[object]


@dataclass
class AtomicBlock:
    target: str
    body: list[object]


@dataclass
class DeclareBlock:
    structs: list[StructDef] = field(default_factory=list)
    vars: list[VarDecl] = field(default_factory=list)


@dataclass
class KeyRead:
    pass


@dataclass
class PrtcStmt:
    char_expr: object


@dataclass
class PlotStmt:
    x_expr: object
    y_expr: object
    color_expr: object


@dataclass
class Block:
    kind: str  # "CPU0", "CONTEXT", "REMOTE"
    name: str | None
    params: list[str]
    declare: DeclareBlock | None
    stmts: list[object] = field(default_factory=list)


@dataclass
class Program:
    map_config: MapConfig
    blocks: list[Block] = field(default_factory=list)


class SternTransformer(Transformer):
    def nl(self, _items):
        return Discard

    def NUMBER(self, tok):
        return int(tok)

    def IDENTIFIER(self, tok):
        return str(tok)

    def params(self, items):
        return list(items)

    def memory_entry(self, items):
        section, size = items
        return MemoryEntry(section=section, size=size)

    def memory_block(self, items):
        return list(items)

    def use_stmt(self, items):
        return list(items)

    def pool_stmt(self, items):
        return ("POOL", items[0])

    def scale_stmt(self, items):
        return ("SCALE", items[0])

    def context_call(self, items):
        name, arg = items
        return ContextCall(name=str(name), arg=str(arg))

    def sync_stmt(self, items):
        body = [item for item in items if item is not None]
        return SyncStmt(body=body)

    def map_block(self, items):
        cfg = MapConfig()
        for item in items:
            if isinstance(item, list) and all(isinstance(x, MemoryEntry) for x in item):
                cfg.memory.extend(item)
            elif isinstance(item, list) and all(isinstance(x, str) for x in item):
                cfg.uses.append(item)
            elif isinstance(item, tuple) and item[0] == "POOL":
                cfg.pool = item[1]
            elif isinstance(item, tuple) and item[0] == "SCALE":
                cfg.scale = item[1]
        return cfg

    def struct_field(self, items):
        name, expr = items
        return StructField(name=name, expr=expr)

    def field_index_read(self, items):
        return FieldIndexRead(base=str(items[0]), field=str(items[1]), index=items[2])

    def field_index_assign(self, items):
        return FieldIndexAssign(
            target=str(items[0]),
            field=str(items[1]),
            index=items[2],
            value=items[3],
        )

    def struct_def(self, items):
        name, *fields = items
        return StructDef(name=name, fields=fields)

    def new_expr(self, items):
        return NewExpr(struct_name=str(items[0]))

    def field_read(self, items):
        return FieldRead(base=str(items[0]), field=str(items[1]))

    def field_assign(self, items):
        return FieldAssign(target=str(items[0]), field=str(items[1]), value=items[2])

    def scalar_decl(self, items):
        name = items[0]
        if len(items) >= 3 and items[1] == "-" and isinstance(items[2], int):
            target = -items[2]
            array_size = items[3] if len(items) > 3 else None
        else:
            target = items[1]
            array_size = items[2] if len(items) > 2 else None
        return VarDecl(name=name, target=target, array_size=array_size)

    def atomic_stmt(self, items):
        filtered = [
            item for item in items
            if item is not None and not (isinstance(item, str) and item in ("{", "}"))
        ]
        target = str(filtered[0])
        body = filtered[1:]
        return AtomicBlock(target=target, body=body)

    def block_decl(self, items):
        return VarDecl(name=items[0], target=None, array_size=items[1])

    def poke_stmt(self, items):
        return Poke(address=items[0], value=items[1])

    def heap_stmt(self, items):
        return HeapInit(base=items[0], size=items[1])

    def alloc_expr(self, items):
        return Alloc(size=items[0])

    def free_stmt(self, items):
        return Free(ptr=items[0])

    def index_read(self, items):
        return IndexRead(base=items[0], index=items[1])

    def index_assign(self, items):
        return IndexAssign(target=items[0], index=items[1], value=items[2])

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

    def to_fp(self, items):
        return ToFp(value=items[0])

    def from_fp(self, items):
        return FromFp(value=items[0])

    def mul_fp(self, items):
        return MulFp(left=items[0], right=items[1])

    def div_fp(self, items):
        return DivFp(left=items[0], right=items[1])

    def neg(self, items):
        val = items[0]
        if isinstance(val, int):
            return -val
        return BinOp("-", 0, val)

    def cond_eq(self, items):
        return Cond("==", items[0], items[1])

    def cond_gt(self, items):
        return Cond(">", items[0], items[1])

    def cond_lt(self, items):
        return Cond("<", items[0], items[1])

    def if_stmt(self, items):
        cond = items[0]
        then_body = items[1][1]
        else_body = items[2][1] if len(items) > 2 else []
        return IfStmt(cond=cond, then_body=then_body, else_body=else_body)

    def then_block(self, items):
        return ("THEN", list(items))

    def else_block(self, items):
        return ("ELSE", list(items))

    def repeat_times_stmt(self, items):
        return RepeatTimes(count=items[0], body=list(items[1:]))

    def repeat_until_stmt(self, items):
        return RepeatUntil(cond=items[0], body=list(items[1:]))

    def match_lt(self, items):
        return MatchCondArm(op="<", rhs_expr=items[0], body=list(items[1:]))

    def match_gt(self, items):
        return MatchCondArm(op=">", rhs_expr=items[0], body=list(items[1:]))

    def match_default_arm(self, items):
        return MatchDefaultArm(body=list(items))

    def match_value_arm(self, items):
        return MatchValueArm(value_expr=items[0], body=list(items[1:]))

    def match_stmt(self, items):
        return MatchStmt(target_expr=items[0], arms=list(items[1:]))

    def assign_stmt(self, items):
        return Assign(target=items[0], value=items[1])

    def key_read(self, _items):
        return KeyRead()

    def prtc_stmt(self, items):
        return PrtcStmt(char_expr=items[0])

    def plot_stmt(self, items):
        return PlotStmt(x_expr=items[0], y_expr=items[1], color_expr=items[2])

    def declare_block(self, items):
        block = DeclareBlock()
        for item in items:
            if isinstance(item, StructDef):
                block.structs.append(item)
            elif isinstance(item, VarDecl):
                block.vars.append(item)
        return block

    def _extract_block_parts(self, items):
        params_list: list[str] = []
        declare: DeclareBlock | None = None
        stmts: list[object] = []
        for item in items:
            if isinstance(item, list) and all(isinstance(x, str) for x in item):
                params_list = item
            elif isinstance(item, DeclareBlock):
                declare = item
            elif isinstance(
                item,
                (
                    Assign,
                    FieldAssign, 
                    IndexAssign,
                    FieldIndexAssign,
                    Poke,
                    Free,
                    HeapInit,
                    ContextCall,
                    SyncStmt,
                    AtomicBlock,
                    PrtcStmt,
                    PlotStmt,
                    IfStmt,
                    RepeatTimes,
                    RepeatUntil,
                    MatchStmt,
                ),
            ):
                stmts.append(item)
        return params_list, declare, stmts

    def cpu0_block(self, items):
        _, declare, stmts = self._extract_block_parts(items)
        return Block(kind="CPU0", name=None, params=[], declare=declare, stmts=stmts)

    def context_block(self, items):
        name = items[0]
        params_list, declare, stmts = self._extract_block_parts(items[1:])
        return Block(kind="CONTEXT", name=name, params=params_list, declare=declare, stmts=stmts)

    def remote_block(self, items):
        name = items[0]
        _, declare, stmts = self._extract_block_parts(items[1:])
        return Block(kind="REMOTE", name=name, params=[], declare=declare, stmts=stmts)

    def program(self, items):
        map_cfg = items[0]
        blocks = items[1:]
        return Program(map_config=map_cfg, blocks=blocks)

    def start(self, items):
        return items[0]