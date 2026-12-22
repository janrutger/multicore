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
    LOCK 3072
    FAIL 11
    LDI I 3073
    ADD I C
    LDX A 0
    TSTZ A
    JMPT 23
    INC C
    LDI A 3
    TSTE C A
    JMPT 38
    JMP 13
    LDI I 3073
    ADD I C
    LDI A 1
    STX A 0
    LDI A 3076
    LDI B 0
    TSTE B C
    JMPT 35
    LDI I 160
    ADD A I
    INC B
    JMP 29
    UNLOCK 3072
    LD B C
    JMP 41
    UNLOCK 3072
    LDI A 0
    LDI B 0
    LD X, A
    LDI I, 0
    ADD I, X
    STX B, 1 ; cpu0 slot_id
    LDI A, 50
    LDI I, 0
    ADD I, X
    STX A, 5 ; init drempel
    LDI A, 1
    LDI I, 0
    ADD I, X
    STX A, 6 ; init ok_vlag
    LDI I 2060
    LDI A 0
    STX A 0
    LDI A 189
    STX A 1
    LDI A 2063
    STX A 2
    LDI C, 3
    LD C C
    LOCK 2060
    FAIL 62
    LDI B 2063
    LDI I 2060
    LDX A 2
    TSTE B A
    JMPT 89
    TSTG B A
    JMPT 89
    LD I B
    LDX A 1
    TSTZ A
    JMPT 76
    JMP 84
    LD I B
    LDX A 2
    TSTG C A
    JMPT 84
    LDI A 1
    STX A 1
    LD A B
    JMP 103
    LD I B
    LDX A 2
    ADDI A 3
    ADD B A
    JMP 65
    LD A B
    ADD B C
    ADDI B 3
    LDI I 2252
    TSTG B I
    JMPT 106
    LDI I 2060
    STX B 2
    LD I A
    LDI B 0
    STX B 0
    LDI B 1
    STX B 1
    STX C 2
    UNLOCK 2060
    LD A A
    JMP 108
    UNLOCK 2060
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
    LOCK 2060
    FAIL 125
    LDI B 2063
    LDI I 2060
    LDX A 2
    TSTE B A
    JMPT 152
    TSTG B A
    JMPT 152
    LD I B
    LDX A 1
    TSTZ A
    JMPT 139
    JMP 147
    LD I B
    LDX A 2
    TSTG C A
    JMPT 147
    LDI A 1
    STX A 1
    LD A B
    JMP 166
    LD I B
    LDX A 2
    ADDI A 3
    ADD B A
    JMP 128
    LD A B
    ADD B C
    ADDI B 3
    LDI I 2252
    TSTG B I
    JMPT 169
    LDI I 2060
    STX B 2
    LD I A
    LDI B 0
    STX B 0
    LDI B 1
    STX B 1
    STX C 2
    UNLOCK 2060
    LD A A
    JMP 171
    UNLOCK 2060
    LDI A 0
    LD M, A
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr pakket
    LDI I, 3
    ADD I, A
    STX M, 0 ; pakket.heap_data
    LDI M, 2048 ; BLOCK addr ruw_blok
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
    LDX B, 2 ; ptr pakket
    LDI I, 5
    ADD I, B
    LDX A, 0 ; pakket.som
    STO A, 2200 ; POKE
    LDI I, 0
    ADD I, X
    LDX Z, 2 ; PTR:pakket
    RCONTEXT Z, 716
    SUCCES 297
    CONTEXT Z, 716
    SUCCES 297
    JMP 292
    ALLSYNC 297
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr pakket
    LDI I, 5
    ADD I, B
    LDX A, 0 ; pakket.som
    LDI B, 391
    TSTG A, B
    JMPF 320
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr pakket
    LDI I, 5
    ADD I, B
    LDX A, 0 ; pakket.som
    LDI B, 389
    TSTG B, A
    JMPF 320
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 6 ; ok_vlag
    LDI I, 0
    ADD I, X
    LDX B, 2 ; pakket
    TSTZ B
    JMPT 334
    LOCK 2060
    FAIL 325
    LOCKP B
    FAIL 327
    LD I B
    LDI A 0
    STX A 1
    UNLOCKP B
    UNLOCK 2060
    LDI M, 10
    LDI I, 0
    STX M, 2052 ; reeks[i]
    LDI M, 20
    LDI I, 1
    STX M, 2052 ; reeks[i]
    LDI M, 30
    LDI I, 2
    STX M, 2052 ; reeks[i]
    LDI Z, 2052 ; BLOCK:reeks
    RCONTEXT Z, 825
    SUCCES 349
    CONTEXT Z, 825
    SUCCES 349
    JMP 344
    LDI I, 0
    ADD I, X
    LDX Z, 5 ; VAL:drempel
    RCONTEXT Z, 934
    SUCCES 357
    CONTEXT Z, 934
    SUCCES 357
    JMP 352
    ALLSYNC 357
    LDI C, 4
    LD C C
    LOCK 2060
    FAIL 360
    LDI B 2063
    LDI I 2060
    LDX A 2
    TSTE B A
    JMPT 387
    TSTG B A
    JMPT 387
    LD I B
    LDX A 1
    TSTZ A
    JMPT 374
    JMP 382
    LD I B
    LDX A 2
    TSTG C A
    JMPT 382
    LDI A 1
    STX A 1
    LD A B
    JMP 401
    LD I B
    LDX A 2
    ADDI A 3
    ADD B A
    JMP 363
    LD A B
    ADD B C
    ADDI B 3
    LDI I 2252
    TSTG B I
    JMPT 404
    LDI I 2060
    STX B 2
    LD I A
    LDI B 0
    STX B 0
    LDI B 1
    STX B 1
    STX C 2
    UNLOCK 2060
    LD A A
    JMP 406
    UNLOCK 2060
    LDI A 0
    LDI I, 0
    ADD I, X
    STX A, 3 ; acct
    LDI M, 1000
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX A, 3 ; ptr acct
    LDI I, 3
    ADD I, A
    ADD I, C
    STX M, 0 ; (*acct)[i]
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX B, 3 ; ptr acct
    LDI I, 3
    ADD I, B
    ADD I, C
    LDX A, 0 ; (*acct)[i]
    STO A, 2201 ; POKE
    LDI I, 0
    ADD I, X
    LDX Z, 3 ; PTR:acct
    RCONTEXT Z, 1016
    SUCCES 435
    CONTEXT Z, 1016
    SUCCES 435
    JMP 430
    LDI I, 0
    ADD I, X
    LDX Z, 3 ; PTR:acct
    RCONTEXT Z, 1134
    SUCCES 443
    CONTEXT Z, 1134
    SUCCES 443
    JMP 438
    ALLSYNC 443
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX B, 3 ; ptr acct
    LDI I, 3
    ADD I, B
    ADD I, C
    LDX A, 0 ; (*acct)[i]
    STO A, 2202 ; POKE
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX B, 3 ; ptr acct
    LDI I, 3
    ADD I, B
    ADD I, C
    LDX A, 0 ; (*acct)[i]
    LDI B, 1101
    TSTG A, B
    JMPF 468
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 6 ; ok_vlag
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX B, 3 ; ptr acct
    LDI I, 3
    ADD I, B
    ADD I, C
    LDX A, 0 ; (*acct)[i]
    LDI B, 1099
    TSTG B, A
    JMPF 483
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 6 ; ok_vlag
    LDI I, 0
    ADD I, X
    LDX B, 3 ; acct
    TSTZ B
    JMPT 497
    LOCK 2060
    FAIL 488
    LOCKP B
    FAIL 490
    LD I B
    LDI A 0
    STX A 1
    UNLOCKP B
    UNLOCK 2060
    LDI I, 0
    ADD I, X
    LDX A, 3 ; acct
    STO A, 2220 ; POKE
    LDI C, 2
    LD C C
    LOCK 2060
    FAIL 503
    LDI B 2063
    LDI I 2060
    LDX A 2
    TSTE B A
    JMPT 530
    TSTG B A
    JMPT 530
    LD I B
    LDX A 1
    TSTZ A
    JMPT 517
    JMP 525
    LD I B
    LDX A 2
    TSTG C A
    JMPT 525
    LDI A 1
    STX A 1
    LD A B
    JMP 544
    LD I B
    LDX A 2
    ADDI A 3
    ADD B A
    JMP 506
    LD A B
    ADD B C
    ADDI B 3
    LDI I 2252
    TSTG B I
    JMPT 547
    LDI I 2060
    STX B 2
    LD I A
    LDI B 0
    STX B 0
    LDI B 1
    STX B 1
    STX C 2
    UNLOCK 2060
    LD A A
    JMP 549
    UNLOCK 2060
    LDI A 0
    LDI I, 0
    ADD I, X
    STX A, 4 ; p_hergebruik
    LDI I, 0
    ADD I, X
    LDX A, 4 ; p_hergebruik
    STO A, 2221 ; POKE
    LDI M, 77
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX A, 4 ; ptr p_hergebruik
    LDI I, 3
    ADD I, A
    ADD I, C
    STX M, 0 ; (*p_hergebruik)[i]
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX B, 4 ; ptr p_hergebruik
    LDI I, 3
    ADD I, B
    ADD I, C
    LDX A, 0 ; (*p_hergebruik)[i]
    STO A, 2203 ; POKE
    LDI I, 0
    ADD I, X
    LDX B, 4 ; p_hergebruik
    TSTZ B
    JMPT 588
    LOCK 2060
    FAIL 579
    LOCKP B
    FAIL 581
    LD I B
    LDI A 0
    STX A 1
    UNLOCKP B
    UNLOCK 2060
    LDI C, 4
    LD C C
    LOCK 2060
    FAIL 590
    LDI B 2063
    LDI I 2060
    LDX A 2
    TSTE B A
    JMPT 617
    TSTG B A
    JMPT 617
    LD I B
    LDX A 1
    TSTZ A
    JMPT 604
    JMP 612
    LD I B
    LDX A 2
    TSTG C A
    JMPT 612
    LDI A 1
    STX A 1
    LD A B
    JMP 631
    LD I B
    LDX A 2
    ADDI A 3
    ADD B A
    JMP 593
    LD A B
    ADD B C
    ADDI B 3
    LDI I 2252
    TSTG B I
    JMPT 634
    LDI I 2060
    STX B 2
    LD I A
    LDI B 0
    STX B 0
    LDI B 1
    STX B 1
    STX C 2
    UNLOCK 2060
    LD A A
    JMP 636
    UNLOCK 2060
    LDI A 0
    LDI I, 0
    ADD I, X
    STX A, 4 ; p_hergebruik
    LDI M, 88
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX A, 4 ; ptr p_hergebruik
    LDI I, 3
    ADD I, A
    ADD I, C
    STX M, 0 ; (*p_hergebruik)[i]
    LDI C, 0
    LDI I, 0
    ADD I, X
    LDX B, 4 ; ptr p_hergebruik
    LDI I, 3
    ADD I, B
    ADD I, C
    LDX A, 0 ; (*p_hergebruik)[i]
    STO A, 2204 ; POKE
    LDI I, 0
    ADD I, X
    LDX B, 4 ; p_hergebruik
    TSTZ B
    JMPT 671
    LOCK 2060
    FAIL 662
    LOCKP B
    FAIL 664
    LD I B
    LDI A 0
    STX A 1
    UNLOCKP B
    UNLOCK 2060
    LDI I, 0
    ADD I, X
    LDX A, 6 ; ok_vlag
    LDI B, 1
    TSTE A, B
    JMPF 693
    LDI A, 79
    LDI B, 1
    OUT B, 0
    OUT A, 1
    OUT B, 5
    IOSYNC
    LDI B, 10
    LDI C, 20
    LDI A, 3
    LDI K, 2
    OUT K, 0
    OUT A, 1
    OUT B, 2
    OUT C, 3
    OUT K, 5
    IOSYNC
    LDI I, 0
    ADD I, X
    LDX A, 6 ; ok_vlag
    LDI B, 0
    TSTE A, B
    JMPF 705
    LDI A, 69
    LDI B, 1
    OUT B, 0
    OUT A, 1
    OUT B, 5
    IOSYNC
    LDI I, 0
    ADD I, X
    LDX B, 1 ; cpu0 slot_id
    LOCK 3072
    FAIL 708
    LDI I 3073
    ADD I B
    LDI A 0
    STX A 0
    UNLOCK 3072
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
    LOCK 3072
    FAIL 726
    LDI I 3073
    ADD I C
    LDX A 0
    TSTZ A
    JMPT 738
    INC C
    LDI A 3
    TSTE C A
    JMPT 753
    JMP 728
    LDI I 3073
    ADD I C
    LDI A 1
    STX A 0
    LDI A 3076
    LDI B 0
    TSTE B C
    JMPT 750
    LDI I 160
    ADD A I
    INC B
    JMP 744
    UNLOCK 3072
    LD B C
    JMP 756
    UNLOCK 3072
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
    FAIL 770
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
    LOCK 3072
    FAIL 817
    LDI I 3073
    ADD I B
    LDI A 0
    STX A 0
    UNLOCK 3072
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
    LOCK 3072
    FAIL 835
    LDI I 3073
    ADD I C
    LDX A 0
    TSTZ A
    JMPT 847
    INC C
    LDI A 3
    TSTE C A
    JMPT 862
    JMP 837
    LDI I 3073
    ADD I C
    LDI A 1
    STX A 0
    LDI A 3076
    LDI B 0
    TSTE B C
    JMPT 859
    LDI I 160
    ADD A I
    INC B
    JMP 853
    UNLOCK 3072
    LD B C
    JMP 865
    UNLOCK 3072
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
    LOCK 3071
    FAIL 880
    LDI B, 3
    LDI I, 0
    ADD I, X
    STX B, 5 ; rep_times init
    LDI I, 0
    ADD I, X
    LDX B, 5 ; rep_times cur
    TSTZ B
    JMPT 918
    LDI I, 0
    ADD I, X
    LDX A, 4 ; totaal
    LDI I, 0
    ADD I, X
    LDX I, 3 ; i
    LDX K, 2052 ; buf[i]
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
    JMP 886
    LDI I, 0
    ADD I, X
    LDX A, 4 ; totaal
    STO A, 2210 ; POKE
    UNLOCK 3071
    LDI I, 0
    ADD I, X
    LDX B, 1 ; ctx slot_id
    LOCK 3072
    FAIL 926
    LDI I 3073
    ADD I B
    LDI A 0
    STX A 0
    UNLOCK 3072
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
    LOCK 3072
    FAIL 944
    LDI I 3073
    ADD I C
    LDX A 0
    TSTZ A
    JMPT 956
    INC C
    LDI A 3
    TSTE C A
    JMPT 971
    JMP 946
    LDI I 3073
    ADD I C
    LDI A 1
    STX A 0
    LDI A 3076
    LDI B 0
    TSTE B C
    JMPT 968
    LDI I 160
    ADD A I
    INC B
    JMP 962
    UNLOCK 3072
    LD B C
    JMP 974
    UNLOCK 3072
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
    JMPF 1001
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
    LDX A, 2 ; v
    STO A, 2211 ; POKE
    LDI I, 0
    ADD I, X
    LDX B, 1 ; ctx slot_id
    LOCK 3072
    FAIL 1008
    LDI I 3073
    ADD I B
    LDI A 0
    STX A 0
    UNLOCK 3072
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
    LOCK 3072
    FAIL 1026
    LDI I 3073
    ADD I C
    LDX A 0
    TSTZ A
    JMPT 1038
    INC C
    LDI A 3
    TSTE C A
    JMPT 1053
    JMP 1028
    LDI I 3073
    ADD I C
    LDI A 1
    STX A 0
    LDI A 3076
    LDI B 0
    TSTE B C
    JMPT 1050
    LDI I 160
    ADD A I
    INC B
    JMP 1044
    UNLOCK 3072
    LD B C
    JMP 1056
    UNLOCK 3072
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
    JMPT 1119
    LDI I, 0
    ADD I, X
    LDX Y, 2 ; ptr acct
    LOCKP Y
    FAIL 1079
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
    JMP 1071
    LDI I, 0
    ADD I, X
    LDX A, 3 ; teller
    STO A, 2212 ; POKE
    LDI I, 0
    ADD I, X
    LDX B, 1 ; ctx slot_id
    LOCK 3072
    FAIL 1126
    LDI I 3073
    ADD I B
    LDI A 0
    STX A 0
    UNLOCK 3072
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
    LOCK 3072
    FAIL 1144
    LDI I 3073
    ADD I C
    LDX A 0
    TSTZ A
    JMPT 1156
    INC C
    LDI A 3
    TSTE C A
    JMPT 1171
    JMP 1146
    LDI I 3073
    ADD I C
    LDI A 1
    STX A 0
    LDI A 3076
    LDI B 0
    TSTE B C
    JMPT 1168
    LDI I 160
    ADD A I
    INC B
    JMP 1162
    UNLOCK 3072
    LD B C
    JMP 1174
    UNLOCK 3072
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
    JMPT 1237
    LDI I, 0
    ADD I, X
    LDX Y, 2 ; ptr acct
    LOCKP Y
    FAIL 1197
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
    JMP 1189
    LDI I, 0
    ADD I, X
    LDX A, 3 ; teller
    STO A, 2213 ; POKE
    LDI I, 0
    ADD I, X
    LDX B, 1 ; ctx slot_id
    LOCK 3072
    FAIL 1244
    LDI I 3073
    ADD I B
    LDI A 0
    STX A 0
    UNLOCK 3072
    AUTOCLOSE
