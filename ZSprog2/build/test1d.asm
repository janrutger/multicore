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
    RCONTEXT Z, 189
    SUCCES 129
    CONTEXT Z, 189
    SUCCES 129
    JMP 124
    LDI A, 1
    STO A, 1223 ; POKE
    ALLSYNC 131
    LDI A, 1
    STO A, 1231 ; POKE
    LDI I, 0
    ADD I, X
    LDX Z, 2 ; PTR:acct
    RCONTEXT Z, 324
    SUCCES 142
    CONTEXT Z, 324
    SUCCES 142
    JMP 137
    LDI I, 0
    ADD I, X
    LDX Z, 2 ; PTR:acct
    RCONTEXT Z, 442
    SUCCES 150
    CONTEXT Z, 442
    SUCCES 150
    JMP 145
    LDI A, 1
    STO A, 1225 ; POKE
    ALLSYNC 152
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
    JMPT 176
    LOCK 1024
    FAIL 167
    LOCKP B
    FAIL 169
    LD I B
    LDI A 0
    STX A 1
    UNLOCKP B
    UNLOCK 1024
    LDI A, 1
    STO A, 1232 ; POKE
    LDI I, 0
    ADD I, X
    LDX B, 1 ; cpu0 slot_id
    LOCK 2048
    FAIL 181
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
    FAIL 199
    LDI I 2049
    ADD I C
    LDX A 0
    TSTZ A
    JMPT 211
    INC C
    LDI A 3
    TSTE C A
    JMPT 226
    JMP 201
    LDI I 2049
    ADD I C
    LDI A 1
    STX A 0
    LDI A 2052
    LDI B 0
    TSTE B C
    JMPT 223
    LDI I 160
    ADD A I
    INC B
    JMP 217
    UNLOCK 2048
    LD B C
    JMP 229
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
    STX A, 3 ; init bonus
    LDI C, 4
    LD C C
    LOCK 1024
    FAIL 242
    LDI B 1027
    LDI I 1024
    LDX A 2
    TSTE B A
    JMPT 269
    TSTG B A
    JMPT 269
    LD I B
    LDX A 1
    TSTZ A
    JMPT 256
    JMP 264
    LD I B
    LDX A 2
    TSTG C A
    JMPT 264
    LDI A 1
    STX A 1
    LD A B
    JMP 283
    LD I B
    LDX A 2
    ADDI A 3
    ADD B A
    JMP 245
    LD A B
    ADD B C
    ADDI B 3
    LDI I 1152
    TSTG B I
    JMPT 286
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
    JMP 288
    UNLOCK 1024
    LDI A 0
    LDI I, 0
    ADD I, X
    STX A, 3 ; bonus
    LDI M, 777
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX A, 3 ; ptr bonus
    LDI I, 3
    ADD I, A
    ADD I, C
    STX M, 0 ; (*bonus)[i]
    LDI I, 0
    ADD I, X
    LDX A, 3 ; bonus
    STO A, 1230 ; POKE
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX B, 3 ; ptr bonus
    LDI I, 3
    ADD I, B
    ADD I, C
    LDX A, 0 ; (*bonus)[i]
    STO A, 1226 ; POKE
    LDI I, 0
    ADD I, X
    LDX B, 1 ; ctx slot_id
    LOCK 2048
    FAIL 316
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
    FAIL 334
    LDI I 2049
    ADD I C
    LDX A 0
    TSTZ A
    JMPT 346
    INC C
    LDI A 3
    TSTE C A
    JMPT 361
    JMP 336
    LDI I 2049
    ADD I C
    LDI A 1
    STX A 0
    LDI A 2052
    LDI B 0
    TSTE B C
    JMPT 358
    LDI I 160
    ADD A I
    INC B
    JMP 352
    UNLOCK 2048
    LD B C
    JMP 364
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
    JMPT 427
    LDI I, 0
    ADD I, X
    LDX Y, 2 ; ptr acct
    LOCKP Y
    FAIL 387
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
    LDI I, 0
    ADD I, X
    LDX Y, 2 ; ptr acct
    UNLOCKP Y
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
    JMP 379
    LDI I, 0
    ADD I, X
    LDX A, 3 ; teller
    STO A, 1221 ; POKE
    LDI I, 0
    ADD I, X
    LDX B, 1 ; ctx slot_id
    LOCK 2048
    FAIL 434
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
    FAIL 452
    LDI I 2049
    ADD I C
    LDX A 0
    TSTZ A
    JMPT 464
    INC C
    LDI A 3
    TSTE C A
    JMPT 479
    JMP 454
    LDI I 2049
    ADD I C
    LDI A 1
    STX A 0
    LDI A 2052
    LDI B 0
    TSTE B C
    JMPT 476
    LDI I 160
    ADD A I
    INC B
    JMP 470
    UNLOCK 2048
    LD B C
    JMP 482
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
    JMPT 545
    LDI I, 0
    ADD I, X
    LDX Y, 2 ; ptr acct
    LOCKP Y
    FAIL 505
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
    LDI I, 0
    ADD I, X
    LDX Y, 2 ; ptr acct
    UNLOCKP Y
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
    JMP 497
    LDI I, 0
    ADD I, X
    LDX A, 3 ; teller
    STO A, 1222 ; POKE
    LDI I, 0
    ADD I, X
    LDX B, 1 ; ctx slot_id
    LOCK 2048
    FAIL 552
    LDI I 2049
    ADD I B
    LDI A 0
    STX A 0
    UNLOCK 2048
    AUTOCLOSE
