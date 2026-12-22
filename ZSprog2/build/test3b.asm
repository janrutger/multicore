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
    LDI Z, 1024 ; BLOCK:reeks
    RCONTEXT Z, 88
    SUCCES 64
    CONTEXT Z, 88
    SUCCES 64
    JMP 59
    ALLSYNC 64
    LDI I, 0
    ADD I, X
    LDX A, 3 ; uitkomst
    LDI I, 0
    ADD I, X
    LDX B, 2 ; drempel
    TSTG A, B
    JMPF 77
    LDI I, 0
    ADD I, X
    LDX A, 3 ; uitkomst
    STO A, 1024 ; POKE
    LDI I, 0
    ADD I, X
    LDX B, 1 ; cpu0 slot_id
    LOCK 2048
    FAIL 80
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
    FAIL 98
    LDI I 2049
    ADD I C
    LDX A 0
    TSTZ A
    JMPT 110
    INC C
    LDI A 3
    TSTE C A
    JMPT 125
    JMP 100
    LDI I 2049
    ADD I C
    LDI A 1
    STX A 0
    LDI A 2052
    LDI B 0
    TSTE B C
    JMPT 122
    LDI I 128
    ADD A I
    INC B
    JMP 116
    UNLOCK 2048
    LD B C
    JMP 128
    UNLOCK 2048
    LDI A 0
    LDI B 0
    LD X, A
    LDI I, 0
    ADD I, X
    STX B, 1 ; ctx slot_id
    LDI I, 0
    ADD I, X
    STX Z, 2 ; param buf
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 3 ; init i
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 4 ; init totaal
    LOCK 2047
    FAIL 143
    LDI B, 3
    LDI I, 0
    ADD I, X
    STX B, 5 ; rep_times init
    LDI I, 0
    ADD I, X
    LDX B, 5 ; rep_times cur
    TSTZ B
    JMPT 181
    LDI I, 0
    ADD I, X
    LDX A, 4 ; totaal
    LDI I, 0
    ADD I, X
    LDX I, 3 ; i
    LDX K, 1024 ; buf[i]
    ADD A, K
    LDI I, 0
    ADD I, X
    STX A, 4 ; totaal
    LDI I, 0
    ADD I, X
    LDX A, 3 ; i
    LDI K, 1
    ADD A, K
    LDI I, 0
    ADD I, X
    STX A, 3 ; i
    LDI I, 0
    ADD I, X
    LDX B, 5 ; rep_times dec
    DEC B
    LDI I, 0
    ADD I, X
    STX B, 5 ; rep_times next
    JMP 149
    UNLOCK 2047
    LDI I, 0
    ADD I, X
    LDX B, 1 ; ctx slot_id
    LOCK 2048
    FAIL 185
    LDI I 2049
    ADD I B
    LDI A 0
    STX A 0
    UNLOCK 2048
    AUTOCLOSE
