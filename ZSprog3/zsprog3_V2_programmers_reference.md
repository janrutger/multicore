# ZSPROG3 V2 — PROGRAMMER'S REFERENCE MANUAL

**Document:** EK-ZSPROG3-RM-002  
**Edition:** Second Edition (Version 2.0)  
**Target Platform:** SternZ32A Multicore Architecture (CPU0 + CONTEXT Offload)  
**Language:** ZSprog3 Structured Systems Language  

> *SternZ32/InmosZ32 style note:*  
> This manual assumes the reader understands word-addressed memory, explicit fixed-point scaling, explicit locks, synchronous barriers, and the virtue of keeping emitter hosts (`EmitHost`) decoupled from reusable codegen modules (`StdFP`).

---

## TABLE OF CONTENTS

1. [System Philosophy & Architecture](#1-system-philosophy--architecture)
2. [Source Structure & Lexical Rules](#2-source-structure--lexical-rules)
3. [Memory Model, Slots & Addressing](#3-memory-model-slots--addressing)
4. [Fixed-Point Arithmetic (`SCALE` & `StdFP`)](#4-fixed-point-arithmetic-scale--stdfp)
5. [Concurrency, Atomicity & Messaging](#5-concurrency-atomicity--messaging)
6. [Instruction & Construct Index (Grammar & Semantics)](#6-instruction--construct-index-grammar--semantics)
7. [Diagnostics, Invariants & Toolchain](#7-diagnostics-invariants--toolchain)
8. [Quick Reference Card](#8-quick-reference-card)

---

## 1. SYSTEM PHILOSOPHY & ARCHITECTURE

ZSprog3 v2 is a minimalist systems language for the **SternZ32A** retro-multicore platform. Building on v1, v2 introduces a formal emitter host protocol (`emit_host.py`), a dedicated fixed-point codegen module (`std_fp.py`), temporary frame-slot recycling in `emit_v2.py`, and explicit emitter selection in `compiler.py` (`--emitter v1|v2`).

Rather than hiding hardware behind garbage-collected runtimes or speculative schedulers, ZSprog3 v2 exposes:

- **Explicit memory segments** (`PROGRAM`, `SHARED`, `PRIVATE`), a shared block `POOL`, and an optional fixed-point `SCALE`.
- **Single-owner shared blocks** declared in `CPU0` and passed to `CONTEXT` workers by `BLOCK:` alias.
- **Deterministic frame slots** bound at runtime into guarded slot-base register `X`, with temporary frame-slot reuse (`alloc_tmp_slot` / `release_tmp_slot`).
- **Explicit mutual exclusion** (`ATOMIC`), **barriers** (`SYNC`), **tag-based message passing** (`WRITE` / `READ`), and **fixed-point operations** (`TO_FP`, `FROM_FP`, `MUL`, `DIV`).

`emit.py` remains in the repository as a legacy v1 emitter for cross-checking; `compiler.py` rejects programs using `SCALE` or fixed-point expressions when `--emitter v1` is selected.

### Compilation Pipeline

```text
  source.zsp
      │
      ▼  parser.py (Lark LALR + grammar.lark)
  AST (Program)
      │
      ▼  transformer.py (resolve_constants, FP AST nodes)
  Constant-folded AST
      │
      ▼  validate.py (scope, POKE bounds, block rules, SCALE checks)
  Validated AST
      │
      ▼  layout.py (SHARED offsets, PRIVATE frames, aliases, fp_scale)
  ProgramLayout
      │
      ├─ --emitter v2 ──▶ emit_v2.py + emit_host.py + std_fp.py
      └─ --emitter v1 ──▶ emit.py (legacy; fails on SCALE / FP)
      │
      ▼  compiler.py (resolve_labels_for_assembler) + assemblerV3.py
  out.bin (machine words)
```

---

## 2. SOURCE STRUCTURE & LEXICAL RULES

A ZSprog3 program consists of one `MAP` section, one `CPU0` entry block, and zero or more `CONTEXT` worker definitions:

```ebnf
start: program
program: map_block cpu0_block context_block*
```

### Lexical Conventions

- **Identifiers:** `[a-zA-Z_][a-zA-Z0-9_]*`
- **Integers:** `[0-9]+` (negative literals appear via `neg_int` / unary `-` in atoms and expressions)
- **Comments:** `#` to end of line (`#[^\n]*`)
- **Whitespace:** Spaces, tabs, and newlines are ignored.

---

## 3. MEMORY MODEL, SLOTS & ADDRESSING

### 3.1 MAP Configuration

| Directive / Segment | Role |
| :--- | :--- |
| `POOL <int>` | Maximum number of shared blocks in the pool (must be `> 0`). |
| `SCALE <int>` | Optional fixed-point scaling factor (must be integer `> 0`); required for `TO_FP`, `FROM_FP`, `MUL`, and `DIV`. |
| `CONST <IDENT> = <const_expr>` | Compile-time integer constant (supports `+`, `-`, `*`, `/`, `%`, unary `-`, forward references, cycle detection). |
| `MEMORY { PROGRAM <n> SHARED <n> PRIVATE <n> }` | Segment budgets enforced by `validate.py` and `layout.py`. |

### 3.2 Frame, Shared Block & Temp-Slot Rules

- **Shared blocks (`IDENT[size]`)** may only be declared inside `CPU0`.
- **Scalar declarations (`IDENT(init)`)** live in the caller/context `PRIVATE` frame.
- **Runtime slot binding:** Each `CPU0` or `CONTEXT` entry acquires a slot from the slot table (`LOCK` / `UNLOCK` scan), binds `X` under `GUARD X`, and releases the slot on exit (`HALT` for `CPU0`, `AUTOCLOSE` for `CONTEXT`).
- **Temporary frame-slot recycling (v2):** `ZSprog3EmitterV2` implements `EmitHost` and recycles temporary frame slots via `alloc_tmp_slot()` and `release_tmp_slot()` (`_tmp_free_slots` per scope), preventing monotonic frame growth and slot collisions in nested expressions (`BinOp`, `MUL`, `DIV`, `IndexAssign`, `RepeatTimes`, `MsgWrite`, `MsgRead`).
- **Indexed `SHARED` access:** `emit_v2.py` emits `STX` / `LDX` using `INDEX_REG` (`I`) and `slot_base_reg` (`X`) via `EmitHost`.

---

## 4. FIXED-POINT ARITHMETIC (`SCALE` & `StdFP`)

When `SCALE <int>` is present in `MAP`, `layout.py` stores `fp_scale` and `emit_v2.py` delegates fixed-point expressions to `StdFP` (`std_fp.py`) with `FPConfig(scale=scale, round_mode="nearest")`.

| Construct | Formula | Emitter / Behavior Notes |
| :--- | :--- | :--- |
| `TO_FP(expr)` | `expr * SCALE` | Evaluates `expr` into `dst`, multiplies by `SCALE` (skipped if `SCALE == 1`). |
| `FROM_FP(expr)` | `expr / SCALE` | Rescales fixed-point to integer using `round_mode` (`nearest` in v2). |
| `MUL(a, b)` | `(a * b) / SCALE` | Spills `rhs` to a recycled temp slot, multiplies `lhs * rhs`, then rescales by `SCALE`. |
| `DIV(a, b)` | `(a * SCALE) / b` | Spills `rhs` to a recycled temp slot, upscales `lhs` by `SCALE`, then divides by `rhs`. |

### Constraints & Implementation Caveats

- **Emitter gating:** `compiler.py` rejects `SCALE` and any fixed-point AST node under `--emitter v1`.
- **Destination & scratch restrictions:** `StdFP` rejects `slot_base_reg` (`X`), `index_reg` (`I`), and its configured scratch registers (`K`, `L` by default) as expression destinations.
- **Rounding modes in `std_fp.py`:** `FPConfig` defines `trunc`, `floor`, and `nearest` (half-away-from-zero using floor-DIV sign compensation). Note that the `trunc` branch in `std_fp.py` currently calls `self.host.label(...)` if present before falling back to `self.host.emit(f"{pos_lbl}:")`, whereas `EmitHost` only defines `fresh_label` and `emit`.

---

## 5. CONCURRENCY, ATOMICITY & MESSAGING

- **Spawning:** Calling a context with `BLOCK:arena` passes the shared block's base address via `TRANSFER_REG` (`Z`) and retries `RCONTEXT` / `CONTEXT` until accepted (`SUCCES`).
- **Alias resolution:** Inside `CONTEXT worker(buf)`, `buf` maps through `param_aliases` to `arena`, so `ATOMIC buf` and `ATOMIC arena` share the same lock symbol key.
- **Message queue:** `WRITE` and `READ` use `HANDLE_REG` (`Y`) for `MSG_*` operations, up to `MAX_MSG_PAYLOAD = 4` payload items.
- **Host protocol (`EmitHost`):** `ZSprog3EmitterV2` exposes `slot_base_reg`, `index_reg`, `emit`, `fresh_label`, `alloc_tmp_slot`, `release_tmp_slot`, `frame_load`, `frame_store`, `emit_expr`, and `error`; `FakeEmitHost` provides a standalone harness for testing `StdFP`.

---

## 6. INSTRUCTION & CONSTRUCT INDEX (GRAMMAR & SEMANTICS)

Each entry below gives the **EBNF grammar**, **AST/emitter behavior**, and **usage notes**.

### Top-Level & Declarations

#### `MAP`
- **Grammar:** `map_block: "MAP" "{" map_item* "}"`  
  `map_item: pool_stmt | scale_stmt | const_stmt | memory_block`
- **Semantics:** Declares `POOL`, optional `SCALE`, `CONST` definitions, and `MEMORY` segment sizes.

#### `CPU0`
- **Grammar:** `cpu0_block: "CPU0" "{" declare_block? stmt* "}"`
- **Semantics:** Primary execution entry (`main`). Owns all shared `block_decl` arrays and may use `KEY`.

#### `CONTEXT`
- **Grammar:** `context_block: "CONTEXT" IDENT "(" IDENT? ")" "{" declare_block? stmt* "}"`
- **Semantics:** Offloadable worker routine (`_ctx_<name>`). Accepts at most one parameter (`VAL` or `BLOCK` alias). Exits via slot release and `AUTOCLOSE`.

#### `DECLARE`
- **Grammar:** `declare_block: "DECLARE" "{" decl_item* "}"`  
  `block_decl: IDENT "[" const_expr "]"`  
  `scalar_decl: IDENT "(" const_expr ")"`
- **Semantics:** Reserves shared blocks (in `CPU0` only) or frame-local scalars with optional non-zero initializers.

---

### Data Movement, Fixed-Point & I/O

#### Assignment (`=`)
- **Grammar:** `assign_stmt: lvalue "=" expr`  
  `lvalue: IDENT "[" expr "]" | IDENT`
- **Semantics:** Evaluates `expr` and stores into a local scalar frame slot (`Assign`) or shared block element (`IndexAssign`, using a recycled temp slot for the index). Context parameters cannot be scalar targets.

#### Fixed-Point Factors (`TO_FP`, `FROM_FP`, `MUL`, `DIV`)
- **Grammar:** `"TO_FP" "(" expr ")"` | `"FROM_FP" "(" expr ")"` | `"MUL" "(" expr "," expr ")"` | `"DIV" "(" expr "," expr ")"`
- **Semantics:** Transformed to `ToFpExpr`, `FromFpExpr`, `MulFpExpr`, and `DivFpExpr`; validated to require `SCALE` in `MAP` and emitted via `StdFP` under `--emitter v2`.

#### `POKE`
- **Grammar:** `poke_stmt: "POKE" "(" atom "," atom ")"`
- **Semantics:** Emits `STO A, <addr>` to write an atom value directly to physical memory. `validate.py` rejects negative addresses and addresses inside `0..PROGRAM-1`.

#### `PRTC`
- **Grammar:** `prtc_stmt: "PRTC" "(" atom ")"`
- **Semantics:** Sends a single character value to the emulated I/O controller (`OUT` ports `0`, `1`, `5` + `IOSYNC`).

#### `PLOT`
- **Grammar:** `plot_stmt: "PLOT" "(" atom "," atom "," atom ")"`
- **Semantics:** Plots `(x, y)` with `color` via I/O ports `0..3`, `5` + `IOSYNC`.

#### `KEY`
- **Grammar:** `factor: "KEY"`
- **Semantics:** Reads keyboard input (`IOSYNC`, `IN dst, 6`). Permitted only in `CPU0`.

---

### Control Flow

#### `IF` / `ELSE`
- **Grammar:** `if_stmt: "IF" "(" cond ")" block_body ("ELSE" block_body)?`
- **Semantics:** Evaluates `cond` (`==`, `>`, `<`) using `TSTE` / `TSTG` and conditional jumps.

#### `REPEAT TIMES`
- **Grammar:** `repeat_times_stmt: "REPEAT" "TIMES" const_expr block_body`
- **Semantics:** Executes `block_body` a fixed constant number of times using a temporary frame counter slot (recycled via `release_tmp_slot` in v2).

#### `REPEAT UNTIL`
- **Grammar:** `repeat_until_stmt: "REPEAT" "UNTIL" "(" cond ")" block_body`
- **Semantics:** Post-test loop: executes `block_body`, then loops back while `cond` is false (exits once `cond` becomes true).

#### `MATCH`
- **Grammar:** `match_stmt: "MATCH" atom "{" match_arm* "}"`  
  `match_arm: "DEFAULT" block_body | COMP_OP atom block_body | atom block_body`
- **Semantics:** Evaluates arms in order: exact value (`TSTE`), comparison (`==`, `>`, `<`), or `DEFAULT` (must be last; only one allowed).

---

### Multicore, Synchronization & Messaging

#### Context Invocation (`<name>(...)`)
- **Grammar:** `context_call: IDENT "(" ctx_arg ")"`  
  `ctx_arg: ("VAL" | "BLOCK") ":" IDENT`
- **Semantics:** Loads `Z` (`TRANSFER_REG`) with a scalar frame value or shared block address, then retries `RCONTEXT` / `CONTEXT` until `SUCCES`.

#### `ATOMIC`
- **Grammar:** `atomic_stmt: "ATOMIC" IDENT block_body`
- **Semantics:** Acquires a dedicated lock address (`LOCK` / `FAIL` spin) for the target shared block (resolved through aliases), executes `body`, and releases with `UNLOCK`.

#### `SYNC`
- **Grammar:** `sync_stmt: "SYNC" block_body?`
- **Semantics:** Emits optional `body` statements followed by `ALLSYNC` barrier synchronization.

#### `WRITE`
- **Grammar:** `write_stmt: "WRITE" "(" msg_tag ("," msg_atom_list)? ")"`
- **Semantics:** Opens a message with `MSG_START`, writes up to 4 payload atoms via `MSG_WRITE` (persisting the handle in a recycled temp slot), and finalizes with `MSG_DONE`.

#### `READ`
- **Grammar:** `read_stmt: "READ" "(" msg_tag ("," msg_target_list)? ")" block_body`
- **Semantics:** Probes `msg_tag` (`MSG_PROBE`); if absent, skips via `FAIL`. Otherwise opens (`MSG_OPEN`), reads up to 4 targets (scalars or indexed blocks), closes (`MSG_CLOSE`), and runs `body`.

---

### Expressions & Operators

| Category | Grammar / Operators | Notes |
| :--- | :--- | :--- |
| Arithmetic | `+`, `-`, `*`, `/`, `%` | Left-associative binary ops; RHS spilled to a recycled temp frame slot in v2. |
| Fixed-point | `TO_FP`, `FROM_FP`, `MUL`, `DIV` | Requires `SCALE` in `MAP` and `--emitter v2`. |
| Unary minus | `-factor` | Negates via `0 - expr`. |
| Index read | `IDENT "[" expr "]"` | Reads element from a `SHARED` block or `BLOCK` alias. |
| Conditions | `expr ("==" \| ">" \| "<") expr` | Single `cond_atom` per `cond` (no boolean `AND`/`OR`). |

---

## 7. DIAGNOSTICS, INVARIANTS & TOOLCHAIN

### Emitter Invariants (`verify_asm_invariants`)

1. **X-contract:** After `GUARD X <- ...`, no mutating instruction may target `X` within that scope.
2. **Lock balance:** `LOCK` / `UNLOCK` depth must return to `0` before `HALT`, `AUTOCLOSE`, or scope switch.
3. **Payload cap:** `WRITE` and `READ` are capped at `MAX_MSG_PAYLOAD = 4`.

### CLI Invocation

```bash
# Compile with v2 emitter (fixed-point enabled)
python3 compiler.py scripts/fixedpoint_smoke.zsp --emitter v2 -asm build/fp.asm -bin build/fp.bin

# Legacy v1 cross-check (fails if SCALE or FP expressions are present)
python3 compiler.py scripts/account_test.zsp --emitter v1 -asm build/out.asm -bin build/out.bin

# Inspect layout and AST
python3 parser.py scripts/parse_test.zsp --print-layout

# Bundle context with git diff (skips OLD-FILES via SKIP_DIRS)
python3 tools/bundle_context.py --with-diff -o build/zsprog3_bundle.md
```

---

## 8. QUICK REFERENCE CARD

```zsp
MAP {
    POOL 128
    SCALE 1000
    CONST TAG_DONE = 210
    MEMORY { PROGRAM 2048 SHARED 1024 PRIVATE 512 }
}

CPU0 {
    DECLARE { acc[4] done(0) a(0) b(0) prod(0) res(0) }
    a = TO_FP(3)
    b = TO_FP(2)
    prod = MUL(a, b)
    res = FROM_FP(prod)
    acc[0] = res
    worker(BLOCK:acc)
    SYNC
    REPEAT UNTIL (done == 1) {
        READ(TAG_DONE) { done = 1 }
    }
}

CONTEXT worker(buf) {
    DECLARE { v(0) }
    ATOMIC buf { v = buf[0] + 1  buf[0] = v }
    WRITE(TAG_DONE)
}
```