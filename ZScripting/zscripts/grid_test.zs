; ==============================================================================
;   TESTPROGRAMMA VOOR grid2d_init, grid2d_get EN grid2d_flip
;   Test op een 32x32 bit-grid (32 woorden in SHARED, 1 woord per rij).
; ==============================================================================

MAP {
    MEMORY {
        PROGRAM 1024
        SHARED  1024
        PRIVATE 512
    }
    START main

    SHARED test_ok 1        ; 0 = nog niet klaar / mislukt, 1 = geslaagd
    SHARED grid_test 32
    

    INCLUDE grid2d_init, grid2d_get, grid2d_flip
}

PROGRAM {
main:
    0 -> A
    0 -> C
    0 -> I
    A -> [test_ok]

    ; 1. Initialiseer 32x32 grid op nul (Ry/Rx_size altijd in een register)
    32 -> A
    32 -> B
    grid2d_init(grid_test, A, B)

    ; Controleer dat (3, 1) bij start 0 is; A (x=3) en B (y=1) moeten intact blijven
    3 -> A
    1 -> B
    grid2d_get(grid_test, A, B, C)
    IF (C ZERO) FALSE {
        JMP fail_test
    }

    ; 2. Flip (3, 1) aan -> verwacht 1, A en B blijven 3 en 1
    grid2d_flip(grid_test, A, B)
    grid2d_get(grid_test, A, B, C)
    1 -> K
    IF (C == K) FALSE {
        JMP fail_test
    }

    ; Controleer dat A nog steeds 3 is en B nog steeds 1
    3 -> K
    IF (A == K) FALSE {
        JMP fail_test
    }
    1 -> K
    IF (B == K) FALSE {
        JMP fail_test
    }

    ; 3. Test randposities: (0, 0) en (31, 7)
    0 -> A
    0 -> B
    grid2d_flip(grid_test, A, B)
    grid2d_get(grid_test, A, B, C)
    1 -> K
    IF (C == K) FALSE {
        JMP fail_test
    }

    31 -> A
    7 -> B
    grid2d_flip(grid_test, A, B)
    grid2d_get(grid_test, A, B, C)
    1 -> K
    IF (C == K) FALSE {
        JMP fail_test
    }

    ; 4. Flip (3, 1) weer uit -> verwacht 0, terwijl (0, 0) en (31, 7) aan blijven
    3 -> A
    1 -> B
    grid2d_flip(grid_test, A, B)
    grid2d_get(grid_test, A, B, C)
    IF (C ZERO) FALSE {
        JMP fail_test
    }

    0 -> A
    0 -> B
    grid2d_get(grid_test, A, B, C)
    1 -> K
    IF (C == K) FALSE {
        JMP fail_test
    }

    ; Alles geslaagd
    1 -> A
    A -> [test_ok]
    HALT

fail_test:
    0 -> A
    A -> [test_ok]
    HALT
}