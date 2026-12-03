; --- BOOTSTRAP VECTOR ---
    JMP MAIN
; ------------------------

main:
    LDI A, 0
    LDI I, 0
    LDI M, 0
    STO A, 1172
    LDI A, 128
    LDI B, 128
; --- Start hygiënische macro: grid2d_init (ID: 1) ---
    ; --- START ATOMIC BLOCK (ID: 1) ---
__M1___ATOMIC_ACQUIRE_1:
    LOCK 2552
    SUCCES __M1___ATOMIC_CRIT_1
    JMP __M1___ATOMIC_ACQUIRE_1
__M1___ATOMIC_CRIT_1:
    STO I, 2551
    STO A, 2550
    STO B, 2549
    LDI I, 0
    STO I, 2548
    STO I, 2547
__M1__g2d_init_loop:
    LDM I, 2547
    TSTE I, B
    JMPT __M1__g2d_init_done
    LDM A, 2548
    STX A, 1024
    LDM A, 2550
    LDM I, 2547
    INC I
    STO I, 2547
    JMP __M1__g2d_init_loop
__M1__g2d_init_done:
    LDM A, 2550
    LDM B, 2549
    LDM I, 2551
    UNLOCK 2552
    ; --- END ATOMIC BLOCK ---
; --- Einde macro: grid2d_init ---
    LDI A, 2
    OUT A, 0
    LDI A, 1
    OUT A, 1
    LDI A, 0
    STO A, 1174

bg_row_loop:
    LDM A, 1174
    LDI K, 128
    TSTE A, K
    JMPT bg_done
    LDI A, 0
    STO A, 1173

bg_col_loop:
    LDM A, 1173
    LDI K, 128
    TSTE A, K
    JMPT bg_next_row
    LDM A, 1173
    MULI A, 3
    OUT A, 2
    LDM A, 1174
    MULI A, 3
    OUT A, 3
    LDI A, 2
    OUT A, 5
    IOSYNC
    LDM A, 1173
    INC A
    STO A, 1173
    JMP bg_col_loop

bg_next_row:
    LDM A, 1174
    INC A
    STO A, 1174
    JMP bg_row_loop

bg_done:
    LDI I, 0
    LDI A, 48
    STX A, 1152
    LDI A, 64
    STX A, 1156
    LDI A, 0
    STX A, 1160
    LDI A, 0
    STX A, 1168
    LDI A, 7
    STX A, 1164
    LDI I, 1
    LDI A, 80
    STX A, 1152
    LDI A, 64
    STX A, 1156
    LDI A, 2
    STX A, 1160
    LDI A, 0
    STX A, 1168
    LDI A, 5
    STX A, 1164
    LDI I, 2
    LDI A, 64
    STX A, 1152
    LDI A, 48
    STX A, 1156
    LDI A, 1
    STX A, 1160
    LDI A, 0
    STX A, 1168
    LDI A, 12
    STX A, 1164
    LDI I, 3
    LDI A, 64
    STX A, 1152
    LDI A, 80
    STX A, 1156
    LDI A, 3
    STX A, 1160
    LDI A, 0
    STX A, 1168
    LDI A, 6
    STX A, 1164
    LDI A, 1
    RBOOT A, ANT_WORKER
    LDI A, 2
    RBOOT A, ANT_WORKER
    LDI A, 3
    RBOOT A, ANT_WORKER
    LDI A, 4
    RBOOT A, ANT_WORKER

MASTER_LISTEN_LOOP:
    LDI B, 100
    MSG_PROBE B
    FAIL _SKIP_READ_1
    MSG_OPEN I
    MSG_READ I, A
    MSG_READ I, X
    MSG_READ I, Y
    MSG_CLOSE I
        OUT A, 1
        LD A, X
        OUT A, 2
        LD A, Y
        OUT A, 3
        LDI A, 2
        OUT A, 5
        IOSYNC
_SKIP_READ_1:
    LDI B, 999
    MSG_PROBE B
    FAIL _SKIP_READ_2
    MSG_OPEN I
    MSG_CLOSE I
        INC M
_SKIP_READ_2:
    LDI K, 4
; --- IF STATEMENT START (ID: 3) ---
    TSTE M, K
    JMPF __IF_END_3
    JMP MASTER_DONE
__IF_END_3:
; --- IF STATEMENT END ---
    JMP MASTER_LISTEN_LOOP

MASTER_DONE:
    LDI A, 1
    STO A, 1172
    HALT

ANT_WORKER:
    CPUID A
    DEC A
    STO A, 2559
    LDM I, 2559
    LDX A, 1152
    STO A, 2558
    LDX A, 1156
    STO A, 2557
    LDX A, 1160
    STO A, 2556
    LDX A, 1164
    STO A, 2555
    LDI A, 0
    STO A, 2554

ant_loop:
    LDM A, 2554
    LDI B, 1000
    TSTE A, B
    JMPT ant_done
; --- START ATOMIC BLOCK (ID: 5) ---
__ATOMIC_ACQUIRE_5:
    LOCK 1175
    SUCCES __ATOMIC_CRIT_5
    JMP __ATOMIC_ACQUIRE_5
__ATOMIC_CRIT_5:
    LDM A, 2558
    LDM B, 2557
; --- Start hygiënische macro: grid2d_get (ID: 2) ---
    ; --- START ATOMIC BLOCK (ID: 2) ---
__M2___ATOMIC_ACQUIRE_2:
    LOCK 2546
    SUCCES __M2___ATOMIC_CRIT_2
    JMP __M2___ATOMIC_ACQUIRE_2
__M2___ATOMIC_CRIT_2:
    STO I, 2545
    STO A, 2544
    STO B, 2543
    LD I, B
    LDX C, 1024
    LDI B, 0
__M2__g2d_get_loop:
    TSTE B, A
    JMPT __M2__g2d_get_mask
    SHIFTR C, 1
    INC B
    JMP __M2__g2d_get_loop
__M2__g2d_get_mask:
    ANDI C, 1
    LDM A, 2544
    LDM B, 2543
    LDM I, 2545
    UNLOCK 2546
    ; --- END ATOMIC BLOCK ---
; --- Einde macro: grid2d_get ---
    STO C, 2553
; --- Start hygiënische macro: grid2d_flip (ID: 3) ---
    ; --- START ATOMIC BLOCK (ID: 3) ---
__M3___ATOMIC_ACQUIRE_3:
    LOCK 2542
    SUCCES __M3___ATOMIC_CRIT_3
    JMP __M3___ATOMIC_ACQUIRE_3
__M3___ATOMIC_CRIT_3:
    STO I, 2541
    STO A, 2540
    STO B, 2539
    LDI I, 1
    STO I, 2538
    LDI B, 0
__M3__g2d_flip_shift_loop:
    TSTE B, A
    JMPT __M3__g2d_flip_load_row
    LDM I, 2538
    SHIFTL I, 1
    STO I, 2538
    INC B
    JMP __M3__g2d_flip_shift_loop
__M3__g2d_flip_load_row:
    LDM I, 2539
    LDX A, 1024
    LDM B, 2538
    XOR A, B
    LDM I, 2539
    STX A, 1024
    LDM A, 2540
    LDM B, 2539
    LDM I, 2541
    UNLOCK 2542
    ; --- END ATOMIC BLOCK ---
; --- Einde macro: grid2d_flip ---
    UNLOCK 1175
; --- END ATOMIC BLOCK ---
    TSTZ C
    JMPT was_zero

was_one:
    LDI A, 1
    JMP prep_pixel

was_zero:
    LDM A, 2555

prep_pixel:
    LDM X, 2558
    MULI X, 3
    LDM Y, 2557
    MULI Y, 3
    LDI B, 100
    LDI I, 3
    MSG_START B, I
    MSG_WRITE I, A
    MSG_WRITE I, X
    MSG_WRITE I, Y
    MSG_DONE I
    LDM A, 2556
    LDM C, 2553
    TSTZ C
    JMPT turn_right

turn_left:
    ADDI A, 3
    JMP norm_dir

turn_right:
    ADDI A, 1

norm_dir:
    ANDI A, 3
    STO A, 2556
    LDI K, 0
    TSTE A, K
    JMPT move_right
    LDI K, 1
    TSTE A, K
    JMPT move_down
    LDI K, 2
    TSTE A, K
    JMPT move_left

move_up:
    LDM A, 2557
    SUBI A, 1
    ANDI A, 127
    STO A, 2557
    JMP after_move

move_right:
    LDM A, 2558
    ADDI A, 1
    ANDI A, 127
    STO A, 2558
    JMP after_move

move_down:
    LDM A, 2557
    ADDI A, 1
    ANDI A, 127
    STO A, 2557
    JMP after_move

move_left:
    LDM A, 2558
    SUBI A, 1
    ANDI A, 127
    STO A, 2558

after_move:
    LDM A, 2554
    INC A
    STO A, 2554
    JMP ant_loop

ant_done:
    LDM I, 2559
    LDM A, 2558
    STX A, 1152
    LDM A, 2557
    STX A, 1156
    LDM A, 2556
    STX A, 1160
    LDM A, 2554
    STX A, 1168
    LDI B, 999
    LDI I, 0
    MSG_START B, I
    MSG_DONE I
    SUSPEND