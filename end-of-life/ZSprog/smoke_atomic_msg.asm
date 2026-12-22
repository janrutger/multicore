; --- init registers ---
LDI I 0
LDI A 0
LDI B 0
LDI C 0
LDI K 0
LDI L 0
LDI M 0
LDI X 0
LDI Y 0
LDI Z 0

; --- SHARED init: addr 2048 = counter (0), addr 2049 = lockword (0) ---
LDI A 0
STO A 2048
STO A 2049

; --- Spawn worker context met lock-adres 2049 in Z ---
LDI Z 2049
_spawn_retry:
RCONTEXT Z _ctx_worker
SUCCES _spawn_ok
CONTEXT Z _ctx_worker
SUCCES _spawn_ok
JMP _spawn_retry

_spawn_ok:
; --- Poll op bericht type 20 ---
_poll_loop:
LDI A 20
MSG_PROBE A
SUCCES _msg_got
JMP _poll_loop

_msg_got:
MSG_OPEN B
MSG_READ B, A
MSG_CLOSE B

; --- Print 'A' (65) en HALT ---
LDI A 65
LDI K 1
OUT K 0
OUT A 1
LDI K 1
OUT K 5
IOSYNC

_halt_sync:
ALLSYNC _halt_sync
HALT

; --- Worker context: Z bevat lock-adres (2049) ---
_ctx_worker:
LDI L 0
ADD L Z

_lock_try:
LOCKP L
SUCCES _in_crit
JMP _lock_try

_in_crit:
LDM A 2048
INC A
STO A 2048
UNLOCKP L

; --- Stuur bericht type 20 met waarde uit A ---
LDI A 20
LDI C 1
MSG_START A, C
LDM A 2048
MSG_WRITE C, A
MSG_DONE C

AUTOCLOSE