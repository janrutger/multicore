; ==============================================================================
;   STERN-Z32 PLATFORM: MANDELBROT LINE-WORKER + HEAP (SIZE 3) & QUEUE
;   CPU 0: Master I/O & Queue Consumer
;   CPU 1+: Line-Worker(s) (200 contexten per regel, met context-save)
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
    CONST TOTAL_PIXELS 40000        ; 40000 for full picture, 10000, for a quater
    CONST QUE_CAP 64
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

    ; --- SHARED Geheugen ---
    SHARED q_buf 69             ; QUE_CAP (32) + header (5)
    SHARED line_lock 1          ; Mutex voor atomaire lijn-uitgifte
    SHARED next_line 1          ; Volgende vrije lijn (0..200)
    SHARED HEAP_BASE 512        ; Start van dynamische heap

    SHARED heap_lock 1
    ; SHARED task_lock 1


    INCLUDE startTaskSave, waitMatrix, fmul_round
    INCLUDE heap_init, malloc, heap_read, heap_write, free
    INCLUDE qcreate, qpush, qpop

    ; MACRO startTaskSave(task, arg) {
    ;     _retry_spawn:
    ;         0 -> I
    ;         ATOMIC [task_lock] {
    ;             RCONTEXT arg task       ; 1. Probeer remote worker via CIU-netwerk
    ;             SUCCES _spawn_ok
    ;             CONTEXT arg task        ; 2. Probeer lokaal op huidige CPU
    ;             SUCCES _spawn_ok
    ;             JMP _spawn_done         ; Niet gelukt -> lock netjes verlaten met A = 0
    ;         _spawn_ok:
    ;             1 -> I                  ; Gelukt -> markeer A = 1
    ;         _spawn_done:
    ;         }
    ;         TST I, 1
    ;         JMPF _retry_spawn           ; Pas buiten ATOMIC opnieuw proberen als het faalde
    ;     }
}

PROGRAM {
; ==========================================================
; DOMEIN 1: CPU 0 (MASTER I/O & QUEUE CONSUMER)
; ==========================================================
main:
    0 -> A
    A -> [q_buf]
    A -> [line_lock]
    A -> [next_line]

    heap_init(HEAP_BASE, 512)
    qcreate(q_buf, QUE_CAP)

    GRAPH_DEV -> A
    OUT A DEV

    ; Boot Line-Worker op CPU 1 (uitbreidbaar met CPU 2, 3, ...)
    4 -> A
    RBOOT A LINE_WORKER_ENTRY

    3 -> A
    RBOOT A LINE_WORKER_ENTRY

    2 -> A
    RBOOT A LINE_WORKER_ENTRY

    5 -> A
    RBOOT A LINE_WORKER_ENTRY

    1 -> A
    RBOOT A LINE_WORKER_ENTRY
    
    ; 6 -> A
    ; RBOOT A LINE_WORKER_ENTRY

    ; 7 -> A
    ; RBOOT A LINE_WORKER_ENTRY

    ; 8 -> A
    ; RBOOT A LINE_WORKER_ENTRY

    ; Z = aantal verwerkte pixels (0..40000)
    0 -> Z

main_loop:
    TOTAL_PIXELS -> A
    TSTE Z, A
    JMPT finish_all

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
    JMPT main_loop              ; Sla binnenkant (MAX_ITER) over
    MULI A, 7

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
; DOMEIN 2: LINE-WORKER CPU (Bijv. CPU 1, schaalbaar naar N CPU's)
; Leest regelnummer, start 200 pixel-contexten met context-save
; ==========================================================
LINE_WORKER_ENTRY:
    0 -> A
    0 -> B
    0 -> C
    0 -> K
    0 -> L                      ; L = huidige lijn (0..199)
    0 -> M                      ; M = huidige px (0..199)
    0 -> X
    0 -> Y
    0 -> Z
    0 -> I

fetch_next_line:
    ; Haal atomair een nieuw regelnummer op in L
    ATOMIC [line_lock] {
        [next_line] -> L
        IMG_HEIGHT -> A
        TSTE L, A
        JMPT no_more_lines_locked

        L -> A
        INC A
        A -> [next_line]
        JMP line_claimed
    no_more_lines_locked:
        IMG_HEIGHT -> L
    line_claimed:
    }

    ; Controleer of alle 200 lijnen zijn vergeven
    IMG_HEIGHT -> A
    TSTE L, A
    JMPT worker_done

    0 -> M                      ; Start bij px = 0 voor deze lijn

line_pixel_loop:
    IMG_WIDTH -> A
    TSTE M, A
    JMPT fetch_next_line        ; Alle 200 pixels van deze lijn gestart -> volgende lijn

    ; Bereken pixel_idx = (L * IMG_WIDTH) + M in register X
    L -> X
    MULI X, 200
    ADD X, M

    startTaskSave(MANDEL_PIXEL_TASK, X)

    INC M
    JMP line_pixel_loop

worker_done:
    SUSPEND


; ==========================================================
; DOMEIN 3: uCore PIXEL-CONTEXT (Input X = pixel_idx 0..39999)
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

    ; B = zy^2
    A -> Y
    M -> A
    M -> B
    fmul_round(A, B, FP_SCALE, FP_HALF)
    A -> B
    Y -> A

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
    I -> Y

    ; Nieuwe zx in A: (zx^2 - zy^2) + cx
    SUB A, B
    ADD A, C

    A -> L
    Y -> M
    INC Z

    JMP mandel_loop

mandel_done:
    ATOMIC [heap_lock] {
        3 -> B
        malloc(B)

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

        
    }
    retry_push:
        qpush(q_buf, B)
        JMPF retry_push
    
    AUTOCLOSE
}