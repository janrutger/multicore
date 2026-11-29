; ==============================================================================
;   STERN-Z32 PLATFORM: LANGTON'S ANT (1 CONTEXT + CIU WRITE/READ, 128x128)
; ==============================================================================

MAP {
    MEMORY {
        PROGRAM 1024
        SHARED  1024
        PRIVATE 512
    }
    START main

    CONST GRID_COLS 128
    CONST GRID_ROWS 128
    CONST MAX_STEPS 15000
    CONST CELL_SCALE 3

    CONST COLOR_ON 7
    CONST COLOR_BG 3

    CONST TAG_PIXEL 100
    CONST TAG_DONE  999

    IO DEV 0
    IO VAL 1
    IO X_POS 2
    IO Y_POS 3
    IO CMD 5

    CONST GRAPH_DEV 2
    CONST PLOT_CMD 2

    SHARED grid_words 128
    SHARED ant_x 1
    SHARED ant_y 1
    SHARED ant_dir 1
    SHARED step_cnt 1
    SHARED test_ok 1

    SHARED bg_x 1
    SHARED bg_y 1

    PRIVATE _ant_x 1
    PRIVATE _ant_y 1
    PRIVATE _ant_dir 1
    PRIVATE _ant_step 1
    PRIVATE _cell_val 1

    INCLUDE grid2d_init, grid2d_get, grid2d_flip
}

PROGRAM {
main:
    0 -> A
    0 -> I
    0 -> M                      ; M = aantal voltooide mier-contexten (doel: 1)
    A -> [test_ok]
    A -> [step_cnt]

    ; 1. Grid op 0 zetten
    GRID_COLS -> A
    GRID_ROWS -> B
    grid2d_init(grid_words, A, B)

    ; 2. Achtergrond tekenen op CPU 0 (donkerblauw = kleur 3)
    GRAPH_DEV -> A
    OUT A DEV
    COLOR_BG -> A
    OUT A VAL

    0 -> A
    A -> [bg_y]

bg_row_loop:
    [bg_y] -> A
    GRID_ROWS -> K
    TSTE A, K
    JMPT bg_done

    0 -> A
    A -> [bg_x]

bg_col_loop:
    [bg_x] -> A
    GRID_COLS -> K
    TSTE A, K
    JMPT bg_next_row

    [bg_x] -> A
    MULI A, CELL_SCALE
    OUT A X_POS

    [bg_y] -> A
    MULI A, CELL_SCALE
    OUT A Y_POS

    PLOT_CMD -> A
    OUT A CMD
    IOSYNC

    [bg_x] -> A
    INC A
    A -> [bg_x]
    JMP bg_col_loop

bg_next_row:
    [bg_y] -> A
    INC A
    A -> [bg_y]
    JMP bg_row_loop

bg_done:
    ; 3. Startpositie in het midden (64, 64), richting 0 (rechts)
    64 -> A
    A -> [ant_x]
    A -> [ant_y]
    0 -> A
    A -> [ant_dir]

    ; 4. Start mier in remote context
    0 -> A
    RCONTEXT A ANT_WORKER

MASTER_LISTEN_LOOP:
    ; A. Ontvangen pixel-updates tekenen (A = kleur, X = geschaalde X, Y = geschaalde Y)
    TAG_PIXEL -> B
    READ B (A, X, Y) {
        OUT A VAL

        X -> A
        OUT A X_POS

        Y -> A
        OUT A Y_POS

        PLOT_CMD -> A
        OUT A CMD
        IOSYNC
    }

    ; B. Luister naar gereed-melding van de mier-context
    TAG_DONE -> B
    READ B () {
        INC M
    }

    1 -> K
    IF (M == K) TRUE {
        JMP MASTER_DONE
    }

    JMP MASTER_LISTEN_LOOP

MASTER_DONE:
    1 -> A
    A -> [test_ok]
    HALT


; ==============================================================================
; REMOTE CONTEXT: ANT_WORKER
; ==============================================================================
ANT_WORKER:
    0 -> I

    [ant_x] -> A
    A -> [_ant_x]
    [ant_y] -> A
    A -> [_ant_y]
    [ant_dir] -> A
    A -> [_ant_dir]
    0 -> A
    A -> [_ant_step]

ant_loop:
    [_ant_step] -> A
    MAX_STEPS -> B
    TSTE A, B
    JMPT ant_done

    ; 1. Lees huidige celwaarde in C (0 = uit, 1 = aan)
    [_ant_x] -> A
    [_ant_y] -> B
    grid2d_get(grid_words, A, B, C)
    C -> [_cell_val]

    ; 2. Flip celwaarde
    [_ant_x] -> A
    [_ant_y] -> B
    grid2d_flip(grid_words, A, B)

    ; 3. Bepaal nieuwe kleur en geschaalde coördinaten voor CPU 0
    [_cell_val] -> C
    TSTZ C
    JMPT was_zero

was_one:
    COLOR_BG -> A
    JMP prep_pixel

was_zero:
    COLOR_ON -> A

prep_pixel:
    [_ant_x] -> X
    MULI X, CELL_SCALE

    [_ant_y] -> Y
    MULI Y, CELL_SCALE

    TAG_PIXEL -> B
    WRITE B (A, X, Y)

    ; 4. Draai richting: was 0 -> rechts (+1), was 1 -> links (+3 mod 4)
    [_ant_dir] -> A
    [_cell_val] -> C
    TSTZ C
    JMPT turn_right

turn_left:
    ADDI A, 3
    JMP norm_dir

turn_right:
    ADDI A, 1

norm_dir:
    ANDI A, 3
    A -> [_ant_dir]

    ; 5. Verplaats mier 1 stap (wrap 0..127)
    0 -> K
    TSTE A, K
    JMPT move_right

    1 -> K
    TSTE A, K
    JMPT move_down

    2 -> K
    TSTE A, K
    JMPT move_left

move_up:
    [_ant_y] -> A
    SUBI A, 1
    ANDI A, 127
    A -> [_ant_y]
    JMP after_move

move_right:
    [_ant_x] -> A
    ADDI A, 1
    ANDI A, 127
    A -> [_ant_x]
    JMP after_move

move_down:
    [_ant_y] -> A
    ADDI A, 1
    ANDI A, 127
    A -> [_ant_y]
    JMP after_move

move_left:
    [_ant_x] -> A
    SUBI A, 1
    ANDI A, 127
    A -> [_ant_x]

after_move:
    [_ant_step] -> A
    INC A
    A -> [_ant_step]
    JMP ant_loop

ant_done:
    [_ant_x] -> A
    A -> [ant_x]
    [_ant_y] -> A
    A -> [ant_y]
    [_ant_dir] -> A
    A -> [ant_dir]
    [_ant_step] -> A
    A -> [step_cnt]

    TAG_DONE -> B
    WRITE B ()
    AUTOCLOSE
}