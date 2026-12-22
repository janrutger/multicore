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
    LDI I 1028
    LDI A 0
    STX A 0
    LDI A 125
    STX A 1
    LDI A 1031
    STX A 2
    LDI C, 3
    LD C C
    LOCK 1028
    FAIL 54
    LDI B 1031
    LDI I 1028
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
    LDI I 1156
    TSTG B I
    JMPT 98
    LDI I 1028
    STX B 2
    LD I A
    LDI B 0
    STX B 0
    LDI B 1
    STX B 1
    STX C 2
    UNLOCK 1028
    LD A A
    JMP 100
    UNLOCK 1028
    LDI A 0
    LDI I, 3
    ADD I, A
    LDI M, 0
    STX M, 0 ; init WerkPakket.heap_data
    LDI I, 4
    ADD I, A
    LDI M, 0
    STX M, 0 ; init WerkPakket.ruw_data
    LDI I, 5
    ADD I, A
    LDI M, 0
    STX M, 0 ; init WerkPakket.som
    LDI I, 0
    ADD I, X
    STX A, 2 ; pakket
    LDI C, 4
    LD C C
    LOCK 1028
    FAIL 117
    LDI B 1031
    LDI I 1028
    LDX A 2
    TSTE B A
    JMPT 144
    TSTG B A
    JMPT 144
    LD I B
    LDX A 1
    TSTZ A
    JMPT 131
    JMP 139
    LD I B
    LDX A 2
    TSTG C A
    JMPT 139
    LDI A 1
    STX A 1
    LD A B
    JMP 158
    LD I B
    LDX A 2
    ADDI A 3
    ADD B A
    JMP 120
    LD A B
    ADD B C
    ADDI B 3
    LDI I 1156
    TSTG B I
    JMPT 161
    LDI I 1028
    STX B 2
    LD I A
    LDI B 0
    STX B 0
    LDI B 1
    STX B 1
    STX C 2
    UNLOCK 1028
    LD A A
    JMP 163
    UNLOCK 1028
    LDI A 0
    LD M, A
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr pakket
    LDI I, 3
    ADD I, A
    STX M, 0 ; pakket.heap_data
    LDI M, 1024 ; BLOCK addr ruw_blok
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr pakket
    LDI I, 4
    ADD I, A
    STX M, 0 ; pakket.ruw_data
    LDI M, 100
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr pakket
    LDI I, 3
    ADD I, A
    LDX B, 0
    LDI I, 3
    ADD I, B
    ADD I, C
    STX M, 0 ; pakket.heap_data[i]
    LDI M, 200
    LDI C, 1
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr pakket
    LDI I, 3
    ADD I, A
    LDX B, 0
    LDI I, 3
    ADD I, B
    ADD I, C
    STX M, 0 ; pakket.heap_data[i]
    LDI M, 15
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr pakket
    LDI I, 4
    ADD I, A
    LDX B, 0
    LD I, B
    ADD I, C
    STX M, 0 ; pakket.ruw_data[i]
    LDI M, 25
    LDI C, 1
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr pakket
    LDI I, 4
    ADD I, A
    LDX B, 0
    LD I, B
    ADD I, C
    STX M, 0 ; pakket.ruw_data[i]
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr pakket
    LDI I, 3
    ADD I, B
    LDX B, 0
    LDI I, 3
    ADD I, B
    ADD I, C
    LDX M, 0 ; pakket.heap_data[i]
    LDI C, 1
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr pakket
    LDI I, 3
    ADD I, B
    LDX B, 0
    LDI I, 3
    ADD I, B
    ADD I, C
    LDX K, 0 ; pakket.heap_data[i]
    ADD M, K
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr pakket
    LDI I, 4
    ADD I, B
    LDX B, 0
    LD I, B
    ADD I, C
    LDX K, 0 ; pakket.ruw_data[i]
    ADD M, K
    LDI C, 1
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr pakket
    LDI I, 4
    ADD I, B
    LDX B, 0
    LD I, B
    ADD I, C
    LDX K, 0 ; pakket.ruw_data[i]
    ADD M, K
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr pakket
    LDI I, 5
    ADD I, A
    STX M, 0 ; pakket.som
    LDI I, 0
    ADD I, X
    LDX Z, 2 ; PTR:pakket
    RCONTEXT Z, 308
    SUCCES 282
    CONTEXT Z, 308
    SUCCES 282
    JMP 277
    ALLSYNC 282
    LDI I, 0
    ADD I, X
    LDX B, 2 ; pakket
    TSTZ B
    JMPT 297
    LOCK 1028
    FAIL 288
    LOCKP B
    FAIL 290
    LD I B
    LDI A 0
    STX A 1
    UNLOCKP B
    UNLOCK 1028
    LDI I, 0
    ADD I, X
    LDX B, 1 ; cpu0 slot_id
    LOCK 2048
    FAIL 300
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
    FAIL 318
    LDI I 2049
    ADD I C
    LDX A 0
    TSTZ A
    JMPT 330
    INC C
    LDI A 3
    TSTE C A
    JMPT 345
    JMP 320
    LDI I 2049
    ADD I C
    LDI A 1
    STX A 0
    LDI A 2052
    LDI B 0
    TSTE B C
    JMPT 342
    LDI I 160
    ADD A I
    INC B
    JMP 336
    UNLOCK 2048
    LD B C
    JMP 348
    UNLOCK 2048
    LDI A 0
    LDI B 0
    LD X, A
    LDI I, 0
    ADD I, X
    STX B, 1 ; ctx slot_id
    LDI I, 0
    ADD I, X
    STX Z, 2 ; param ctx
    LDI A, 50
    LDI I, 0
    ADD I, X
    STX A, 3 ; init extra
    LDI I, 0
    ADD I, X
    LDX Y, 2 ; ptr ctx
    LOCKP Y
    FAIL 362
    LDI I, 0
    ADD I, X
    LDX M, 3 ; extra
    LDI C, 2
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr ctx
    LDI I, 3
    ADD I, A
    LDX B, 0
    LDI I, 3
    ADD I, B
    ADD I, C
    STX M, 0 ; ctx.heap_data[i]
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr ctx
    LDI I, 5
    ADD I, B
    LDX M, 0 ; ctx.som
    LDI C, 2
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr ctx
    LDI I, 3
    ADD I, B
    LDX B, 0
    LDI I, 3
    ADD I, B
    ADD I, C
    LDX K, 0 ; ctx.heap_data[i]
    ADD M, K
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr ctx
    LDI I, 5
    ADD I, A
    STX M, 0 ; ctx.som
    LDI I, 0
    ADD I, X
    LDX Y, 2 ; ptr ctx
    UNLOCKP Y
    LDI I, 0
    ADD I, X
    LDX B, 1 ; ctx slot_id
    LOCK 2048
    FAIL 409
    LDI I 2049
    ADD I B
    LDI A 0
    STX A 0
    UNLOCK 2048
    AUTOCLOSE
