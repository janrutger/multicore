# Eisen & Ontwerp: Nieuwe `codeGen` voor ZSprog (SternZ32 / InmosZ32)

Dit document beschrijft de functionele en technische eisen voor een **nieuwe, schone `codeGen`** die de AST-output van `transformer.py` (na `resolve_constants`) direct, voorspelbaar en zonder uitzonderings-stapeling vertaalt naar geldige **SternZ32 assembly** voor `assemblerV3.py`.

## 1. Uitgangspunten & Architectuurprincipes

1. **ISA-eerst, geen noodoplossingen**
   * De hardware/simulator-instructies (`LOCKP`/`UNLOCKP`, `RCONTEXT`/`CONTEXT`, `MSG_START`/`MSG_WRITE`/`MSG_DONE`, `MSG_PROBE`/`MSG_OPEN`/`MSG_READ`/`MSG_CLOSE`, `ALLSYNC`, `AUTOCLOSE`, `HALT`) vormen de vaste basis.
   * De codegenerator past zich aan de ISA aan in plaats van per taalfeature extra uitzonderingen toe te voegen.

2. **Vaste registerrollen zonder verborgen bijwerkingen**
   * `X` (`SLOT_BASE_REG`) bewaart altijd de slotbasis van de actieve `CPU0` of `CONTEXT`.
   * `I` is het expliciete index-/adresregister voor `LDX`/`STX`. Helpers mogen `I` niet stilletjes overschrijven zonder dat dit onderdeel is van het contract.
   * `reserved_regs` op de generatorstatus beschermt registers die tijdens een blok of transactie vast moeten blijven staan (bijv. `L` tijdens `ATOMIC` op een pointer/blok, of het transactie-register tijdens `WRITE`).

3. **Eén eenduidige symbolen- en adresresolutie vooraf**
   * Elke variabele, parameter en blok krijgt vooraf één vaste `VarLoc`:
     * `kind`: `"scalar" | "block" | "pointer"`
     * `segment`: `"PRIVATE" | "SHARED"`
     * `addr` (vast adres) of `slot_offset` (offset t.o.v. `X`)
     * `payload_offset` (`0` voor `scalar`/`block`, `3` voor `ALLOC`/`NEW`-heapobjecten)
     * `struct_type` (optioneel voor `STRUCT`-instanties)
   * Tijdens het uitspugen van statements worden deze eigenschappen **niet** muterend overschreven.

4. **Strikt format-compatibel met `assemblerV3.py`**
   * Labels eindigen op `:` en zijn case-insensitive (assembler maakt ze uppercase).
   * Alleen geldige `Op`-mnemonics uit `opcodes.py` in de 5 formaten:
     * `FORMAT_ZERO`: bijv. `HALT`, `NOP`, `IOSYNC`, `AUTOCLOSE`
     * `FORMAT_ONE_ADDR`: bijv. `JMP`, `JMPF`, `JMPT`, `SUCCES`, `FAIL`, `ALLSYNC`
     * `FORMAT_ONE_REG`: bijv. `INC`, `DEC`, `TSTZ`, `LOCKP`, `UNLOCKP`, `MSG_PROBE`, `MSG_OPEN`, `MSG_CLOSE`, `MSG_DONE`
     * `FORMAT_TWO_REG_REG` / `FORMAT_TWO_REG_VAL`: bijv. `LDI`, `LD`, `LDM`, `STO`, `LDX`, `STX`, `ADD`, `SUB`, `MUL`, `DIV`, `MOD`, `TSTE`, `TSTG`, `RCONTEXT`, `CONTEXT`, `OUT`, `IN`, `MSG_START`, `MSG_WRITE`, `MSG_READ`

## 2. Geheugen- & Slotindeling

Op basis van `Program.map_config`:

* `PROGRAM`: `0 .. program_size - 1` (standaard `1024`)
* `SHARED`: `program_size .. program_size + shared_size - 1` (standaard `1024`)
* `PRIVATE`: `program_size + shared_size .. program_size + shared_size + private_size - 1` (standaard `512`)
* `POOL`: grootte van één `PRIVATE`-slot (`SLOT_HEADER_SIZE = 4`, `MAX_SLOTS_PER_CPU = 3`).
* `SLOT_ID_OFFSET = 1`, `SLOT_BODY_OFFSET = 2`.

### 2.1 Onderscheid tussen `PRIVATE`-memory, `PRIVATE`-pool, `SHARED`-blok en `HEAP`

Om verwarring en adresfouten in de nieuwe `codeGen` te voorkomen, worden deze vier geheugenconcepten strikt gescheiden:

* **`PRIVATE` memory (het segment per CPU):**
  * Het volledige privé-geheugengebied van één CPU zoals gedefinieerd in `MAP` (`MEMORY { PRIVATE <n> }`, bijv. 512 woorden).
  * Niet gedeeld met andere CPU's; bedoeld voor het slotbeheer en de lokale werkruimte van `CPU0` en contexten op die CPU.

* **`PRIVATE` pool / slots (max. 3 per CPU):**
  * Binnen `PRIVATE` staat vooraan een **4-woorden header** (`+0` lock, `+1..+3` statuswoorden) die maximaal **3 slots (`POOL`)** per CPU beheert.
  * Elke actieve uitvoering (`CPU0` of een `CONTEXT`) claimt bij start één vrij slot en houdt het basisadres van dat slot in `X` (`SLOT_BASE_REG`).
  * Indeling van één slot: `+0` slotbasis (in `X`), `+1` slot-ID (`0..2`), `+2..` lokale variabelen en tijdelijke slots (`temps`).
  * *Regel voor codegen:* lokale variabelen worden altijd relatief aan `X` benaderd (`slot_offset`).

* **Statisch `SHARED`-blok (bijv. `block[10]`):**
  * Wordt tijdens compile-time direct in het globale `SHARED`-segment gereserveerd met een vast basisadres.
  * Heeft **geen objectheader** (`payload_offset = 0`): `block[0]` staat dus direct op `basisadres + 0`.
  * *Regel voor codegen:* indexering is `basisadres + index`; bij `ATOMIC block` lock je op het blokadres zelf (`LOCKP`).

* **Dynamisch `HEAP`-geheugen (`HEAP`, `ALLOC`, `FREE`, `NEW`):**
  * Leeft *binnen* een vooraf gereserveerd `SHARED`-blok dat met `HEAP(buffer, grootte)` is geïnitialiseerd.
  * Elk met `ALLOC(...)` of `NEW` aangemaakt object krijgt een **3-woorden header** vóór de data (`+0` lock, `+1` status, `+2` size).
  * Daardoor is `payload_offset = 3`: `p[0]` en het eerste structveld staan op `basisadres + 3`.
  * *Regel voor codegen:* `ATOMIC p` lockt op het **basisadres** (`+0`), terwijl data-toegang (`p[i]`, `p.veld`) altijd eerst `+3` optelt.

| Concept | Segment | Header | `payload_offset` | Toegang | Lock-gedrag (`ATOMIC`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Lokale scalar** (`x(0)`) | `PRIVATE` (in slot) | — | `0` | `slot_offset` t.o.v. `X` | `LOCK <addr>` / `UNLOCK <addr>` |
| **Statisch blok** (`buf[10]`) | `SHARED` | Geen | `0` | `basisadres + index` | `LOCKP` / `UNLOCKP` op basisadres |
| **Heap-object** (`ALLOC`/`NEW`) | `SHARED` (in heap) | 3 woorden (`+0` lock, `+1` status, `+2` size) | `3` | `basisadres + 3 + index` | `LOCKP` / `UNLOCKP` op basisadres (`+0`) |

## 3. Functionele Eisen per AST-node (`transformer.py`)

### 3.1 Programma & Blokken
* **`Program(map_config, blocks)`**: roept eerst `resolve_constants(program)` aan. Genereert eerst `CPU0`, sluit af met `ALLSYNC` + `HALT`, en genereert daarna alle `CONTEXT`-blokken.
* **`Block(kind="CPU0")`**: initialiseert registers, claimt slot 0 via `PrivateSlotEmitter`, declareert `PRIVATE` scalars en `SHARED` blokken, verwerkt statements.
* **`Block(kind="CONTEXT")`**: begint op `_ctx_<naam>:`, initialiseert registers behalve parameterregister `Z`, claimt een `PRIVATE`-slot, slaat de parameter(s) op volgens de metadata uit de aanroep, voert statements uit, geeft het slot vrij en eindigt met `AUTOCLOSE`.
* **`ContextCall(name, arg)`**: zet argument in `Z` (waarde of blokadres) en spawnt met `RCONTEXT Z _ctx_<naam>` / `CONTEXT Z _ctx_<naam>` + `SUCCES` retry-lus.

### 3.2 Declaraties & Data
* **`VarDecl` (`scalar_decl`)**: `PRIVATE` scalar (geïnitialiseerd met constante indien `int`).
* **`VarDecl` (`block_decl`)**: `SHARED` blok van `array_size` woorden (`kind="block"`, `payload_offset=0`).
* **`StructDef` / `StructField`**: registreert veld-indexen en metadata per `STRUCT`-type.

### 3.3 Expressies
* **`int` / `str`**: laadt constante (`LDI`) of variabele (`LDM` / `LDX` / blokadres `LDI`).
* **`BinOp` (`+`, `-`, `*`, `/`, `%`)**: evalueert linker- en rechterkant naar afzonderlijke registers (`ADD`, `SUB`, `MUL`, `DIV`, `MOD`).
* **`IndexRead` / `IndexAssign`**: berekent $\text{adres} = \text{basis} + \text{payload\_offset} + \text{index}$ in `I` en doet `LDX` / `STX`.
* **`FieldRead` / `FieldAssign`**: berekent $\text{adres} = \text{basis} + \text{HEAP\_HEADER\_SIZE} + \text{veld\_index}$ in `I`.
* **`FieldIndexRead` / `FieldIndexAssign`**: leest pointer uit struct-veld, telt `payload_offset` en `index` op.
* **`ToFp`, `FromFp`, `MulFp`, `DivFp`**: delegeert naar `StdFixedPointEmitter` op basis van `SCALE`.
* **`Alloc`, `NewExpr`, `Free`, `HeapInit`**: delegeert naar `StdMemEmitter` (`HEAP_HEADER_SIZE = 3`).
* **`KeyRead`**: leest via `StdIoEmitter.emit_key` (alleen toegestaan in `CPU0`).

### 3.4 Statements & Control Flow
* **`Assign`**: evalueert RHS en schrijft naar doel (`STO` of `STX`).
* **`Poke`**: schrijft waarde direct naar vast geheugenadres (`STO`).
* **`Cond` (`==`, `>`, `<`)**: gebruikt `TSTE` / `TSTG` (met `<` als omgekeerde `TSTG`).
* **`IfStmt`**: `JMPF` naar `ELSE` of eindlabel.
* **`RepeatTimes`**: teller in tijdelijk slot/register, `TSTZ`, `JMPT`, `DEC`.
* **`RepeatUntil`**: voert body uit en springt met `JMPF` terug totdat conditie waar is.
* **`MatchStmt`**: waarde-armen (`TSTE`), voorwaardelijke armen (`<` / `>`) en optionele `DEFAULT`.

### 3.5 Concurrency, Synchronisatie & Communicatie
* **`AtomicBlock(target, body)`**:
  * Bij `scalar`: `LOCK <addr>` / `SUCCES` / `JMP` en na de body `UNLOCK <addr>`.
  * Bij `block` of `pointer`: laadt het lock-adres éénmalig in `L`, reserveert `"L"` in `reserved_regs`, voert `LOCKP L` / `SUCCES` / `JMP` uit, genereert de body (waarbij `L` onaangeraakt blijft), en sluit af met `UNLOCKP L`.
* **`SyncStmt(body)`**: optionele body in een lus totdat `ALLSYNC <label>` slaagt.
* **`MsgWrite(msg_type, values)`**:
  * `msg_type` → `A`, `len(values)` → `C`, `MSG_START A, C`.
  * Per payload-waarde: bewaar `C` (`tx_id`) of reserveer `"C"`, evalueer waarde naar `A`, `MSG_WRITE C, A`.
  * Sluit af met `MSG_DONE C`.
* **`MsgRead(msg_type, targets, body)`**:
  * `msg_type` → `A`, `MSG_PROBE A`, `SUCCES hit` / `JMP skip`.
  * `MSG_OPEN B`, voor elk target `MSG_READ B, A` en opslaan (met bescherming van `B`).
  * `MSG_CLOSE B`, daarna eventuele `body`.

### 3.6 I/O (`CPU0`-gebonden)
* **`PrtcStmt`**: delegeert naar `StdIoEmitter.emit_prtc` (met `IOSYNC`).
* **`PlotStmt`**: evalueert `x`, `y`, `color` en delegeert naar `StdIoEmitter.emit_plot` (met `IOSYNC`).

## 4. Volledige Lijst Ondersteunde ZSprog-Instructies

### 4.1 Programma-, kaart- en blokstructuur
* `MAP { ... }` — geheugenkaart (`MEMORY`, `POOL`, `SCALE`, `CONST`, `USE`)
* `CPU0 { ... }` — hoofd-CPU-blok (inclusief `DECLARE` en statements)
* `CONTEXT name(params) { ... }` — spawnbare context/worker met optionele parameters en `DECLARE`
* `REMOTE name { ... }` — remote blokdefinitie in de AST (in v1 expliciet als nog niet ondersteund / gereserveerd markeren)
* `DECLARE { ... }` — declaraties van `STRUCT`-definities en variabelen/blokken

### 4.2 Declaraties & typen
* `STRUCT Name { field(expr) ... }` — struct-definitie en veld-offsets
* `ident(expr)` / `ident(expr[expr])` — scalaire declaratie (eventueel met initiële waarde en/of array-grootte)
* `ident[expr]` — blok-/bufferdeclaratie (zonder header)

### 4.3 Expressies & operatoren
* Literalen & namen: `NUMBER`, `-NUMBER`, `IDENTIFIER`
* Rekenkunde: `+`, `-`, `*`, `/`, `%`, unair `-`
* Geheugen-/struct-lezen: `ident[expr]`, `ident.field`, `ident.field[expr]`
* Allocatie-expressies: `NEW StructName`, `ALLOC(expr)`
* Fixed-point: `toFP(expr)`, `fromFP(expr)`, `mulFP(a, b)`, `divFP(a, b)`
* Invoer: `KEY` (CPU0 / IO-emitter)

### 4.4 Toewijzingen & geheugen-operaties
* `ident = expr` — variabele-toewijzing (inclusief pointer-/struct-propagatie)
* `ident[expr] = expr` — geïndexeerde schrijfactie
* `ident.field = expr` — veld-toewijzing
* `ident.field[expr] = expr` — geïndexeerde veld-toewijzing
* `POKE(addr_expr, val_expr)` — directe geheugenschrijf
* `HEAP(base_expr, size_expr)` — initialisatie van de heap
* `FREE(ptr_expr)` — vrijgeven van heap-geheugen

### 4.5 Control flow
* `IF (cond) { ... } [ELSE { ... }]` — voorwaardelijke vertakking (`==`, `>`, `<`)
* `REPEAT TIMES expr { ... }` — vaste herhaling
* `REPEAT UNTIL (cond) { ... }` — conditielus
* `MATCH expr { < val { ... } | > val { ... } | [==] val { ... } | DEFAULT { ... } }` — patroon-/vergelijkingsblok

### 4.6 Multicore, synchronisatie & berichten (CIU)
* `context_name(arg)` — context-spawn (`ContextCall`)
* `ATOMIC target { ... }` — exclusieve sectie (`LOCK`/`UNLOCK` of `LOCKP`/`UNLOCKP`)
* `SYNC [{ ... }]` — synchronisatieblok / barrière
* `WRITE(msg_type, val1, val2, ...)` — uitgaand CIU-bericht (`MsgWrite`)
* `READ(msg_type, target1, target2, ...) [{ ... }]` — inkomend CIU-bericht (`MsgRead`)

### 4.7 I/O
* `PRTC(char_expr)` — karakteruitvoer (CPU0)
* `PLOT(x_expr, y_expr, color_expr)` — pixel-/puntuitvoer (CPU0)

### 4.8 Voorgestelde scope-indeling voor v1
* **Eerst (kern + rooktests)**: `MAP`, `CPU0`, `CONTEXT`, `DECLARE`, scalaire/blok-declaraties, rekenkunde, `IF`/`REPEAT`, `WRITE`/`READ`, `ATOMIC`, `SYNC`.
* **Daarna (uitbreiding)**: `ALLOC`/`FREE`, `PRTC`/`PLOT`/`KEY`, fixed-point (`toFP`/`fromFP`/`mulFP`/`divFP`), `MATCH`, `POKE`.
* **Als laatste (complexe layout)**: `STRUCT`, `NEW`, `field`/`field_index`-lezen en -schrijven, en een expliciete beslissing over `REMOTE`.

## 5. Opzet voor de Nieuwe `codeGen`

```
codegen_v2/
├── layout.py        # MemoryLayout, SlotLayout, VarLoc, SymbolTable, vooraf-resolutie
├── machine.py       # GenState, registerrollen, reserved_regs, pick_scratch, primitives
├── emit_expr.py     # Expressies, index/field-adressering, BinOp, fixed-point
├── emit_ctrl.py     # IF, REPEAT TIMES, REPEAT UNTIL, MATCH, SYNC
├── emit_conc.py     # ATOMIC (LOCK/LOCKP), CONTEXT-spawn, WRITE/READ (CIU)
└── codegen.py       # Hoofdpijplijn: CPU0 -> ALLSYNC -> HALT -> CONTEXT-blokken
```

### Kern-datastructuren (`machine.py`)

```python
from dataclasses import dataclass, field


@dataclass(frozen=True)
class VarLoc:
    name: str
    kind: str                  # "scalar" | "block" | "pointer"
    segment: str               # "PRIVATE" | "SHARED"
    addr: int | None = None
    slot_offset: int | None = None
    size: int = 1
    payload_offset: int = 0
    struct_type: str | None = None


@dataclass
class GenState:
    locs: dict[str, VarLoc]
    slot_base_reg: str = "X"
    reserved_regs: set[str] = field(default_factory=set)
    lines: list[str] = field(default_factory=list)
    _seq: int = 0

    def label(self, prefix: str) -> str:
        self._seq += 1
        return f"_{prefix}_{self._seq}"

    def emit(self, inst: str) -> None:
        self.lines.append(inst)

    def reserve(self, reg: str) -> None:
        self.reserved_regs.add(reg)

    def release(self, reg: str) -> None:
        self.reserved_regs.discard(reg)

    def pick_scratch(self, preferred: str, extra_blocked: set[str] | None = None) -> str:
        blocked = {self.slot_base_reg} | self.reserved_regs | (extra_blocked or set())
        if preferred not in blocked:
            return preferred
        for reg in ("K", "L", "M", "C", "B", "A", "Y", "Z"):
            if reg not in blocked:
                return reg
        raise RuntimeError("Geen vrij scratch-register beschikbaar")
```

## 6. Aanbevolen Implementatievolgorde

1. **Basis**: `layout.py`, `machine.py`, scalars, `SHARED`-blokken, `Assign`, `BinOp`, `IF`, `REPEAT`, `PRTC`.
2. **Multicore & Berichten**: `CONTEXT`-spawn, slot claim/release, `WRITE` / `READ` tussen `CPU0` en 1..N workers.
3. **Synchronisatie**: `ATOMIC` op `scalar`, `block` en `pointer` met `reserved_regs={"L"}`, en `SYNC`.
4. **Geheugen & Structs**: `HEAP`, `ALLOC`, `FREE`, `STRUCT`, `NEW`, veld- en array-toegang.
5. **Overige features**: `MATCH`, `PLOT`, `KEY`, fixed-point (`toFP`, `fromFP`, `mulFP`, `divFP`).