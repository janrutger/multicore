; ==============================================================================
;   STERN-Z32 PLATFORM: SLOW BIT-GRID FILL DEMO (bit_get + bit_flip + DISPLAY)
;   Laat een 8x4 grid (32 bits in 4 woorden van 8 bits) stap voor stap vollopen
;   en tekent elke bit-flip zichtbaar op het scherm.
; ==============================================================================

; ==============================================================================
;   STERN-Z32 PLATFORM: SLOW BIT-GRID FILL & CLEAR DEMO (2 PASSES)
;   Pass 0: Laat een 32x32 grid stap voor stap vollopen (0 -> 1, groen)
;   Pass 1: Flipped alle bits weer terug (1 -> 0, zwart)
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
    SHARED cur_word 1
    SHARED cur_col 1
    SHARED pass_num 1

    INCLUDE bit_get, bit_flip
}

PROGRAM {
main:
    ; Koppel grafisch device
    GRAPH_DEV -> A
    OUT A DEV

    ; Maak grid_words schoon (32 woorden op 0)
    0 -> I
    32 -> K
clear_words:
    0 -> A
    STX A, grid_words
    INC I
    TSTE I, K
    JMPF clear_words

    ; Start bij pass 0
    0 -> A
    A -> [pass_num]

start_pass:
    ; Reset bit-teller aan het begin van elke pass
    0 -> A
    A -> [cur_bit]
    A -> [cur_word]
    A -> [cur_col]

fill_step_loop:
    [cur_bit] -> A
    TOTAL_BITS -> B
    TSTE A, B
    JMPT pass_done

    ; Bereken rij (cur_word = bit / 32) en kolom (cur_col = bit % 32)
    [cur_bit] -> A
    GRID_COLS -> B
    DIV A, B
    A -> [cur_word]

    [cur_bit] -> A
    GRID_COLS -> B
    MOD A, B
    A -> [cur_col]

    ; Haal huidig woord op uit grid_words[cur_word] in register B
    [cur_word] -> I
    LDX B, grid_words

    ; Bouw bitmasker in I op voor positie cur_col (0..31)
    [cur_col] -> C
    0 -> Z
    1 -> I

shift_mask_loop:
    TSTE Z, C
    JMPT mask_ready
    SHIFTL I, 1
    INC Z
    JMP shift_mask_loop

mask_ready:
    ; Flip bit in woord B (0 -> 1 in pass 0, 1 -> 0 in pass 1)
    XOR B, I

    ; Sla bijgewerkt woord terug op in grid_words[cur_word]
    [cur_word] -> I
    STX B, grid_words

    ; Lees bit terug uit grid_words[cur_word] om kleur te bepalen
    [cur_word] -> I
    LDX A, grid_words
    [cur_col] -> C
    0 -> Z

shift_read_loop:
    TSTE Z, C
    JMPT read_ready
    SHIFTR A, 1
    INC Z
    JMP shift_read_loop

read_ready:
    ANDI A, 1
    TSTZ A
    JMPT pixel_is_off

pixel_is_on:
    COLOR_ON -> A
    JMP draw_cell

pixel_is_off:
    COLOR_OFF -> A

draw_cell:
    OUT A VAL

    [cur_col] -> A
    MULI A, CELL_SCALE
    OUT A X_POS

    [cur_word] -> A
    MULI A, CELL_SCALE
    OUT A Y_POS

    PLOT_CMD -> A
    OUT A CMD
    IOSYNC

    ; Korte vertraging
    0 -> C
    DELAY_LOOPS -> K
delay_loop:
    INC C
    TSTE C, K
    JMPF delay_loop

    ; Volgende bit
    [cur_bit] -> A
    INC A
    A -> [cur_bit]
    JMP fill_step_loop

pass_done:
    ; Controleer of we pass 0 net hebben afgerond
    [pass_num] -> A
    INC A
    A -> [pass_num]
    2 -> B
    TSTE A, B
    JMPF start_pass

done_all:
    HALT
}