# Pointers en geheugenoffsets in ZSprog

Dit naslagwerk legt uit hoe `codeGen.py` omgaat met variabelen, pointers, geheugenblokken (`block`), `ALLOC` / `FREE` en het doorgeven van waarden aan `CONTEXT`-blokken — zonder dat daarbij op variabelenamen (zoals `_ptr`) wordt gegokt.

---

## 1. De basis: `kind` en `payload_offset`

Elke variabele krijgt in de symbolentabel (`VarEntry`) onder andere deze twee eigenschappen:

* **`kind`**:
  * `"scalar"`: een gewone waarde (standaard bij declaratie van een variabele, zoals `x(10)`).
  * `"pointer"`: wijst naar een dynamisch op de heap gealloceerd object (ontstaat o.a. bij `ALLOC(...)`).
  * `"block"`: een statisch gereserveerd geheugenblok (zoals `heap_buf[64]` of `vlag[4]`).
* **`payload_offset`**:
  * `0` voor `"scalar"` en `"block"` (er staat geen objectheader vóór de data).
  * `3` (`HEAP_HEADER_SIZE`) voor een `"pointer"` uit `ALLOC(...)`, omdat `std_mem` een header van **3 woorden** gebruikt vóór de payload:
    * `+0`: lock-woord (gebruikt door `LOCKP` / `UNLOCKP` en `ATOMIC`)
    * `+1`: statuswoord (`1` = bezet, `0` = vrij na `FREE`)
    * `+2`: grootte van het blok
    * `+3` en verder: de bruikbare elementen `[0]`, `[1]`, `[2]`, ...

---

## 2. Levensloop van een pointer

### Stap 1: Declaratie
Bij `DECLARE` start een gewone variabele standaard als `kind="scalar"` en `payload_offset=0`. Een blok met vierkante haken (`vlag[4]`) wordt een `"block"` met `payload_offset=0`.

### Stap 2: Toewijzing (`Assign`)
De rechterkant van een toewijzing bepaalt de metadata van het doel:
* `hp = ALLOC(4)` $\rightarrow$ `hp` krijgt `kind="pointer"` en `payload_offset=3`.
* `kopie = hp` $\rightarrow$ `kopie` neemt `kind` en `payload_offset` over van `hp`.
* `hp = 0` $\rightarrow$ `hp` valt terug op `kind="scalar"` en `payload_offset=0`.

### Stap 3: Indexeren (`hp[i]` en `p[i]`)
Bij het lezen of schrijven met een index berekent `_emit_compute_index_addr_in_i` het adres als:

$$\text{adres} = \text{basisadres} + \text{payload\_offset} + \text{index}$$

* Bij `vlag[3]` (`kind="block"`, `payload_offset=0`): basisadres + `0` + `3`.
* Bij `hp[0]` (`kind="pointer"`, `payload_offset=3`): basisadres + `3` + `0` (wijst dus naar het eerste payload-woord na de 3 headerwoorden).

### Stap 4: Doorgeven aan een `CONTEXT`
Bij een aanroep zoals `werk_1 hp`:
1. De waarde van `hp` (het basisadres van het heap-object) wordt in register `Z` gezet.
2. `codeGen.py` noteert `(arg_entry.kind, arg_entry.payload_offset)` van het argument (`hp`) voor de parameter `p` van `werk_1`.
3. In `werk_1` krijgt parameter `p` daardoor ook `kind="pointer"` en `payload_offset=3`, zodat `p[0]`, `p[1]` en `p[2]` op dezelfde manier voorbij de header rekenen.

---

## 3. Klein voorbeeldprogramma

```text
MAP {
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
        startwaarde(10)
    }

    HEAP(heap_buf, 64)
    hp = ALLOC(2)      # hp wordt pointer met payload_offset = 3
    hp[0] = startwaarde
    werk_1 hp          # geeft pointer én metadata (pointer, offset=3) door aan p
}

CONTEXT werk_1(p) {
    DECLARE {
        stap(5)
        tmp(0)
    }

    ATOMIC p {
        tmp = p[0] + stap
        p[0] = tmp
    }
    p[1] = tmp
}
```

### Wat hier gebeurt
1. `CPU0` zet een heap op in `heap_buf` (`SHARED`) en alloceert 2 payload-woorden via `hp = ALLOC(2)`.
2. `hp[0] = startwaarde` schrijft `10` op het eerste payload-woord (dus basisadres `+ 3 + 0`).
3. `werk_1 hp` start de context met `p` als pointer (inclusief `payload_offset = 3`).
4. Binnen `ATOMIC p { ... }` wordt `p[0]` veilig uitgelezen (`10`), verhoogd met `5` (`15`) en teruggeschreven naar `p[0]`. Daarna wordt `15` in `p[1]` gezet.

---

## 4. Snelle checklist voor het onthouden

* **Geen naam-trucjes meer:** `_ptr` in een naam maakt een variabele geen pointer; `ALLOC(...)` en pointer-toewijzingen doen dat.
* **`payload_offset = 3` hoort bij `ALLOC`-heapobjecten:** blokken zoals `vlag[4]` hebben geen header en blijven op offset `0`.
* **`ATOMIC p` gebruikt de header (+0 lock):** `ATOMIC` lockt op het object zelf (`LOCKP` / `UNLOCKP`), terwijl indexering `[i]` de `payload_offset` (`+3`) optelt om bij de data te komen.
* **Lokale context-symbolen:** `CPU0` en elke `CONTEXT` hebben hun eigen symbolentabel voor hun eigen adressen en slot-offsets.