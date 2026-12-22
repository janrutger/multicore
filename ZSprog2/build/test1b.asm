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
    LDI I 160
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
    LDI I 1024
    LDI A 0
    STX A 0
    LDI A 125
    STX A 1
    LDI A 1027
    STX A 2
    LDI C, 4
    LD C C
    LOCK 1024
    FAIL 54
    LDI B 1027
    LDI I 1024
    LDX A 2
    TSTE B A
    JMPT 81
    TSTG B A
    JMPT 81
    LD I B
    LDX A 1
    TSTZ A
    JMPT 68
    JMP 76
    LD I B
    LDX A 2
    TSTG C A
    JMPT 76
    LDI A 1
    STX A 1
    LD A B
    JMP 95
    LD I B
    LDX A 2
    ADDI A 3
    ADD B A
    JMP 57
    LD A B
    ADD B C
    ADDI B 3
    LDI I 1152
    TSTG B I
    JMPT 98
    LDI I 1024
    STX B 2
    LD I A
    LDI B 0
    STX B 0
    LDI B 1
    STX B 1
    STX C 2
    UNLOCK 1024
    LD A A
    JMP 100
    UNLOCK 1024
    LDI A 0
    LDI I, 0
    ADD I, X
    STX A, 2 ; p1
    LDI M, 100
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr p1
    LDI I, 3
    ADD I, A
    ADD I, C
    STX M, 0 ; (*p1)[i]
    LDI M, 200
    LDI C, 1
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr p1
    LDI I, 3
    ADD I, A
    ADD I, C
    STX M, 0 ; (*p1)[i]
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr p1
    LDI I, 3
    ADD I, B
    ADD I, C
    LDX A, 0 ; (*p1)[i]
    LDI C, 1
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr p1
    LDI I, 3
    ADD I, B
    ADD I, C
    LDX K, 0 ; (*p1)[i]
    ADD A, K
    LDI I, 0
    ADD I, X
    STX A, 3 ; som
    LDI I, 0
    ADD I, X
    LDX A, 3 ; som
    STO A, 1200 ; POKE
    LDI A, 0
    STO A, 1210 ; POKE
    LDI I, 0
    ADD I, X
    LDX Z, 2 ; PTR:p1
    RCONTEXT Z, 192
    SUCCES 155
    CONTEXT Z, 192
    SUCCES 155
    JMP 150
    LDI A, 999
    STO A, 1213 ; POKE
    ALLSYNC 157
    LDI C, 1
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr p1
    LDI I, 3
    ADD I, B
    ADD I, C
    LDX A, 0 ; (*p1)[i]
    STO A, 1212 ; POKE
    LDI I, 0
    ADD I, X
    LDX B, 2 ; p1
    TSTZ B
    JMPT 181
    LOCK 1024
    FAIL 172
    LOCKP B
    FAIL 174
    LD I B
    LDI A 0
    STX A 1
    UNLOCKP B
    UNLOCK 1024
    LDI I, 0
    ADD I, X
    LDX B, 1 ; cpu0 slot_id
    LOCK 2048
    FAIL 184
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
    FAIL 202
    LDI I 2049
    ADD I C
    LDX A 0
    TSTZ A
    JMPT 214
    INC C
    LDI A 3
    TSTE C A
    JMPT 229
    JMP 204
    LDI I 2049
    ADD I C
    LDI A 1
    STX A 0
    LDI A 2052
    LDI B 0
    TSTE B C
    JMPT 226
    LDI I 160
    ADD A I
    INC B
    JMP 220
    UNLOCK 2048
    LD B C
    JMP 232
    UNLOCK 2048
    LDI A 0
    LDI B 0
    LD X, A
    LDI I, 0
    ADD I, X
    STX B, 1 ; ctx slot_id
    LDI I, 0
    ADD I, X
    STX Z, 2 ; param ptr
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr ptr
    LDI I, 3
    ADD I, B
    ADD I, C
    LDX A, 0 ; (*ptr)[i]
    LDI C, 1
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr ptr
    LDI I, 3
    ADD I, B
    ADD I, C
    LDX K, 0 ; (*ptr)[i]
    ADD A, K
    LDI I, 0
    ADD I, X
    STX A, 3 ; waarde
    LDI I, 0
    ADD I, X
    LDX A, 3 ; waarde
    STO A, 1211 ; POKE
    LDI M, 555
    LDI C, 1
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr ptr
    LDI I, 3
    ADD I, A
    ADD I, C
    STX M, 0 ; (*ptr)[i]
    LDI A, 1
    STO A, 1210 ; POKE
    LDI I, 0
    ADD I, X
    LDX B, 1 ; ctx slot_id
    LOCK 2048
    FAIL 277
    LDI I 2049
    ADD I B
    LDI A 0
    STX A 0
    UNLOCK 2048
    AUTOCLOSE
