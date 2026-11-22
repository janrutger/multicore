; ==============================================================================
;   STERN-Z32 PLATFORM: MINIMAL 1-PRODUCER / 1-CONSUMER QUEUE TEST
; ==============================================================================

MAP {
    MEMORY {
        PROGRAM 1024
        SHARED  1024
        PRIVATE 512
    }
    START main

    CONST QUE_CAP 2
    CONST TARGET_ITEMS 5

    SHARED sum_val 1
    SHARED cons_popped 1
    SHARED next_val 1

    SHARED q_buf 9              ; [0]=lock, [1]=cap, [2]=head, [3]=tail, [4]=count, [5..8]=slots
    SHARED HEAP_BASE 128

   ; --- Vereiste PRIVATE scratch voor QUE macro's ---
    PRIVATE _que_count 1
    PRIVATE _que_cap 1
    PRIVATE _que_idx 1
    PRIVATE _que_item_save 1
    PRIVATE _que_create_save 1

    ; --- Vereiste PRIVATE scratch voor HEAP macro's ---
    PRIVATE _hp_req_size 1
    PRIVATE _hp_scan_ptr 1
    PRIVATE _hp_ret_ptr 1
    PRIVATE _hp_tmp 1

    INCLUDE startTask, waitMatrix, heap_init, malloc, heap_read, heap_write, free, qcreate, qpush, qpop
}

PROGRAM {
main:
    0 -> A
    A -> [q_buf]
    A -> [sum_val]
    A -> [cons_popped]
    10 -> A
    A -> [next_val]

    heap_init(HEAP_BASE, 128)
    qcreate(q_buf, QUE_CAP)

    1 -> L
    startTask(producer_worker, L)

    2 -> L
    startTask(consumer_worker, L)

    waitMatrix()
    HALT

producer_worker:
    0 -> C
    REPEAT C TIMES TARGET_ITEMS {
        [next_val] -> X
        ADDI X, 10
        X -> [next_val]

        1 -> B
        malloc(B)
        heap_write(B, 0, X)

    retry_push:
        qpush(q_buf, B)
        JMPF retry_push
    }

    AUTOCLOSE

consumer_worker:
    0 -> B
    0 -> C
consume_loop:
    [cons_popped] -> A
    TARGET_ITEMS -> L
    TSTE A, L
    JMPT consumer_done

    qpop(q_buf, B)
    JMPF consume_loop

    heap_read(B, 0, X)
    free(B)

    ATOMIC [q_buf] {
        [sum_val] -> A
        ADD A, X
        A -> [sum_val]

        [cons_popped] -> A
        INC A
        A -> [cons_popped]
    }

    JMP consume_loop

consumer_done:
    AUTOCLOSE
}