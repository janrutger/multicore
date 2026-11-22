; ==============================================================================
;   STERN-Z32 PLATFORM: ISOLATIE-TEST VOOR TSTE/TSTG + LDM + SPRONGEN
; ==============================================================================

MAP {
    MEMORY {
        PROGRAM 1024
        SHARED  1024
        PRIVATE 512
    }
    START main

    SHARED status_code 1
    SHARED dummy_mem 1
    PRIVATE scratch_val 1
}

PROGRAM {
main:
    0 -> A
    0 -> B
    0 -> I
    A -> [status_code]
    42 -> A
    A -> [dummy_mem]
    77 -> A
    A -> [scratch_val]

    ; --- Test 1: TSTE I, I (TRUE) -> LDM -> JMPF (mag NIET springen) ---
    1 -> I
    TSTE I, I
    LDM B, scratch_val
    JMPF err_tste_true_jmpf

    ; --- Test 2: TSTG I, I (FALSE) -> LDM -> JMPF (MOET springen) ---
    TSTG I, I
    LDM B, dummy_mem
    JMPF ok_test2
    JMP err_tstg_false_jmpf

ok_test2:
    ; --- Test 3: TSTE I, I (TRUE) -> LDM -> JMPT (MOET springen) ---
    TSTE I, I
    LDM B, scratch_val
    JMPT ok_test3
    JMP err_tste_true_jmpt

ok_test3:
    1 -> A
    A -> [status_code]
    HALT

err_tste_true_jmpf:
    10 -> A
    A -> [status_code]
    HALT

err_tstg_false_jmpf:
    20 -> A
    A -> [status_code]
    HALT

err_tste_true_jmpt:
    30 -> A
    A -> [status_code]
    HALT
}