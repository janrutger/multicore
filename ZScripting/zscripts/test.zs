; ==============================================================================
;   ISOLATIE-TEST: Macro-parameter als doel van '->' (assign_target)
; ==============================================================================

MAP {
    MEMORY {
        PROGRAM 1024
        SHARED  1024
        PRIVATE 512
    }
    START main

    SHARED out_val 1

    ; Test-macro: zet 0 in parameter-register 'target_reg'
    MACRO clear_reg(target_reg) {
        LDI target_reg 0
        ; 0 -> target_reg
    }
}

PROGRAM {
main:
    42 -> A
    clear_reg(A)
    A -> [out_val]
    HALT
}