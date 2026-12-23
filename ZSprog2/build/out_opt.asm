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
    LD I, X
    STX B, 1 ; cpu0 slot_id
    LDI I 2060
    LDI A 0
    STX A 0
    LDI A 253
    STX A 1
    LDI A 2063
    STX A 2
    LDI A, 0
    LD I, X
    STX A, 3 ; cur_pixel
    STX A, 4 ; active_count
    STX A, 5 ; done_flag
    STX A, 6 ; idx
    LDI C, 5
    LOCK 2060
    FAIL 58
    LDI B 2063
    LDI I 2060
    LDX A 2
    TSTE B A
    JMPT 85
    TSTG B A
    JMPT 85
    LD I B
    LDX A 1
    TSTZ A
    JMPT 72
    JMP 80
    LD I B
    LDX A 2
    TSTG C A
    JMPT 80
    LDI A 1
    STX A 1
    LD A B
    JMP 99
    LD I B
    LDX A 2
    ADDI A 3
    ADD B A
    JMP 61
    LD A B
    ADD B C
    ADDI B 3
    LDI I 2316
    TSTG B I
    JMPT 101
    LDI I 2060
    STX B 2
    LD I A
    LDI B 0
    STX B 0
    LDI B 1
    STX B 1
    STX C 2
    UNLOCK 2060
    JMP 103
    UNLOCK 2060
    LDI A 0
    LDI I, 3
    ADD I, A
    LDI M, 0
    STX M, 0 ; init MandelMailbox.pixel_id
    LDI I, 4
    ADD I, A
    STX M, 0 ; init MandelMailbox.px
    LDI I, 5
    ADD I, A
    STX M, 0 ; init MandelMailbox.py
    LDI I, 6
    ADD I, A
    STX M, 0 ; init MandelMailbox.color
    LDI I, 7
    ADD I, A
    STX M, 0 ; init MandelMailbox.status
    LD I, X
    STX A, 2 ; cur_mb
    LDX A, 2 ; ptr cur_mb
    LDI I, 3
    ADD I, A
    STX M, 0 ; cur_mb.pixel_id
    LD I, X
    LDX A, 2 ; ptr cur_mb
    LDI I, 4
    ADD I, A
    STX M, 0 ; cur_mb.px
    LD I, X
    LDX A, 2 ; ptr cur_mb
    LDI I, 5
    ADD I, A
    STX M, 0 ; cur_mb.py
    LD I, X
    LDX A, 2 ; ptr cur_mb
    LDI I, 6
    ADD I, A
    STX M, 0 ; cur_mb.color
    LD I, X
    LDX A, 2 ; ptr cur_mb
    LDI I, 7
    ADD I, A
    STX M, 0 ; cur_mb.status
    LD I, X
    LDX M, 2 ; cur_mb
    LDX I, 6 ; idx
    STX M, 2048 ; mb_ptrs[i]
    LD I, X
    LDX A, 6 ; idx
    ADDI A, 1
    STX A, 6 ; idx
    LDX A, 6 ; idx
    LDI B, 12
    TSTE A, B
    JMPF 57
    LDI A, 0
    LD I, X
    STX A, 6 ; idx
    LD I, X
    LDX I, 6 ; idx
    LDX A, 2048 ; mb_ptrs[i]
    LD I, X
    STX A, 2 ; cur_mb
    LDX B, 2 ; ptr cur_mb
    LDI I, 7
    ADD I, B
    LDX A, 0 ; cur_mb.status
    LD I, X
    STX A, 7 ; st_val
    LDX A, 7 ; st_val
    LDI B, 2
    TSTE A, B
    JMPF 235
    LD I, X
    LDX B, 2 ; ptr cur_mb
    LDI I, 6
    ADD I, B
    LDX A, 0 ; cur_mb.color
    LD I, X
    STX A, 10 ; col_val
    LDX B, 2 ; ptr cur_mb
    LDI I, 4
    ADD I, B
    LDX A, 0 ; cur_mb.px
    LD I, X
    STX A, 8 ; px_val
    LDX B, 2 ; ptr cur_mb
    LDI I, 5
    ADD I, B
    LDX A, 0 ; cur_mb.py
    LD I, X
    STX A, 9 ; py_val
    LDX A, 10 ; col_val
    LDI B, 32
    TSTE A, B
    JMPF 202
    LDI A, 0
    LD I, X
    STX A, 13 ; draw_col
    JMP 224
    LD I, X
    LDX A, 10 ; col_val
    LDI K, 15
    MOD A, K
    ADDI A, 1
    STX A, 13 ; draw_col
    LDX A, 8 ; px_val
    ADDI A, 220
    STX A, 11 ; draw_x
    LDX A, 9 ; py_val
    ADDI A, 140
    STX A, 12 ; draw_y
    LDX B, 11 ; draw_x
    LDX C, 12 ; draw_y
    LDX A, 13 ; draw_col
    LDI K, 2
    OUT K, 0
    OUT A, 1
    OUT B, 2
    OUT C, 3
    OUT K, 5
    IOSYNC
    LDI M, 0
    LD I, X
    LDX A, 2 ; ptr cur_mb
    LDI I, 7
    ADD I, A
    STX M, 0 ; cur_mb.status
    LD I, X
    LDX A, 4 ; active_count
    LDI K, 1
    SUB A, K
    STX A, 4 ; active_count
    LD I, X
    LDX B, 2 ; ptr cur_mb
    LDI I, 7
    ADD I, B
    LDX A, 0 ; cur_mb.status
    LD I, X
    STX A, 7 ; st_val
    LDX A, 7 ; st_val
    LDI B, 0
    TSTE A, B
    JMPF 282
    LDI A, 40000
    LD I, X
    LDX B, 3 ; cur_pixel
    TSTG A, B
    JMPF 282
    LD I, X
    LDX M, 3 ; cur_pixel
    LDX A, 2 ; ptr cur_mb
    LDI I, 3
    ADD I, A
    STX M, 0 ; cur_mb.pixel_id
    LDI M, 0
    LD I, X
    LDX A, 2 ; ptr cur_mb
    LDI I, 6
    ADD I, A
    STX M, 0 ; cur_mb.color
    LDI M, 1
    LD I, X
    LDX A, 2 ; ptr cur_mb
    LDI I, 7
    ADD I, A
    STX M, 0 ; cur_mb.status
    LD I, X
    LDX A, 3 ; cur_pixel
    ADDI A, 1
    STX A, 3 ; cur_pixel
    LDX A, 4 ; active_count
    ADDI A, 1
    STX A, 4 ; active_count
    LDX Z, 2 ; PTR:cur_mb
    RCONTEXT Z, 347
    SUCCES 282
    CONTEXT Z, 347
    SUCCES 282
    JMP 277
    LD I, X
    LDX A, 6 ; idx
    ADDI A, 1
    STX A, 6 ; idx
    LDX A, 6 ; idx
    LDI B, 12
    TSTE A, B
    JMPF 160
    LD I, X
    LDX A, 3 ; cur_pixel
    LDI B, 40000
    TSTE A, B
    JMPF 303
    LD I, X
    LDX A, 4 ; active_count
    LDI B, 0
    TSTE A, B
    JMPF 303
    LDI A, 1
    LD I, X
    STX A, 5 ; done_flag
    LD I, X
    LDX A, 5 ; done_flag
    LDI B, 1
    TSTE A, B
    JMPF 157
    ALLSYNC 308
    LDI A, 0
    LD I, X
    STX A, 6 ; idx
    LD I, X
    LDX I, 6 ; idx
    LDX A, 2048 ; mb_ptrs[i]
    LD I, X
    STX A, 2 ; cur_mb
    LDX B, 2 ; cur_mb
    TSTZ B
    JMPT 329
    LOCK 2060
    FAIL 320
    LOCKP B
    FAIL 322
    LD I B
    LDI A 0
    STX A 1
    UNLOCKP B
    UNLOCK 2060
    LD I, X
    LDX A, 6 ; idx
    ADDI A, 1
    STX A, 6 ; idx
    LDX A, 6 ; idx
    LDI B, 12
    TSTE A, B
    JMPF 312
    LD I, X
    LDX B, 1 ; cpu0 slot_id
    LOCK 3072
    FAIL 339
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
    FAIL 357
    LDI I 3073
    ADD I C
    LDX A 0
    TSTZ A
    JMPT 369
    INC C
    LDI A 3
    TSTE C A
    JMPT 384
    JMP 359
    LDI I 3073
    ADD I C
    LDI A 1
    STX A 0
    LDI A 3076
    LDI B 0
    TSTE B C
    JMPT 381
    LDI I 160
    ADD A I
    INC B
    JMP 375
    UNLOCK 3072
    LD B C
    JMP 387
    UNLOCK 3072
    LDI A 0
    LDI B 0
    LD X, A
    LD I, X
    STX B, 1 ; ctx slot_id
    STX Z, 2 ; param ctx_mb
    LDI A, 0
    STX A, 3 ; init pid
    STX A, 4 ; init px
    STX A, 5 ; init py
    STX A, 6 ; init cx
    STX A, 7 ; init cy
    STX A, 8 ; init zx
    STX A, 9 ; init zy
    STX A, 10 ; init zx2
    STX A, 11 ; init zy2
    STX A, 12 ; init norm2
    STX A, 13 ; init next_x
    STX A, 14 ; init next_y
    STX A, 15 ; init iters
    STX A, 16 ; init klaar
    LDX B, 2 ; ptr ctx_mb
    LDI I, 3
    ADD I, B
    LDX A, 0 ; ctx_mb.pixel_id
    LD I, X
    STX A, 3 ; pid
    LDX A, 3 ; pid
    LDI K, 200
    MOD A, K
    STX A, 4 ; px
    LDX A, 3 ; pid
    LDI K, 200
    DIV A, K
    STX A, 5 ; py
    LDX A, 4 ; px
    LDI K, 15
    MUL A, K
    LDI K, 2000
    SUB A, K
    STX A, 6 ; cx
    LDX A, 5 ; py
    LDI K, 15
    MUL A, K
    LDI K, 1500
    SUB A, K
    STX A, 7 ; cy
    LDI A, 0
    STX A, 8 ; zx
    STX A, 9 ; zy
    STX A, 15 ; iters
    STX A, 16 ; klaar
    LD I, X
    LDX M, 8 ; zx
    STX M, 17 ; mulFP rhs
    LDX A, 8 ; zx
    LDX K, 17 ; mulFP rhs
    MUL A K
    ADDI A 500
    DIVI A 1000
    STX A, 10 ; zx2
    LDX M, 9 ; zy
    STX M, 17 ; mulFP rhs
    LDX A, 9 ; zy
    LDX K, 17 ; mulFP rhs
    MUL A K
    ADDI A 500
    DIVI A 1000
    STX A, 11 ; zy2
    LDX A, 10 ; zx2
    LDX K, 11 ; zy2
    ADD A, K
    STX A, 12 ; norm2
    LDX A, 12 ; norm2
    LDI B, 4000
    TSTG A, B
    JMPF 466
    LDI A, 1
    LD I, X
    STX A, 16 ; klaar
    JMP 499
    LD I, X
    LDX A, 10 ; zx2
    LDX K, 11 ; zy2
    SUB A, K
    LDX K, 6 ; cx
    ADD A, K
    STX A, 13 ; next_x
    LDX M, 9 ; zy
    STX M, 17 ; mulFP rhs
    LDI A, 2
    LDX K, 8 ; zx
    MUL A, K
    LDX K, 17 ; mulFP rhs
    MUL A K
    ADDI A 500
    DIVI A 1000
    LDX K, 7 ; cy
    ADD A, K
    STX A, 14 ; next_y
    LDX A, 13 ; next_x
    STX A, 8 ; zx
    LDX A, 14 ; next_y
    STX A, 9 ; zy
    LDX A, 15 ; iters
    ADDI A, 1
    STX A, 15 ; iters
    LDX A, 15 ; iters
    LDI B, 32
    TSTE A, B
    JMPF 499
    LDI A, 1
    LD I, X
    STX A, 16 ; klaar
    LD I, X
    LDX A, 16 ; klaar
    LDI B, 1
    TSTE A, B
    JMPF 437
    LD I, X
    LDX Y, 2 ; ptr ctx_mb
    LOCKP Y
    FAIL 506
    LD I, X
    LDX M, 4 ; px
    LDX A, 2 ; ptr ctx_mb
    LDI I, 4
    ADD I, A
    STX M, 0 ; ctx_mb.px
    LD I, X
    LDX M, 5 ; py
    LDX A, 2 ; ptr ctx_mb
    LDI I, 5
    ADD I, A
    STX M, 0 ; ctx_mb.py
    LD I, X
    LDX M, 15 ; iters
    LDX A, 2 ; ptr ctx_mb
    LDI I, 6
    ADD I, A
    STX M, 0 ; ctx_mb.color
    LDI M, 2
    LD I, X
    LDX A, 2 ; ptr ctx_mb
    LDI I, 7
    ADD I, A
    STX M, 0 ; ctx_mb.status
    LD I, X
    LDX Y, 2 ; ptr ctx_mb
    UNLOCKP Y
    LD I, X
    LDX B, 1 ; ctx slot_id
    LOCK 3072
    FAIL 537
    LDI I 3073
    ADD I B
    LDI A 0
    STX A 0
    UNLOCK 3072
    AUTOCLOSE
