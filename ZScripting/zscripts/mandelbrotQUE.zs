; ==============================================================================
;   STERN-Z32 PLATFORM: MANDELBROT VIA HEAP (SIZE 3) & QUEUE
; ==============================================================================

MAP {
    MEMORY {
        PROGRAM 1024
        SHARED  1024
        PRIVATE 512
    }
    START main

    CONST IMG_WIDTH 200
    CONST IMG_HEIGHT 200
    CONST TOTAL_PIXELS 40000
    CONST QUE_CAP 32
    CONST MAX_ITER 32

    CONST FP_SCALE 1000
    CONST FP_HALF 500
    CONST BAILOUT 4000

    IO DEV 0
    IO VAL 1
    IO X_POS 2
    IO Y_POS 3
    IO CMD 5

    CONST GRAPH_DEV 2
    CONST PLOT_CMD 2

    SHARED q_buf 37         ; QUE_CAP + header (5)
    SHARED HEAP_BASE 128

    ; --- Vereiste PRIVATE scratch voor QUE macro's ---
    PRIVATE _que_count 1
    PRIVATE _que_cap 1
    PRIVATE _que_idx 1
    PRIVATE _que_item_save 1
    PRIVATE _que_create_save 1

    ; --- Vereiste PRIVATE scratch voor HEAP macro's ---
    PRIVATE _hp_req_size 1
    PRIVATE _hp_scan_ptr 1
    PRIVATE _hp_ret_ptr 1
    PRIVATE _hp_tmp 1

    INCLUDE startTask, waitMatrix, fmul_round, 
    INCLUDE heap_init, malloc, heap_read, heap_write, free, 
    INCLUDE qcreate, qpush, qpop
}

PROGRAM {
main:
    0 -> A
    A -> [q_buf]

    heap_init(HEAP_BASE, 512)
    qcreate(q_buf, QUE_CAP)

    GRAPH_DEV -> A
    OUT A DEV

    ; X = volgende pixel-index om te spawnen (0..900)
    ; Z = aantal reeds geplotte pixels (0..900)
    0 -> X
    0 -> Z

main_loop:
    TOTAL_PIXELS -> A
    TSTE Z, A
    JMPT finish_all

    TOTAL_PIXELS -> A
    TSTE X, A
    JMPT check_queue_only

    startTask(MANDEL_PIXEL_TASK, X)
    INC X

check_queue_only:
    0 -> B
    qpop(q_buf, B)
    JMPF main_loop

    heap_read(B, 0, M)          ; M = px
    heap_read(B, 1, Y)          ; Y = py
    heap_read(B, 2, C)          ; C = iter
    free(B)

    INC Z

    C -> A
    MAX_ITER -> L
    TSTE A, L
    ; JMPT color_black
    JMPT main_loop
    MULI A, 7
    JMP plot_pixel

color_black:
    0 -> A

plot_pixel:
    OUT A VAL

    M -> A
    MULI A, 2
    OUT A X_POS

    Y -> A
    MULI A, 2
    OUT A Y_POS

    PLOT_CMD -> A
    OUT A CMD
    IOSYNC

    JMP main_loop

finish_all:
    waitMatrix()
    HALT

; ==========================================================
; CONTEXT: Input X = pixel_idx (0..899)
; Registers tijdens berekening:
;   C = cx, K = cy, L = zx, M = zy, Z = iter
; ==========================================================
MANDEL_PIXEL_TASK:
    0 -> A
    0 -> B
    0 -> C
    0 -> K
    0 -> L
    0 -> M
    0 -> Y
    0 -> Z
    0 -> I

    ; px -> A -> cx in C
    X -> A
    IMG_WIDTH -> B
    MOD A, B
    MULI A, 14
    SUBI A, 2000
    A -> C

    ; py -> A -> cy in K
    X -> A
    IMG_WIDTH -> B
    DIV A, B
    MULI A, 14
    SUBI A, 1400
    A -> K

    ; zx = 0, zy = 0, iter = 0
    0 -> L
    0 -> M
    0 -> Z

mandel_loop:
    MAX_ITER -> B
    TSTE Z, B
    JMPT mandel_done

    ; A = zx^2
    L -> A
    L -> B
    fmul_round(A, B, FP_SCALE, FP_HALF)

    ; B = zy^2 (bewaar zx^2 in Y tijdens zy^2 berekening)
    A -> Y
    M -> A
    M -> B
    fmul_round(A, B, FP_SCALE, FP_HALF)
    A -> B                      ; B = zy^2
    Y -> A                      ; A = zx^2

    ; Bailout: zx^2 + zy^2 > BAILOUT
    A -> I
    ADD I, B
    BAILOUT -> Y
    TSTG I, Y
    JMPT mandel_done

    ; Nieuwe zy in Y: ((2 * zx * zy) / FP_SCALE) + cy
    L -> I
    M -> Y
    fmul_round(I, Y, FP_SCALE, FP_HALF)
    MULI I, 2
    ADD I, K
    I -> Y                      ; Y = zy_next

    ; Nieuwe zx in A: (zx^2 - zy^2) + cx
    SUB A, B
    ADD A, C                    ; A = zx_next

    A -> L                      ; zx = zx_next
    Y -> M                      ; zy = zy_next
    INC Z

    JMP mandel_loop

mandel_done:
    3 -> B
    malloc(B)                   ; B = ptr

    ; [0] = px
    X -> A
    IMG_WIDTH -> C
    MOD A, C
    heap_write(B, 0, A)

    ; [1] = py
    X -> A
    IMG_WIDTH -> C
    DIV A, C
    heap_write(B, 1, A)

    ; [2] = iter
    heap_write(B, 2, Z)

retry_push:
    qpush(q_buf, B)
    JMPF retry_push

    AUTOCLOSE
}