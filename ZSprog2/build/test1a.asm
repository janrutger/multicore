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
    LDI C, 2
    LD C C
    LOCK 1024
    FAIL 105
    LDI B 1027
    LDI I 1024
    LDX A 2
    TSTE B A
    JMPT 132
    TSTG B A
    JMPT 132
    LD I B
    LDX A 1
    TSTZ A
    JMPT 119
    JMP 127
    LD I B
    LDX A 2
    TSTG C A
    JMPT 127
    LDI A 1
    STX A 1
    LD A B
    JMP 146
    LD I B
    LDX A 2
    ADDI A 3
    ADD B A
    JMP 108
    LD A B
    ADD B C
    ADDI B 3
    LDI I 1152
    TSTG B I
    JMPT 149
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
    JMP 151
    UNLOCK 1024
    LDI A 0
    LDI I, 0
    ADD I, X
    STX A, 3 ; p2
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
    LDI M, 15
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX A, 3 ; ptr p2
    LDI I, 3
    ADD I, A
    ADD I, C
    STX M, 0 ; (*p2)[i]
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr p1
    LDI I, 3
    ADD I, B
    ADD I, C
    LDX A, 0 ; (*p1)[i]
    STO A, 1201 ; POKE
    LDI C, 1
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr p1
    LDI I, 3
    ADD I, B
    ADD I, C
    LDX A, 0 ; (*p1)[i]
    STO A, 1202 ; POKE
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX B, 3 ; ptr p2
    LDI I, 3
    ADD I, B
    ADD I, C
    LDX A, 0 ; (*p2)[i]
    STO A, 1203 ; POKE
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
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX B, 3 ; ptr p2
    LDI I, 3
    ADD I, B
    ADD I, C
    LDX K, 0 ; (*p2)[i]
    ADD A, K
    LDI I, 0
    ADD I, X
    STX A, 5 ; som
    LDI I, 0
    ADD I, X
    LDX A, 5 ; som
    STO A, 1200 ; POKE
    LDI I, 0
    ADD I, X
    LDX B, 2 ; p1
    TSTZ B
    JMPT 255
    LOCK 1024
    FAIL 246
    LOCKP B
    FAIL 248
    LD I B
    LDI A 0
    STX A 1
    UNLOCKP B
    UNLOCK 1024
    LDI C, 4
    LD C C
    LOCK 1024
    FAIL 257
    LDI B 1027
    LDI I 1024
    LDX A 2
    TSTE B A
    JMPT 284
    TSTG B A
    JMPT 284
    LD I B
    LDX A 1
    TSTZ A
    JMPT 271
    JMP 279
    LD I B
    LDX A 2
    TSTG C A
    JMPT 279
    LDI A 1
    STX A 1
    LD A B
    JMP 298
    LD I B
    LDX A 2
    ADDI A 3
    ADD B A
    JMP 260
    LD A B
    ADD B C
    ADDI B 3
    LDI I 1152
    TSTG B I
    JMPT 301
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
    JMP 303
    UNLOCK 1024
    LDI A 0
    LDI I, 0
    ADD I, X
    STX A, 4 ; p3
    LDI M, 77
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX A, 4 ; ptr p3
    LDI I, 3
    ADD I, A
    ADD I, C
    STX M, 0 ; (*p3)[i]
    LDI I, 0
    ADD I, X
    LDX B, 3 ; p2
    TSTZ B
    JMPT 329
    LOCK 1024
    FAIL 320
    LOCKP B
    FAIL 322
    LD I B
    LDI A 0
    STX A 1
    UNLOCKP B
    UNLOCK 1024
    LDI I, 0
    ADD I, X
    LDX B, 4 ; p3
    TSTZ B
    JMPT 343
    LOCK 1024
    FAIL 334
    LOCKP B
    FAIL 336
    LD I B
    LDI A 0
    STX A 1
    UNLOCKP B
    UNLOCK 1024
    LDI I, 0
    ADD I, X
    LDX B, 1 ; cpu0 slot_id
    LOCK 2048
    FAIL 346
    LDI I 2049
    ADD I B
    LDI A 0
    STX A 0
    UNLOCK 2048
    HALT
