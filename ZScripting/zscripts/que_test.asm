; --- BOOTSTRAP VECTOR ---
    JMP MAIN
; ------------------------

main:
    LDI A, 0
    LDI B, 0
    STO A, 1024
    STO A, 1162
    STO A, 1163
    STO A, 1025
; --- Start hygiënische macro: heap_init (ID: 1) ---
    LDI I, 0
    STO I, 2554
    STO I, 2553
    STO I, 2552
    LDI I, 1034
    LDI A, 0
    STX A, 0
    LDI A, 128
    SUBI A, 3
    STX A, 1
    LDI A, 1034
    ADDI A, 3
    STX A, 2
; --- Einde macro: heap_init ---
; --- Start hygiënische macro: qcreate (ID: 2) ---
    ; --- START ATOMIC BLOCK (ID: 1) ---
__M2___ATOMIC_ACQUIRE_1:
    LOCK 1025
    SUCCES __M2___ATOMIC_CRIT_1
    JMP __M2___ATOMIC_ACQUIRE_1
__M2___ATOMIC_CRIT_1:
    STO A, 2555
    LDI I, 2
    LDI A, 0
    STX A, 1025
    LDI I, 3
    LDI A, 0
    STX A, 1025
    LDI I, 4
    LDI A, 0
    STX A, 1025
    LDI I, 1
    LDI A, 4
    STX A, 1025
    LDM A, 2555
    UNLOCK 1025
    ; --- END ATOMIC BLOCK ---
; --- Einde macro: qcreate ---
; --- Start hygiënische macro: qpop (ID: 3) ---
    ; --- START ATOMIC BLOCK (ID: 5) ---
__M3___ATOMIC_ACQUIRE_5:
    LOCK 1025
    SUCCES __M3___ATOMIC_CRIT_5
    JMP __M3___ATOMIC_ACQUIRE_5
__M3___ATOMIC_CRIT_5:
    STO B, 2556
    LDI I, 4
    LDX I, 1025
    STO I, 2559
    ; --- IF STATEMENT START (ID: 3) ---
    TSTZ I
    JMPF __M3___IF_ELSE_3
    TSTG I, I
    LDM B, 2556
    JMP __M3___IF_END_3
__M3___IF_ELSE_3:
    LDI I, 2
    LDX I, 1025
    ADDI I, 5
    LDX B, 1025
    STO B, 2556
    LDI I, 1
    LDX I, 1025
    STO I, 2558
    LDI I, 2
    LDX I, 1025
    INC I
    LDM B, 2558
    MOD I, B
    STO I, 2558
    LDI I, 2
    LDM B, 2558
    STX B, 1025
    LDM I, 2559
    DEC I
    STO I, 2559
    LDI I, 4
    LDM B, 2559
    STX B, 1025
    LDM B, 2556
    TSTE I, I
__M3___IF_END_3:
    ; --- IF STATEMENT END ---
    UNLOCK 1025
    ; --- END ATOMIC BLOCK ---
; --- Einde macro: qpop ---
    JMPT fail_test
    LDI C, 0
    LDI L, 10
    LDI C, 4
; --- REPEAT LOOP START ---
__REP_START_5:
    LDI B, 1
; --- Start hygiënische macro: malloc (ID: 4) ---
__M4__hp_lock:
    LOCK 1034
    FAIL __M4__hp_lock
    STO B, 2554
    LDI I, 1034
    ADDI I, 3
    STO I, 2553
    LDI I, 1034
    LDX B, 2
    STO B, 2551
__M4__hp_scan_loop:
    LDM I, 2553
    LDM B, 2551
    TSTE I, B
    JMPT __M4__hp_try_bump
    TSTG I, B
    JMPT __M4__hp_try_bump
    LDX B, 1
    TSTZ B
    JMPT __M4__hp_check_size
    JMP __M4__hp_next_slot
__M4__hp_check_size:
    LDM I, 2553
    LDX B, 2
    LDM I, 2554
    TSTG I, B
    JMPT __M4__hp_next_slot
    LDM B, 2553
    STO B, 2552
    LDM I, 2553
    LDI B, 1
    STX B, 1
    JMP __M4__hp_unlock_ok
__M4__hp_next_slot:
    LDM I, 2553
    LDX B, 2
    ADDI B, 3
    ADD B, I
    STO B, 2553
    JMP __M4__hp_scan_loop
__M4__hp_try_bump:
    LDM B, 2551
    STO B, 2552
    LDM I, 2554
    ADDI I, 3
    ADD B, I
    LDI I, 1034
    LDX I, 1
    ADDI I, 1034
    ADDI I, 3
    TSTG B, I
    JMPT __M4__hp_fail
    LDI I, 1034
    STX B, 2
    LDM I, 2552
    LDI B, 0
    STX B, 0
    LDI B, 1
    STX B, 1
    LDM B, 2554
    STX B, 2
__M4__hp_unlock_ok:
    UNLOCK 1034
    LDM B, 2552
    JMP __M4__hp_done
__M4__hp_fail:
    LDI B, 0
    STO B, 2552
    UNLOCK 1034
__M4__hp_done:
; --- Einde macro: malloc ---
; --- Start hygiënische macro: heap_write (ID: 5) ---
__M5__hw_lock:
    LOCKP B
    FAIL __M5__hw_lock
    LD I, B
    ADDI I, 3
    ADDI I, 0
    STX L, 0
__M5__hw_unlock:
    UNLOCKP B
    FAIL __M5__hw_unlock
; --- Einde macro: heap_write ---
; --- Start hygiënische macro: qpush (ID: 6) ---
; --- START ATOMIC BLOCK (ID: 3) ---
__M6___ATOMIC_ACQUIRE_3:
    LOCK 1025
    SUCCES __M6___ATOMIC_CRIT_3
    JMP __M6___ATOMIC_ACQUIRE_3
__M6___ATOMIC_CRIT_3:
    STO B, 2556
    LDI I, 4
    LDX I, 1025
    STO I, 2559
    LDI I, 1
    LDX I, 1025
    STO I, 2558
    LDM I, 2559
    LDM B, 2558
; --- IF STATEMENT START (ID: 1) ---
    TSTE I, B
    JMPF __M6___IF_ELSE_1
    TSTG I, I
    JMP __M6___IF_END_1
__M6___IF_ELSE_1:
    LDI I, 3
    LDX I, 1025
    ADDI I, 5
    STO I, 2557
    LDM B, 2556
    LDM I, 2557
    STX B, 1025
    LDI I, 3
    LDX I, 1025
    INC I
    LDM B, 2558
    MOD I, B
    STO I, 2558
    LDI I, 3
    LDM B, 2558
    STX B, 1025
    LDM I, 2559
    INC I
    STO I, 2559
    LDI I, 4
    LDM B, 2559
    STX B, 1025
    TSTE I, I
__M6___IF_END_1:
; --- IF STATEMENT END ---
    LDM B, 2556
    UNLOCK 1025
; --- END ATOMIC BLOCK ---
; --- Einde macro: qpush ---
    JMPF fail_test
    ADDI L, 10
    DEC C
    TSTZ C
    JMPF __REP_START_5
; --- REPEAT LOOP END ---
    LDI B, 1
; --- Start hygiënische macro: malloc (ID: 7) ---
__M7__hp_lock:
    LOCK 1034
    FAIL __M7__hp_lock
    STO B, 2554
    LDI I, 1034
    ADDI I, 3
    STO I, 2553
    LDI I, 1034
    LDX B, 2
    STO B, 2551
__M7__hp_scan_loop:
    LDM I, 2553
    LDM B, 2551
    TSTE I, B
    JMPT __M7__hp_try_bump
    TSTG I, B
    JMPT __M7__hp_try_bump
    LDX B, 1
    TSTZ B
    JMPT __M7__hp_check_size
    JMP __M7__hp_next_slot
__M7__hp_check_size:
    LDM I, 2553
    LDX B, 2
    LDM I, 2554
    TSTG I, B
    JMPT __M7__hp_next_slot
    LDM B, 2553
    STO B, 2552
    LDM I, 2553
    LDI B, 1
    STX B, 1
    JMP __M7__hp_unlock_ok
__M7__hp_next_slot:
    LDM I, 2553
    LDX B, 2
    ADDI B, 3
    ADD B, I
    STO B, 2553
    JMP __M7__hp_scan_loop
__M7__hp_try_bump:
    LDM B, 2551
    STO B, 2552
    LDM I, 2554
    ADDI I, 3
    ADD B, I
    LDI I, 1034
    LDX I, 1
    ADDI I, 1034
    ADDI I, 3
    TSTG B, I
    JMPT __M7__hp_fail
    LDI I, 1034
    STX B, 2
    LDM I, 2552
    LDI B, 0
    STX B, 0
    LDI B, 1
    STX B, 1
    LDM B, 2554
    STX B, 2
__M7__hp_unlock_ok:
    UNLOCK 1034
    LDM B, 2552
    JMP __M7__hp_done
__M7__hp_fail:
    LDI B, 0
    STO B, 2552
    UNLOCK 1034
__M7__hp_done:
; --- Einde macro: malloc ---
    LDI X, 99
; --- Start hygiënische macro: heap_write (ID: 8) ---
__M8__hw_lock:
    LOCKP B
    FAIL __M8__hw_lock
    LD I, B
    ADDI I, 3
    ADDI I, 0
    STX X, 0
__M8__hw_unlock:
    UNLOCKP B
    FAIL __M8__hw_unlock
; --- Einde macro: heap_write ---
; --- Start hygiënische macro: qpush (ID: 9) ---
    ; --- START ATOMIC BLOCK (ID: 3) ---
__M9___ATOMIC_ACQUIRE_3:
    LOCK 1025
    SUCCES __M9___ATOMIC_CRIT_3
    JMP __M9___ATOMIC_ACQUIRE_3
__M9___ATOMIC_CRIT_3:
    STO B, 2556
    LDI I, 4
    LDX I, 1025
    STO I, 2559
    LDI I, 1
    LDX I, 1025
    STO I, 2558
    LDM I, 2559
    LDM B, 2558
    ; --- IF STATEMENT START (ID: 1) ---
    TSTE I, B
    JMPF __M9___IF_ELSE_1
    TSTG I, I
    JMP __M9___IF_END_1
__M9___IF_ELSE_1:
    LDI I, 3
    LDX I, 1025
    ADDI I, 5
    STO I, 2557
    LDM B, 2556
    LDM I, 2557
    STX B, 1025
    LDI I, 3
    LDX I, 1025
    INC I
    LDM B, 2558
    MOD I, B
    STO I, 2558
    LDI I, 3
    LDM B, 2558
    STX B, 1025
    LDM I, 2559
    INC I
    STO I, 2559
    LDI I, 4
    LDM B, 2559
    STX B, 1025
    TSTE I, I
__M9___IF_END_1:
    ; --- IF STATEMENT END ---
    LDM B, 2556
    UNLOCK 1025
    ; --- END ATOMIC BLOCK ---
; --- Einde macro: qpush ---
    JMPT fail_test
; --- Start hygiënische macro: free (ID: 10) ---
__M10__fr_base:
    LOCK 1034
    FAIL __M10__fr_base
__M10__fr_lock:
    LOCKP B
    FAIL __M10__fr_lock
    STO B, 2551
    LDI B, 0
    LDM I, 2551
    STX B, 1
    LDM B, 2551
__M10__fr_unlock:
    UNLOCKP B
    FAIL __M10__fr_unlock
    UNLOCK 1034
; --- Einde macro: free ---
    LDI C, 0
    LDI C, 2
; --- REPEAT LOOP START ---
__REP_START_6:
; --- Start hygiënische macro: qpop (ID: 11) ---
; --- START ATOMIC BLOCK (ID: 5) ---
__M11___ATOMIC_ACQUIRE_5:
    LOCK 1025
    SUCCES __M11___ATOMIC_CRIT_5
    JMP __M11___ATOMIC_ACQUIRE_5
__M11___ATOMIC_CRIT_5:
    STO B, 2556
    LDI I, 4
    LDX I, 1025
    STO I, 2559
; --- IF STATEMENT START (ID: 3) ---
    TSTZ I
    JMPF __M11___IF_ELSE_3
    TSTG I, I
    LDM B, 2556
    JMP __M11___IF_END_3
__M11___IF_ELSE_3:
    LDI I, 2
    LDX I, 1025
    ADDI I, 5
    LDX B, 1025
    STO B, 2556
    LDI I, 1
    LDX I, 1025
    STO I, 2558
    LDI I, 2
    LDX I, 1025
    INC I
    LDM B, 2558
    MOD I, B
    STO I, 2558
    LDI I, 2
    LDM B, 2558
    STX B, 1025
    LDM I, 2559
    DEC I
    STO I, 2559
    LDI I, 4
    LDM B, 2559
    STX B, 1025
    LDM B, 2556
    TSTE I, I
__M11___IF_END_3:
; --- IF STATEMENT END ---
    UNLOCK 1025
; --- END ATOMIC BLOCK ---
; --- Einde macro: qpop ---
    JMPF fail_test
; --- Start hygiënische macro: heap_read (ID: 12) ---
__M12__hr_lock:
    LOCKP B
    FAIL __M12__hr_lock
    LD I, B
    ADDI I, 3
    ADDI I, 0
    LDX X, 0
__M12__hr_unlock:
    UNLOCKP B
    FAIL __M12__hr_unlock
; --- Einde macro: heap_read ---
; --- Start hygiënische macro: free (ID: 13) ---
__M13__fr_base:
    LOCK 1034
    FAIL __M13__fr_base
__M13__fr_lock:
    LOCKP B
    FAIL __M13__fr_lock
    STO B, 2551
    LDI B, 0
    LDM I, 2551
    STX B, 1
    LDM B, 2551
__M13__fr_unlock:
    UNLOCKP B
    FAIL __M13__fr_unlock
    UNLOCK 1034
; --- Einde macro: free ---
    LDM A, 1024
    ADD A, X
    STO A, 1024
    LDM A, 1162
    INC A
    STO A, 1162
    DEC C
    TSTZ C
    JMPF __REP_START_6
; --- REPEAT LOOP END ---
    LDI C, 0
    LDI L, 50
    LDI C, 3
; --- REPEAT LOOP START ---
__REP_START_7:
    LDI B, 1
; --- Start hygiënische macro: malloc (ID: 14) ---
__M14__hp_lock:
    LOCK 1034
    FAIL __M14__hp_lock
    STO B, 2554
    LDI I, 1034
    ADDI I, 3
    STO I, 2553
    LDI I, 1034
    LDX B, 2
    STO B, 2551
__M14__hp_scan_loop:
    LDM I, 2553
    LDM B, 2551
    TSTE I, B
    JMPT __M14__hp_try_bump
    TSTG I, B
    JMPT __M14__hp_try_bump
    LDX B, 1
    TSTZ B
    JMPT __M14__hp_check_size
    JMP __M14__hp_next_slot
__M14__hp_check_size:
    LDM I, 2553
    LDX B, 2
    LDM I, 2554
    TSTG I, B
    JMPT __M14__hp_next_slot
    LDM B, 2553
    STO B, 2552
    LDM I, 2553
    LDI B, 1
    STX B, 1
    JMP __M14__hp_unlock_ok
__M14__hp_next_slot:
    LDM I, 2553
    LDX B, 2
    ADDI B, 3
    ADD B, I
    STO B, 2553
    JMP __M14__hp_scan_loop
__M14__hp_try_bump:
    LDM B, 2551
    STO B, 2552
    LDM I, 2554
    ADDI I, 3
    ADD B, I
    LDI I, 1034
    LDX I, 1
    ADDI I, 1034
    ADDI I, 3
    TSTG B, I
    JMPT __M14__hp_fail
    LDI I, 1034
    STX B, 2
    LDM I, 2552
    LDI B, 0
    STX B, 0
    LDI B, 1
    STX B, 1
    LDM B, 2554
    STX B, 2
__M14__hp_unlock_ok:
    UNLOCK 1034
    LDM B, 2552
    JMP __M14__hp_done
__M14__hp_fail:
    LDI B, 0
    STO B, 2552
    UNLOCK 1034
__M14__hp_done:
; --- Einde macro: malloc ---
; --- Start hygiënische macro: heap_write (ID: 15) ---
__M15__hw_lock:
    LOCKP B
    FAIL __M15__hw_lock
    LD I, B
    ADDI I, 3
    ADDI I, 0
    STX L, 0
__M15__hw_unlock:
    UNLOCKP B
    FAIL __M15__hw_unlock
; --- Einde macro: heap_write ---
; --- Start hygiënische macro: qpush (ID: 16) ---
; --- START ATOMIC BLOCK (ID: 3) ---
__M16___ATOMIC_ACQUIRE_3:
    LOCK 1025
    SUCCES __M16___ATOMIC_CRIT_3
    JMP __M16___ATOMIC_ACQUIRE_3
__M16___ATOMIC_CRIT_3:
    STO B, 2556
    LDI I, 4
    LDX I, 1025
    STO I, 2559
    LDI I, 1
    LDX I, 1025
    STO I, 2558
    LDM I, 2559
    LDM B, 2558
; --- IF STATEMENT START (ID: 1) ---
    TSTE I, B
    JMPF __M16___IF_ELSE_1
    TSTG I, I
    JMP __M16___IF_END_1
__M16___IF_ELSE_1:
    LDI I, 3
    LDX I, 1025
    ADDI I, 5
    STO I, 2557
    LDM B, 2556
    LDM I, 2557
    STX B, 1025
    LDI I, 3
    LDX I, 1025
    INC I
    LDM B, 2558
    MOD I, B
    STO I, 2558
    LDI I, 3
    LDM B, 2558
    STX B, 1025
    LDM I, 2559
    INC I
    STO I, 2559
    LDI I, 4
    LDM B, 2559
    STX B, 1025
    TSTE I, I
__M16___IF_END_1:
; --- IF STATEMENT END ---
    LDM B, 2556
    UNLOCK 1025
; --- END ATOMIC BLOCK ---
; --- Einde macro: qpush ---
    JMPF fail_test
    ADDI L, 10
    DEC C
    TSTZ C
    JMPF __REP_START_7
; --- REPEAT LOOP END ---
    LDI C, 0
    LDI C, 5
; --- REPEAT LOOP START ---
__REP_START_8:
; --- Start hygiënische macro: qpop (ID: 17) ---
; --- START ATOMIC BLOCK (ID: 5) ---
__M17___ATOMIC_ACQUIRE_5:
    LOCK 1025
    SUCCES __M17___ATOMIC_CRIT_5
    JMP __M17___ATOMIC_ACQUIRE_5
__M17___ATOMIC_CRIT_5:
    STO B, 2556
    LDI I, 4
    LDX I, 1025
    STO I, 2559
; --- IF STATEMENT START (ID: 3) ---
    TSTZ I
    JMPF __M17___IF_ELSE_3
    TSTG I, I
    LDM B, 2556
    JMP __M17___IF_END_3
__M17___IF_ELSE_3:
    LDI I, 2
    LDX I, 1025
    ADDI I, 5
    LDX B, 1025
    STO B, 2556
    LDI I, 1
    LDX I, 1025
    STO I, 2558
    LDI I, 2
    LDX I, 1025
    INC I
    LDM B, 2558
    MOD I, B
    STO I, 2558
    LDI I, 2
    LDM B, 2558
    STX B, 1025
    LDM I, 2559
    DEC I
    STO I, 2559
    LDI I, 4
    LDM B, 2559
    STX B, 1025
    LDM B, 2556
    TSTE I, I
__M17___IF_END_3:
; --- IF STATEMENT END ---
    UNLOCK 1025
; --- END ATOMIC BLOCK ---
; --- Einde macro: qpop ---
    JMPF fail_test
; --- Start hygiënische macro: heap_read (ID: 18) ---
__M18__hr_lock:
    LOCKP B
    FAIL __M18__hr_lock
    LD I, B
    ADDI I, 3
    ADDI I, 0
    LDX X, 0
__M18__hr_unlock:
    UNLOCKP B
    FAIL __M18__hr_unlock
; --- Einde macro: heap_read ---
; --- Start hygiënische macro: free (ID: 19) ---
__M19__fr_base:
    LOCK 1034
    FAIL __M19__fr_base
__M19__fr_lock:
    LOCKP B
    FAIL __M19__fr_lock
    STO B, 2551
    LDI B, 0
    LDM I, 2551
    STX B, 1
    LDM B, 2551
__M19__fr_unlock:
    UNLOCKP B
    FAIL __M19__fr_unlock
    UNLOCK 1034
; --- Einde macro: free ---
    LDM A, 1024
    ADD A, X
    STO A, 1024
    LDM A, 1162
    INC A
    STO A, 1162
    DEC C
    TSTZ C
    JMPF __REP_START_8
; --- REPEAT LOOP END ---
; --- Start hygiënische macro: qpop (ID: 20) ---
    ; --- START ATOMIC BLOCK (ID: 5) ---
__M20___ATOMIC_ACQUIRE_5:
    LOCK 1025
    SUCCES __M20___ATOMIC_CRIT_5
    JMP __M20___ATOMIC_ACQUIRE_5
__M20___ATOMIC_CRIT_5:
    STO B, 2556
    LDI I, 4
    LDX I, 1025
    STO I, 2559
    ; --- IF STATEMENT START (ID: 3) ---
    TSTZ I
    JMPF __M20___IF_ELSE_3
    TSTG I, I
    LDM B, 2556
    JMP __M20___IF_END_3
__M20___IF_ELSE_3:
    LDI I, 2
    LDX I, 1025
    ADDI I, 5
    LDX B, 1025
    STO B, 2556
    LDI I, 1
    LDX I, 1025
    STO I, 2558
    LDI I, 2
    LDX I, 1025
    INC I
    LDM B, 2558
    MOD I, B
    STO I, 2558
    LDI I, 2
    LDM B, 2558
    STX B, 1025
    LDM I, 2559
    DEC I
    STO I, 2559
    LDI I, 4
    LDM B, 2559
    STX B, 1025
    LDM B, 2556
    TSTE I, I
__M20___IF_END_3:
    ; --- IF STATEMENT END ---
    UNLOCK 1025
    ; --- END ATOMIC BLOCK ---
; --- Einde macro: qpop ---
    JMPT fail_test
    LDI A, 1
    STO A, 1163
    HALT

fail_test:
    LDI A, -1
    STO A, 1163
    HALT