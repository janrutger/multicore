; --- BOOTSTRAP VECTOR ---
    JMP MAIN
; ------------------------

main:
    LDI A, 0
    LDI B, 0
    LDI I, 0
    STO A, 1024
    LDI A, 42
    STO A, 1025
    LDI A, 77
    STO A, 2559
    LDI I, 1
    TSTE I, I
    LDM B, 2559
    JMPF err_tste_true_jmpf
    TSTG I, I
    LDM B, 1025
    JMPF ok_test2
    JMP err_tstg_false_jmpf

ok_test2:
    TSTE I, I
    LDM B, 2559
    JMPT ok_test3
    JMP err_tste_true_jmpt

ok_test3:
    LDI A, 1
    STO A, 1024
    HALT

err_tste_true_jmpf:
    LDI A, 10
    STO A, 1024
    HALT

err_tstg_false_jmpf:
    LDI A, 20
    STO A, 1024
    HALT

err_tste_true_jmpt:
    LDI A, 30
    STO A, 1024
    HALT