# ZSprog Taalreferentie (STERN-Z32)

**ZSprog** is een gestructureerde high-level programmeertaal die compileert naar STERN-Z32 assembly. De taal is ontworpen voor multicore-uitvoering (`CPU0` en parallelle `CONTEXT`-workers) met expliciete controle over geheugensegmenten (`PROGRAM`, `SHARED`, `PRIVATE`), hardware-locks en directe I/O op `CPU0`.

---

## 1. Algemene Programmastructuur

Elk `ZSprog`-bestand bestaat uit een verplicht `MAP`-blok, gevolgd door precies één `CPU0`-blok en nul of meer `CONTEXT`-blokken (of `REMOTE`-blokken).

```text
MAP {
    USE std_io
    POOL 160

    MEMORY {
        PROGRAM 1024
        SHARED  1024
        PRIVATE 512
    }
}

CPU0 {
    DECLARE {
        # declaraties
    }
    # statements
}

CONTEXT worker(arg) {
    DECLARE {
        # lokale declaraties
    }
    # statements
}
```

* **Commentaar:** Begint met `#` en loopt door tot het einde van de regel.
* **Kleine/hoofdletters:** Keywords (`MAP`, `CPU0`, `CONTEXT`, `IF`, `PLOT`, enz.) zijn hoofdlettergevoelig; identifiers (`a-z`, `A-Z`, `_`, cijfers) ook.

---

## 2. Configuratie (`MAP`)

Het `MAP`-blok configureert geheugengrenzen, slot-groottes en bibliotheekmodules.

| Directive | Syntax | Uitleg |
| :--- | :--- | :--- |
| **`MEMORY`** | `MEMORY { PROGRAM <n> SHARED <n> PRIVATE <n> }` | Stelt de grootte (in woorden) van elk geheugensegment in. Standaardwaarden zijn `PROGRAM 1024`, `SHARED 1024`, `PRIVATE 512`. |
| **`POOL`** | `POOL <n>` | Bepaalt de grootte (in woorden) van één `PRIVATE`-slot per worker-context. Een CPU ondersteunt maximaal 3 gelijktijdige slots (naast een 4-woorden header). |
| **`USE`** | `USE <lib1>, <lib2>` | Importeert standaardmodules zoals `std_io`. |

---

## 3. Uitvoeringsblokken (`CPU0` & `CONTEXT`)

### `CPU0 { ... }`
* Het hoofdprogramma dat op core 0 start.
* Initialiseert de eigen `PRIVATE`-slotomgeving en de heap (indien gebruikt).
* Sluit automatisch af met een `ALLSYNC`-barrière gevolgd door `HALT`, zodat `CPU0` netjes wacht tot alle gestarte `CONTEXT`-workers klaar zijn.
* **Exclusief voor `CPU0`:** Hardware-I/O (`PRTC`, `PLOT`, `KEY`) is uitsluitend toegestaan binnen `CPU0`.

### `CONTEXT <naam>(<param>) { ... }`
* Definieert een parallelle worker-routine die lokaal of op een buur-CPU (`RCONTEXT` / `CONTEXT`) kan worden gestart.
* Claimt bij aanvang automatisch een vrij `PRIVATE`-slot in het lokale geheugen van de uitvoerende core, slaat de meegegeven parameter (`<param>`) daarin op, voert de body uit, geeft het slot weer vrij en eindigt met `AUTOCLOSE`.
* Kan momenteel **één parameter** ontvangen. Om meerdere waarden door te geven gebruik je een gedeeld geheugenblok (`naam[n]`) of een `ALLOC`-pointer.

### Aanroepen van een `CONTEXT`
```text
worker mijn_arg
```
* Roept het `CONTEXT`-blok `worker` aan met variabele `mijn_arg` als argument.
* De compiler genereert een non-blocking spawn-lus die eerst `RCONTEXT` (remote core) en daarna `CONTEXT` (lokale core) probeert totdat een core een vrij slot heeft.

---

## 4. Variabelen & Geheugen (`DECLARE`)

Binnen `CPU0` en `CONTEXT` kunnen variabelen worden gedeclareerd in een `DECLARE { ... }`-blok.

| Declaratie | Segment | Type | Uitleg |
| :--- | :--- | :--- | :--- |
| `naam(waarde)` | `PRIVATE` | Scalar | Declareert een lokale variabele in het `PRIVATE`-slot van de core/context en initialiseert deze met een constante integer (bijv. `x(0)` of `min_x(-2000)`). |
| `naam[grootte]` | `SHARED` | Block | Reserveert een vast blok van `<grootte>` woorden in het gedeelde `SHARED`-geheugen. Toegankelijk via indexering (`naam[i]`). |
| `STRUCT naam { ... }` | — | Struct-definitie | Wordt door de parser ondersteund als structuurdefinitie met velden `veld(expr)`. |

> **Let op bij `SHARED` blokken in `CONTEXT`:** Een blokdeclaratie (`buf[16]`) wijst een uniek vast adresbereik in `SHARED` RAM toe aan dat blok.

---

## 5. Expressies & Rekenkunde

Expressies ondersteunen gehele getallen (inclusief negatieve getallen), variabelen, array/pointer-indexering en rekenkundige operatoren met standaard operatorvoorrang (`*`, `/`, `%` vóór `+`, `-`).

### Operatoren & Operanden
* **Gehele getallen & negatie:** `42`, `-2000`, `-(a + b)`
* **Rekenkundig:**
  * `a + b` — Optellen (`ADD`)
  * `a - b` — Aftrekken (`SUB`)
  * `a * b` — Vermenigvuldigen (`MUL`)
  * `a / b` — Gehele deling (`DIV`)
  * `a % b` — Modulo / rest (`MOD`)
* **Haakjes:** `(a + b) * c`
* **Geïndexeerd lezen:** `arr[index]` of `ptr[index]`
  * Leest het woord op `basisadres + payload_offset + index`.
  * Voor een `SHARED`-blok (`arr[4]`) is `payload_offset = 0`.
  * Voor een heap-pointer (`hp = ALLOC(4)`) is `payload_offset = 3`, zodat `hp[0]` direct het eerste datawoord na de 3-woorden heap-header benadert.

---

## 6. Toewijzingen & Geheugenbeheer

| Statement / Expressie | Syntax | Uitleg |
| :--- | :--- | :--- |
| **Toewijzing** | `x = expr` | Evalueert `expr` en slaat het resultaat op in variabele `x`. Neemt bij pointer-toewijzing automatisch het `pointer`-type en de header-offset over. |
| **Geïndexeerd schrijven** | `arr[index] = expr` | Schrijft de waarde van `expr` naar positie `index` in een `SHARED`-blok of gealloceerd heap-blok. |
| **Direct geheugen schrijven** | `POKE(adres, expr)` | Schrijft de waarde van `expr` rechtstreeks naar een vast geheugenadres (integer of variabele-adres). |
| **Heap initialiseren** | `HEAP(buffer, grootte)` | Initialiseert een dynamische heap (`std_mem`) binnen een vooraf gereserveerd `SHARED`-blok (minimaal 8 woorden). |
| **Geheugen alloceren** | `ptr = ALLOC(grootte)` | Alloceert `<grootte>` woorden op de `SHARED`-heap (thread-safe met hardware-lock) en geeft het basisadres terug (of `0` als de heap vol is). |
| **Geheugen vrijgeven** | `FREE(ptr)` | Geeft een eerder met `ALLOC` verkregen geheugenblok weer vrij op de heap. |

---

## 7. Control Flow (Beslissingen & Lussen)

### Voorwaarden (`cond`)
Vergelijkingen gebruiken de hardware-testinstructies `TSTE` en `TSTG`:
* `a == b` — Gelijk aan
* `a > b` — Groter dan
* `a < b` — Kleiner dan

### `IF` / `ELSE`
```text
IF (x < 0) {
    x = 0 - x
} ELSE {
    x = x + 1
}
```
* De `ELSE`-tak is optioneel.

### `REPEAT TIMES`
Voert een blok een vast (of berekend) aantal keren uit:
```text
REPEAT TIMES 10 {
    teller = teller + 1
}
```

### `REPEAT UNTIL`
Voert de body minstens één keer uit en herhaalt totdat de voorwaarde waar (`TRUE`) is:
```text
REPEAT UNTIL (iter == max_iter) {
    iter = iter + 1
}
```

### `MATCH`
Vergelijkt één doelwaarde met meerdere vaste waarden of ongelijkheden:
```text
MATCH status {
    0 {
        # status == 0 (stopt na eerste match)
    }
    == 1 {
        # status == 1
    }
    DEFAULT {
        # als geen enkele waarde-arm overeenkwam
    }
}
```
Ook voorwaardelijke armen (`< expr { ... }` en `> expr { ... }`) worden ondersteund.

---

## 8. Synchronisatie (`ATOMIC`)

Met `ATOMIC` voer je een kritieke sectie uit onder een hardware-spinlock (`LOCK`/`UNLOCK` voor vaste `SHARED`-blokken, of `LOCKP`/`UNLOCKP` voor dynamische `ALLOC`-pointers):

```text
ATOMIC gedeelde_pointer {
    gedeelde_pointer[0] = gedeelde_pointer[0] + 1
}
```

---

## 9. Hardware I/O (`std_io`, alleen op `CPU0`)

Vereist `USE std_io` in het `MAP`-blok en mag alleen binnen `CPU0` worden aangeroepen.

| Instructie | Syntax | Uitleg |
| :--- | :--- | :--- |
| **`PRTC`** | `PRTC(char_expr)` | Stuurt een ASCII-karakter naar het Character Display (`DEV 1`, `CMD 1`) en synchroniseert met `IOSYNC`. |
| **`PLOT`** | `PLOT(x_expr, y_expr, color_expr)` | Tekent een pixel op `(x, y)` met kleurwaarde `color` op het Graphical Display (`DEV 2`, `CMD 2`) en synchroniseert met `IOSYNC`. |
| **`KEY`** | `toets = KEY` | Leest niet-blokkerend de laatst ingedrukte ASCII-toetscode van het toetsenbord (`PORT 6`) in een expressie (geeft `0` als er geen toets is ingedrukt). |

---

## 10. Compleet Voorbeeld (Multicore + Heap + Atomic + I/O)

```text
MAP {
    USE std_io
    POOL 160

    MEMORY {
        PROGRAM 1024
        SHARED  1024
        PRIVATE 512
    }
}

CPU0 {
    DECLARE {
        heap_buf[64]
        hp(0)
        init_val(10)
    }

    HEAP(heap_buf, 64)
    hp = ALLOC(4)
    hp[0] = init_val

    werk_1 hp
    werk_2 hp

    IF (hp[0] > 40) {
        PRTC(79)
    }
}

CONTEXT werk_1(p) {
    DECLARE {
        stap(5)
    }

    ATOMIC p {
        p[0] = p[0] + stap
    }
}

CONTEXT werk_2(p) {
    DECLARE {
        stap(27)
    }

    ATOMIC p {
        p[0] = p[0] + stap
    }
}
```