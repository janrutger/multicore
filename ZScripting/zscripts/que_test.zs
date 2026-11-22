; ==============================================================================
;   STERN-Z32 PLATFORM: SINGLE-CONTEXT RINGBUFFER QUEUE TEST
; ==============================================================================

MAP {
    MEMORY {
        PROGRAM 1024
        SHARED  1024
        PRIVATE 512
    }
    START main

    CONST QUE_CAP 4

    SHARED sum_val 1
    SHARED q_buf 9              ; [0]=lock, [1]=cap, [2]=head, [3]=tail, [4]=count, [5..8]=slots
    SHARED HEAP_BASE 128
    
    SHARED pop_count 1
    SHARED test_ok 1
    

    ; --- Vereiste PRIVATE scratch voor QUE macro's ---
    PRIVATE _hq_count 1
    PRIVATE _hq_cap 1
    PRIVATE _hq_idx 1
    PRIVATE _hq_item_save 1
    PRIVATE _hq_create_save 1

    ; --- Vereiste PRIVATE scratch voor HEAP macro's ---
    PRIVATE _hp_req_size 1
    PRIVATE _hp_scan_ptr 1
    PRIVATE _hp_ret_ptr 1
    PRIVATE _hp_tmp 1

    INCLUDE heap_init, malloc, heap_read, heap_write, free, qcreate, qpush, qpop
}

PROGRAM {
main:
    0 -> A
    0 -> B
    A -> [sum_val]
    A -> [pop_count]
    A -> [test_ok]
    A -> [q_buf]                ; Zorg dat lock op [q_buf] op 0 start

    heap_init(HEAP_BASE, 128)
    qcreate(q_buf, QUE_CAP)

    ; 1. Lege queue -> moet FALSE geven
    qpop(q_buf, B)
    JMPT fail_test

    ; 2. Vul queue met 4 items (10, 20, 30, 40)
    0 -> C
    10 -> L
    REPEAT C TIMES 4 {
        1 -> B
        malloc(B)
        heap_write(B, 0, L)
        qpush(q_buf, B)
        JMPF fail_test
        ADDI L, 10
    }

    ; 3. 5e push op volle queue -> moet FALSE geven en B intact laten voor free(B)
    1 -> B
    malloc(B)
    99 -> X
    heap_write(B, 0, X)
    qpush(q_buf, B)
    JMPT fail_test
    free(B)

    ; 4. Pop 2 items (verwacht 10 en 20 -> som 30) en geef vrij
    0 -> C
    REPEAT C TIMES 3 {
        qpop(q_buf, B)
        JMPF fail_test
        heap_read(B, 0, X)
        free(B)

        [sum_val] -> A
        ADD A, X
        A -> [sum_val]

        [pop_count] -> A
        INC A
        A -> [pop_count]
    }

    ; 5. Push nog 3 items (50, 60, 70) -> test wrap-around over head/tail
    0 -> C
    50 -> L
    REPEAT C TIMES 3 {
        1 -> B
        malloc(B)
        heap_write(B, 0, L)
        qpush(q_buf, B)
        JMPF fail_test
        ADDI L, 10
    }

    ; 6. Pop resterende 5 items (30, 40, 50, 60, 70 -> som 250; totaal sum_val = 280, pop_count = 7)
    0 -> C
    REPEAT C TIMES 5 {
        qpop(q_buf, B)
        JMPF fail_test
        heap_read(B, 0, X)
        free(B)

        [sum_val] -> A
        ADD A, X
        A -> [sum_val]

        [pop_count] -> A
        INC A
        A -> [pop_count]
    }

    ; 7. Queue moet nu weer leeg zijn -> qpop moet FALSE geven
    qpop(q_buf, B)
    JMPT fail_test

    1 -> A
    A -> [test_ok]
    HALT

fail_test:
    -1 -> A
    A -> [test_ok]
    HALT
}