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
    STX A, 2 ; acct
    LDI M, 1000
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr acct
    LDI I, 3
    ADD I, A
    ADD I, C
    STX M, 0 ; (*acct)[i]
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr acct
    LDI I, 3
    ADD I, B
    ADD I, C
    LDX A, 0 ; (*acct)[i]
    STO A, 1220 ; POKE
    LDI I, 0
    ADD I, X
    LDX Z, 2 ; PTR:acct
    RCONTEXT Z, 174
    SUCCES 129
    CONTEXT Z, 174
    SUCCES 129
    JMP 124
    LDI I, 0
    ADD I, X
    LDX Z, 2 ; PTR:acct
    RCONTEXT Z, 286
    SUCCES 137
    CONTEXT Z, 286
    SUCCES 137
    JMP 132
    LDI A, 1
    STO A, 1223 ; POKE
    ALLSYNC 139
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr acct
    LDI I, 3
    ADD I, B
    ADD I, C
    LDX A, 0 ; (*acct)[i]
    STO A, 1224 ; POKE
    LDI I, 0
    ADD I, X
    LDX B, 2 ; acct
    TSTZ B
    JMPT 163
    LOCK 1024
    FAIL 154
    LOCKP B
    FAIL 156
    LD I B
    LDI A 0
    STX A 1
    UNLOCKP B
    UNLOCK 1024
    LDI I, 0
    ADD I, X
    LDX B, 1 ; cpu0 slot_id
    LOCK 2048
    FAIL 166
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
    FAIL 184
    LDI I 2049
    ADD I C
    LDX A 0
    TSTZ A
    JMPT 196
    INC C
    LDI A 3
    TSTE C A
    JMPT 211
    JMP 186
    LDI I 2049
    ADD I C
    LDI A 1
    STX A 0
    LDI A 2052
    LDI B 0
    TSTE B C
    JMPT 208
    LDI I 160
    ADD A I
    INC B
    JMP 202
    UNLOCK 2048
    LD B C
    JMP 214
    UNLOCK 2048
    LDI A 0
    LDI B 0
    LD X, A
    LDI I, 0
    ADD I, X
    STX B, 1 ; ctx slot_id
    LDI I, 0
    ADD I, X
    STX Z, 2 ; param acct
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 3 ; init teller
    LDI B, 20
    LDI I, 0
    ADD I, X
    STX B, 4 ; rep_times init
    LDI I, 0
    ADD I, X
    LDX B, 4 ; rep_times cur
    TSTZ B
    JMPT 271
    LOCK 2047
    FAIL 234
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr acct
    LDI I, 3
    ADD I, B
    ADD I, C
    LDX M, 0 ; (*acct)[i]
    LDI K, 10
    ADD M, K
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr acct
    LDI I, 3
    ADD I, A
    ADD I, C
    STX M, 0 ; (*acct)[i]
    UNLOCK 2047
    LDI I, 0
    ADD I, X
    LDX A, 3 ; teller
    LDI K, 1
    ADD A, K
    LDI I, 0
    ADD I, X
    STX A, 3 ; teller
    LDI I, 0
    ADD I, X
    LDX B, 4 ; rep_times dec
    DEC B
    LDI I, 0
    ADD I, X
    STX B, 4 ; rep_times next
    JMP 229
    LDI I, 0
    ADD I, X
    LDX A, 3 ; teller
    STO A, 1221 ; POKE
    LDI I, 0
    ADD I, X
    LDX B, 1 ; ctx slot_id
    LOCK 2048
    FAIL 278
    LDI I 2049
    ADD I B
    LDI A 0
    STX A 0
    UNLOCK 2048
    AUTOCLOSE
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
    FAIL 296
    LDI I 2049
    ADD I C
    LDX A 0
    TSTZ A
    JMPT 308
    INC C
    LDI A 3
    TSTE C A
    JMPT 323
    JMP 298
    LDI I 2049
    ADD I C
    LDI A 1
    STX A 0
    LDI A 2052
    LDI B 0
    TSTE B C
    JMPT 320
    LDI I 160
    ADD A I
    INC B
    JMP 314
    UNLOCK 2048
    LD B C
    JMP 326
    UNLOCK 2048
    LDI A 0
    LDI B 0
    LD X, A
    LDI I, 0
    ADD I, X
    STX B, 1 ; ctx slot_id
    LDI I, 0
    ADD I, X
    STX Z, 2 ; param acct
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 3 ; init teller
    LDI B, 20
    LDI I, 0
    ADD I, X
    STX B, 4 ; rep_times init
    LDI I, 0
    ADD I, X
    LDX B, 4 ; rep_times cur
    TSTZ B
    JMPT 383
    LOCK 2047
    FAIL 346
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr acct
    LDI I, 3
    ADD I, B
    ADD I, C
    LDX M, 0 ; (*acct)[i]
    LDI K, 5
    SUB M, K
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr acct
    LDI I, 3
    ADD I, A
    ADD I, C
    STX M, 0 ; (*acct)[i]
    UNLOCK 2047
    LDI I, 0
    ADD I, X
    LDX A, 3 ; teller
    LDI K, 1
    ADD A, K
    LDI I, 0
    ADD I, X
    STX A, 3 ; teller
    LDI I, 0
    ADD I, X
    LDX B, 4 ; rep_times dec
    DEC B
    LDI I, 0
    ADD I, X
    STX B, 4 ; rep_times next
    JMP 341
    LDI I, 0
    ADD I, X
    LDX A, 3 ; teller
    STO A, 1222 ; POKE
    LDI I, 0
    ADD I, X
    LDX B, 1 ; ctx slot_id
    LOCK 2048
    FAIL 390
    LDI I 2049
    ADD I B
    LDI A 0
    STX A 0
    UNLOCK 2048
    AUTOCLOSE
