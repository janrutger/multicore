; --- BOOTSTRAP VECTOR ---
    JMP EVAL_MAIN
; ------------------------

eval_main:
    LDI Z, 0
    STO Z, 2048
    STO Z, 2049
    STO Z, 2050
    STO Z, 2051
    STO Z, 2062
    LDI A, 1
    STO A, 5118
    LDI I, 0
    LDI A, 500
    STX A, 2052
    LDI I, 1
    LDI A, -600
    STX A, 2052
    LDI I, 2
    LDI A, -600
    STX A, 2052
    LDI I, 3
    LDI A, 500
    STX A, 2052
    LDI I, 0
    LDI A, -100
    STX A, 2056
    LDI I, 1
    LDI A, -100
    STX A, 2056
    LDI I, 0
    LDI A, 700
    STX A, 2058
    LDI I, 1
    LDI A, 700
    STX A, 2058
    LDI A, -200
    STO A, 2060
; --- Start hygiënische macro: qcreate (ID: 1) ---
    ; --- START ATOMIC BLOCK (ID: 1) ---
__M1___ATOMIC_ACQUIRE_1:
    LOCK 2063
    SUCCES __M1___ATOMIC_CRIT_1
    JMP __M1___ATOMIC_ACQUIRE_1
__M1___ATOMIC_CRIT_1:
    STO A, 5103
    LDI I, 2
    LDI A, 0
    STX A, 2063
    LDI I, 3
    LDI A, 0
    STX A, 2063
    LDI I, 4
    LDI A, 0
    STX A, 2063
    LDI I, 1
    LDI A, 32
    STX A, 2063
    LDM A, 5103
    UNLOCK 2063
    ; --- END ATOMIC BLOCK ---
; --- Einde macro: qcreate ---
    LDI A, 12345
    STO A, 5119
    LDI A, 1
    RBOOT A, trainer_main

round_loop:
    LDI Z, 0
    STO Z, 5117
    LDI M, 100
    LDI Y, 0

question_loop:
    TSTE Y, M
    JMPT eval_round_done
; --- Start hygiënische macro: rand (ID: 2) ---
    LDM A, 5119
    RND32 A, 21
    STO A, 5119
    SHIFTR A, 30
; --- Einde macro: rand ---
    ANDI A, 1
; --- MATCH STATEMENT START (ID: 5) ---
    TST A, 0
    JMPF __MATCH_5_ARM_1
    LDI C, 0
    LDI B, 0
    JMP __MATCH_END_5
__MATCH_5_ARM_1:
    LDI C, 1
    LDI B, 1000
__MATCH_END_5:
; --- MATCH STATEMENT END ---
    STO B, 5116
; --- Start hygiënische macro: rand (ID: 3) ---
    LDM A, 5119
    RND32 A, 21
    STO A, 5119
    SHIFTR A, 30
; --- Einde macro: rand ---
    ANDI A, 1
; --- MATCH STATEMENT START (ID: 6) ---
    TST A, 0
    JMPF __MATCH_6_ARM_1
    LDI K, 0
    LDI B, 0
    JMP __MATCH_END_6
__MATCH_6_ARM_1:
    LDI K, 1
    LDI B, 1000
__MATCH_END_6:
; --- MATCH STATEMENT END ---
    STO B, 5115
    LD L, C
    XOR L, K
    STO L, 5114
    LD L, Y
    ANDI L, 1
    LDI Z, 0
; --- IF STATEMENT START (ID: 7) ---
    TSTE L, Z
    JMPF __IF_END_7
    LD A, C
    SHIFTL A, 2
    LD B, K
    SHIFTL B, 1
    XOR A, B
    LDM L, 5114
    XOR A, L
; --- Start hygiënische macro: qpush (ID: 4) ---
; --- START ATOMIC BLOCK (ID: 3) ---
__M4___ATOMIC_ACQUIRE_3:
    LOCK 2063
    SUCCES __M4___ATOMIC_CRIT_3
    JMP __M4___ATOMIC_ACQUIRE_3
__M4___ATOMIC_CRIT_3:
    STO A, 5104
    LDI I, 4
    LDX I, 2063
    STO I, 5107
    LDI I, 1
    LDX I, 2063
    STO I, 5106
    LDM I, 5107
    LDM A, 5106
; --- IF STATEMENT START (ID: 1) ---
    TSTE I, A
    JMPF __M4___IF_ELSE_1
    TSTG I, I
    JMP __M4___IF_END_1
__M4___IF_ELSE_1:
    LDI I, 3
    LDX I, 2063
    ADDI I, 5
    STO I, 5105
    LDM A, 5104
    LDM I, 5105
    STX A, 2063
    LDI I, 3
    LDX I, 2063
    INC I
    LDM A, 5106
    MOD I, A
    STO I, 5106
    LDI I, 3
    LDM A, 5106
    STX A, 2063
    LDM I, 5107
    INC I
    STO I, 5107
    LDI I, 4
    LDM A, 5107
    STX A, 2063
    TSTE I, I
__M4___IF_END_1:
; --- IF STATEMENT END ---
    LDM A, 5104
    UNLOCK 2063
; --- END ATOMIC BLOCK ---
; --- Einde macro: qpush ---
__IF_END_7:
; --- IF STATEMENT END ---
; --- START ATOMIC BLOCK (ID: 11) ---
__ATOMIC_ACQUIRE_11:
    LOCK 2061
    SUCCES __ATOMIC_CRIT_11
    JMP __ATOMIC_ACQUIRE_11
__ATOMIC_CRIT_11:
    LDI I, 0
    LDM A, 5116
    LDX B, 2052
; --- Start hygiënische macro: fmul_round (ID: 5) ---
    MUL A, B
    ADDI A, 500
    DIVI A, 1000
; --- Einde macro: fmul_round ---
    LDI I, 2
    LDM C, 5115
    LDX K, 2052
; --- Start hygiënische macro: fmul_round (ID: 6) ---
    MUL C, K
    ADDI C, 500
    DIVI C, 1000
; --- Einde macro: fmul_round ---
    ADD A, C
    LDI I, 0
    LDX L, 2056
    ADD A, L
    LDI Z, 0
; --- MATCH STATEMENT START (ID: 8) ---
    TSTG A, Z
    JMPF __MATCH_8_ARM_1
    STO A, 5113
    JMP __MATCH_END_8
__MATCH_8_ARM_1:
    STO Z, 5113
__MATCH_END_8:
; --- MATCH STATEMENT END ---
    LDI I, 1
    LDM A, 5116
    LDX B, 2052
; --- Start hygiënische macro: fmul_round (ID: 7) ---
    MUL A, B
    ADDI A, 500
    DIVI A, 1000
; --- Einde macro: fmul_round ---
    LDI I, 3
    LDM C, 5115
    LDX K, 2052
; --- Start hygiënische macro: fmul_round (ID: 8) ---
    MUL C, K
    ADDI C, 500
    DIVI C, 1000
; --- Einde macro: fmul_round ---
    ADD A, C
    LDI I, 1
    LDX L, 2056
    ADD A, L
    LDI Z, 0
; --- MATCH STATEMENT START (ID: 9) ---
    TSTG A, Z
    JMPF __MATCH_9_ARM_1
    STO A, 5112
    JMP __MATCH_END_9
__MATCH_9_ARM_1:
    STO Z, 5112
__MATCH_END_9:
; --- MATCH STATEMENT END ---
    LDI I, 0
    LDM A, 5113
    LDX B, 2058
; --- Start hygiënische macro: fmul_round (ID: 9) ---
    MUL A, B
    ADDI A, 500
    DIVI A, 1000
; --- Einde macro: fmul_round ---
    LDI I, 1
    LDM C, 5112
    LDX K, 2058
; --- Start hygiënische macro: fmul_round (ID: 10) ---
    MUL C, K
    ADDI C, 500
    DIVI C, 1000
; --- Einde macro: fmul_round ---
    ADD A, C
    LDM L, 2060
    ADD A, L
    STO A, 5111
    UNLOCK 2061
; --- END ATOMIC BLOCK ---
    LDI B, 500
    LDM A, 5111
; --- MATCH STATEMENT START (ID: 11) ---
    TSTG A, B
    JMPF __MATCH_11_ARM_1
    LDI A, 1
    JMP __MATCH_END_11
__MATCH_11_ARM_1:
    LDI A, 0
__MATCH_END_11:
; --- MATCH STATEMENT END ---
    LDM B, 5114
; --- IF STATEMENT START (ID: 12) ---
    TSTE A, B
    JMPF __IF_END_12
    LDM C, 5117
    INC C
    STO C, 5117
__IF_END_12:
; --- IF STATEMENT END ---
    INC Y
    JMP question_loop

eval_round_done:
    LDM A, 5117
    LDM L, 5118
    LDI Z, 0
    LDI B, 100
; --- IF STATEMENT START (ID: 17) ---
    TSTE A, B
    JMPF __IF_END_17
    LDM K, 2048
; --- IF STATEMENT START (ID: 13) ---
    TSTE K, Z
    JMPF __IF_END_13
    STO L, 2048
__IF_END_13:
; --- IF STATEMENT END ---
    LDM K, 2049
; --- IF STATEMENT START (ID: 14) ---
    TSTE K, Z
    JMPF __IF_END_14
    STO L, 2049
__IF_END_14:
; --- IF STATEMENT END ---
    LDM K, 2050
; --- IF STATEMENT START (ID: 15) ---
    TSTE K, Z
    JMPF __IF_END_15
    STO L, 2050
__IF_END_15:
; --- IF STATEMENT END ---
    LDM K, 2051
; --- IF STATEMENT START (ID: 16) ---
    TSTE K, Z
    JMPF __IF_END_16
    STO L, 2051
__IF_END_16:
; --- IF STATEMENT END ---
    LDI K, 1
    STO K, 2062
    HALT
__IF_END_17:
; --- IF STATEMENT END ---
    LDI B, 74
; --- IF STATEMENT START (ID: 21) ---
    TSTG A, B
    JMPF __IF_END_21
    LDM K, 2048
; --- IF STATEMENT START (ID: 18) ---
    TSTE K, Z
    JMPF __IF_END_18
    STO L, 2048
__IF_END_18:
; --- IF STATEMENT END ---
    LDM K, 2049
; --- IF STATEMENT START (ID: 19) ---
    TSTE K, Z
    JMPF __IF_END_19
    STO L, 2049
__IF_END_19:
; --- IF STATEMENT END ---
    LDM K, 2050
; --- IF STATEMENT START (ID: 20) ---
    TSTE K, Z
    JMPF __IF_END_20
    STO L, 2050
__IF_END_20:
; --- IF STATEMENT END ---
    JMP next_round
__IF_END_21:
; --- IF STATEMENT END ---
    LDI B, 49
; --- IF STATEMENT START (ID: 24) ---
    TSTG A, B
    JMPF __IF_END_24
    LDM K, 2048
; --- IF STATEMENT START (ID: 22) ---
    TSTE K, Z
    JMPF __IF_END_22
    STO L, 2048
__IF_END_22:
; --- IF STATEMENT END ---
    LDM K, 2049
; --- IF STATEMENT START (ID: 23) ---
    TSTE K, Z
    JMPF __IF_END_23
    STO L, 2049
__IF_END_23:
; --- IF STATEMENT END ---
    JMP next_round
__IF_END_24:
; --- IF STATEMENT END ---
    LDI B, 24
; --- IF STATEMENT START (ID: 26) ---
    TSTG A, B
    JMPF __IF_END_26
    LDM K, 2048
; --- IF STATEMENT START (ID: 25) ---
    TSTE K, Z
    JMPF __IF_END_25
    STO L, 2048
__IF_END_25:
; --- IF STATEMENT END ---
__IF_END_26:
; --- IF STATEMENT END ---

next_round:
    INC L
    STO L, 5118
    JMP round_loop

trainer_main:

trainer_loop:
    LDI Z, 0
    LDM A, 2062
; --- IF STATEMENT START (ID: 27) ---
    TSTG A, Z
    JMPF __IF_END_27
    HALT
__IF_END_27:
; --- IF STATEMENT END ---
; --- Start hygiënische macro: qpop (ID: 11) ---
    ; --- START ATOMIC BLOCK (ID: 5) ---
__M11___ATOMIC_ACQUIRE_5:
    LOCK 2063
    SUCCES __M11___ATOMIC_CRIT_5
    JMP __M11___ATOMIC_ACQUIRE_5
__M11___ATOMIC_CRIT_5:
    STO A, 5104
    LDI I, 4
    LDX I, 2063
    STO I, 5107
    ; --- IF STATEMENT START (ID: 3) ---
    TSTZ I
    JMPF __M11___IF_ELSE_3
    TSTG I, I
    LDM A, 5104
    JMP __M11___IF_END_3
__M11___IF_ELSE_3:
    LDI I, 2
    LDX I, 2063
    ADDI I, 5
    LDX A, 2063
    STO A, 5104
    LDI I, 1
    LDX I, 2063
    STO I, 5106
    LDI I, 2
    LDX I, 2063
    INC I
    LDM A, 5106
    MOD I, A
    STO I, 5106
    LDI I, 2
    LDM A, 5106
    STX A, 2063
    LDM I, 5107
    DEC I
    STO I, 5107
    LDI I, 4
    LDM A, 5107
    STX A, 2063
    LDM A, 5104
    TSTE I, I
__M11___IF_END_3:
    ; --- IF STATEMENT END ---
    UNLOCK 2063
    ; --- END ATOMIC BLOCK ---
; --- Einde macro: qpop ---
    JMPF trainer_loop
    LDI Z, 0
    LD L, A
    ANDI L, 1
    STO L, 5114
    LD B, A
    SHIFTR B, 1
    ANDI B, 1
; --- MATCH STATEMENT START (ID: 28) ---
    TST B, 0
    JMPF __MATCH_28_ARM_1
    LDI B, 0
    JMP __MATCH_END_28
__MATCH_28_ARM_1:
    LDI B, 1000
__MATCH_END_28:
; --- MATCH STATEMENT END ---
    STO B, 5115
    SHIFTR A, 2
    ANDI A, 1
; --- MATCH STATEMENT START (ID: 29) ---
    TST A, 0
    JMPF __MATCH_29_ARM_1
    LDI A, 0
    JMP __MATCH_END_29
__MATCH_29_ARM_1:
    LDI A, 1000
__MATCH_END_29:
; --- MATCH STATEMENT END ---
    STO A, 5116
; --- START ATOMIC BLOCK (ID: 35) ---
__ATOMIC_ACQUIRE_35:
    LOCK 2061
    SUCCES __ATOMIC_CRIT_35
    JMP __ATOMIC_ACQUIRE_35
__ATOMIC_CRIT_35:
    LDI I, 0
    LDM A, 5116
    LDX B, 2052
; --- Start hygiënische macro: fmul_round (ID: 12) ---
    MUL A, B
    ADDI A, 500
    DIVI A, 1000
; --- Einde macro: fmul_round ---
    LDI I, 2
    LDM C, 5115
    LDX K, 2052
; --- Start hygiënische macro: fmul_round (ID: 13) ---
    MUL C, K
    ADDI C, 500
    DIVI C, 1000
; --- Einde macro: fmul_round ---
    ADD A, C
    LDI I, 0
    LDX L, 2056
    ADD A, L
    LDI Z, 0
; --- MATCH STATEMENT START (ID: 30) ---
    TSTG A, Z
    JMPF __MATCH_30_ARM_1
    STO A, 5113
    JMP __MATCH_END_30
__MATCH_30_ARM_1:
    STO Z, 5113
__MATCH_END_30:
; --- MATCH STATEMENT END ---
    LDI I, 1
    LDM A, 5116
    LDX B, 2052
; --- Start hygiënische macro: fmul_round (ID: 14) ---
    MUL A, B
    ADDI A, 500
    DIVI A, 1000
; --- Einde macro: fmul_round ---
    LDI I, 3
    LDM C, 5115
    LDX K, 2052
; --- Start hygiënische macro: fmul_round (ID: 15) ---
    MUL C, K
    ADDI C, 500
    DIVI C, 1000
; --- Einde macro: fmul_round ---
    ADD A, C
    LDI I, 1
    LDX L, 2056
    ADD A, L
    LDI Z, 0
; --- MATCH STATEMENT START (ID: 31) ---
    TSTG A, Z
    JMPF __MATCH_31_ARM_1
    STO A, 5112
    JMP __MATCH_END_31
__MATCH_31_ARM_1:
    STO Z, 5112
__MATCH_END_31:
; --- MATCH STATEMENT END ---
    LDI I, 0
    LDM A, 5113
    LDX B, 2058
; --- Start hygiënische macro: fmul_round (ID: 16) ---
    MUL A, B
    ADDI A, 500
    DIVI A, 1000
; --- Einde macro: fmul_round ---
    LDI I, 1
    LDM C, 5112
    LDX K, 2058
; --- Start hygiënische macro: fmul_round (ID: 17) ---
    MUL C, K
    ADDI C, 500
    DIVI C, 1000
; --- Einde macro: fmul_round ---
    ADD A, C
    LDM L, 2060
    ADD A, L
    STO A, 5111
    LDM B, 5114
    MULI B, 1000
    SUB B, A
    STO B, 5110
    LD C, B
    SHIFTR C, 4
    ADD L, C
    STO L, 2060
    LDI I, 0
    LDM A, 5113
    LDM B, 5110
; --- Start hygiënische macro: fmul_round (ID: 18) ---
    MUL A, B
    ADDI A, 500
    DIVI A, 1000
; --- Einde macro: fmul_round ---
    SHIFTR A, 4
    LDI I, 0
    LDX K, 2058
    ADD K, A
    LDI I, 0
    STX K, 2058
    LDI I, 1
    LDM A, 5112
    LDM B, 5110
; --- Start hygiënische macro: fmul_round (ID: 19) ---
    MUL A, B
    ADDI A, 500
    DIVI A, 1000
; --- Einde macro: fmul_round ---
    SHIFTR A, 4
    LDI I, 1
    LDX K, 2058
    ADD K, A
    LDI I, 1
    STX K, 2058
    LDI Z, 0
    LDM A, 5113
; --- MATCH STATEMENT START (ID: 32) ---
    TSTG A, Z
    JMPF __MATCH_32_ARM_1
    LDI I, 0
    LDX B, 2058
    LDM C, 5110
; --- Start hygiënische macro: fmul_round (ID: 20) ---
    MUL C, B
    ADDI C, 500
    DIVI C, 1000
; --- Einde macro: fmul_round ---
    STO C, 5109
    JMP __MATCH_END_32
__MATCH_32_ARM_1:
    STO Z, 5109
__MATCH_END_32:
; --- MATCH STATEMENT END ---
    LDI Z, 0
    LDM A, 5112
; --- MATCH STATEMENT START (ID: 33) ---
    TSTG A, Z
    JMPF __MATCH_33_ARM_1
    LDI I, 1
    LDX B, 2058
    LDM C, 5110
; --- Start hygiënische macro: fmul_round (ID: 21) ---
    MUL C, B
    ADDI C, 500
    DIVI C, 1000
; --- Einde macro: fmul_round ---
    STO C, 5108
    JMP __MATCH_END_33
__MATCH_33_ARM_1:
    STO Z, 5108
__MATCH_END_33:
; --- MATCH STATEMENT END ---
    LDI I, 0
    LDX K, 2056
    LDM A, 5109
    SHIFTR A, 4
    ADD K, A
    LDI I, 0
    STX K, 2056
    LDI I, 1
    LDX K, 2056
    LDM A, 5108
    SHIFTR A, 4
    ADD K, A
    LDI I, 1
    STX K, 2056
    LDI I, 0
    LDM A, 5116
    LDM B, 5109
; --- Start hygiënische macro: fmul_round (ID: 22) ---
    MUL A, B
    ADDI A, 500
    DIVI A, 1000
; --- Einde macro: fmul_round ---
    SHIFTR A, 4
    LDI I, 0
    LDX K, 2052
    ADD K, A
    LDI I, 0
    STX K, 2052
    LDI I, 1
    LDM A, 5116
    LDM B, 5108
; --- Start hygiënische macro: fmul_round (ID: 23) ---
    MUL A, B
    ADDI A, 500
    DIVI A, 1000
; --- Einde macro: fmul_round ---
    SHIFTR A, 4
    LDI I, 1
    LDX K, 2052
    ADD K, A
    LDI I, 1
    STX K, 2052
    LDI I, 2
    LDM A, 5115
    LDM B, 5109
; --- Start hygiënische macro: fmul_round (ID: 24) ---
    MUL A, B
    ADDI A, 500
    DIVI A, 1000
; --- Einde macro: fmul_round ---
    SHIFTR A, 4
    LDI I, 2
    LDX K, 2052
    ADD K, A
    LDI I, 2
    STX K, 2052
    LDI I, 3
    LDM A, 5115
    LDM B, 5108
; --- Start hygiënische macro: fmul_round (ID: 25) ---
    MUL A, B
    ADDI A, 500
    DIVI A, 1000
; --- Einde macro: fmul_round ---
    SHIFTR A, 4
    LDI I, 3
    LDX K, 2052
    ADD K, A
    LDI I, 3
    STX K, 2052
    UNLOCK 2061
; --- END ATOMIC BLOCK ---
    JMP trainer_loop