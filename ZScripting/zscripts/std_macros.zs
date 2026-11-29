; ==========================================================
; STERN-Z32 STANDARD MACRO LIBRARY (std_macros.zs)
; ==========================================================

; === DYNAMISCHE TASK DISPATCHER (CIU & Lokaal) ===
MACRO startTask(task, arg) {
    _spawntask:
        RCONTEXT arg task       ; 1. Probeer remote worker via CIU netwerk
        SUCCES _spawnd
        CONTEXT arg task        ; 2. Probeer lokaal op CPU 0
        SUCCES _spawnd
        JMP _spawntask          ; Wacht tot er elders context-ruimte vrijkomt
    _spawnd:
}

DECLARE startTaskSave {
    SHARED task_lock 1
}

MACRO startTaskSave(task, arg) {
    _retry_spawn:
        0 -> I
        ATOMIC [task_lock] {
            RCONTEXT arg task       ; 1. Probeer remote worker via CIU-netwerk
            SUCCES _spawn_ok
            CONTEXT arg task        ; 2. Probeer lokaal op huidige CPU
            SUCCES _spawn_ok
            JMP _spawn_done         ; Niet gelukt -> lock netjes verlaten met I = 0
        _spawn_ok:
            1 -> I                  ; Gelukt -> markeer I = 1
        _spawn_done:
        }
        TST I, 1
        JMPF _retry_spawn           ; Pas buiten ATOMIC opnieuw proberen als het faalde
}


MACRO rand(val, size) {
        LDM val SEED       
        RND32 val 21       
        STO val SEED       
        SHIFTR val size    
}

MACRO waitMatrix() {
        _waitMatrix:
        ALLSYNC _waitMatrix
    }


; Fixed-Point Vermenigvuldigingsmacro met Round-to-Nearest afronding
MACRO fmul_round(Rx, Ry, scale, half) {
    MUL Rx, Ry
    ADDI Rx, half
    DIVI Rx, scale
}

MACRO fdiv_round(Rx, denominator, scale_val, half_val) {
    MULI Rx, scale_val
    ADDI Rx, half_val
    DIV Rx, denominator
}

; ==========================================================
; HEAP & RUNTIME OBJECT MACROS (MAIN-PROCES HEAP)
; Object layout: [0]=Mutex, [1]=Status (0=FREE,1=ALLOC), [2]=Size, [3..]=Payload
; Heap header:   [0]=Mutex, [1]=Size, [2]=Bumper
; ==========================================================

DECLARE heap_init {
    PRIVATE _hp_req_size 1
    PRIVATE _hp_scan_ptr 1
    PRIVATE _hp_ret_ptr 1
    PRIVATE _hp_tmp 1
}

MACRO heap_init(heap_base, heap_size) {
    LDI I, 0
    STO I, _hp_req_size
    STO I, _hp_scan_ptr
    STO I, _hp_ret_ptr

    ; [heap_base + 0] = 0 (mutex vrij)
    LDI I, heap_base
    LDI A, 0
    STX A, 0

    ; [heap_base + 1] = heap_size
    LDI A, heap_size
    SUBI A, 3                       ; echte heap size is heapsize - headersize (3)
    STX A, 1

    ; [heap_base + 2] = heap_base + 3 (bumper start)
    LDI A, heap_base
    ADDI A, 3
    STX A, 2
}

MACRO malloc(rx) {
    ; STO rx, _hp_req_size

    _hp_lock:
        LOCK HEAP_BASE
        FAIL _hp_lock

    STO rx, _hp_req_size

    ; scan_ptr = HEAP_BASE + 3
    LDI I, HEAP_BASE
    ADDI I, 3
    STO I, _hp_scan_ptr

    ; _hp_tmp = bumper (op HEAP_BASE + 2)
    LDI I, HEAP_BASE
    LDX rx, 2
    STO rx, _hp_tmp

    _hp_scan_loop:
        LDM I, _hp_scan_ptr
        LDM rx, _hp_tmp
        TSTE I, rx
        JMPT _hp_try_bump
        TSTG I, rx
        JMPT _hp_try_bump

        ; Lees status op [scan_ptr + 1]
        LDX rx, 1
        TSTZ rx
        JMPT _hp_check_size
        JMP _hp_next_slot

    _hp_check_size:
        ; Lees slot-size op [scan_ptr + 2]
        LDM I, _hp_scan_ptr
        LDX rx, 2
        LDM I, _hp_req_size

        ; slot_size >= req_size  <=>  NOT (req_size > slot_size)
        TSTG I, rx
        JMPT _hp_next_slot

        ; Hergebruik slot op _hp_scan_ptr
        LDM rx, _hp_scan_ptr
        STO rx, _hp_ret_ptr

        LDM I, _hp_scan_ptr
        LDI rx, 1
        STX rx, 1
        JMP _hp_unlock_ok

    _hp_next_slot:
        ; scan_ptr = scan_ptr + 3 + slot_size
        LDM I, _hp_scan_ptr
        LDX rx, 2
        ADDI rx, 3
        ADD rx, I
        STO rx, _hp_scan_ptr
        JMP _hp_scan_loop

    _hp_try_bump:
        ; ret_ptr = huidige bumper
        LDM rx, _hp_tmp
        STO rx, _hp_ret_ptr

        ; nieuwe_bumper = bumper + req_size + 3
        LDM I, _hp_req_size
        ADDI I, 3
        ADD rx, I

        ; heap_einde = HEAP_BASE + 3 + heap_size
        LDI I, HEAP_BASE
        LDX I, 1
        ADDI I, HEAP_BASE
        ADDI I, 3

        ; Als nieuwe_bumper > heap_einde -> fail
        TSTG rx, I
        JMPT _hp_fail

        ; Update bumper op [HEAP_BASE + 2]
        LDI I, HEAP_BASE
        STX rx, 2

        ; Initialiseer object header op _hp_ret_ptr
        LDM I, _hp_ret_ptr
        LDI rx, 0
        STX rx, 0
        LDI rx, 1
        STX rx, 1
        LDM rx, _hp_req_size
        STX rx, 2

    _hp_unlock_ok:
        UNLOCK HEAP_BASE
        LDM rx, _hp_ret_ptr
        JMP _hp_done

    _hp_fail:
        LDI rx, 0
        STO rx, _hp_ret_ptr
        UNLOCK HEAP_BASE

    _hp_done:
}

MACRO heap_read(ptr_reg, idx_val, out_reg) {
    _hr_lock:
        LOCKP ptr_reg
        FAIL _hr_lock

    LD I, ptr_reg
    ADDI I, 3
    ADDI I, idx_val
    LDX out_reg, 0

    _hr_unlock:
        UNLOCKP ptr_reg
        FAIL _hr_unlock
}

MACRO heap_write(ptr_reg, idx_val, val_reg) {
    _hw_lock:
        LOCKP ptr_reg
        FAIL _hw_lock

    LD I, ptr_reg
    ADDI I, 3
    ADDI I, idx_val
    STX val_reg, 0

    _hw_unlock:
        UNLOCKP ptr_reg
        FAIL _hw_unlock
}

MACRO free(ptr_reg) {
    _fr_base:
        LOCK HEAP_BASE
        FAIL _fr_base

    _fr_lock:
        LOCKP ptr_reg
        FAIL _fr_lock

    STO ptr_reg, _hp_tmp
    LDI ptr_reg, 0
    LDM I, _hp_tmp
    STX ptr_reg, 1
    LDM ptr_reg, _hp_tmp

    UNLOCKP ptr_reg    

    UNLOCK HEAP_BASE
}

; ==============================================================================
;   ONGENESTE SHARED RINGBUFFER QUEUE MACRO'S (Volledig atomair, ongenest)
;   Vereiste PRIVATE scratch in MAP:
;     PRIVATE _que_count 1
;     PRIVATE _que_cap 1
;     PRIVATE _que_idx 1
;     PRIVATE _que_item_save 1
;     PRIVATE _que_create_save 1
; ==============================================================================

DECLARE qcreate {
    PRIVATE _que_count 1
    PRIVATE _que_cap 1
    PRIVATE _que_idx 1
    PRIVATE _que_item_save 1
    PRIVATE _que_create_save 1
}


MACRO qcreate(q_base, cap_const) {
    ATOMIC [q_base] {
        STO A, _que_create_save

        LDI I, 2
        LDI A, 0
        STX A, q_base

        LDI I, 3
        LDI A, 0
        STX A, q_base

        LDI I, 4
        LDI A, 0
        STX A, q_base

        LDI I, 1
        LDI A, cap_const
        STX A, q_base

        LDM A, _que_create_save
    }
}

MACRO qpush(q_base, reg_item) {
    ATOMIC [q_base] {
        STO reg_item, _que_item_save

        ; Lees count ([+4]) en capacity ([+1])
        LDI I, 4
        LDX I, q_base
        STO I, _que_count

        LDI I, 1
        LDX I, q_base
        STO I, _que_cap

        ; Vergelijk count met capacity met reg_item als kladregister
        LDM I, _que_count
        LDM reg_item, _que_cap
        IF (I == reg_item) TRUE {
            TSTG I, I               ; Queue vol -> status-vlag FALSE
        } ELSE {
            ; 1. Schrijf bewaarde item-pointer naar slot (5 + tail)
            LDI I, 3
            LDX I, q_base
            ADDI I, 5
            STO I, _que_idx

            LDM reg_item, _que_item_save
            LDM I, _que_idx
            STX reg_item, q_base

            ; 2. tail = (tail + 1) % capacity
            LDI I, 3
            LDX I, q_base
            INC I
            LDM reg_item, _que_cap
            MOD I, reg_item
            STO I, _que_cap            ; nieuwe tail tijdelijk in _que_cap

            LDI I, 3
            LDM reg_item, _que_cap
            STX reg_item, q_base

            ; 3. count = count + 1
            LDM I, _que_count
            INC I
            STO I, _que_count

            LDI I, 4
            LDM reg_item, _que_count
            STX reg_item, q_base

            TSTE I, I               ; Gelukt -> status-vlag TRUE
        }

        LDM reg_item, _que_item_save
    }
}

MACRO qpop(q_base, reg_item) {
    ATOMIC [q_base] {
        STO reg_item, _que_item_save

        ; Lees count ([+4])
        LDI I, 4
        LDX I, q_base
        STO I, _que_count

        IF (I ZERO) TRUE {
            TSTG I, I               ; Queue leeg -> status-vlag FALSE
            LDM reg_item, _que_item_save
        } ELSE {
            ; 1. Lees item-pointer uit slot (5 + head)
            LDI I, 2
            LDX I, q_base
            ADDI I, 5
            LDX reg_item, q_base
            STO reg_item, _que_item_save

            ; 2. head = (head + 1) % capacity
            LDI I, 1
            LDX I, q_base
            STO I, _que_cap

            LDI I, 2
            LDX I, q_base
            INC I
            LDM reg_item, _que_cap
            MOD I, reg_item
            STO I, _que_cap            ; nieuwe head tijdelijk in _que_cap

            LDI I, 2
            LDM reg_item, _que_cap
            STX reg_item, q_base

            ; 3. count = count - 1
            LDM I, _que_count
            DEC I
            STO I, _que_count

            LDI I, 4
            LDM reg_item, _que_count
            STX reg_item, q_base

            ; Zet opgehaalde pointer in reg_item en status-vlag TRUE
            LDM reg_item, _que_item_save
            TSTE I, I
        }
    }
}

; ==========================================================
; BIT-PACKED bit_get and bit_flip
; ==========================================================

MACRO bit_get(r, bit) {
    SHIFTR r, bit
    ANDI r, 1
}

MACRO bit_flip(r, bit) {
    LDI I, 1
    SHIFTL I, bit
    XOR r, I
}



; ==========================================================
; GRID 2D macro's (veilige assembly-vorm)
; ==========================================================
DECLARE grid2d_init {
    PRIVATE _g2d_init 1
    PRIVATE _g2d_save_i 1
    PRIVATE _g2d_save_rx 1
    PRIVATE _g2d_save_ry 1
    PRIVATE _g2d_zero 1
    PRIVATE _g2d_idx 1
}

MACRO grid2d_init(grid_arr, Rx_size, Ry_size) {
    ATOMIC [_g2d_init] {
        STO I, _g2d_save_i
        STO Rx_size, _g2d_save_rx
        STO Ry_size, _g2d_save_ry

        ; Zet 0 klaar in _g2d_zero en start rij-index _g2d_idx op 0
        LDI I, 0
        STO I, _g2d_zero
        STO I, _g2d_idx

    _g2d_init_loop:
        LDM I, _g2d_idx
        TSTE I, Ry_size
        JMPT _g2d_init_done

        ; Schrijf 0 naar grid_arr[idx] met I als index en Rx_size als tijdelijke 0-bron
        LDM Rx_size, _g2d_zero
        STX Rx_size, grid_arr

        ; Herstel Rx_size (breedte) en verhoog index _g2d_idx
        LDM Rx_size, _g2d_save_rx
        LDM I, _g2d_idx
        INC I
        STO I, _g2d_idx
        JMP _g2d_init_loop

    _g2d_init_done:
        LDM Rx_size, _g2d_save_rx
        LDM Ry_size, _g2d_save_ry
        LDM I, _g2d_save_i
    }
}

; ##### grid2d_get
DECLARE grid2d_get {
    PRIVATE _g2d_get 1
    PRIVATE _g2d_get_save_i 1
    PRIVATE _g2d_get_save_rx 1
    PRIVATE _g2d_get_save_ry 1
}

MACRO grid2d_get(grid_arr, Rx, Ry, Rout) {
    ATOMIC [_g2d_get] {
        STO I, _g2d_get_save_i
        STO Rx, _g2d_get_save_rx
        STO Ry, _g2d_get_save_ry

        ; 1. Laad rijwoord op index Ry uit grid_arr in Rout
        LD I, Ry
        LDX Rout, grid_arr

        ; 2. Gebruik Ry als lusteller (0..Rx) en schuif Rout telkens 1 bit naar rechts
        LDI Ry, 0
    _g2d_get_loop:
        TSTE Ry, Rx
        JMPT _g2d_get_mask
        SHIFTR Rout, 1
        INC Ry
        JMP _g2d_get_loop

    _g2d_get_mask:
        ANDI Rout, 1

        ; 3. Herstel originele registerwaarden
        LDM Rx, _g2d_get_save_rx
        LDM Ry, _g2d_get_save_ry
        LDM I, _g2d_get_save_i
    }
}

; ####### grid2d_flip
DECLARE grid2d_flip {
    PRIVATE _g2d_flip 1
    PRIVATE _g2d_flip_save_i 1
    PRIVATE _g2d_flip_save_rx 1
    PRIVATE _g2d_flip_save_ry 1
    PRIVATE _g2d_flip_mask 1
}

MACRO grid2d_flip(grid_arr, Rx, Ry) {
    ATOMIC [_g2d_flip] {
        STO I, _g2d_flip_save_i
        STO Rx, _g2d_flip_save_rx
        STO Ry, _g2d_flip_save_ry

        ; 1. Bouw masker (1 << Rx) in [_g2d_flip_mask] met Ry als teller (0..Rx)
        LDI I, 1
        STO I, _g2d_flip_mask
        LDI Ry, 0
    _g2d_flip_shift_loop:
        TSTE Ry, Rx
        JMPT _g2d_flip_load_row
        LDM I, _g2d_flip_mask
        SHIFTL I, 1
        STO I, _g2d_flip_mask
        INC Ry
        JMP _g2d_flip_shift_loop

    _g2d_flip_load_row:
        ; 2. Laad rijwoord op index Ry uit grid_arr in Rx (originele Rx staat veilig in _g2d_flip_save_rx)
        LDM I, _g2d_flip_save_ry
        LDX Rx, grid_arr

        ; 3. Flip het bit met XOR tegen het masker in Ry
        LDM Ry, _g2d_flip_mask
        XOR Rx, Ry

        ; 4. Schrijf het bijgewerkte rijwoord terug op index Ry
        LDM I, _g2d_flip_save_ry
        STX Rx, grid_arr

        ; 5. Herstel originele registerwaarden
        LDM Rx, _g2d_flip_save_rx
        LDM Ry, _g2d_flip_save_ry
        LDM I, _g2d_flip_save_i
    }
}