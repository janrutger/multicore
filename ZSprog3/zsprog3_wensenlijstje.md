# ZSprog3 Wensenlijstje (Backlog)

Dit document verzamelt toekomstige uitbreidingen voor **ZSprog3** (na **v3.0.0**). De volgorde en prioritering bepalen we later.

---

## 1. `SYNC { codeblock }` — Polling + gegarandeerde drain

* **Status:** Afgerond in v3.0.1 (eerste vastgelegde wens vervuld)
* **Implementatie:**
  * Klassieke `SYNC` zonder blok blijft ongewijzigd (`sync_lbl` + `ALLSYNC sync_lbl`).
  * `SYNC { codeblock }` in `ZSprog3EmitterV2` (`emit_v2.py`) plaatst `sync_poll`, voert `codeblock` uit, geeft `ALLSYNC <poll_lbl>` uit en voert `codeblock` nogmaals als afsluitende drain-doorgang uit.
  * Geverifieerd met `scripts/mandelbrotSYNC.zsp` en de sprong-/luscontrole op `out_4.asm` (`scripts/parse_test.zsp`).
* **Doel:** Voorkomt dubbele `READ`/`PLOT`-lussen zoals in `scripts/mandelbrotTRY.zsp` (aparte wachtlus + losse drainlus).

---

## 2. Geheugenblokken als pointer doorgeven (`ADDR` / `BIND`)

* **Status:** Afgerond in v3.0.2 (compile-time v1; tweede vastgelegde wens vervuld)
* **Implementatie:**
  * `grammar.lark`: `ADDR(IDENT)`-expressie en `BIND IDENT = IDENT [const_expr]`-statement.
  * `transformer.py`: `AddrExpr`, `BindStmt` en herleiding van `source_index` naar een integer via `_eval_const_expr` in `resolve_constants()`.
  * `validate.py`: `ADDR` beperkt tot `CPU0`-gedeelde blokken; `BIND` beperkt tot `CONTEXT`-blokken zonder naamconflicten, met geldige blok-bron en niet-negatieve constante index.
  * `layout.py`: `_collect_addr_stores` -> `ProgramLayout.addr_slots`, `_resolve_binds` -> `BlockLayout.param_aliases` en weergave in `format_layout_text()`.
  * `emit_v2.py`: `AddrExpr` als `LDI <dst>, <addr>` (`ADDR:<target>`) en check op opgeloste `BIND`-aliases.
  * Geverifieerd met `scripts/addr_bind_smoke.zsp` en `scripts/mandelbrotBIND.zsp`.
* **Bekende grenzen / restpunten (niet blokkerend voor v1):**
  * Meerdere `BLOCK:`-callers op dezelfde `CONTEXT` blijven een algemene eigenschap van het per-`CONTEXT` `param_aliases`-model.
  * Legacy `emit.py` (`--emitter v1`) ondersteunt `ADDR`/`BIND` niet en wordt in `compiler.py` nog niet expliciet geblokkeerd.
  * In `layout.py` loopt `_resolve_binds` nog niet door `TryContextCall.exception_body` en de uitgecommentarieerde `# addr_slots_out`-regel staat er nog.
* **Doel:** Maakt indirectie en samengestelde gedeelde structuren mogelijk (blok met adressen naar andere blokken) zonder extra runtime-locks of GC/allocator-complexiteit.
* **Exit-criterium:** Als de alias-herleiding voor `BIND` in de praktijk te lastig blijkt, deze stap laten vallen en het plan daarop inkorten.


---

## 3. Inline macro's in `MAP` (`MACRO plot(xv, yv, c) { codeblock }`)

* **Status:** Uitgesteld / geparkeerd (derde vastgelegde wens; geen prioriteit tot er concrete noodzaak is)
* **Reden voor uitstel:** Met de randvoorwaarden uit de afstemming (geen expressies in de aanroep, geen blok-/index-parameters, geen mutatie van parameters, geen eigen `DECLARE`, geen geneste macro's) weegt de extra compiler- en testcomplexiteit op dit moment niet op tegen de praktische winst en transparantie van de taal.
* **Oorspronkelijke semantiek (bewaard voor latere heroverweging):**
  * In het `MAP`-segment kunnen herbruikbare codeblokken (met optionele parameters) worden gedefinieerd, bijvoorbeeld:
    ```zsp
    MAP {
        MACRO plot(xv, yv, c) {
            # ...
        }
    }
    ```
  * Inlining vindt **binnen de ZSprog-code** plaats via een pre-expand pas **vóór `resolve_constants`, `validate.py` en `layout.py`** (geen call-stack of GC-overhead op de hardware, en de emitter hoeft niets van macro's te weten).
* **Oorspronkelijke grenzen & beperkingen:**
  * Een macro mag uitsluitend de waarden uit de aanroep (`IDENT`, `INT` en `CONST`) gebruiken, aangevuld met interne `INT`-literals en `MAP`-`CONST`s — bewuste functionele beperking zonder impliciete toegang tot overige variabelen uit de aanroepende scope.
  * Geen eigen `DECLARE`-blokken in macro's
  * Geen recursie, geen wederkerige expansie en geen geneste `MACRO`-definities (met harde cyclus-/dieptecheck).
  * Geen `BLOCK:`-magie of `ATOMIC`-parametrering in de eerste versie.
* **Exit-criterium:** Bij heroverweging eerst toetsen op echte herhaling in `.zsp`-scripts; anders parameterloos houden of definitief schrappen.
* **Doel:** Vermindert duplicatie (zoals `PLOT`-afhandeling in lussen) en behoudt het compacte BASIC-karakter van `.zsp`-scripts.
* **Laag:** `grammar.lark`, `transformer.py` en pre-expand pas vóór `validate.py` en `layout.py`.

---

## 4. Hardwarematige `rnd32` via `val = RND(seed, size)`

* **Status:** Afgerond in v3.0.4 (vierde vastgelegde wens vervuld)
* **Implementatie & gemaakte keuzes:**
  * In `DECLARE` kan een `PRIVATE` seed-variabele worden ingesteld (bijv. `seed(1234)`), aangeroepen als expressie `val = RND(seed, size)` met `size` in `1..32` (`size == 32` zonder shift).
  * De onderliggende 32-bit state in `seed` wordt bij elke aanroep bijgewerkt via de `rnd32`-microcode (`valid_v` -> `mv_tw` -> `rol32_vw` -> `xor_vw` -> `add` -> `rol32_vw` -> `setResult`) zonder gedeelde RNG-locks.
  * Codegen behoudt `RND32` + optionele `SHIFTR (32 - size)` in `emit_v2.py` (bewust geen `MOD` om sign-quirks te vermijden en geen `SHIFTL` vanwege ongeclamped shifts in `shftl_vw`/`shftr_vw`).
  * Geen extra compiler-warnings bij kleine `size`-waarden; het gedrag bij kleine bitbreedtes (mogelijke `0`-uitkomsten) is gedocumenteerd in de release notes.
  * Meerdere `RND`-aanroepen in één expressie gelden als opeenvolgende draws (met aandachtspunt bij code-review).
* **Verificatie:**
  * `scripts/rnd_smoke.zsp`: tussen-seeds en `SHIFTR`-gedrag bij `r4 = 0` en `r1 = 0` bevestigd (inclusief `CONTEXT`-worker).
  * `scripts/rnd_100_smoke.zsp` (`size = 1`, 100 trekkingen): 53/47 verdeling, eind-seed `455537070`.
  * `scripts/rnd_100_smoke.zsp` (`size = 4`, 800 trekkingen, 16 buckets): `min = 40`, `max = 62`, `zeros = 40` (gemiddelde `50`), eind-seed `715863077`.
* **Doel:** Biedt snelle, worker-lokale pseudo-random getallen zonder zware `MUL`/`MOD`-lussen of gedeelde RNG-locks.

---

## 5. Overige ideeën (nog te sorteren)

### Ergonomie & BASIC-gevoel
* **Samengestelde condities:** `AND`/`OR` en `!=`/`<=`/`>=` in `grammar.lark` en `emit_v2.py`.
* **`TRY`-verfijning:**
  * Onderscheid tussen "slots vol" en harde spawn-fouten.
  * `retry_count` als `ConstRef` wikkelen in `transformer.py` voor consistente foutmeldingen bij onbekende namen.

### Toolchain & emitter-hygiëne
* **`_stmts_have_fp` in `compiler.py`:** `TryContextCall` (`exception_body`) meenemen in de recursieve AST-traversal.
* **Standaard emitter:** Beslissen of `--emitter v2` op termijn de standaard wordt in `compiler.py`.
* **Fixed-point afrondingsmodus:** CLI-schakelaar voor `nearest` / `trunc` / `floor` in `emit_v2.py`.
* **Ongebruikte `CONTEXT`-parameters:** Eventueel alsnog opslaan in het frame waar nuttig.

### Hardware & simulatie
* **`MMU STALL`-debugprint:** Standaard uitschakelen in `memoryMMU.py` bij normale runs.
* **Wall-clock tijd op 32 CPU's:** Verder onderzoek naar Python/TK-, GC- (Wezen-check) en panel-update overhead.