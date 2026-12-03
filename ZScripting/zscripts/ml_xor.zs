MAP {
    MEMORY {
        PROGRAM 1024
        SHARED  1024
        PRIVATE 512
    }

    START eval_main

    CONST SCALE 1000
    CONST HALF  500
    CONST THRESHOLD 500
    CONST Q_CAP 32

    ; --- EERSTE 4 ADDRESSEN VAN SHARED: MIJLPAAL-RONDES (25%, 50%, 75%, 100%) ---
    SHARED milestone_25 1
    SHARED milestone_50 1
    SHARED milestone_75 1
    SHARED milestone_100 1

    ; --- GEDEELDE XOR-NETWERKGEWICHTEN (2 -> 2 hidden -> 1 output) ---
    SHARED w_ih 4
    SHARED b_h  2
    SHARED w_ho 2
    SHARED b_o  1

    SHARED lock_weights 1
    SHARED sim_stop_flag 1

    ; Ringbuffer: 5 headerwoorden + Q_CAP items
    SHARED sample_q 37

    ; --- PRIVATE VARIABELEN PER CPU ---
    PRIVATE SEED 1
    PRIVATE round_cnt 1
    PRIVATE correct_cnt 1
    PRIVATE cur_x0 1
    PRIVATE cur_x1 1
    PRIVATE cur_target 1
    PRIVATE h0 1
    PRIVATE h1 1
    PRIVATE out_val 1
    PRIVATE err_val 1
    PRIVATE dh0 1
    PRIVATE dh1 1

    INCLUDE fmul_round, rand, qcreate, qpush, qpop
}


PROGRAM {
; =====================================================================
; CPU 0: EVALUATOR & DATA-GENERATOR (100 vragen per ronde)
; =====================================================================
eval_main:
    0 -> Z
    0 -> I
    Z -> [milestone_25]
    Z -> [milestone_50]
    Z -> [milestone_75]
    Z -> [milestone_100]
    Z -> [sim_stop_flag]
    1 -> A
    A -> [round_cnt]

    0 -> C
    0 -> B
    0 -> K 
    0 -> L


    ; Startgewichten
    0 -> I
    500 -> A
    STX A, w_ih
    1 -> I
    -600 -> A
    STX A, w_ih
    2 -> I
    -600 -> A
    STX A, w_ih
    3 -> I
    500 -> A
    STX A, w_ih

    0 -> I
    -100 -> A
    STX A, b_h
    1 -> I
    -100 -> A
    STX A, b_h

    0 -> I
    700 -> A
    STX A, w_ho
    1 -> I
    700 -> A
    STX A, w_ho

    -200 -> A
    A -> [b_o]

    qcreate(sample_q, Q_CAP)
    12345 -> A
    A -> [SEED]

    1 -> A
    RBOOT A, trainer_main

round_loop:
    0 -> Z
    Z -> [correct_cnt]
    ; 100 -> M
    5 -> M
    0 -> Y

question_loop:
    TSTE Y, M
    JMPT eval_round_done

    ; Genereer x0 (0 of 1 in C, geschaald in B)
    rand(A, 30)
    ANDI A, 1
    MATCH A {
        0 -> {
            0 -> C
            0 -> B
        }
        DEFAULT -> {
            1 -> C
            SCALE -> B
        }
    }
    B -> [cur_x0]

    ; Genereer x1 (0 of 1 in K, geschaald in B)
    rand(A, 30)
    ANDI A, 1
    MATCH A {
        0 -> {
            0 -> K
            0 -> B
        }
        DEFAULT -> {
            1 -> K
            SCALE -> B
        }
    }
    B -> [cur_x1]

    ; XOR-target = C XOR K
    LD L, C
    XOR L, K
    L -> [cur_target]

    ; Iedere 2e vraag via qpush aanbieden aan trainer (overschrijft I!)
    LD L, Y
    ANDI L, 1
    0 -> Z
    IF (L == Z) TRUE {
        LD A, C
        SHIFTL A, 2
        LD B, K
        SHIFTL B, 1
        XOR A, B
        [cur_target] -> L
        XOR A, L
        qpush(sample_q, A)
    }

    ; --- FORWARD PASS VOOR EVALUATIE ---
    ATOMIC [lock_weights] {
        ; h0 = ReLU(x0*w00 + x1*w10 + b_h[0])
        0 -> I
        [cur_x0] -> A
        LDX B, w_ih
        fmul_round(A, B, SCALE, HALF)

        2 -> I
        [cur_x1] -> C
        LDX K, w_ih
        fmul_round(C, K, SCALE, HALF)
        ADD A, C

        0 -> I
        LDX L, b_h
        ADD A, L
        0 -> Z
        MATCH {
            (A > Z) TRUE -> {
                A -> [h0]
            }
            DEFAULT -> {
                Z -> [h0]
            }
        }

        ; h1 = ReLU(x0*w01 + x1*w11 + b_h[1])
        1 -> I
        [cur_x0] -> A
        LDX B, w_ih
        fmul_round(A, B, SCALE, HALF)

        3 -> I
        [cur_x1] -> C
        LDX K, w_ih
        fmul_round(C, K, SCALE, HALF)
        ADD A, C

        1 -> I
        LDX L, b_h
        ADD A, L
        0 -> Z
        MATCH {
            (A > Z) TRUE -> {
                A -> [h1]
            }
            DEFAULT -> {
                Z -> [h1]
            }
        }

        ; out = h0*w_ho[0] + h1*w_ho[1] + b_o
        0 -> I
        [h0] -> A
        LDX B, w_ho
        fmul_round(A, B, SCALE, HALF)

        1 -> I
        [h1] -> C
        LDX K, w_ho
        fmul_round(C, K, SCALE, HALF)
        ADD A, C
        [b_o] -> L
        ADD A, L
        A -> [out_val]
    }

    ; Voorspelling (0 of 1) vergelijken met [cur_target]
    THRESHOLD -> B
    [out_val] -> A
    MATCH {
        (A > B) TRUE -> {
            1 -> A
        }
        DEFAULT -> {
            0 -> A
        }
    }

    [cur_target] -> B
    IF (A == B) TRUE {
        [correct_cnt] -> C
        INC C
        C -> [correct_cnt]
    }

    INC Y
    JMP question_loop

eval_round_done:
    [correct_cnt] -> A
    [round_cnt] -> L
    0 -> Z

    ; 100% gehaald? Dan alle lagere mijlpalen (indien nog 0) + 100% vastleggen en stoppen
    100 -> B
    IF (A == B) TRUE {
        [milestone_25] -> K
        IF (K == Z) TRUE {
            L -> [milestone_25]
        }
        [milestone_50] -> K
        IF (K == Z) TRUE {
            L -> [milestone_50]
        }
        [milestone_75] -> K
        IF (K == Z) TRUE {
            L -> [milestone_75]
        }
        [milestone_100] -> K
        IF (K == Z) TRUE {
            L -> [milestone_100]
        HALT                        ; DEBUG HALT
        }

        1 -> K
        K -> [sim_stop_flag]
        HALT
    }

    74 -> B
    IF (A > B) TRUE {
        [milestone_25] -> K
        IF (K == Z) TRUE {
            L -> [milestone_25]
        }
        [milestone_50] -> K
        IF (K == Z) TRUE {
            L -> [milestone_50]
        }
        [milestone_75] -> K
        IF (K == Z) TRUE {
            L -> [milestone_75]
        }
        JMP next_round
    }

    49 -> B
    IF (A > B) TRUE {
        [milestone_25] -> K
        IF (K == Z) TRUE {
            L -> [milestone_25]
        }
        [milestone_50] -> K
        IF (K == Z) TRUE {
            L -> [milestone_50]
        }
        JMP next_round
    }

    24 -> B
    IF (A > B) TRUE {
        [milestone_25] -> K
        IF (K == Z) TRUE {
            L -> [milestone_25]
        }
    }

next_round:
    INC L
    L -> [round_cnt]
    JMP round_loop


; =====================================================================
; CPU 1: TRAINER (Forward + Volledige Backpropagation op XOR)
; =====================================================================
trainer_main:

trainer_loop:
    0 -> I
    0 -> Z

    0 -> B
    0 -> K
    0 -> L 

    [sim_stop_flag] -> A
    IF (A > Z) TRUE {
        HALT
    }

    ; qpop overschrijft I
    qpop(sample_q, A)
    JMPF trainer_loop

    0 -> Z

    ; Unpack bit2=x0, bit1=x1, bit0=target
    LD L, A
    ANDI L, 1
    L -> [cur_target]

    LD B, A
    SHIFTR B, 1
    ANDI B, 1
    MATCH B {
        0 -> {
            0 -> B
        }
        DEFAULT -> {
            SCALE -> B
        }
    }
    B -> [cur_x1]

    SHIFTR A, 2
    ANDI A, 1
    MATCH A {
        0 -> {
            0 -> A
        }
        DEFAULT -> {
            SCALE -> A
        }
    }
    A -> [cur_x0]

    ATOMIC [lock_weights] {
        ; --- 1. FORWARD PASS ---
        0 -> I
        [cur_x0] -> A
        LDX B, w_ih
        fmul_round(A, B, SCALE, HALF)

        2 -> I
        [cur_x1] -> C
        LDX K, w_ih
        fmul_round(C, K, SCALE, HALF)
        ADD A, C

        0 -> I
        LDX L, b_h
        ADD A, L
        0 -> Z
        MATCH {
            (A > Z) TRUE -> {
                A -> [h0]
            }
            DEFAULT -> {
                Z -> [h0]
            }
        }

        1 -> I
        [cur_x0] -> A
        LDX B, w_ih
        fmul_round(A, B, SCALE, HALF)

        3 -> I
        [cur_x1] -> C
        LDX K, w_ih
        fmul_round(C, K, SCALE, HALF)
        ADD A, C

        1 -> I
        LDX L, b_h
        ADD A, L
        0 -> Z
        MATCH {
            (A > Z) TRUE -> {
                A -> [h1]
            }
            DEFAULT -> {
                Z -> [h1]
            }
        }

        0 -> I
        [h0] -> A
        LDX B, w_ho
        fmul_round(A, B, SCALE, HALF)

        1 -> I
        [h1] -> C
        LDX K, w_ho
        fmul_round(C, K, SCALE, HALF)
        ADD A, C
        [b_o] -> L
        ADD A, L
        A -> [out_val]

        ; --- 2. FOUT & OUTPUT-LAAG UPDATE ---
        [cur_target] -> B
        MULI B, SCALE
        SUB B, A
        B -> [err_val]

        ; b_o += (err >> 4)
        LD C, B
        SHIFTR C, 4
        ADD L, C
        L -> [b_o]

        ; w_ho[0] += (fmul(h0, err) >> 4)
        0 -> I
        [h0] -> A
        [err_val] -> B
        fmul_round(A, B, SCALE, HALF)
        SHIFTR A, 4
        0 -> I
        LDX K, w_ho
        ADD K, A
        0 -> I
        STX K, w_ho

        ; w_ho[1] += (fmul(h1, err) >> 4)
        1 -> I
        [h1] -> A
        [err_val] -> B
        fmul_round(A, B, SCALE, HALF)
        SHIFTR A, 4
        1 -> I
        LDX K, w_ho
        ADD K, A
        1 -> I
        STX K, w_ho

        ; --- 3. HIDDEN-LAAG FOUT & UPDATE ---
        0 -> Z
        [h0] -> A
        MATCH {
            (A > Z) TRUE -> {
                0 -> I
                LDX B, w_ho
                [err_val] -> C
                fmul_round(C, B, SCALE, HALF)
                C -> [dh0]
            }
            DEFAULT -> {
                Z -> [dh0]
            }
        }

        0 -> Z
        [h1] -> A
        MATCH {
            (A > Z) TRUE -> {
                1 -> I
                LDX B, w_ho
                [err_val] -> C
                fmul_round(C, B, SCALE, HALF)
                C -> [dh1]
            }
            DEFAULT -> {
                Z -> [dh1]
            }
        }

        ; b_h[0] += (dh0 >> 4) en b_h[1] += (dh1 >> 4)
        0 -> I
        LDX K, b_h
        [dh0] -> A
        SHIFTR A, 4
        ADD K, A
        0 -> I
        STX K, b_h

        1 -> I
        LDX K, b_h
        [dh1] -> A
        SHIFTR A, 4
        ADD K, A
        1 -> I
        STX K, b_h

        ; w_ih[0] (x0 -> h0)
        0 -> I
        [cur_x0] -> A
        [dh0] -> B
        fmul_round(A, B, SCALE, HALF)
        SHIFTR A, 4
        0 -> I
        LDX K, w_ih
        ADD K, A
        0 -> I
        STX K, w_ih

        ; w_ih[1] (x0 -> h1)
        1 -> I
        [cur_x0] -> A
        [dh1] -> B
        fmul_round(A, B, SCALE, HALF)
        SHIFTR A, 4
        1 -> I
        LDX K, w_ih
        ADD K, A
        1 -> I
        STX K, w_ih

        ; w_ih[2] (x1 -> h0)
        2 -> I
        [cur_x1] -> A
        [dh0] -> B
        fmul_round(A, B, SCALE, HALF)
        SHIFTR A, 4
        2 -> I
        LDX K, w_ih
        ADD K, A
        2 -> I
        STX K, w_ih

        ; w_ih[3] (x1 -> h1)
        3 -> I
        [cur_x1] -> A
        [dh1] -> B
        fmul_round(A, B, SCALE, HALF)
        SHIFTR A, 4
        3 -> I
        LDX K, w_ih
        ADD K, A
        3 -> I
        STX K, w_ih
    }

    JMP trainer_loop
}