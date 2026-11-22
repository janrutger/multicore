; ==============================================================================
;   STERN-Z32 PLATFORM: MULTI-PRODUCER QUEUE & HEAP TEST
; ==============================================================================

MAP {
    MEMORY {
        PROGRAM 1024
        SHARED  1024
        PRIVATE 512
    }
    START main

    CONST QUE_CAP 4
    CONST ITEMS_PER_PROD 4

    SHARED prod_pushed 1
    SHARED prod_failed 1

    SHARED q_buf 9              ; [0]=lock, [1]=cap, [2]=head, [3]=tail, [4]=count, [5..8]=slots
    SHARED HEAP_BASE 128

    
    SHARED prod_done 1
    SHARED next_val 1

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

    INCLUDE startTask, heap_init, malloc, heap_write, free, qcreate, qpush
}

PROGRAM {
main:
    0 -> A
    A -> [q_buf]
    A -> [prod_pushed]
    A -> [prod_failed]
    A -> [prod_done]
    10 -> A
    A -> [next_val]

    heap_init(HEAP_BASE, 128)
    qcreate(q_buf, QUE_CAP)

    ; Spawn 3 producers (arg = producer-id 1, 2, 3)
    1 -> L
    startTask(producer_worker, L)

    2 -> L
    startTask(producer_worker, L)

    3 -> L
    startTask(producer_worker, L)

wait_producers:
    [prod_done] -> A
    3 -> B
    TSTE A, B
    JMPT finish
    JMP wait_producers

finish:
    HALT

producer_worker:
    ; L bevat bij start het argument (producer-id)
    0 -> C
    REPEAT C TIMES ITEMS_PER_PROD {
        ; Genereer uniek testgetal in X (atomair via [q_buf] of eigen lock; hier simpel via [q_buf])
        ATOMIC [q_buf] {
            [next_val] -> X
            ADDI X, 10
            X -> [next_val]
        }

        1 -> B
        malloc(B)
        heap_write(B, 0, X)

        qpush(q_buf, B)
        JMPF push_was_full

        ATOMIC [q_buf] {
            [prod_pushed] -> A
            INC A
            A -> [prod_pushed]
        }
        JMP next_item

    push_was_full:
        ; Queue zat vol: blok weer vrijgeven en failed-teller verhogen
        free(B)
        ATOMIC [q_buf] {
            [prod_failed] -> A
            INC A
            A -> [prod_failed]
        }

    next_item:
    }

    ATOMIC [q_buf] {
        [prod_done] -> A
        INC A
        A -> [prod_done]
    }

    AUTOCLOSE
}