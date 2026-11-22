; ==============================================================================
;   STERN-Z32 PLATFORM: 2-PRODUCER / 2-CONSUMER QUEUE TEST (6 ITEMS, CAP 3)
; ==============================================================================

MAP {
    MEMORY {
        PROGRAM 1024
        SHARED  1024
        PRIVATE 512
    }
    START main

    CONST QUE_CAP 3
    CONST N_PRODS 2
    CONST N_CONS 2
    CONST ITEMS_PER_PROD 3
    CONST TARGET_ITEMS 6

    SHARED sum_val 1
    SHARED cons_popped 1
    SHARED items_claimed 1
    SHARED next_val 1

    SHARED q_buf 8              ; [0]=lock, [1]=cap, [2]=head, [3]=tail, [4]=count, [5..7]=slots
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

    INCLUDE startTask, waitMatrix, 
    INCLUDE heap_init, malloc, heap_read, heap_write, free,
    INCLUDE qcreate, qpush, qpop
}

PROGRAM {
main:
    0 -> A
    A -> [q_buf]
    A -> [sum_val]
    A -> [cons_popped]
    A -> [items_claimed]
    10 -> A
    A -> [next_val]

    heap_init(HEAP_BASE, 128)
    qcreate(q_buf, QUE_CAP)

    ; Spawn consumers
    1 -> L
    startTask(consumer_worker, L)

    2 -> L
    startTask(consumer_worker, L)

    ; Spawn producers
    3 -> L
    startTask(producer_worker, L)

    4 -> L
    startTask(producer_worker, L)

    waitMatrix()
    HALT

producer_worker:
    0 -> B
    0 -> C
    REPEAT C TIMES ITEMS_PER_PROD {
        ATOMIC [q_buf] {
            [next_val] -> X
            ADDI X, 10
            X -> [next_val]
        }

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
claim_loop:
    ; 0 = niet geclaimd / klaar, 1 = item geclaimd
    0 -> X
    ATOMIC [q_buf] {
        [items_claimed] -> A
        TARGET_ITEMS -> L
        TSTE A, L
        JMPT skip_claim

        INC A
        A -> [items_claimed]
        1 -> X

    skip_claim:
    }

    ; Hier is de ATOMIC-lock altijd weer netjes vrijgegeven
    1 -> L
    TSTE X, L
    JMPF check_done

pop_claimed_item:
    qpop(q_buf, B)
    JMPF pop_claimed_item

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

    JMP claim_loop

check_done:
    [items_claimed] -> A
    TARGET_ITEMS -> L
    TSTE A, L
    JMPT consumer_done
    JMP claim_loop

consumer_done:
    AUTOCLOSE



}