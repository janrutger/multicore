    LDI I, 0
    LDI A, 0
    LDI B, 0
    LDI C, 0
    LDI K, 0
    LDI L, 0
    LDI M, 0
    LDI X, 0
    LDI Y, 0
    LDI Z, 0
    LDI C 0
    LOCK 2048
    FAIL 11
    LDI I 2049
    ADD I C
    LDX A 0
    TSTZ A
    JMPT 23
    INC C
    LDI A 3
    TSTE C A
    JMPT 38
    JMP 13
    LDI I 2049
    ADD I C
    LDI A 1
    STX A 0
    LDI A 2052
    LDI B 0
    TSTE B C
    JMPT 35
    LDI I 128
    ADD A I
    INC B
    JMP 29
    UNLOCK 2048
    LD B C
    JMP 41
    UNLOCK 2048
    LDI A 0
    LDI B 0
    LD X, A
    LDI I, 0
    ADD I, X
    STX B, 1 ; cpu0 slot_id
    LDI A, 50
    LDI I, 0
    ADD I, X
    STX A, 2 ; init drempel
    LDI M, 10
    LDI I, 0
    STX M, 1024 ; reeks[i]
    LDI M, 20
    LDI I, 1
    STX M, 1024 ; reeks[i]
    LDI M, 30
    LDI I, 2
    STX M, 1024 ; reeks[i]
    LDI I, 0
    ADD I, X
    LDX Z, 2 ; VAL:drempel
    RCONTEXT Z, 90
    SUCCES 66
    CONTEXT Z, 90
    SUCCES 66
    JMP 61
    ALLSYNC 66
    LDI I, 0
    ADD I, X
    LDX A, 3 ; uitkomst
    LDI I, 0
    ADD I, X
    LDX B, 2 ; drempel
    TSTG A, B
    JMPF 79
    LDI I, 0
    ADD I, X
    LDX A, 3 ; uitkomst
    STO A, 1024 ; POKE
    LDI I, 0
    ADD I, X
    LDX B, 1 ; cpu0 slot_id
    LOCK 2048
    FAIL 82
    LDI I 2049
    ADD I B
    LDI A 0
    STX A 0
    UNLOCK 2048
    HALT
    LDI I, 0
    LDI A, 0
    LDI B, 0
    LDI C, 0
    LDI K, 0
    LDI L, 0
    LDI M, 0
    LDI X, 0
    LDI Y, 0
    LDI C 0
    LOCK 2048
    FAIL 100
    LDI I 2049
    ADD I C
    LDX A 0
    TSTZ A
    JMPT 112
    INC C
    LDI A 3
    TSTE C A
    JMPT 127
    JMP 102
    LDI I 2049
    ADD I C
    LDI A 1
    STX A 0
    LDI A 2052
    LDI B 0
    TSTE B C
    JMPT 124
    LDI I 128
    ADD A I
    INC B
    JMP 118
    UNLOCK 2048
    LD B C
    JMP 130
    UNLOCK 2048
    LDI A 0
    LDI B 0
    LD X, A
    LDI I, 0
    ADD I, X
    STX B, 1 ; ctx slot_id
    LDI I, 0
    ADD I, X
    STX Z, 2 ; param v
    LDI A, 5
    LDI I, 0
    ADD I, X
    STX A, 3 ; init bias
    LDI I, 0
    ADD I, X
    LDX A, 2 ; v
    LDI B, 100
    TSTG B, A
    JMPF 157
    LDI I, 0
    ADD I, X
    LDX A, 2 ; v
    LDI I, 0
    ADD I, X
    LDX K, 3 ; bias
    ADD A, K
    LDI I, 0
    ADD I, X
    STX A, 2 ; v
    LDI I, 0
    ADD I, X
    LDX B, 1 ; ctx slot_id
    LOCK 2048
    FAIL 160
    LDI I 2049
    ADD I B
    LDI A 0
    STX A 0
    UNLOCK 2048
    AUTOCLOSE
