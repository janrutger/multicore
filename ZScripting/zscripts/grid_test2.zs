; ==============================================================================
;   STERN-Z32 PLATFORM: 32x32 GRID2D DISPLAY DEMO (2 PASSES)
;   Pass 0: Zet bits 0..1023 aan via grid2d_flip + grid2d_get en teken op display
;   Pass 1: Flip bits 0..1023 weer uit via grid2d_flip + grid2d_get en teken op display
; ==============================================================================

MAP {
    MEMORY {
        PROGRAM 1024
        SHARED  1024
        PRIVATE 512
    }
    START main

    CONST GRID_COLS 32
    CONST GRID_ROWS 32
    CONST TOTAL_BITS 1024
    CONST CELL_SCALE 10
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

    SHARED grid_words 32
    SHARED cur_bit 1
    SHARED cur_x 1
    SHARED cur_y 1
    SHARED pass_num 1
    SHARED test_ok 1

    INCLUDE grid2d_init, grid2d_get, grid2d_flip
}

PROGRAM {
main:
    0 -> A
    0 -> I              ; I moet wel bestaan voordat deze in MACROś gebruikt kan worden
    A -> [test_ok]
    A -> [pass_num]

    GRAPH_DEV -> A
    OUT A DEV

    ; Initialiseer 32 rijen op 0 (A = nulwaarde, B = 32 rijen)
    GRID_COLS -> A
    GRID_ROWS -> B
    grid2d_init(grid_words, A, B)

start_pass:
    0 -> A
    A -> [cur_bit]
    A -> [cur_x]
    A -> [cur_y]

step_loop:
    [cur_bit] -> A
    TOTAL_BITS -> B
    TSTE A, B
    JMPT pass_done

    ; Bereken x = bit % 32 en y = bit / 32
    [cur_bit] -> A
    GRID_COLS -> B
    MOD A, B
    A -> [cur_x]

    [cur_bit] -> A
    GRID_COLS -> B
    DIV A, B
    A -> [cur_y]

    ; Flip bit op (cur_x, cur_y) en lees actuele waarde in C
    [cur_x] -> A
    [cur_y] -> B
    grid2d_flip(grid_words, A, B)
    grid2d_get(grid_words, A, B, C)

    ; Bepaal kleur op basis van bitwaarde in C
    TSTZ C
    JMPT pixel_is_off

pixel_is_on:
    COLOR_ON -> A
    JMP draw_cell

pixel_is_off:
    COLOR_OFF -> A

draw_cell:
    OUT A VAL

    [cur_x] -> A
    MULI A, CELL_SCALE
    OUT A X_POS

    [cur_y] -> A
    MULI A, CELL_SCALE
    OUT A Y_POS

    PLOT_CMD -> A
    OUT A CMD
    IOSYNC

    ; Korte vertraging
;     0 -> C
;     DELAY_LOOPS -> K
; delay_loop:
;     INC C
;     TSTE C, K
;     JMPF delay_loop

    ; Volgende bit
    [cur_bit] -> A
    INC A
    A -> [cur_bit]
    JMP step_loop

pass_done:
    [pass_num] -> A
    INC A
    A -> [pass_num]
    2 -> B
    TSTE A, B
    JMPF start_pass

done_all:
    1 -> A
    A -> [test_ok]
    HALT
}