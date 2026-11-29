; ==============================================================================
;   STERN-Z32 PLATFORM: LANGTON'S ANT OP 64x64 GRID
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
    CONST DELAY_LOOPS 1

    CONST COLOR_ON 7
    CONST COLOR_OFF 0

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

    CONST COLOR_BG 1
    SHARED bg_x 1
    SHARED bg_y 1
    

    INCLUDE grid2d_init, grid2d_get, grid2d_flip
}

PROGRAM {
main:
    0 -> A
    0 -> I
    A -> [test_ok]
    A -> [step_cnt]

    GRAPH_DEV -> A
    OUT A DEV

    ; Grid op 0 zetten (A = breedte, B = aantal woorden/rijen)
    GRID_COLS -> A
    GRID_ROWS -> B
    grid2d_init(grid_words, A, B)

    ; Snelle achtergrond-init in donkerblauw (kleur 3)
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
    A -> [bg_x] ; let op: gebruik SHARED bg_x 1 en SHARED bg_y 1
    JMP bg_col_loop

bg_next_row:
    [bg_y] -> A
    INC A
    A -> [bg_y]
    JMP bg_row_loop

bg_done:

    ; Startpositie in het midden (32, 32), richting 0 (rechts)
    64 -> A
    A -> [ant_x]
    A -> [ant_y]
    0 -> A
    A -> [ant_dir]

ant_loop:
    [step_cnt] -> A
    MAX_STEPS -> B
    TSTE A, B
    JMPT done

    ; 1. Lees huidige celwaarde in C (0 = uit, 1 = aan)
    [ant_x] -> A
    [ant_y] -> B
    grid2d_get(grid_words, A, B, C)

    ; 2. Flip celwaarde (A en B blijven intact)
    grid2d_flip(grid_words, A, B)

    ; 3. Teken nieuwe status van de cel op display
    TSTZ C
    JMPT was_zero

was_one:
    ; Was 1 -> is nu 0
    COLOR_OFF -> A
    JMP draw_cell

was_zero:
    ; Was 0 -> is nu 1
    COLOR_ON -> A

draw_cell:
    OUT A VAL

    [ant_x] -> A
    MULI A, CELL_SCALE
    OUT A X_POS

    [ant_y] -> A
    MULI A, CELL_SCALE
    OUT A Y_POS

    PLOT_CMD -> A
    OUT A CMD
    IOSYNC

    ; 4. Draai richting: was 0 -> rechts (+1), was 1 -> links (+3 mod 4)
    [ant_dir] -> A
    TSTZ C
    JMPT turn_right

turn_left:
    ADDI A, 3
    JMP norm_dir

turn_right:
    ADDI A, 1

norm_dir:
    ANDI A, 3
    A -> [ant_dir]

    ; 5. Verplaats mier 1 stap in nieuwe richting (met wrap op 0..63)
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
    [ant_y] -> A
    SUBI A, 1
    ANDI A, 127
    A -> [ant_y]
    JMP after_move

move_right:
    [ant_x] -> A
    ADDI A, 1
    ANDI A, 127
    A -> [ant_x]
    JMP after_move

move_down:
    [ant_y] -> A
    ADDI A, 1
    ANDI A, 127
    A -> [ant_y]
    JMP after_move

move_left:
    [ant_x] -> A
    SUBI A, 1
    ANDI A, 127
    A -> [ant_x]

after_move:
    ; Korte vertraging
;     0 -> C
;     DELAY_LOOPS -> K
; delay_loop:
;     INC C
;     TSTE C, K
;     JMPF delay_loop

    ; Volgende stap
    [step_cnt] -> A
    INC A
    A -> [step_cnt]
    JMP ant_loop

done:
    1 -> A
    A -> [test_ok]
    HALT
}