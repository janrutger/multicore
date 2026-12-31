# ZSprog3 Wensenlijstje (Backlog)

Dit document verzamelt toekomstige uitbreidingen voor **ZSprog3** (na **v3.0.0**). De volgorde en prioritering bepalen we later.

---

## 1. `SYNC { codeblock }` — Polling + gegarandeerde drain

* **Status:** Open (eerste vastgelegde wens)
* **Semantiek:**
  * `SYNC` zonder blok blijft ongewijzigd.
  * `SYNC { codeblock }` voert `codeblock` uit in **iedere ronde** zolang `SYNC` nog niet klaar is (interleaved werk / polling), en draait gegarandeerd **minimaal 1×** als afsluitende drain zodra `SYNC` wel klaar is.
* **Doel:** Voorkomt dubbele `READ`/`PLOT`-lussen zoals in `scripts/mandelbrotTRY.zsp` (aparte wachtlus + losse drainlus).
* **Laag:** `emit_v2.py` + `SternZ32A` (eventueel `grammar.lark`/`validate.py`/`layout.py` indien een onderscheid met klassieke `SYNC` nodig is).
* **Open hardware-vraag:** Ondersteunt `ALLSYNC` op SternZ32A een niet-blokkerend `SUCCES`/`FAIL`-pad (zodat de lus het blok kan uitvoeren tussen de checks door), of is er een aparte test-variant nodig?

---

## 2. Geheugenblokken als pointer doorgeven (`ADDR` / `BIND`)

* **Status:** Open (tweede vastgelegde wens)
* **Semantiek:**
  * In `CPU0` / aanroeper: het adres van een gedeeld blok opslaan als waarde in een ander blok, bijvoorbeeld:
    ```zsp
    buff[3] = ADDR(arena)
    ```
  * In de `CONTEXT`: die waarde weer terughalen en koppelen als een block-alias op een bestaand `CPU0`-`SharedBlock` (analoog aan `param_aliases` bij `CONTEXT`), bijvoorbeeld:
    ```zsp
    BIND arenacontext = buff[3]
    ```
  * Daarna moet `arenacontext` op dezelfde manier bruikbaar zijn als een directe `BLOCK:`-parameter (indexering `arenacontext[i]` én `ATOMIC arenacontext { ... }` met hetzelfde compile-time lock-adres als `arena`).
* **Contract / SternZ32-begrenzing:**
  * `ADDR` en `BIND` werken **uitsluitend** op `SharedBlock`-declaraties die in `CPU0` bekend zijn.
  * `CONTEXT`-blokken mogen **nooit** zelf `SHARED`-geheugen reserveren, claimen of losse runtime-adressen als nieuwe blokken behandelen.
  * Omdat de compiler de bron naar een bekend `SharedBlock` herleidt, is `ATOMIC` geen runtime-lock-probleem: `_alloc_atomic_lock` kan hetzelfde vaste lock-adres gebruiken als bij een `BLOCK:`-argument.
* **Doel:** Maakt indirectie en samengestelde gedeelde structuren mogelijk (blok met adressen naar andere blokken), zodat een `CONTEXT` niet afhankelijk is van één enkele `BLOCK:`-parameter, zonder extra runtime-locks of GC/allocator-complexiteit.
* **Laag:** `grammar.lark`, `transformer.py`, `validate.py`, `layout.py` en `emit_v2.py`.
* **Open ontwerpvragen / checks:**
  * **Herleidbaarheid & foutpad:** Hoe dwingen we in `validate.py` / `layout.py` af dat een `BIND`-bron compile-time aan een `CPU0`-`SharedBlock` koppelbaar is (en geven we een harde compile-fout bij onbekende/ambigue bronnen)?
  * **Alias-conflicten:** Hoe gaat `layout.py` om met meerdere `BIND`-punten of `param_aliases` op hetzelfde symbool zonder conflicterende alias-fouten?
  * **`header_words`-consistentie:** Klopt de offset tussen `ADDR(arena)` en `_shared_block_addr` in `emit_v2.py` (geen dubbele optelling van `sb.header_words`)?
* **Exit-criterium:** Als de alias-herleiding voor `BIND` in de praktijk te lastig blijkt, deze stap laten vallen en het plan daarop inkorten, oflaten vallen

---

## 3. Inline macro's in `MAP` (`MACRO plot(xv, yv, c) { codeblock }`)

* **Status:** Open (derde vastgelegde wens)
* **Semantiek:**
  * In het `MAP`-segment kunnen herbruikbare codeblokken (met optionele parameters) worden gedefinieerd, bijvoorbeeld:
    ```zsp
    MAP {
        MACRO plot(xv, yv, c) {
            # ...
        }
    }
    ```
  * Inlining vindt **binnen de ZSprog-code** plaats via een pre-expand pas **vóór `resolve_constants`, `validate.py` en `layout.py`** (geen call-stack of GC-overhead op de hardware, en de emitter hoeft niets van macro's te weten).
* **Grenzen & beperkingen:**
  * Een macro mag uitsluitend de waarden uit de aanroep (`IDENT`, `INT` en `CONST`) gebruiken, aangevuld met interne `INT`-literals en `MAP`-`CONST`s — bewuste functionele beperking zonder impliciete toegang tot overige variabelen uit de aanroepende scope.
  * Geen eigen `DECLARE`-blokken in macro's
  * Geen recursie, geen wederkerige expansie en geen geneste `MACRO`-definities (met harde cyclus-/dieptecheck).
  * Geen `BLOCK:`-magie of `ATOMIC`-parametrering in de eerste versie.
* **Exit-criterium:** Als parameters + substitutie in de pre-expand pas tot rare randgevallen of onleesbare foutmeldingen leiden, terugvallen op parameterloze inline-macro's of de wens schrappen.
* **Doel:** Vermindert duplicatie (zoals `PLOT`-afhandeling in lussen) en behoudt het compacte BASIC-karakter van `.zsp`-scripts.
* **Laag:** `grammar.lark`, `transformer.py` en pre-expand pas vóór `validate.py` en `layout.py`.

---

## 4. Hardwarematige `rnd32` via `val = RND(seed, size)`

* **Status:** Open (vierde vastgelegde wens)
* **Semantiek:**
  * In `DECLARE` kan een `PRIVATE` seed-variabele worden ingesteld, bijvoorbeeld `seed(1234)`.
  * Aanroep als expressie (analoog aan `KEY`):
    ```zsp
    val = RND(seed, 8)
    ```
  * `size` geeft de gewenste bitbreedte aan (bijv. `8` voor een 8-bit getal); de schaling/reductie vanuit 32-bit gebruikt `32 - size` (zoals de `24`-factor in `rand(A, 24)` in ZScripting).
  * De onderliggende 32-bit state in `seed` wordt bij elke aanroep bijgewerkt via de `rnd32`-microcode (`valid_v` → `mv_tw` → `rol32_vw` → `xor_vw` → `add` → `rol32_vw` → `setResult`).
* **Doel:** Biedt snelle, worker-lokale pseudo-random getallen zonder zware `MUL`/`MOD`-lussen of gedeelde RNG-locks.
* **Laag:** `grammar.lark`, `transformer.py`, `validate.py`, `compiler.py` (eventuele v1-blokkade), `emit_v2.py` en `assemblerV3.py` / `SternZ32A`.
* **Open ontwerpvragen:**
  * **State-mutatie & validatie:** In `validate.py` afdwingen dat `seed` een `PRIVATE`-scalar is (geen `CONST` of `BLOCK`) en `size` in `1..32` valt (bij `32` geen shift).
  * **Geneste expressies:** Hoe gaan we om met meerdere `RND`-aanroepen in één expressie (bijv. `a = RND(seed, 8) + RND(seed, 8)` — bewust toestaan als opeenvolgende draws of waarschuwen)?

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