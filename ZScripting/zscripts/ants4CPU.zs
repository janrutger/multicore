; ==============================================================================
;   STERN-Z32 PLATFORM: LANGTON'S ANT (4 RBOOT CPUs + CIU WRITE/READ, 128x128)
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
    CONST MAX_STEPS 1000        ; 15000 is de standaard warde
    CONST CELL_SCALE 3
    CONST ANT_COUNT 4

    CONST COLOR_BG 1
    CONST COLOR_ANT0 7
    CONST COLOR_ANT1 5
    CONST COLOR_ANT2 12
    CONST COLOR_ANT3 6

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

    ; Per-mier boekhouding (index 0 .. ANT_COUNT-1)
    SHARED ant_x 4
    SHARED ant_y 4
    SHARED ant_dir 4
    SHARED ant_color 4
    SHARED ant_step 4

    SHARED test_ok 1
    SHARED bg_x 1
    SHARED bg_y 1

    ; Lokale staat per worker-CPU (CPU-bound: 1 mier per CPU op CPU 1..4)
    PRIVATE _ant_id 1
    PRIVATE _ant_x 1
    PRIVATE _ant_y 1
    PRIVATE _ant_dir 1
    PRIVATE _ant_color 1
    PRIVATE _ant_step 1
    PRIVATE _cell_val 1

    SHARED grid_lock 1

    INCLUDE grid2d_init, grid2d_get, grid2d_flip
}

PROGRAM {
main:
    0 -> A
    0 -> I
    0 -> M                      ; M = aantal voltooide mier-CPUs (doel: ANT_COUNT)
    A -> [test_ok]

    ; 1. Grid op 0 zetten
    GRID_COLS -> A
    GRID_ROWS -> B
    grid2d_init(grid_words, A, B)

    ; 2. Achtergrond tekenen op CPU 0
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
    ; 3. Mier 0 (CPU 1): (48, 64), richting 0 (rechts), kleur 7
    0 -> I
    48 -> A
    A -> [ant_x + I]
    64 -> A
    A -> [ant_y + I]
    0 -> A
    A -> [ant_dir + I]
    0 -> A
    A -> [ant_step + I]
    COLOR_ANT0 -> A
    A -> [ant_color + I]

    ; 4. Mier 1 (CPU 2): (80, 64), richting 2 (links), kleur 5
    1 -> I
    80 -> A
    A -> [ant_x + I]
    64 -> A
    A -> [ant_y + I]
    2 -> A
    A -> [ant_dir + I]
    0 -> A
    A -> [ant_step + I]
    COLOR_ANT1 -> A
    A -> [ant_color + I]

    ; 5. Mier 2 (CPU 3): (64, 48), richting 1 (omlaag), kleur 12
    2 -> I
    64 -> A
    A -> [ant_x + I]
    48 -> A
    A -> [ant_y + I]
    1 -> A
    A -> [ant_dir + I]
    0 -> A
    A -> [ant_step + I]
    COLOR_ANT2 -> A
    A -> [ant_color + I]

    ; 6. Mier 3 (CPU 4): (64, 80), richting 3 (omhoog), kleur 6
    3 -> I
    64 -> A
    A -> [ant_x + I]
    80 -> A
    A -> [ant_y + I]
    3 -> A
    A -> [ant_dir + I]
    0 -> A
    A -> [ant_step + I]
    COLOR_ANT3 -> A
    A -> [ant_color + I]

    ; 7. Boot alle 4 mieren als main-proces op CPU 1..4 (register A = doel-CPU)
    1 -> A
    RBOOT A ANT_WORKER

    2 -> A
    RBOOT A ANT_WORKER

    3 -> A
    RBOOT A ANT_WORKER

    4 -> A
    RBOOT A ANT_WORKER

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

    ; B. Luister naar gereed-melding van de mier-CPUs
    TAG_DONE -> B
    READ B () {
        INC M
    }

    ANT_COUNT -> K
    IF (M == K) TRUE {
        JMP MASTER_DONE
    }

    JMP MASTER_LISTEN_LOOP

MASTER_DONE:
    1 -> A
    A -> [test_ok]
    HALT


; ==============================================================================
; REMOTE CPU MAIN: ANT_WORKER (haalt eigen CPU-ID 1..4 op via CPUID)
; ==============================================================================
ANT_WORKER:
    CPUID A                     ; haalt eigen CPU-nummer (1..4) in A
    DEC A                       ; CPU 1..4 -> mier-index 0..3
    A -> [_ant_id]
    [_ant_id] -> I

    [ant_x + I] -> A
    A -> [_ant_x]
    [ant_y + I] -> A
    A -> [_ant_y]
    [ant_dir + I] -> A
    A -> [_ant_dir]
    [ant_color + I] -> A
    A -> [_ant_color]
    0 -> A
    A -> [_ant_step]

ant_loop:
    [_ant_step] -> A
    MAX_STEPS -> B
    TSTE A, B
    JMPT ant_done

    ; 1 & 2. Lees celwaarde en flip atomair op het gedeelde grid
    ATOMIC [grid_lock] {
        [_ant_x] -> A
        [_ant_y] -> B
        grid2d_get(grid_words, A, B, C)
        C -> [_cell_val]

        grid2d_flip(grid_words, A, B)
    }

    ; 3. Bepaal nieuwe kleur en geschaalde coördinaten voor CPU 0
    TSTZ C
    JMPT was_zero

was_one:
    COLOR_BG -> A
    JMP prep_pixel

was_zero:
    [_ant_color] -> A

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
    [_ant_id] -> I

    [_ant_x] -> A
    A -> [ant_x + I]
    [_ant_y] -> A
    A -> [ant_y + I]
    [_ant_dir] -> A
    A -> [ant_dir + I]
    [_ant_step] -> A
    A -> [ant_step + I]

    TAG_DONE -> B
    WRITE B ()
    SUSPEND
}