MAP {
    POOL 160
    SCALE 1000

    CONST IMG_W = 200
    CONST IMG_H = 200
    CONST TOTAL_PIXELS = IMG_W * IMG_H
    CONST STEP_SIZE = 15
    CONST MAX_ITER = 32

    CONST TAG_PIXEL = 201
    CONST TAG_DONE  = 209
    CONST EXPECTED_DONE = 36

    # cursor_state[0] = volgende regel (0..IMG_H)
    # cursor_state[1] = 1 wanneer alle regels zijn uitgedeeld, anders 0
    CONST CURSOR_NEXT_ROW = 0
    CONST CURSOR_EXHAUSTED = 1

    MEMORY {
        PROGRAM 2048
        SHARED  1024
        PRIVATE 512
    }
}

CPU0 {
    DECLARE {
        cursor_state[2]

        px(0)
        py(0)
        color(0)

        done_seen(0)
        pixels_seen(0)
        drain_polls(0)

        draw_x(0)
        draw_y(0)
        draw_col(0)
    }

    cursor_state[0] = 0
    cursor_state[1] = 0

    done_seen = 0
    pixels_seen = 0

    # Start 4 workers op de gedeelde cursor
    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)

    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)

    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)

    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)

    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)

    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)

    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)

    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)

    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)
    mandel_msg_worker(BLOCK:cursor_state)



    

    REPEAT UNTIL (done_seen == EXPECTED_DONE) {
        READ(TAG_PIXEL, px, py, color) {
            pixels_seen = pixels_seen + 1
            IF (color == MAX_ITER) {
                draw_col = 0
            } ELSE {
                draw_col = (color % 15) + 1
                draw_x = px + 220
                draw_y = py + 140
                PLOT(draw_x, draw_y, draw_col)
            }
        }

        READ(TAG_DONE) {
            done_seen = done_seen + 1
        }
    }

    # Drainfase: vang eventuele nakomende pixel-berichten op nadat beide workers TAG_DONE stuurden
    drain_polls = 0
    # REPEAT UNTIL (drain_polls == 64) {
    REPEAT UNTIL ( pixels_seen == TOTAL_PIXELS) {
        READ(TAG_PIXEL, px, py, color) {
            pixels_seen = pixels_seen + 1
            drain_polls = 0
            IF (color == MAX_ITER) {
                draw_col = 0
            } ELSE {
                draw_col = (color % 15) + 1
                draw_x = px + 220
                draw_y = py + 140
                PLOT(draw_x, draw_y, draw_col)
            }
        }
        drain_polls = drain_polls + 1
    }

    PRTC(79)
}

CONTEXT mandel_msg_worker(cur) {
    DECLARE {
        row(0)
        exhausted(0)
        col(0)

        cx(0)
        cy(0)
        zx(0)
        zy(0)
        zx2(0)
        zy2(0)
        norm2(0)
        next_x(0)
        next_y(0)
        iters(0)
        klaar(0)
    }

    exhausted = 0

    REPEAT UNTIL (exhausted == 1) {
        ATOMIC cur {
            row = cur[0]
            IF (row > IMG_H) {
                exhausted = 1
                cur[1] = 1
            } ELSE {
                IF (row == IMG_H) {
                    exhausted = 1
                    cur[1] = 1
                } ELSE {
                    cur[0] = row + 1
                }
            }
        }

        IF (exhausted == 0) {
            cy = (row * STEP_SIZE) - 1500
            col = 0

            REPEAT UNTIL (col == IMG_W) {
                cx = (col * STEP_SIZE) - 2000
                zx = 0
                zy = 0
                iters = 0
                klaar = 0

                REPEAT UNTIL (klaar == 1) {
                    zx2 = mulFP(zx, zx)
                    zy2 = mulFP(zy, zy)
                    norm2 = zx2 + zy2

                    IF (norm2 > 4000) {
                        klaar = 1
                    } ELSE {
                        next_x = (zx2 - zy2) + cx
                        next_y = mulFP(2 * zx, zy) + cy
                        zx = next_x
                        zy = next_y
                        iters = iters + 1

                        IF (iters == MAX_ITER) {
                            klaar = 1
                        }
                    }
                }

                WRITE(TAG_PIXEL, col, row, iters)
                col = col + 1
            }
        }
    }

    WRITE(TAG_DONE)
}