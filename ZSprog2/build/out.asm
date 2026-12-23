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
    LDI I 2060
    LDI A 0
    STX A 0
    LDI A 253
    STX A 1
    LDI A 2063
    STX A 2
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 3 ; cur_pixel
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 4 ; active_count
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 5 ; done_flag
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 6 ; idx
    LDI C, 5
    LD C C
    LOCK 2060
    FAIL 70
    LDI B 2063
    LDI I 2060
    LDX A 2
    TSTE B A
    JMPT 97
    TSTG B A
    JMPT 97
    LD I B
    LDX A 1
    TSTZ A
    JMPT 84
    JMP 92
    LD I B
    LDX A 2
    TSTG C A
    JMPT 92
    LDI A 1
    STX A 1
    LD A B
    JMP 111
    LD I B
    LDX A 2
    ADDI A 3
    ADD B A
    JMP 73
    LD A B
    ADD B C
    ADDI B 3
    LDI I 2316
    TSTG B I
    JMPT 114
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
    JMP 116
    UNLOCK 2060
    LDI A 0
    LDI I, 3
    ADD I, A
    LDI M, 0
    STX M, 0 ; init MandelMailbox.pixel_id
    LDI I, 4
    ADD I, A
    LDI M, 0
    STX M, 0 ; init MandelMailbox.px
    LDI I, 5
    ADD I, A
    LDI M, 0
    STX M, 0 ; init MandelMailbox.py
    LDI I, 6
    ADD I, A
    LDI M, 0
    STX M, 0 ; init MandelMailbox.color
    LDI I, 7
    ADD I, A
    LDI M, 0
    STX M, 0 ; init MandelMailbox.status
    LDI I, 0
    ADD I, X
    STX A, 2 ; cur_mb
    LDI M, 0
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr cur_mb
    LDI I, 3
    ADD I, A
    STX M, 0 ; cur_mb.pixel_id
    LDI M, 0
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr cur_mb
    LDI I, 4
    ADD I, A
    STX M, 0 ; cur_mb.px
    LDI M, 0
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr cur_mb
    LDI I, 5
    ADD I, A
    STX M, 0 ; cur_mb.py
    LDI M, 0
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr cur_mb
    LDI I, 6
    ADD I, A
    STX M, 0 ; cur_mb.color
    LDI M, 0
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr cur_mb
    LDI I, 7
    ADD I, A
    STX M, 0 ; cur_mb.status
    LDI I, 0
    ADD I, X
    LDX M, 2 ; cur_mb
    LDI I, 0
    ADD I, X
    LDX I, 6 ; idx
    STX M, 2048 ; mb_ptrs[i]
    LDI I, 0
    ADD I, X
    LDX A, 6 ; idx
    LDI K, 1
    ADD A, K
    LDI I, 0
    ADD I, X
    STX A, 6 ; idx
    LDI I, 0
    ADD I, X
    LDX A, 6 ; idx
    LDI B, 12
    TSTE A, B
    JMPF 68
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 6 ; idx
    LDI I, 0
    ADD I, X
    LDX I, 6 ; idx
    LDX A, 2048 ; mb_ptrs[i]
    LDI I, 0
    ADD I, X
    STX A, 2 ; cur_mb
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr cur_mb
    LDI I, 7
    ADD I, B
    LDX A, 0 ; cur_mb.status
    LDI I, 0
    ADD I, X
    STX A, 7 ; st_val
    LDI I, 0
    ADD I, X
    LDX A, 7 ; st_val
    LDI B, 2
    TSTE A, B
    JMPF 316
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr cur_mb
    LDI I, 6
    ADD I, B
    LDX A, 0 ; cur_mb.color
    LDI I, 0
    ADD I, X
    STX A, 10 ; col_val
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr cur_mb
    LDI I, 4
    ADD I, B
    LDX A, 0 ; cur_mb.px
    LDI I, 0
    ADD I, X
    STX A, 8 ; px_val
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr cur_mb
    LDI I, 5
    ADD I, B
    LDX A, 0 ; cur_mb.py
    LDI I, 0
    ADD I, X
    STX A, 9 ; py_val
    LDI I, 0
    ADD I, X
    LDX A, 10 ; col_val
    LDI B, 32
    TSTE A, B
    JMPF 259
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 13 ; draw_col
    JMP 301
    LDI I, 0
    ADD I, X
    LDX A, 10 ; col_val
    LDI K, 15
    MOD A, K
    LDI K, 1
    ADD A, K
    LDI I, 0
    ADD I, X
    STX A, 13 ; draw_col
    LDI I, 0
    ADD I, X
    LDX A, 8 ; px_val
    LDI K, 220
    ADD A, K
    LDI I, 0
    ADD I, X
    STX A, 11 ; draw_x
    LDI I, 0
    ADD I, X
    LDX A, 9 ; py_val
    LDI K, 140
    ADD A, K
    LDI I, 0
    ADD I, X
    STX A, 12 ; draw_y
    LDI I, 0
    ADD I, X
    LDX B, 11 ; draw_x
    LDI I, 0
    ADD I, X
    LDX C, 12 ; draw_y
    LDI I, 0
    ADD I, X
    LDX A, 13 ; draw_col
    LDI K, 2
    OUT K, 0
    OUT A, 1
    OUT B, 2
    OUT C, 3
    OUT K, 5
    IOSYNC
    LDI M, 0
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr cur_mb
    LDI I, 7
    ADD I, A
    STX M, 0 ; cur_mb.status
    LDI I, 0
    ADD I, X
    LDX A, 4 ; active_count
    LDI K, 1
    SUB A, K
    LDI I, 0
    ADD I, X
    STX A, 4 ; active_count
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr cur_mb
    LDI I, 7
    ADD I, B
    LDX A, 0 ; cur_mb.status
    LDI I, 0
    ADD I, X
    STX A, 7 ; st_val
    LDI I, 0
    ADD I, X
    LDX A, 7 ; st_val
    LDI B, 0
    TSTE A, B
    JMPF 384
    LDI A, 40000
    LDI I, 0
    ADD I, X
    LDX B, 3 ; cur_pixel
    TSTG A, B
    JMPF 384
    LDI I, 0
    ADD I, X
    LDX M, 3 ; cur_pixel
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr cur_mb
    LDI I, 3
    ADD I, A
    STX M, 0 ; cur_mb.pixel_id
    LDI M, 0
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr cur_mb
    LDI I, 6
    ADD I, A
    STX M, 0 ; cur_mb.color
    LDI M, 1
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr cur_mb
    LDI I, 7
    ADD I, A
    STX M, 0 ; cur_mb.status
    LDI I, 0
    ADD I, X
    LDX A, 3 ; cur_pixel
    LDI K, 1
    ADD A, K
    LDI I, 0
    ADD I, X
    STX A, 3 ; cur_pixel
    LDI I, 0
    ADD I, X
    LDX A, 4 ; active_count
    LDI K, 1
    ADD A, K
    LDI I, 0
    ADD I, X
    STX A, 4 ; active_count
    LDI I, 0
    ADD I, X
    LDX Z, 2 ; PTR:cur_mb
    RCONTEXT Z, 471
    SUCCES 384
    CONTEXT Z, 471
    SUCCES 384
    JMP 379
    LDI I, 0
    ADD I, X
    LDX A, 6 ; idx
    LDI K, 1
    ADD A, K
    LDI I, 0
    ADD I, X
    STX A, 6 ; idx
    LDI I, 0
    ADD I, X
    LDX A, 6 ; idx
    LDI B, 12
    TSTE A, B
    JMPF 199
    LDI I, 0
    ADD I, X
    LDX A, 3 ; cur_pixel
    LDI B, 40000
    TSTE A, B
    JMPF 414
    LDI I, 0
    ADD I, X
    LDX A, 4 ; active_count
    LDI B, 0
    TSTE A, B
    JMPF 414
    LDI A, 1
    LDI I, 0
    ADD I, X
    STX A, 5 ; done_flag
    LDI I, 0
    ADD I, X
    LDX A, 5 ; done_flag
    LDI B, 1
    TSTE A, B
    JMPF 195
    ALLSYNC 420
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 6 ; idx
    LDI I, 0
    ADD I, X
    LDX I, 6 ; idx
    LDX A, 2048 ; mb_ptrs[i]
    LDI I, 0
    ADD I, X
    STX A, 2 ; cur_mb
    LDI I, 0
    ADD I, X
    LDX B, 2 ; cur_mb
    TSTZ B
    JMPT 446
    LOCK 2060
    FAIL 437
    LOCKP B
    FAIL 439
    LD I B
    LDI A 0
    STX A 1
    UNLOCKP B
    UNLOCK 2060
    LDI I, 0
    ADD I, X
    LDX A, 6 ; idx
    LDI K, 1
    ADD A, K
    LDI I, 0
    ADD I, X
    STX A, 6 ; idx
    LDI I, 0
    ADD I, X
    LDX A, 6 ; idx
    LDI B, 12
    TSTE A, B
    JMPF 425
    LDI I, 0
    ADD I, X
    LDX B, 1 ; cpu0 slot_id
    LOCK 3072
    FAIL 463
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
    FAIL 481
    LDI I 3073
    ADD I C
    LDX A 0
    TSTZ A
    JMPT 493
    INC C
    LDI A 3
    TSTE C A
    JMPT 508
    JMP 483
    LDI I 3073
    ADD I C
    LDI A 1
    STX A 0
    LDI A 3076
    LDI B 0
    TSTE B C
    JMPT 505
    LDI I 160
    ADD A I
    INC B
    JMP 499
    UNLOCK 3072
    LD B C
    JMP 511
    UNLOCK 3072
    LDI A 0
    LDI B 0
    LD X, A
    LDI I, 0
    ADD I, X
    STX B, 1 ; ctx slot_id
    LDI I, 0
    ADD I, X
    STX Z, 2 ; param ctx_mb
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 3 ; init pid
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 4 ; init px
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 5 ; init py
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 6 ; init cx
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 7 ; init cy
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 8 ; init zx
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 9 ; init zy
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 10 ; init zx2
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 11 ; init zy2
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 12 ; init norm2
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 13 ; init next_x
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 14 ; init next_y
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 15 ; init iters
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 16 ; init klaar
    LDI I, 0
    ADD I, X
    LDX B, 2 ; ptr ctx_mb
    LDI I, 3
    ADD I, B
    LDX A, 0 ; ctx_mb.pixel_id
    LDI I, 0
    ADD I, X
    STX A, 3 ; pid
    LDI I, 0
    ADD I, X
    LDX A, 3 ; pid
    LDI K, 200
    MOD A, K
    LDI I, 0
    ADD I, X
    STX A, 4 ; px
    LDI I, 0
    ADD I, X
    LDX A, 3 ; pid
    LDI K, 200
    DIV A, K
    LDI I, 0
    ADD I, X
    STX A, 5 ; py
    LDI I, 0
    ADD I, X
    LDX A, 4 ; px
    LDI K, 15
    MUL A, K
    LDI K, 2000
    SUB A, K
    LDI I, 0
    ADD I, X
    STX A, 6 ; cx
    LDI I, 0
    ADD I, X
    LDX A, 5 ; py
    LDI K, 15
    MUL A, K
    LDI K, 1500
    SUB A, K
    LDI I, 0
    ADD I, X
    STX A, 7 ; cy
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 8 ; zx
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 9 ; zy
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 15 ; iters
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 16 ; klaar
    LDI I, 0
    ADD I, X
    LDX M, 8 ; zx
    LDI I, 0
    ADD I, X
    STX M, 17 ; mulFP rhs
    LDI I, 0
    ADD I, X
    LDX A, 8 ; zx
    LDI I, 0
    ADD I, X
    LDX K, 17 ; mulFP rhs
    MUL A K
    ADDI A 500
    DIVI A 1000
    LDI I, 0
    ADD I, X
    STX A, 10 ; zx2
    LDI I, 0
    ADD I, X
    LDX M, 9 ; zy
    LDI I, 0
    ADD I, X
    STX M, 17 ; mulFP rhs
    LDI I, 0
    ADD I, X
    LDX A, 9 ; zy
    LDI I, 0
    ADD I, X
    LDX K, 17 ; mulFP rhs
    MUL A K
    ADDI A 500
    DIVI A 1000
    LDI I, 0
    ADD I, X
    STX A, 11 ; zy2
    LDI I, 0
    ADD I, X
    LDX A, 10 ; zx2
    LDI I, 0
    ADD I, X
    LDX K, 11 ; zy2
    ADD A, K
    LDI I, 0
    ADD I, X
    STX A, 12 ; norm2
    LDI I, 0
    ADD I, X
    LDX A, 12 ; norm2
    LDI B, 4000
    TSTG A, B
    JMPF 692
    LDI A, 1
    LDI I, 0
    ADD I, X
    STX A, 16 ; klaar
    JMP 760
    LDI I, 0
    ADD I, X
    LDX A, 10 ; zx2
    LDI I, 0
    ADD I, X
    LDX K, 11 ; zy2
    SUB A, K
    LDI I, 0
    ADD I, X
    LDX K, 6 ; cx
    ADD A, K
    LDI I, 0
    ADD I, X
    STX A, 13 ; next_x
    LDI I, 0
    ADD I, X
    LDX M, 9 ; zy
    LDI I, 0
    ADD I, X
    STX M, 17 ; mulFP rhs
    LDI A, 2
    LDI I, 0
    ADD I, X
    LDX K, 8 ; zx
    MUL A, K
    LDI I, 0
    ADD I, X
    LDX K, 17 ; mulFP rhs
    MUL A K
    ADDI A 500
    DIVI A 1000
    LDI I, 0
    ADD I, X
    LDX K, 7 ; cy
    ADD A, K
    LDI I, 0
    ADD I, X
    STX A, 14 ; next_y
    LDI I, 0
    ADD I, X
    LDX A, 13 ; next_x
    LDI I, 0
    ADD I, X
    STX A, 8 ; zx
    LDI I, 0
    ADD I, X
    LDX A, 14 ; next_y
    LDI I, 0
    ADD I, X
    STX A, 9 ; zy
    LDI I, 0
    ADD I, X
    LDX A, 15 ; iters
    LDI K, 1
    ADD A, K
    LDI I, 0
    ADD I, X
    STX A, 15 ; iters
    LDI I, 0
    ADD I, X
    LDX A, 15 ; iters
    LDI B, 32
    TSTE A, B
    JMPF 760
    LDI A, 1
    LDI I, 0
    ADD I, X
    STX A, 16 ; klaar
    LDI I, 0
    ADD I, X
    LDX A, 16 ; klaar
    LDI B, 1
    TSTE A, B
    JMPF 635
    LDI I, 0
    ADD I, X
    LDX Y, 2 ; ptr ctx_mb
    LOCKP Y
    FAIL 769
    LDI I, 0
    ADD I, X
    LDX M, 4 ; px
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr ctx_mb
    LDI I, 4
    ADD I, A
    STX M, 0 ; ctx_mb.px
    LDI I, 0
    ADD I, X
    LDX M, 5 ; py
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr ctx_mb
    LDI I, 5
    ADD I, A
    STX M, 0 ; ctx_mb.py
    LDI I, 0
    ADD I, X
    LDX M, 15 ; iters
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr ctx_mb
    LDI I, 6
    ADD I, A
    STX M, 0 ; ctx_mb.color
    LDI M, 2
    LDI I, 0
    ADD I, X
    LDX A, 2 ; ptr ctx_mb
    LDI I, 7
    ADD I, A
    STX M, 0 ; ctx_mb.status
    LDI I, 0
    ADD I, X
    LDX Y, 2 ; ptr ctx_mb
    UNLOCKP Y
    LDI I, 0
    ADD I, X
    LDX B, 1 ; ctx slot_id
    LOCK 3072
    FAIL 812
    LDI I 3073
    ADD I B
    LDI A 0
    STX A 0
    UNLOCK 3072
    AUTOCLOSE
