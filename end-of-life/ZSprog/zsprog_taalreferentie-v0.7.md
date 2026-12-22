# ZSprog Taalreferentie (STERN-Z32)

**ZSprog** is een gestructureerde high-level programmeertaal die compileert naar STERN-Z32 assembly. De taal is ontworpen voor multicore-uitvoering (`CPU0` en parallelle `CONTEXT`-workers) met expliciete controle over geheugensegmenten (`PROGRAM`, `SHARED`, `PRIVATE`), heap-structuren, hardware-locks en directe I/O op `CPU0`.

---

## 1. Algemene Programmastructuur

Elk `ZSprog`-bestand bestaat uit een verplicht `MAP`-blok, gevolgd door precies één `CPU0`-blok en nul of meer `CONTEXT`-blokken (of `REMOTE`-blokken).

```text
MAP {
    USE std_io, std_fixedpoint
    SCALE 1000
    POOL 160

    MEMORY {
        PROGRAM 1024
        SHARED  1024
        PRIVATE 512
    }
}

CPU0 {
    DECLARE {
        # structs en declaraties
    }
    # statements
}

CONTEXT worker(arg) {
    DECLARE {
        # lokale structs en declaraties
    }
    # statements
}
```

* **Commentaar:** Begint met `#` en loopt door tot het einde van de regel.
* **Kleine/hoofdletters:** Keywords (`MAP`, `CPU0`, `CONTEXT`, `STRUCT`, `NEW`, `SYNC`, `ATOMIC`, `IF`, `PLOT`, enz.) zijn hoofdlettergevoelig; identifiers (`a-z`, `A-Z`, `_`, cijfers) ook.

---

## 2. Configuratie (`MAP`)

Het `MAP`-blok configureert geheugengrenzen, slot-groottes, fixed-point schaal en bibliotheekmodules.

| Directive | Syntax | Uitleg |
| :--- | :--- | :--- |
| **`MEMORY`** | `MEMORY { PROGRAM <n> SHARED <n> PRIVATE <n> }` | Stelt de grootte (in woorden) van elk geheugensegment in. Standaardwaarden zijn `PROGRAM 1024`, `SHARED 1024`, `PRIVATE 512`. |
| **`POOL`** | `POOL <n>` | Bepaalt de grootte (in woorden) van één `PRIVATE`-slot per worker-context. Een CPU ondersteunt maximaal 3 gelijktijdige slots (naast een 4-woorden header). |
| **`SCALE`** | `SCALE <n>` | Stelt de fixed-point schaalfactor in voor `std_fixedpoint` (bijv. `SCALE 1000`). |
| **`USE`** | `USE <lib1>, <lib2>` | Importeert standaardmodules zoals `std_io` en `std_fixedpoint`. |

---

## 3. Uitvoeringsblokken (`CPU0` & `CONTEXT`)

### `CPU0 { ... }`
* Het hoofdprogramma dat op core 0 start.
* Initialiseert de eigen `PRIVATE`-slotomgeving en optioneel de heap via `HEAP(buffer, grootte)`.
* Sluit automatisch af met een afsluitende `ALLSYNC`-barrière gevolgd door `HALT`.
* **Exclusief voor `CPU0`:** Hardware-I/O (`PRTC`, `PLOT`, `KEY`) is uitsluitend toegestaan binnen `CPU0`.

### `CONTEXT <naam>(<param>) { ... }`
* Definieert een parallelle worker-routine die lokaal of op een buur-CPU (`RCONTEXT` / `CONTEXT`) kan worden gestart.
* Claimt bij aanvang automatisch een vrij `PRIVATE`-slot, bewaart de meegegeven parameter (`<param>`) in het slot, voert de body uit, geeft het slot weer vrij en eindigt met `AUTOCLOSE`.
* Kan momenteel **één parameter** ontvangen (bijv. een scalar, een `SHARED`-blok of een `NEW` / `ALLOC`-pointer naar een struct of buffer).

### Aanroepen van een `CONTEXT`
```text
worker mijn_arg
```
* Probeert non-blocking eerst `RCONTEXT` (remote core) en daarna `CONTEXT` (lokale core) in een lus totdat de spawn slaagt.

---

## 4. Variabelen, Arrays & Structs (`DECLARE`)

Binnen `CPU0` en `CONTEXT` kunnen in `DECLARE { ... }` zowel `STRUCT`-definities als variabelen en gedeelde blokken worden gedeclareerd.

| Declaratie | Segment / Type | Uitleg |
| :--- | :--- | :--- |
| `naam(waarde)` | `PRIVATE` scalar | Declareert een lokale variabele in het `PRIVATE`-slot en initialiseert deze met een constante integer (positief of negatief, bijv. `x(0)` of `min_x(-2000)`). |
| `naam[grootte]` | `SHARED` block | Reserveert een vast blok van `<grootte>` woorden in `SHARED`-geheugen. Toegankelijk via `naam[i]`. |
| `STRUCT Naam { ... }` | Struct-definitie | Definieert een recordtype met velden `veld(init_expr)`. Instantieer op de heap met `NEW Naam` en benader velden met `ptr.veld`. |

### `STRUCT` en `NEW`
```text
DECLARE {
    STRUCT TellerContract {
        teller(0)
        stap(5)
        totaal(0)
    }

    heap_buf[256]
    contract(0)
}

HEAP(heap_buf, 256)
contract = NEW TellerContract
contract.totaal = 100
```
* `NEW TellerContract` reserveert op de `SHARED`-heap ruimte voor alle velden (plus de 3-woorden heap-header) en initialiseert elk veld met zijn `init_expr`.
* Veldtoegang (`contract.teller` en `contract.totaal = 115`) rekent automatisch `ptr + HEAP_HEADER_SIZE + veld_index` uit.
* Ruim een struct-instantie op met `FREE(contract)` nadat alle workers klaar zijn.

---

## 5. Expressies, Rekenkunde & Fixed-Point

Expressies ondersteunen gehele getallen (inclusief negatieve getallen), variabelen, array/pointer-indexering, struct-velden, fixed-point operaties en rekenkundige operatoren met standaard voorrang (`*`, `/`, `%` vóór `+`, `-`).

### Operatoren & Operanden
* **Gehele getallen & negatie:** `42`, `-2000`, `-(a + b)`
* **Rekenkundig:** `+` (`ADD`), `-` (`SUB`), `*` (`MUL`), `/` (`DIV`), `%` (`MOD`)
* **Haakjes:** `(a + b) * c`
* **Geïndexeerd lezen:** `arr[index]` of `ptr[index]` (leest op `basisadres + payload_offset + index`; bij `ALLOC` / `NEW` is `payload_offset = 3`).
* **Veld lezen:** `ptr.veld` (leest het bijbehorende veld uit een `NEW`-struct-pointer).

### Fixed-Point Rekenkunde (`std_fixedpoint`)
Met `USE std_fixedpoint` en optioneel `SCALE <n>` in `MAP` kun je fixed-point waarden omzetten en vermenigvuldigen/delen:

| Functie | Syntax | Uitleg |
| :--- | :--- | :--- |
| **`toFP`** | `toFP(expr)` | Zet een gehele waarde om naar fixed-point representatie volgens `SCALE`. |
| **`fromFP`** | `fromFP(expr)` | Zet een fixed-point waarde terug om naar een geheel getal. |
| **`mulFP`** | `mulFP(a, b)` | Vermenigvuldigt twee fixed-point waarden met schaalcorrectie. |
| **`divFP`** | `divFP(a, b)` | Deelt twee fixed-point waarden met schaalcorrectie. |

---

## 6. Toewijzingen & Geheugenbeheer

| Statement / Expressie | Syntax | Uitleg |
| :--- | :--- | :--- |
| **Toewijzing** | `x = expr` | Evalueert `expr` en slaat het resultaat op in `x`. Neemt bij `NEW`, `ALLOC` of pointer-variabelen het `pointer`-type en `struct_type` mee. |
| **Veldtoewijzing** | `ptr.veld = expr` | Schrijft `expr` naar `veld` van struct-pointer `ptr`. |
| **Geïndexeerd schrijven** | `arr[index] = expr` | Schrijft `expr` naar `index` in een `SHARED`-blok of gealloceerd heap-blok. |
| **Direct geheugen schrijven** | `POKE(adres, expr)` | Schrijft `expr` direct naar een vast geheugenadres. |
| **Heap initialiseren** | `HEAP(buffer, grootte)` | Initialiseert een dynamische heap (`std_mem`) binnen een gereserveerd `SHARED`-blok. |
| **Geheugen alloceren** | `ptr = ALLOC(grootte)` | Alloceert `<grootte>` woorden op de `SHARED`-heap en geeft het basisadres terug. |
| **Geheugen vrijgeven** | `FREE(ptr)` | Geeft een met `ALLOC` of `NEW` gealloceerd blok weer vrij op de heap. |

---

## 7. Control Flow (Beslissingen, Lussen & Synchronisatie)

### Voorwaarden (`cond`)
Vergelijkingen gebruiken `TSTE` en `TSTG`:
* `a == b` — Gelijk aan
* `a > b` — Groter dan
* `a < b` — Kleiner dan

### `IF` / `ELSE`, `REPEAT TIMES`, `REPEAT UNTIL` & `MATCH`
* **`IF (cond) { ... } ELSE { ... }`:** Conditionele uitvoering (`ELSE` is optioneel).
* **`REPEAT TIMES count { ... }`:** Herhaalt de body `count` keer.
* **`REPEAT UNTIL (cond) { ... }`:** Voert de body uit en herhaalt totdat `cond` waar is.
* **`MATCH expr { ... }`:** Ondersteunt waarde-armen (`0 { ... }`, `== 1 { ... }`), voorwaardelijke armen (`< n { ... }`, `> n { ... }`) en `DEFAULT { ... }`.

### `SYNC` en optioneel `SYNC { ... }`
Omdat `CONTEXT`-aanroepen op andere cores kunnen doorlopen terwijl `CPU0` verdergaat, laat `SYNC` `CPU0` wachten bij een `ALLSYNC`-barrière totdat lopende contexten synchroon zijn:

```text
REPEAT TIMES 3 {
    worker contract
}
SYNC
eind_teller = contract.teller
```

Met een optioneel codeblok wordt de body herhaald zolang de `ALLSYNC`-barrière nog niet voltooid is:

```text
REPEAT TIMES 4 {
    mandel_worker contract
}
SYNC {
    wacht_ticks = wacht_ticks + 1
}
```

> **Aandachtspunt bij `SYNC { ... }`:** Het blok kan meerdere keren draaien vóórdat `ALLSYNC` slaagt; gebruik het dus alleen voor idempotente of teller-/status-acties en roep `FREE(ptr)` pas ná `SYNC` aan.

---

## 8. Atomaire Kritieke Secties (`ATOMIC`)

Met `ATOMIC` voer je een kritieke sectie uit onder een hardware-spinlock (`LOCK`/`UNLOCK` voor vaste adressen, of `LOCKP`/`UNLOCKP` voor heap-pointers zoals een `NEW`-struct of `ALLOC`-blok):

```text
ATOMIC job {
    job.teller = job.teller + job.stap
    job.totaal = job.totaal + job.stap
}
```

---

## 9. Hardware I/O (`std_io`, alleen op `CPU0`)

Vereist `USE std_io` in `MAP` en mag alleen in `CPU0` worden gebruikt.

| Instructie | Syntax | Uitleg |
| :--- | :--- | :--- |
| **`PRTC`** | `PRTC(char_expr)` | Stuurt een ASCII-karakter naar het Character Display (`DEV 1`, `CMD 1`) met `IOSYNC`. |
| **`PLOT`** | `PLOT(x_expr, y_expr, color_expr)` | Tekent een pixel op `(x, y)` met kleurwaarde `color` op het Graphical Display (`DEV 2`, `CMD 2`) met `IOSYNC`. |
| **`KEY`** | `toets = KEY` | Leest niet-blokkerend de laatst ingedrukte ASCII-toetscode (`PORT 6`; `0` indien geen toets). |

---

## 10. Voorbeeld: `STRUCT`-Contract + `ATOMIC` + `SYNC`

```text
MAP {
    USE std_io, std_fixedpoint
    SCALE 1000
    POOL 160

    MEMORY {
        PROGRAM 1024
        SHARED  1024
        PRIVATE 512
    }
}

CPU0 {
    DECLARE {
        STRUCT TellerContract {
            teller(0)
            stap(5)
            totaal(0)
        }

        heap_buf[256]
        contract(0)
        eind_teller(0)
        eind_totaal(0)
    }

    HEAP(heap_buf, 256)
    contract = NEW TellerContract
    contract.totaal = 100

    REPEAT TIMES 3 {
        worker contract
    }

    SYNC

    eind_teller = contract.teller
    eind_totaal = contract.totaal

    IF (eind_teller == 15) {
        IF (eind_totaal == 115) {
            PRTC(79)
        } ELSE {
            PRTC(69)
        }
    } ELSE {
        PRTC(69)
    }

    FREE(contract)
}

CONTEXT worker(job) {
    ATOMIC job {
        job.teller = job.teller + job.stap
        job.totaal = job.totaal + job.stap
    }
}
```