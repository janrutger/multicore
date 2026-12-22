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
    LOCK 2048
    FAIL 11
    LDI I 2049
    ADD I C
    LDX A 0
    TSTZ A
    JMPT 23
    INC C
    LDI A 3
    TSTE C A
    JMPT 38
    JMP 13
    LDI I 2049
    ADD I C
    LDI A 1
    STX A 0
    LDI A 2052
    LDI B 0
    TSTE B C
    JMPT 35
    LDI I 160
    ADD A I
    INC B
    JMP 29
    UNLOCK 2048
    LD B C
    JMP 41
    UNLOCK 2048
    LDI A 0
    LDI B 0
    LD X, A
    LDI I, 0
    ADD I, X
    STX B, 1 ; cpu0 slot_id
    LDI A, 1
    LDI I, 0
    ADD I, X
    STX A, 5 ; init vlag
    LDI A, 0
    LDI I, 0
    ADD I, X
    STX A, 2 ; teller
    LDI B, 4
    LDI I, 0
    ADD I, X
    STX B, 6 ; rep_times init
    LDI I, 0
    ADD I, X
    LDX B, 6 ; rep_times cur
    TSTZ B
    JMPT 90
    LDI I, 0
    ADD I, X
    LDX A, 2 ; teller
    LDI K, 1
    ADD A, K
    LDI I, 0
    ADD I, X
    STX A, 2 ; teller
    LDI I, 0
    ADD I, X
    LDX A, 4 ; som
    LDI I, 0
    ADD I, X
    LDX K, 2 ; teller
    LDI L, 10
    MUL K, L
    ADD A, K
    LDI I, 0
    ADD I, X
    STX A, 4 ; som
    LDI I, 0
    ADD I, X
    LDX B, 6 ; rep_times dec
    DEC B
    LDI I, 0
    ADD I, X
    STX B, 6 ; rep_times next
    JMP 57
    LDI I, 0
    ADD I, X
    LDX A, 2 ; teller
    LDI B, 4
    TSTE A, B
    JMPF 101
    LDI A, 1
    LDI I, 0
    ADD I, X
    STX A, 3 ; status
    JMP 105
    LDI A, 2
    LDI I, 0
    ADD I, X
    STX A, 3 ; status
    LDI I, 0
    ADD I, X
    LDX M, 4 ; som
    LDI I, 0
    ADD I, X
    LDX I, 2 ; teller
    LDI K, 1
    SUB I, K
    STX M, 1024 ; buf[i]
    LDI I, 0
    ADD I, X
    LDX A, 2 ; teller
    LDI K, 1
    SUB A, K
    LDI I, 0
    ADD I, X
    STX A, 2 ; teller
    LDI I, 0
    ADD I, X
    LDX A, 2 ; teller
    LDI B, 1
    TSTG B, A
    JMPF 105
    LDI I, 0
    ADD I, X
    LDX A, 3 ; status
    LDI B, 1
    TSTE A, B
    JMPF 151
    LDI A, 79
    LDI B, 1
    OUT B, 0
    OUT A, 1
    OUT B, 5
    IOSYNC
    LDI B, 10
    LDI C, 20
    LDI A, 3
    LDI K, 2
    OUT K, 0
    OUT A, 1
    OUT B, 2
    OUT C, 3
    OUT K, 5
    IOSYNC
    JMP 171
    LDI I, 0
    ADD I, X
    LDX A, 3 ; status
    LDI B, 1
    TSTG A, B
    JMPF 164
    LDI A, 69
    LDI B, 1
    OUT B, 0
    OUT A, 1
    OUT B, 5
    IOSYNC
    JMP 171
    LDI A, 63
    LDI B, 1
    OUT B, 0
    OUT A, 1
    OUT B, 5
    IOSYNC
    JMP 171
    LDI I, 0
    ADD I, X
    LDX B, 1 ; cpu0 slot_id
    LOCK 2048
    FAIL 174
    LDI I 2049
    ADD I B
    LDI A 0
    STX A 0
    UNLOCK 2048
    HALT
