# SternZ32 Context Bundle

Root: `/home/janrutger/git/Multicore/SternZ32A`

## Bestanden
- `CIUbusV2r1.py`
- `ExecuterZ32AV2r2.py`
- `IOcontroller.py`
- `InmosZ32A.py`
- `InmosZ32NT.py`
- `SternZ32A.py`
- `assemblerV2.py`
- `frontpanelZ32G.py`
- `frontpanelZ32NT.py`
- `graphDisplay.py`
- `graphDisplayNT.py`
- `memoryMMU.py`
- `opcodes.py`
- `postmortem_debugger.py`
- `sternZ32_bundele.md`
- `sternz32_hardware_guide.md`
- `tekstdisplay.py`
- `tekstdisplayNT.py`
- `tools/bundel_script.py`
- `ucore.py`

## Recente wijzigingen
### git status --short
```text
M SternZ32A/CIUbusV2r1.py
 M SternZ32A/ExecuterZ32AV2r2.py
 M SternZ32A/IOcontroller.py
 M SternZ32A/SternZ32A.py
 M SternZ32A/memoryMMU.py
?? SternZ32A/InmosZ32NT.py
?? SternZ32A/frontpanelZ32NT.py
?? SternZ32A/graphDisplayNT.py
?? SternZ32A/sternZ32_bundele.md
?? SternZ32A/tekstdisplayNT.py
?? SternZ32A/tools/
```

### git diff HEAD --stat
```text
SternZ32A/CIUbusV2r1.py       | 2 +-
 SternZ32A/ExecuterZ32AV2r2.py | 2 +-
 SternZ32A/IOcontroller.py     | 4 ++--
 SternZ32A/SternZ32A.py        | 4 ++--
 SternZ32A/memoryMMU.py        | 5 ++++-
 5 files changed, 10 insertions(+), 7 deletions(-)
```

### git diff HEAD
```diff
diff --git a/SternZ32A/CIUbusV2r1.py b/SternZ32A/CIUbusV2r1.py
index 43cba0f..c75e53c 100644
--- a/SternZ32A/CIUbusV2r1.py
+++ b/SternZ32A/CIUbusV2r1.py
@@ -79,5 +79,5 @@ class CIU:
     """
 
-    HIGH_WATERMARK = 12  # Minimaal aantal vrije cores vereist op worker voor ACK
+    HIGH_WATERMARK = 15  # Minimaal aantal vrije cores vereist op worker voor ACK
                          # 15 is de veilgige waarde voor ZScripting, 12 voor ZSprog
     MAILBOX_DEPTH = 512  # Hardware capaciteit FIFO
diff --git a/SternZ32A/ExecuterZ32AV2r2.py b/SternZ32A/ExecuterZ32AV2r2.py
index f2c66e5..91d6c91 100644
--- a/SternZ32A/ExecuterZ32AV2r2.py
+++ b/SternZ32A/ExecuterZ32AV2r2.py
@@ -390,5 +390,5 @@ def _h_context(master_cpu, target, reg1, arg2):
 
     # Check high-watermark
-    if len(master_cpu.free_cores) < 12:     # 15 is de veilgige waarde voor ZScripting, 12 voor ZSprog
+    if len(master_cpu.free_cores) < 15:     # 15 is de veilgige waarde voor ZScripting, 12 voor ZSprog
         target.status = 0
         target.fsm_state = 'FETCH'
diff --git a/SternZ32A/IOcontroller.py b/SternZ32A/IOcontroller.py
index 5b2f1da..610af34 100644
--- a/SternZ32A/IOcontroller.py
+++ b/SternZ32A/IOcontroller.py
@@ -2,6 +2,6 @@ import tkinter as tk
 import sys
 
-from tekstdisplay  import textDisplay 
-from graphDisplay  import GraphicalDisplay
+from tekstdisplayNT  import textDisplay 
+from graphDisplayNT  import GraphicalDisplay
 
 class IOController:
diff --git a/SternZ32A/SternZ32A.py b/SternZ32A/SternZ32A.py
index 86bcab4..84dcefc 100644
--- a/SternZ32A/SternZ32A.py
+++ b/SternZ32A/SternZ32A.py
@@ -8,6 +8,6 @@ import tkinter as tk
 import random
 from assemblerV2 import assemble
-from frontpanelZ32G import FrontPanel
-from InmosZ32A import CPU
+from frontpanelZ32NT import FrontPanel
+from InmosZ32NT import CPU
 from IOcontroller import IOController
 from postmortem_debugger import PostMortemDebugger
diff --git a/SternZ32A/memoryMMU.py b/SternZ32A/memoryMMU.py
index 18c9404..888c4b2 100644
--- a/SternZ32A/memoryMMU.py
+++ b/SternZ32A/memoryMMU.py
@@ -128,5 +128,8 @@ class MMU:
                 # Een ANDERE CPU was in deze klokcyclus al eerder met schrijven naar dit blok!
                 self.stats["stalls"] += 1
-                # print(f"Adres {adres} is locked, stalling to next tick")
+                # print(
+                #     f"[MMU STALL] cpu={cpu_id} owner={owner} "
+                #     f"adres={adres} offset={offset} block={block_id}"
+                # )
                 return "STALL"
 

```

## `CIUbusV2r1.py`
```py
from ExecuterZ32AV2r2 import HardwareContext

# --- CIU PACKET OPCODES ---
CMD_CONTEXT = 1          # Remote Context Injection (RCONTEXT)
CMD_BOOT = 2             # Remote CPU Boot / Wakeup
CMD_SYNC = 3             # Barrier Query (ALLSYNC)
CMD_MSG_RESERVE = 4      # Remote Mailbox: Reserveer schrijfslot
CMD_MSG_WRITE_DATA = 5   # Remote Mailbox: Schrijf datawoord
CMD_MSG_VALIDATE = 6     # Remote Mailbox: Zet status op VALID


class CIUBus:
    """Representeert de gedeelde CIU Interconnect Bus op het mainboard.
    Iedere CPU koppelt zijn CIU aan deze bus.
    """

    def __init__(self):
        self.nodes = {}  # Map van cpu_id -> ciu_instance
        self.rr_pointer = 0    # Hardware Round-Robin pointer voor eerlijke werklastverdeling

    def attach(self, ciu):
        """Koppelt een CIU aan de bus."""
        cpu_id = getattr(ciu.cpu, 'ID', None)
        if cpu_id is not None:
            self.nodes[cpu_id] = ciu

    def send_packet(self, target_cpu_id, packet):
        """Punt-naar-punt transmissie via de bus."""
        target_ciu = self.nodes.get(target_cpu_id)
        if target_ciu:
            return target_ciu.receive_packet(packet)
        return False

    def request_round_robin_context(self, sender_ciu, packet):
        """ECHTE ROUND-ROBIN BUS ARBITER:
        Scant alle beschikbare CPU's op de bus, roterend vanaf de laatst succesvolle positie.
        """
        if not self.nodes:
            return False

        cpu_ids = sorted(self.nodes.keys())
        num_nodes = len(cpu_ids)
        my_id = getattr(sender_ciu.cpu, 'ID', None)

        # Scant exact 1 ronde over de bus vanaf de huidige rr_pointer
        for i in range(num_nodes):
            current_idx = (self.rr_pointer + i) % num_nodes
            target_id = cpu_ids[current_idx]

            # Sla de zendende CPU zelf over
            if target_id == my_id:
                continue

            target_ciu = self.nodes[target_id]
            
            # Probeer de context aan te bieden
            if target_ciu.receive_packet(packet):
                # SUCCES! Schuif de Round-Robin pointer op naar de volgende CPU voor de volgende beurt
                self.rr_pointer = (current_idx + 1) % num_nodes
                return True

        return False  # Geen enkele CPU op de bus heeft capaciteit/vrije cores

    def broadcast_sync(self, sender_ciu):
        """Broadcast vraag naar alle ANDERE CPU's op de bus voor ALLSYNC."""
        packet = (CMD_SYNC, 0, 0, 0)
        for cpu_id, ciu in self.nodes.items():
            if ciu == sender_ciu:
                continue
            if not ciu.receive_packet(packet):
                return False  # Zodra één CPU niet idle is, faalt de sync
        return True


class CIU:
    """Channel Interface Unit - Bevindt zich op het CPU-silicon.
    Verbonden met de centrale CIUBus voor directe P2P communicatie
    en voorzien van de hardwarematige 512-slot FIFO Mailbox Controller.
    """

    HIGH_WATERMARK = 15  # Minimaal aantal vrije cores vereist op worker voor ACK
                         # 15 is de veilgige waarde voor ZScripting, 12 voor ZSprog
    MAILBOX_DEPTH = 512  # Hardware capaciteit FIFO

    def __init__(self, cpu, bus=None):
        self.cpu = cpu
        self.bus = bus
        if self.bus:
            self.bus.attach(self)

        # --- FIFO MAILBOX HARDWARE ---
        self.mailbox = [
            {
                "status": "FREE",
                "sender_cpuid": None,
                "msg_size": 0,
                "msg_tag": 0,
                "data": []
            }
            for _ in range(self.MAILBOX_DEPTH)
        ]

        self.write_pointer = 0
        self.read_pointer = 0
        self.active_messages = 0

        # Flow Control
        self.rx_flow_blocked = False
        self.WATERMARK_HIGH = 511
        self.WATERMARK_LOW = 256

        # Transactietabellen
        self.tx_slots = {}
        self.rx_slots = {}

        self.next_tx_id = 1
        self.next_rx_id = 1

    def attach_bus(self, bus):
        """Sluit de CIU achteraf aan op een bus."""
        self.bus = bus
        self.bus.attach(self)

    # =========================================================================
    # BUS-GEBASEERDE FUNCTIONALITEIT (RCONTEXT, RBOOT, ALLSYNC)
    # =========================================================================
    def request_remote_context(self, task_pc, arg_reg, arg_val, target_cpu_id=None):
        my_id = getattr(self.cpu, 'ID', 0)
        packet = (CMD_CONTEXT, arg_reg, arg_val, task_pc, my_id)

        if not self.bus:
            return False

        # 1. Specifieke adressering (Punt-naar-Punt)
        if target_cpu_id is not None:
            return self.bus.send_packet(target_cpu_id, packet)

        # 2. Automatische verdeling via de Echte Round-Robin Bus Arbiter
        return self.bus.request_round_robin_context(self, packet)

    def send_boot_remote(self, target_cpu_id, start_pc):
        """Boot een specifieke CPU via zijn ID over de bus."""
        if self.bus and target_cpu_id in self.bus.nodes:
            my_id = getattr(self.cpu, 'ID', 0)
            packet = (CMD_BOOT, 0, 0, start_pc, my_id)
            return self.bus.send_packet(target_cpu_id, packet)
        return False

    def are_all_neighbors_idle(self):
        """Controleert via de bus of ALLE andere CPU's in ruststand zijn."""
        if not self.bus:
            return True
        return self.bus.broadcast_sync(self)

    # =========================================================================
    # MAILBOX INSTRUCTIES (ZENDER / WRITE API)
    # =========================================================================

    def msg_start(self, rx_msg_tag, ry_msg_size, parent_id):
        my_id = getattr(self.cpu, 'ID', 0)

        # print(f"[DEBUG] msg_start my_id={my_id} parent_id={parent_id} tag={rx_msg_tag} size={ry_msg_size} tx_slots={list(self.tx_slots.keys())}")

        if parent_id == my_id:
            neighbor_ciu = self
        else:
            if not self.bus or parent_id not in self.bus.nodes:
                raise RuntimeError(
                    f"HARD EXIT [UNKNOWN_REMOTE_CPU]: Target CPU {parent_id} "
                    f"is niet aangesloten op de CIU bus."
                )
            neighbor_ciu = self.bus.nodes[parent_id]

        packet = (CMD_MSG_RESERVE, my_id, ry_msg_size, rx_msg_tag)
        remote_write_ptr = neighbor_ciu.receive_packet(packet)

        if remote_write_ptr is False or remote_write_ptr is None:
            return False, 0

        tx_id = self.next_tx_id
        self.next_tx_id = (self.next_tx_id % 65535) + 1

        self.tx_slots[tx_id] = {
            "remote_ciu": neighbor_ciu,
            "write_ptr": remote_write_ptr,
            "offset": 0
        }
        # print(f"[DEBUG] msg_start created tx_id={tx_id} ptr={remote_write_ptr} known={list(self.tx_slots.keys())}")

        return True, tx_id

    def msg_write(self, ry_tx_slot_id, rx_value):
        # print(f"[DEBUG] msg_write tx_id={ry_tx_slot_id} known={list(self.tx_slots.keys())}")
        if ry_tx_slot_id not in self.tx_slots:
            return False


        tx_info = self.tx_slots[ry_tx_slot_id]
        neighbor_ciu = tx_info["remote_ciu"]
        write_ptr = tx_info["write_ptr"]

        packet = (CMD_MSG_WRITE_DATA, write_ptr, rx_value, 0)
        success = neighbor_ciu.receive_packet(packet)

        if success:
            tx_info["offset"] += 1
            return True

        return False

    def msg_done(self, ry_tx_slot_id):
        # print(f"[DEBUG] msg_done tx_id={ry_tx_slot_id} known={list(self.tx_slots.keys())}")
        if ry_tx_slot_id not in self.tx_slots:
            return False


        tx_info = self.tx_slots[ry_tx_slot_id]
        neighbor_ciu = tx_info["remote_ciu"]
        write_ptr = tx_info["write_ptr"]

        packet = (CMD_MSG_VALIDATE, write_ptr, 0, 0)
        success = neighbor_ciu.receive_packet(packet)

        if success:
            del self.tx_slots[ry_tx_slot_id]
            return True

        return False

    # =========================================================================
    # MAILBOX INSTRUCTIES (ONTVANGER / READ API)
    # =========================================================================

    def msg_open(self):
        slot = self.mailbox[self.read_pointer]

        # print("[DEBUG] msg_open")

        if slot["status"] != "VALID":
            return False, 0

        slot["status"] = "READING"

        rx_id = self.next_rx_id
        self.next_rx_id = (self.next_rx_id % 65535) + 1

        self.rx_slots[rx_id] = {
            "fifo_index": self.read_pointer,
            "offset": 0
        }

        self.read_pointer = (self.read_pointer + 1) % self.MAILBOX_DEPTH
        return True, rx_id

    def msg_probe(self, expected_tag):
        # print("[DEBUG] msg_probe")
        slot = self.mailbox[self.read_pointer]
        if slot["status"] == "VALID" and slot["msg_tag"] == expected_tag:
            return True
        return False

    def msg_read(self, ry_read_slot_id):
        # print("[DEBUG] msg_read")
        if ry_read_slot_id not in self.rx_slots:
            return False, 0

        rx_info = self.rx_slots[ry_read_slot_id]
        fifo_idx = rx_info["fifo_index"]
        slot = self.mailbox[fifo_idx]

        if slot["status"] != "READING":
            return False, 0

        offset = rx_info["offset"]
        if offset >= len(slot["data"]):
            return False, 0

        val = slot["data"][offset]
        rx_info["offset"] += 1
        return True, val

    def msg_close(self, ry_read_slot_id):
        # print("[DEBUG] msg_close")
        if ry_read_slot_id not in self.rx_slots:
            return False

        fifo_idx = self.rx_slots[ry_read_slot_id]["fifo_index"]

        self.mailbox[fifo_idx]["status"] = "FREE"
        self.mailbox[fifo_idx]["data"] = []
        self.mailbox[fifo_idx]["sender_cpuid"] = None
        self.mailbox[fifo_idx]["msg_size"] = 0
        self.mailbox[fifo_idx]["msg_tag"] = 0

        if self.active_messages > 0:
            self.active_messages -= 1

        if self.rx_flow_blocked and self.active_messages <= self.WATERMARK_LOW:
            self.rx_flow_blocked = False

            cpu_id = getattr(self.cpu, 'ID', '?')
            print(
                f"\033[32m[CIU INFO    CPU {cpu_id}] ✅ Low Watermark bereikt "
                f"({self.active_messages}/{self.MAILBOX_DEPTH} slots bezet). "
                f"Flow Control opgeheven: inkomende berichten worden weer toegelaten!\033[0m"
            )

        del self.rx_slots[ry_read_slot_id]
        return True

    # =========================================================================
    # CIU PAKKET AFHANDELING
    # =========================================================================

    def receive_packet(self, packet):
        cmd, arg_reg, arg_val, target_pc, *extra = packet 

        if cmd == CMD_CONTEXT:
            # HIGH_WATERMARK aantal vrije cores vereist op worker voor ACK
            # 15 is de veilgige waarde voor ZScripting, 12 voor ZSprog
            if len(self.cpu.free_cores) < self.HIGH_WATERMARK:
            # if len(self.cpu.contexts) >= 3:                   # For debug purpose
                return False
            if self.cpu.fsm_state != "WAIT_FOR_WORK":
                return False

            source_cpu_id = extra[0] if extra else getattr(self.cpu, 'ID', 0)
            nieuwe_ctx = HardwareContext(
                self.cpu,
                source_reg=arg_reg,
                direct_value=arg_val,
                parent_cpu_id=source_cpu_id
            )
            nieuwe_ctx.PC = target_pc
            nieuwe_ctx.fsm_state = "FETCH"
            self.cpu.contexts.append(nieuwe_ctx)
            return True

        elif cmd == CMD_BOOT:
            if self.cpu.fsm_state not in ["WAIT_FOR_WORK", "HALT"]:
                return False
            if len(self.cpu.free_cores) < self.HIGH_WATERMARK:
                self.cpu.fsm_state = "HALT"
                return False

            if extra:
                self.cpu.parent_id = extra[0]

            self.cpu.PC = target_pc
            self.cpu.fsm_state = "FETCH"
            return True

        elif cmd == CMD_SYNC:
            return len(self.cpu.contexts) == 0

        elif cmd == CMD_MSG_RESERVE:
            sender_cpuid = arg_reg
            msg_size     = arg_val
            msg_tag      = target_pc

            if self.rx_flow_blocked:
                return False

            if self.active_messages >= self.WATERMARK_HIGH:
                self.rx_flow_blocked = True

                # --- DIAGNOSTISCHE WAARSCHUWING ---
                cpu_id = getattr(self.cpu, 'ID', '?')
                print(
                    f"\033[33m[CIU WARNING CPU {cpu_id}] ⚠️ High Watermark bereikt "
                    f"({self.active_messages}/{self.MAILBOX_DEPTH} slots bezet). "
                    f"Flow Control geactiveerd: inkomende berichten worden tijdelijk gestald!\033[0m"
                )

            if self.active_messages >= self.MAILBOX_DEPTH:
                raise RuntimeError(f"HARD EXIT [FIFO_OVERFLOW]: CPU {getattr(self.cpu, 'ID', '?')}")

            if self.mailbox[self.write_pointer]["status"] != "FREE":
                raise RuntimeError(f"HARD EXIT [POINTER_COLLISION]: CPU {getattr(self.cpu, 'ID', '?')}")

            reserved_ptr = self.write_pointer
            self.mailbox[reserved_ptr]["status"]       = "WRITING"
            self.mailbox[reserved_ptr]["sender_cpuid"] = sender_cpuid
            self.mailbox[reserved_ptr]["msg_size"]     = msg_size
            self.mailbox[reserved_ptr]["msg_tag"]      = msg_tag
            self.mailbox[reserved_ptr]["data"]         = []

            self.active_messages += 1
            self.write_pointer = (self.write_pointer + 1) % self.MAILBOX_DEPTH

            return reserved_ptr

        elif cmd == CMD_MSG_WRITE_DATA:
            write_ptr = arg_reg
            value     = arg_val

            slot = self.mailbox[write_ptr]
            if slot["status"] != "WRITING":
                return False

            slot["data"].append(value)
            return True

        elif cmd == CMD_MSG_VALIDATE:
            write_ptr = arg_reg
            slot = self.mailbox[write_ptr]

            if slot["status"] == "WRITING":
                slot["status"] = "VALID"

            return True

        return False
```

## `ExecuterZ32AV2r2.py`
```py
# Importeer de STERN-boekhouding uit het andere bestand
from opcodes import Op, FORMAT_ZERO, FORMAT_ONE_ADDR, FORMAT_ONE_REG, FORMAT_TWO_REG_REG, FORMAT_TWO_REG_VAL

class HardwareContext:
    def __init__(self, master_cpu, source_reg, direct_value=None, parent_cpu_id=None):
        self.parent_id = parent_cpu_id
        self.memory    = master_cpu.memory
        self.cores     = master_cpu.cores
        self.registers = {i: None for i in range(10)}

        # Lokale statusvlag per hardware-context
        self.status = 1

        if direct_value is not None:
            source_value = direct_value
        else:
            source_core_id = master_cpu.registers[source_reg]
            if source_core_id is None:
                raise RuntimeError(
                    f"Hardware Fault: Register {source_reg} bevat geen geldige ucore-wijzer!"
                )
            source_value = master_cpu.cores[source_core_id].value

        if not master_cpu.free_cores:
            master_cpu.status = 0
        else:
            allocated_core_id = master_cpu.free_cores.popleft()
            master_cpu.status = 1

            target_core = master_cpu.cores[allocated_core_id]
            target_core.value = source_value
            target_core.coreStatus = "VALID"
            target_core.upc = 0
            target_core.status = True
            target_core.work = 0
            target_core.transfer = 0
            target_core.sign_v = 0
            target_core.sign_w = 0

            self.registers[source_reg] = allocated_core_id

            self.fsm_state = "FETCH"
            self.MIR = None
            self.PC = 0
            self.decoded_opcode = 0
            self.decoded_reg1 = 0
            self.decoded_arg2 = 0
            self.last_test_core = None


# =========================================================================
# HELPER FUNCTIES VOOR UCORE REKENINSTRUCTIES
# =========================================================================

def _exec_binary_ucore(master_cpu, target, op_name, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
    core_id = master_cpu.free_cores.popleft()
    src1_core = target.registers[reg1]
    src2_core = target.registers[arg2]
    master_cpu.cores[core_id].dispatch(op_name, arg1=src1_core, arg2=src2_core)
    target.registers[reg1] = core_id
    target.fsm_state = 'FETCH'

def _exec_imm_ucore(master_cpu, target, op_name, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
    core_id = master_cpu.free_cores.popleft()
    src1_core = target.registers[reg1]
    master_cpu.cores[core_id].transfer = arg2
    master_cpu.cores[core_id].dispatch(op_name, arg1=src1_core, arg2=None)
    target.registers[reg1] = core_id
    target.fsm_state = 'FETCH'


# =========================================================================
# HANDLERS PER INSTRUCTIE (DISPATCH TARGETS)
# =========================================================================

# --- COMPUTE & DATA TRANSFER HANDLERS ---
def _h_ldi(master_cpu, target, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
    core_id = master_cpu.free_cores.popleft()
    master_cpu.cores[core_id].transfer = arg2
    master_cpu.cores[core_id].dispatch('ldv')
    target.registers[reg1] = core_id
    target.fsm_state = 'FETCH'

def _h_ld(master_cpu, target, reg1, arg2):
    _exec_binary_ucore(master_cpu, target, 'ld', reg1, arg2)

def _h_cpu_id(master_cpu, target, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
    core_id = master_cpu.free_cores.popleft()
    master_cpu.cores[core_id].transfer = master_cpu.ID
    master_cpu.cores[core_id].dispatch('ldv')
    target.registers[reg1] = core_id
    target.fsm_state = 'FETCH'

def _h_pid(master_cpu, target, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
    core_id = master_cpu.free_cores.popleft()
    parent_id_value = target.parent_id if target.parent_id is not None else master_cpu.ID
    master_cpu.cores[core_id].transfer = parent_id_value
    master_cpu.cores[core_id].dispatch('ldv')
    target.registers[reg1] = core_id
    target.fsm_state = 'FETCH'

def _h_ldm(master_cpu, target, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
    core_id = master_cpu.free_cores.popleft()
    mem_value = master_cpu.memory.memRead(arg2, master_cpu.ID)
    master_cpu.cores[core_id].transfer = mem_value
    master_cpu.cores[core_id].dispatch('ldv')
    target.registers[reg1] = core_id
    target.fsm_state = 'FETCH'

def _h_ldx(master_cpu, target, reg1, arg2):
    index_core = target.registers[0]
    if index_core is not None and master_cpu.cores[index_core].coreStatus == 'VALID':
        if not master_cpu.free_cores:
            target.fsm_state = 'EXECUTE'
            return
            
        core_id = master_cpu.free_cores.popleft()
        effective_addr = arg2 + master_cpu.cores[index_core].value
        ram_value = master_cpu.memory.memRead(effective_addr, master_cpu.ID)
        
        master_cpu.cores[core_id].transfer = ram_value
        master_cpu.cores[core_id].dispatch('ldv')
        target.registers[reg1] = core_id
        target.fsm_state = 'FETCH'
    else:
        target.fsm_state = 'EXECUTE'

def _h_add(master_cpu, target, reg1, arg2):    _exec_binary_ucore(master_cpu, target, 'add', reg1, arg2)
def _h_sub(master_cpu, target, reg1, arg2):    _exec_binary_ucore(master_cpu, target, 'sub', reg1, arg2)
def _h_mul(master_cpu, target, reg1, arg2):    _exec_binary_ucore(master_cpu, target, 'mul', reg1, arg2)
def _h_div(master_cpu, target, reg1, arg2):    _exec_binary_ucore(master_cpu, target, 'div', reg1, arg2)
def _h_mod(master_cpu, target, reg1, arg2):    _exec_binary_ucore(master_cpu, target, 'mod', reg1, arg2)
def _h_xor(master_cpu, target, reg1, arg2):    _exec_binary_ucore(master_cpu, target, 'xor_vw', reg1, arg2)

def _h_andi(master_cpu, target, reg1, arg2):   _exec_imm_ucore(master_cpu, target, 'andi', reg1, arg2)
def _h_addi(master_cpu, target, reg1, arg2):   _exec_imm_ucore(master_cpu, target, 'addi', reg1, arg2)
def _h_subi(master_cpu, target, reg1, arg2):   _exec_imm_ucore(master_cpu, target, 'subi', reg1, arg2)
def _h_muli(master_cpu, target, reg1, arg2):   _exec_imm_ucore(master_cpu, target, 'muli', reg1, arg2)
def _h_divi(master_cpu, target, reg1, arg2):   _exec_imm_ucore(master_cpu, target, 'divi', reg1, arg2)
def _h_shiftl(master_cpu, target, reg1, arg2): _exec_imm_ucore(master_cpu, target, 'shftl', reg1, arg2)
def _h_shiftr(master_cpu, target, reg1, arg2): _exec_imm_ucore(master_cpu, target, 'shftr', reg1, arg2)
def _h_rnd32(master_cpu, target, reg1, arg2):  _exec_imm_ucore(master_cpu, target, 'rnd32', reg1, arg2)
def _h_rotl32(master_cpu, target, reg1, arg2): _exec_imm_ucore(master_cpu, target, 'rol32', reg1, arg2)

def _h_inc(master_cpu, target, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
    core_id = master_cpu.free_cores.popleft()
    src1_core = target.registers[reg1]
    master_cpu.cores[core_id].dispatch('inc', arg1=src1_core, arg2=None)
    target.registers[reg1] = core_id
    target.fsm_state = 'FETCH'

def _h_dec(master_cpu, target, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
    core_id = master_cpu.free_cores.popleft()
    src1_core = target.registers[reg1]
    master_cpu.cores[core_id].dispatch('dec', arg1=src1_core, arg2=None)
    target.registers[reg1] = core_id
    target.fsm_state = 'FETCH'

# --- COMPARISON & TEST HANDLERS ---
def _h_tst(master_cpu, target, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
    core_id = master_cpu.free_cores.popleft()
    src1_core = target.registers[reg1]
    master_cpu.cores[core_id].transfer = arg2
    master_cpu.cores[core_id].dispatch('tst', arg1=src1_core, arg2=None)
    target.registers[reg1] = core_id
    target.last_test_core = core_id
    target.fsm_state = 'FETCH'

def _h_tste(master_cpu, target, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
    core_id = master_cpu.free_cores.popleft()
    src1_core = target.registers[reg1]
    src2_core = target.registers[arg2]
    master_cpu.cores[core_id].dispatch('cmpe', arg1=src1_core, arg2=src2_core)
    target.registers[reg1] = core_id
    target.last_test_core = core_id
    target.fsm_state = 'FETCH'

def _h_tstg(master_cpu, target, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
    core_id = master_cpu.free_cores.popleft()
    src1_core = target.registers[reg1]
    src2_core = target.registers[arg2]
    master_cpu.cores[core_id].dispatch('cmpgt', arg1=src1_core, arg2=src2_core)
    target.registers[reg1] = core_id
    target.last_test_core = core_id
    target.fsm_state = 'FETCH'

def _h_tstz(master_cpu, target, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
    core_id = master_cpu.free_cores.popleft()
    src1_core = target.registers[reg1]
    master_cpu.cores[core_id].dispatch('tstz', arg1=src1_core, arg2=None)
    target.registers[reg1] = core_id
    target.last_test_core = core_id
    target.fsm_state = 'FETCH'

def _h_lock(master_cpu, target, reg1, arg2):
    # arg2 is het shared memory adres van de mutex
    current_val = master_cpu.memory.memRead(arg2, master_cpu.ID)
    if current_val == 0:
        # Probeer atomair 1 te schrijven (Test-and-Set)
        status = master_cpu.memory.memWrite(1, adres=arg2, cpu_id=master_cpu.ID)
        if status == "STALL":
            target.fsm_state = 'EXECUTE'
            return
        target.status = 1  # Gelukt! Lock is verkregen (SUCCES = True)
    else:
        target.status = 0  # Bezet! Lock is al in gebruik (SUCCES = False)
        # print("DEBUG locked")
    target.fsm_state = 'FETCH'

def _h_unlock(master_cpu, target, reg1, arg2):
    # arg2 is het shared memory adres van de mutex
    status = master_cpu.memory.memWrite(0, adres=arg2, cpu_id=master_cpu.ID)
    if status == "STALL":
        target.fsm_state = 'EXECUTE'
        return
    target.status = 1
    target.fsm_state = 'FETCH'

def _h_lockp(master_cpu, target, reg1, arg2):
    # Haal het werkelijke RAM-adres op uit de waarde van het opgegeven register (reg1)
    core_id = target.registers[reg1]
    if core_id is None or master_cpu.cores[core_id].coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'  # Wacht tot de registerwaarde geldig is
        return

    target_addr = master_cpu.cores[core_id].value
    
    # Lees de huidige waarde van het element uit shared memory
    current_val = master_cpu.memory.memRead(target_addr, master_cpu.ID)
    if current_val == 0:
        # Probeer atomair 1 te schrijven (Test-and-Set)
        status = master_cpu.memory.memWrite(1, adres=target_addr, cpu_id=master_cpu.ID)
        if status == "STALL":
            target.fsm_state = 'EXECUTE'
            return
        target.status = 1  # Gelukt! Lock is verkregen (SUCCES = True)
    else:
        target.status = 0  # Bezet! Lock is al in gebruik door een andere kern (FAIL = True)
        
    target.fsm_state = 'FETCH'

def _h_unlockp(master_cpu, target, reg1, arg2):
    # Haal het RAM-adres op uit het register
    core_id = target.registers[reg1]
    if core_id is None or master_cpu.cores[core_id].coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'
        return

    target_addr = master_cpu.cores[core_id].value
    
    # Zet het geheugenadres atomair weer op 0 (vrijgeven)
    status = master_cpu.memory.memWrite(0, adres=target_addr, cpu_id=master_cpu.ID)
    if status == "STALL":
        target.fsm_state = 'EXECUTE'
        return
        
    target.status = 1
    target.fsm_state = 'FETCH'

# --- MEMORY STORE HANDLERS ---
def _h_sto(master_cpu, target, reg1, arg2):
    core_id = target.registers[reg1]
    if core_id is None:
        raise RuntimeError(f"Hardware Fault: STO op PC={target.PC-1}. Reg {reg1} is leeg!")
    
    if master_cpu.cores[core_id].coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'
        return
        
    status = master_cpu.memory.memWrite(master_cpu.cores[core_id].value, adres=arg2, cpu_id=master_cpu.ID)
    if status == "STALL":
        target.fsm_state = 'EXECUTE'
        return
        
    target.fsm_state = 'FETCH'

def _h_stx(master_cpu, target, reg1, arg2):
    index_core = target.registers[0]
    data_core = target.registers[reg1]
    
    if (index_core is not None and master_cpu.cores[index_core].coreStatus == 'VALID' and
        data_core is not None and master_cpu.cores[data_core].coreStatus == 'VALID'):
        
        effective_addr = arg2 + master_cpu.cores[index_core].value
        status = master_cpu.memory.memWrite(master_cpu.cores[data_core].value, adres=effective_addr, cpu_id=master_cpu.ID)
        if status == "STALL":
            target.fsm_state = 'EXECUTE'
            return
        target.fsm_state = 'FETCH'
    else:
        target.fsm_state = 'EXECUTE'

# --- BRANCHING & CONTROL FLOW ---
def _h_halt(master_cpu, target, reg1, arg2):
    target.fsm_state = 'HALT'

def _h_suspend(master_cpu, target, reg1, arg2):
    target.fsm_state = 'WAIT_FOR_WORK'

def _h_jmp(master_cpu, target, reg1, arg2):
    target.PC = arg2
    target.fsm_state = 'FETCH'

def _h_jmpt(master_cpu, target, reg1, arg2):
    if target.last_test_core is None:
        raise RuntimeError("Hardware Fault: JMPT zonder voorafgaande TSTE!")
        
    test_core = master_cpu.cores[target.last_test_core]
    if test_core.coreStatus == 'WORKING':
        target.fsm_state = 'EXECUTE'
        return
        
    if test_core.status is True:
        target.PC = arg2
    target.fsm_state = 'FETCH'

def _h_jmpf(master_cpu, target, reg1, arg2):
    if target.last_test_core is None:
        raise RuntimeError("Hardware Fault: JMPF zonder voorafgaande TSTE!")
        
    test_core = master_cpu.cores[target.last_test_core]
    if test_core.coreStatus == 'WORKING':
        target.fsm_state = 'EXECUTE'
        return
        
    if test_core.status is False:
        target.PC = arg2
    target.fsm_state = 'FETCH'

def _h_succes(master_cpu, target, reg1, arg2):
    if target.status:
        target.PC = arg2
    target.fsm_state = 'FETCH'

def _h_fail(master_cpu, target, reg1, arg2):
    if not target.status:
        target.PC = arg2
    target.fsm_state = 'FETCH'

# --- THREADING, MULTI-CORE & CLUSTER CONTROL ---
def _h_context(master_cpu, target, reg1, arg2):
    if target != master_cpu:
        raise RuntimeError("Hardware Fault: Een sub-context probeerde zelf een CONTEXT te spawnen!")
    
    src_core_id = target.registers[reg1]
    if src_core_id is None:
        target.fsm_state = 'EXECUTE'
        return
    
    core_src = master_cpu.cores[src_core_id]
    if core_src.coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'
        return

    # Check high-watermark
    if len(master_cpu.free_cores) < 15:     # 15 is de veilgige waarde voor ZScripting, 12 voor ZSprog
        target.status = 0
        target.fsm_state = 'FETCH'
        return

    parent_cpu_id = getattr(target, 'parent_cpu_id', getattr(target, 'ID', 0))
    nieuwe_ctx = HardwareContext(master_cpu, reg1, parent_cpu_id=parent_cpu_id)
    nieuwe_ctx.PC = arg2
    nieuwe_ctx.fsm_state = 'FETCH'
    
    master_cpu.contexts.append(nieuwe_ctx)
    target.status = 1
    target.fsm_state = 'FETCH'

def _h_rcontext(master_cpu, target, reg1, arg2):
    src_core_id = target.registers[reg1]
    if src_core_id is None:
        target.fsm_state = 'EXECUTE'
        return
        
    core_src = master_cpu.cores[src_core_id]
    if core_src.coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'
        return

    ack = master_cpu.ciu.request_remote_context(arg2, reg1, core_src.value)
    target.status = 1 if ack else 0
    target.fsm_state = 'FETCH'

def _h_sync(master_cpu, target, reg1, arg2):
    if len(master_cpu.contexts) > 0:
        target.PC = arg2
        target.status = 0
    else:
        target.status = 1
    target.fsm_state = 'FETCH'

def _h_allsync(master_cpu, target, reg1, arg2):
    lokale_activiteit = len(master_cpu.contexts) > 0
    remote_activiteit = not master_cpu.ciu.are_all_neighbors_idle()

    if lokale_activiteit or remote_activiteit:
        target.PC = arg2
        target.status = 0
    else:
        target.status = 1
    target.fsm_state = 'FETCH'

def _h_rboot(master_cpu, target, reg1, arg2):
    core_id = target.registers[reg1]
    if core_id is None:
        target.fsm_state = 'EXECUTE'
        return
        
    core_link = master_cpu.cores[core_id]
    if core_link.coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'
        return

    ack = master_cpu.ciu.send_boot_remote(core_link.value, arg2)
    target.status = 1 if ack else 0
    target.fsm_state = 'FETCH'

def _h_close(master_cpu, target, reg1, arg2):
    if target == master_cpu:
        raise RuntimeError("Hardware Fault: De master-CPU mag CLOSE niet aanroepen!")
        
    for reg_val in target.registers.values():
        if reg_val is not None:
            if master_cpu.cores[reg_val].coreStatus == 'WORKING':
                target.fsm_state = 'EXECUTE'
                return
                
    target.fsm_state = 'DONE'

def _h_autoclose(master_cpu, target, reg1, arg2):
    if target == master_cpu:
        raise RuntimeError("Hardware Fault: De master-CPU mag AUTOCLOSE niet aanroepen!")
        
    for core_id in target.registers.values():
        if core_id is not None:
            if master_cpu.cores[core_id].coreStatus == 'WORKING':
                target.fsm_state = 'EXECUTE'
                return
                
    for core_id in target.registers.values():
        if core_id is not None:
            master_cpu.cores[core_id].coreStatus = 'IDLE'

    target.fsm_state = 'HALT'
    if target in master_cpu.contexts:
        master_cpu.contexts.remove(target)

def _h_join(master_cpu, target, reg1, arg2):
    if target != master_cpu:
        raise RuntimeError("Hardware Fault: Een sub-context kan geen JOIN uitvoeren!")

    if not master_cpu.contexts:
        target.status = 0
        target.PC = arg2
        target.fsm_state = 'FETCH'
        return

    oudste_thread = master_cpu.contexts[0]
    if oudste_thread.fsm_state not in ['DONE', 'HALT', 'CLOSE']:
        target.status = 0
        target.PC = arg2
        target.fsm_state = 'FETCH'
        return

    thread_result_core = oudste_thread.registers.get(reg1)
    if thread_result_core is None:
        raise RuntimeError(f"Hardware Fault: Thread reg {reg1} bevat geen uCore-pointer!")

    if master_cpu.cores[thread_result_core].coreStatus == 'WORKING':
        target.status = 0
        target.PC = arg2
        target.fsm_state = 'FETCH'
        return

    master_cpu.registers[reg1] = thread_result_core
    for reg_idx, core_id in oudste_thread.registers.items():
        if core_id is not None and core_id != thread_result_core:
            master_cpu.cores[core_id].coreStatus = 'IDLE'

    master_cpu.contexts.pop(0)
    target.status = 1
    target.fsm_state = 'FETCH'

# --- IO CONTROLLER HANDLERS ---
def _h_out(master_cpu, target, reg1, arg2):
    core_id = target.registers[reg1]
    if core_id is None:
        raise RuntimeError(f"Hardware Fault: OUT gebruikt leeg register R{reg1}!")
    if master_cpu.cores[core_id].coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'
        return
        
    if master_cpu.io_bus is not None:
        success = master_cpu.io_bus.cpu_out(reg_num=arg2, value=master_cpu.cores[core_id].value)
        if not success:
            target.fsm_state = 'EXECUTE'
            return
    else:
        raise RuntimeError("Hardware Fault: OUT uitgevoerd maar geen IO-bus gekoppeld!")
        
    target.fsm_state = 'FETCH'

def _h_in(master_cpu, target, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
        
    if master_cpu.io_bus is not None:
        io_value = master_cpu.io_bus.cpu_in(reg_num=arg2)
        core_id = master_cpu.free_cores.popleft()
        master_cpu.cores[core_id].transfer = io_value
        master_cpu.cores[core_id].dispatch('ldv')
        target.registers[reg1] = core_id
        target.fsm_state = 'FETCH'
    else:
        raise RuntimeError("Hardware Fault: IN uitgevoerd maar geen IO-bus gekoppeld!")

def _h_iosync(master_cpu, target, reg1, arg2):
    if master_cpu.io_bus is not None:
        master_cpu.io_bus.cpu_iosync()
    else:
        raise RuntimeError("Hardware Fault: IOSYNC uitgevoerd maar geen IO-bus gekoppeld!")
    target.fsm_state = 'FETCH'

# --- CIU MAILBOX HANDLERS ---
def _h_msg_start(master_cpu, target, reg1, arg2):
    rx_core_id = target.registers[reg1]
    ry_core_id = target.registers[arg2]
    
    if rx_core_id is None or ry_core_id is None:
        target.fsm_state = 'EXECUTE'
        return
        
    core_rx = master_cpu.cores[rx_core_id]
    core_ry = master_cpu.cores[ry_core_id]
    
    if core_rx.coreStatus != 'VALID' or core_ry.coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'
        return
        
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return

    parent_id = getattr(target, 'parent_cpu_id', getattr(target, 'parent_id', getattr(master_cpu, 'parent_id', 0)))
    
    # Probeer bericht te starten via de CIU
    success, tx_id = master_cpu.ciu.msg_start(core_rx.value, core_ry.value, parent_id)
    
    # --- NIEUW: STALL BIJ FULL FIFO (FLOW CONTROL) ---
    if not success:
        target.fsm_state = 'EXECUTE'  # Buurman FIFO is vol: Blijf in EXECUTE en probeer volgende tick opnieuw!
        return

    target.status = 1

    core_id = master_cpu.free_cores.popleft()
    master_cpu.cores[core_id].transfer = tx_id
    master_cpu.cores[core_id].dispatch('ldv')
    target.registers[arg2] = core_id
    target.fsm_state = 'FETCH'

def _h_msg_write(master_cpu, target, reg1, arg2):
    ry_core_id = target.registers[reg1]
    rx_core_id = target.registers[arg2]
    if ry_core_id is None or rx_core_id is None:
        target.fsm_state = 'EXECUTE'
        return
        
    core_ry = master_cpu.cores[ry_core_id]
    core_rx = master_cpu.cores[rx_core_id]
    if core_ry.coreStatus != 'VALID' or core_rx.coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'
        return

    success = master_cpu.ciu.msg_write(core_ry.value, core_rx.value)
    target.status = 1 if success else 0
    target.fsm_state = 'FETCH'

def _h_msg_done(master_cpu, target, reg1, arg2):
    ry_core_id = target.registers[reg1]
    if ry_core_id is None:
        target.fsm_state = 'EXECUTE'
        return
        
    core_ry = master_cpu.cores[ry_core_id]
    if core_ry.coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'
        return

    success = master_cpu.ciu.msg_done(core_ry.value)
    target.status = 1 if success else 0
    target.fsm_state = 'FETCH'

def _h_msg_open(master_cpu, target, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
        
    success, rx_id = master_cpu.ciu.msg_open()
    target.status = 1 if success else 0

    if success:
        core_id = master_cpu.free_cores.popleft()
        master_cpu.cores[core_id].transfer = rx_id
        master_cpu.cores[core_id].dispatch('ldv')
        target.registers[reg1] = core_id
    target.fsm_state = 'FETCH'

def _h_msg_probe(master_cpu, target, reg1, arg2):
    rx_core_id = target.registers[reg1]
    if rx_core_id is None:
        target.fsm_state = 'EXECUTE'
        return
        
    core_rx = master_cpu.cores[rx_core_id]
    if core_rx.coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'
        return

    match = master_cpu.ciu.msg_probe(core_rx.value)
    target.status = 1 if match else 0
    target.fsm_state = 'FETCH'

def _h_msg_read(master_cpu, target, reg1, arg2):
    ry_core_id = target.registers[reg1]
    if ry_core_id is None:
        target.fsm_state = 'EXECUTE'
        return
        
    core_ry = master_cpu.cores[ry_core_id]
    if core_ry.coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'
        return
        
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return

    success, data_val = master_cpu.ciu.msg_read(core_ry.value)
    target.status = 1 if success else 0

    if success:
        core_id = master_cpu.free_cores.popleft()
        master_cpu.cores[core_id].transfer = data_val
        master_cpu.cores[core_id].dispatch('ldv')
        target.registers[arg2] = core_id
    target.fsm_state = 'FETCH'

def _h_msg_close(master_cpu, target, reg1, arg2):
    ry_core_id = target.registers[reg1]
    if ry_core_id is None:
        target.fsm_state = 'EXECUTE'
        return
        
    core_ry = master_cpu.cores[ry_core_id]
    if core_ry.coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'
        return

    success = master_cpu.ciu.msg_close(core_ry.value)
    target.status = 1 if success else 0
    target.fsm_state = 'FETCH'


# =========================================================================
# DISPATCH TABLE MAPPING (O(1) INSTRUCTIE EXECUTIE TABLE)
# =========================================================================

EXEC_DISPATCH = {
    # Compute & Load
    Op.LDI: _h_ldi,       Op.LD: _h_ld,         Op.CPUID: _h_cpu_id,  Op.PID: _h_pid,
    Op.LDM: _h_ldm,       Op.LDX: _h_ldx,
    
    # Arithmetic
    Op.ADD: _h_add,       Op.SUB: _h_sub,       Op.MUL: _h_mul,       Op.DIV: _h_div,
    Op.ADDI: _h_addi,     Op.SUBI: _h_subi,     Op.MULI: _h_muli,     Op.DIVI: _h_divi,
    Op.INC: _h_inc,       Op.DEC: _h_dec,       Op.MOD: _h_mod,       Op.XOR: _h_xor, Op.ANDI: _h_andi,
    Op.SHIFTL: _h_shiftl, Op.SHIFTR: _h_shiftr, Op.RND32: _h_rnd32,   Op.ROTL32: _h_rotl32,

    # Comparisons & Test
    Op.TST: _h_tst,       Op.TSTE: _h_tste,     Op.TSTG: _h_tstg,     Op.TSTZ: _h_tstz,

    # Memory Store
    Op.STO: _h_sto,       Op.STX: _h_stx,

    # Control Flow & Branching
    Op.HALT: _h_halt,     Op.SUSPEND: _h_suspend, Op.JMP: _h_jmp,
    Op.JMPT: _h_jmpt,     Op.JMPF: _h_jmpf,     Op.SUCCES: _h_succes, Op.FAIL: _h_fail,
    Op.LOCK: _h_lock,     Op.UNLOCK: _h_unlock, Op.LOCKP:   _h_lockp, Op.UNLOCKP: _h_unlockp,

    # Threading, Multi-Core & Parallelism
    Op.CONTEXT: _h_context,   Op.RCONTEXT: _h_rcontext, Op.SYNC: _h_sync,
    Op.ALLSYNC: _h_allsync,   Op.RBOOT: _h_rboot,       Op.CLOSE: _h_close,
    Op.AUTOCLOSE: _h_autoclose, Op.JOIN: _h_join,

    # I/O Bus
    Op.OUT: _h_out,       Op.IN: _h_in,         Op.IOSYNC: _h_iosync,

    # CIU Mailbox
    Op.MSG_START: _h_msg_start, Op.MSG_WRITE: _h_msg_write, Op.MSG_DONE: _h_msg_done,
    Op.MSG_OPEN: _h_msg_open,   Op.MSG_PROBE: _h_msg_probe, Op.MSG_READ: _h_msg_read,
    Op.MSG_CLOSE: _h_msg_close,
}


# =========================================================================
# HOOFD EXECUTION CYCLE (STATE MACHINE)
# =========================================================================

def _execute_cycleZ32(master_cpu, target):
    if target.fsm_state == 'FETCH':
        target.MIR = master_cpu.memory.memRead(target.PC)
        target.PC += 1
        target.fsm_state = 'DECODE'

    elif target.fsm_state == 'DECODE':
        if target.MIR == 0:               
            target.fsm_state = 'FETCH'
            return
            
        try:
            opcode = Op(target.MIR % 100)
        except ValueError:
            print(f"Hardware error: Unknown opcode {target.MIR % 100}")
            target.fsm_state = 'FETCH'
            return

        target.decoded_opcode = opcode
        payload = target.MIR // 100

        if opcode in FORMAT_ZERO:  
            target.decoded_reg1 = 0
            target.decoded_arg2 = 0
        elif opcode in FORMAT_ONE_ADDR:  
            target.decoded_reg1 = 0
            target.decoded_arg2 = payload       
        elif opcode in FORMAT_TWO_REG_REG:
            target.decoded_reg1 = payload % 10  
            target.decoded_arg2 = payload // 10 
        elif opcode in FORMAT_TWO_REG_VAL:
            target.decoded_reg1 = payload % 10  
            target.decoded_arg2 = payload // 10 
        elif opcode in FORMAT_ONE_REG:
            target.decoded_reg1 = payload % 10
            target.decoded_arg2 = 0
        else:
            target.decoded_reg1 = payload % 10  
            target.decoded_arg2 = payload // 10 

        target.fsm_state = 'EXECUTE'

    elif target.fsm_state == 'EXECUTE':
        opcode = target.decoded_opcode
        reg1   = target.decoded_reg1
        arg2   = target.decoded_arg2

        handler = EXEC_DISPATCH.get(opcode)
        if handler:
            handler(master_cpu, target, reg1, arg2)
        else:
            raise RuntimeError(f"Hardware Error: Geen handler gedefinieerd voor opcode {opcode}")
```

## `IOcontroller.py`
```py
import tkinter as tk
import sys

from tekstdisplayNT  import textDisplay 
from graphDisplayNT  import GraphicalDisplay

class IOController:
    def __init__(self, master_root, tekst=False, kbd=False, xyplot=False):
        """
        De hardware IO-Controller chip voor het SternZ32 platform.
        Beheert de registers reg0 t/m reg6 en wikkelt communicatie asynchroon af.
        """
        self.root = master_root
        self.tekst = tekst
        self.kbd   = kbd
        self.xyplot = xyplot
        
        # 1. Interne Hardware Registers van de IO-Controller
        self.registers = {
            0: 0,  # reg0: Device Type (1 = Karakter, 2 = Grafisch)
            1: 0,  # reg1: Value 1 (Char of Kleur)
            2: 0,  # reg2: Value 2 (X-coördinaat)
            3: 0,  # reg3: Value 3 (Y-coördinaat)
            4: 0,  # reg4: Value 4 (Gereserveerd)
            5: 0,  # reg5: Instruction / Trigger (1=print, 2=plot, 3=clear, 4=setcursor)
            6: 0   # reg6: KBD Input Data (ASCII waarde)
        }
        
        # 2. Hardware Status Flags
        self.write_flag = 0
        self.read_flag = 0
        
        # 3. Hardware Buffers
        self.kbd_buffer = []
        
        # 4. Koppeling met de fysieke Peripherals (zet de boel aan)
        
        if self.tekst:
            self.text_device      = textDisplay(master_root=self.root)
        if self.xyplot:   
            self.graphical_device = GraphicalDisplay(master_root=self.root)
        
        # Initialiseer Toetsenbord-hardware binding op het hoofdvenster
        if self.kbd:
            self.root.bind("<Key>", self.hardware_keyboard_callback)
        

    def hardware_keyboard_callback(self, event):
        """Achtergrond-tick interceptor: Vangt fysieke sleutels op en buffert ze."""
        if event.char:
            char_code = ord(event.char)
            self.kbd_buffer.append(char_code)


    # --- CPU BUS INTERFACE INSTRUCTIES ---

    def cpu_out(self, reg_num, value):
        """
        Uitvoering van de OUT Rx reg# instructie.
        Returnt True als de schrijfactie slaagt, of False als de core moet STALLEN.
        """
        if self.write_flag == 1:
            return False  # IO-Controller is bezet -> STALL de CPU core!
        
        if reg_num in self.registers:
            self.registers[reg_num] = value
            # Het schrijven naar reg5 triggert direct de hardware write-flag!
            if reg_num == 5:
                self.write_flag = 1
                
        return True

    def cpu_in(self, reg_num):
        """
        Uitvoering van de IN Rx reg# instructie.
        Leest het register (meestal reg6) en reset de read-flag conform specificatie.
        """
        val = self.registers.get(reg_num, 0)
        if reg_num == 6:
            self.read_flag = 0  # CPU heeft data verwerkt, zet flag op 0
        return val

    def cpu_iosync(self):
        """
        Uitvoering van de IOSYNC instructie (Non-blocking tick).
        Verwerkt zowel de write-sectie als de read-sectie van de controller.
        """
        # --- WRITE SECTIE ---
        if self.write_flag == 1:
            dev_type = self.registers[0]
            inst_code = self.registers[5]
            
            # Vertaal hardware instructie-id naar string commando's voor devices
            cmd_map = {1: "print", 2: "plot", 3: "clear", 4: "move_cursor"}
            inst_str = cmd_map.get(inst_code, "unknown")
            
            if dev_type == 1:  # Character Display
                self.text_device.receive_command(
                    instruction=inst_str,
                    value1=self.registers[1],
                    value2=self.registers[2],
                    value3=self.registers[3]
                )
            elif dev_type == 2:  # Graphical Display
                self.graphical_device.receive_command(
                    instruction=inst_str,
                    value1=self.registers[1],
                    value2=self.registers[2],
                    value3=self.registers[3]
                )
            
            self.write_flag = 0  # Command verwerkt en verzonden, vrij voor volgende OUT

        # --- READ SECTIE ---
        if self.read_flag == 0:
            if self.kbd_buffer:
                next_key = self.kbd_buffer.pop(0)
                self.registers[6] = next_key
                self.read_flag = 1
            else:
                self.registers[6] = 0  # NULL: geen input beschikbaar
                self.read_flag = 0

    def tick(self):
        """
        De achtergrond-tick op het mainboard.
        Geeft de aangesloten fysieke schermen een klokpuls om hun caches te renderen.
        """
        if self.tekst:
            self.text_device.tick()
        if self.xyplot:
            self.graphical_device.tick()




# =========================================================================
# HARDWARE IO-CONTROLLER TECHNICAL SELF-TEST (POST)
# =========================================================================

if __name__ == "__main__":
    print("==================================================")
    print("  STERN-Z32G IO-CONTROLLER CHIP - DIAGNOSTIC POST ")
    print("==================================================")
    
    # We starten een onzichtbare master root voor de Tkinter context
    root = tk.Tk()
    root.withdraw() 
    
    print("[POST] STEP 1: Initialiseren IO-Controller & Peripherals...")
    ioc = IOController(root, tekst=True, kbd=True, xyplot=True)
    print("[ OK ] Hardware componenten opgestart.")
    
    # --- TEST 1: Register Lezen/Schrijven ---
    print("[POST] STEP 2: Register Integriteitscontrole...")
    ioc.registers[1] = 0xAA
    if ioc.registers[1] == 0xAA:
        print("[ OK ] Register R/W stabiel.")
    else:
        print("[FAIL] Register corruptie gedetecteerd!"); sys.exit(1)
        
    # --- TEST 2: Bus Protocol & Write-Flag Trigger ---
    print("[POST] STEP 3: Bus Protocol & Write-Flag verificatie...")
    # Schrijf een commando (Type=1 (Karakter), Data='!', Inst=1 (Print))
    ioc.cpu_out(0, 1)
    ioc.cpu_out(1, ord('!'))
    ioc.cpu_out(5, 1) # Schrijven naar reg5 moet write_flag op 1 zetten
    
    if ioc.write_flag == 1:
        print("[ OK ] Write-flag correct getriggerd.")
    else:
        print("[FAIL] Write-flag trigger faalt!"); sys.exit(1)
        
    # Probeer nu nogmaals te schrijven; dit moet weigeren (False / Stall) wegens bezette controller
    if ioc.cpu_out(5, 1) == False:
        print("[ OK ] CPU Core Stall-beveiliging operationeel (Bus Locked).")
    else:
        print("[FAIL] Stall-beveiliging reageert niet!"); sys.exit(1)
        
    # Voer IOSYNC uit om de boel te flushen
    ioc.cpu_iosync()
    if ioc.write_flag == 0:
        print("[ OK ] IOSYNC wist de write-flag succesvol na verwerking.")
    else:
        print("[FAIL] IOSYNC heeft de write-flag niet vrijgegeven!"); sys.exit(1)

    # --- TEST 3: Toetsenbord Read-Flag Logica ---
    print("[POST] STEP 4: KBD Buffer & Read-Flag check...")
    ioc.kbd_buffer.append(65) # Simuleer indrukken van 'A' (ASCII 65)
    ioc.cpu_iosync()          # Laat de read-sectie dit oppikken
    
    if ioc.read_flag == 1 and ioc.registers[6] == 65:
        print("[ OK ] Toetsenbord-data correct doorgesluisd naar reg6 (Read-flag = 1).")
    else:
        print("[FAIL] Toetsenbord input logica defect!"); sys.exit(1)
        
    val = ioc.cpu_in(6) # CPU leest reg6 uit
    if ioc.read_flag == 0 and val == 65:
        print("[ OK ] CPU IN instructie reset de read-flag correct naar 0.")
    else:
        print("[FAIL] CPU IN instructie reset de read-flag niet!"); sys.exit(1)

    # --- TEST 4: Peripherals Visuele Bus Simulatie ---
    print("[POST] STEP 5: Genereren van testpatronen op de schermen via Bus-simulatie...")
    
    # Stuur welkomstboodschap naar TextDisplay via de officiële bus-instructies
    boodschap = "Inmos-Z32 IO-Controller POST: SUCCESS!\r\nLuistert nu actief op de bus..."
    for char in boodschap:
        ioc.cpu_out(0, 1)             # DevType = 1 (Text)
        ioc.cpu_out(1, ord(char))     # Char code
        ioc.cpu_out(5, 1)             # Instruction = 1 (Print)
        ioc.cpu_iosync()              # Verwerk direct
        
    # Teken een groen diagnostisch vierkant op het GraphicalDisplay via de bus
    # We plotten een kader van 100x100 pixels vanaf positie (50, 50)
    for x in range(50, 150):
        # Bovenste en onderste lijn
        for y in [50, 150]:
            ioc.cpu_out(0, 2)         # DevType = 2 (Grafisch)
            ioc.cpu_out(1, 21)        # Kleurcode (21mod8)
            ioc.cpu_out(2, x)         # X-coördinaat
            ioc.cpu_out(3, y)         # Y-coördinaat
            ioc.cpu_out(5, 2)         # Instruction = 2 (Plot)
            ioc.cpu_iosync()
            
    for y in range(50, 151):
        # Linker en rechter lijn
        for x in [50, 150]:
            ioc.cpu_out(0, 2)
            ioc.cpu_out(1, 12)      # kleus is 12MOD8
            ioc.cpu_out(2, x)
            ioc.cpu_out(3, y)
            ioc.cpu_out(5, 2)
            ioc.cpu_iosync()

    print("\n[ STATUS ] ALLE HARDWARE CHECKS: GESLAAGD!")
    print("[ INFO   ] Vensters blijven open ter visuele controle. Druk op Ctrl+C om te stoppen.")

    # Start een oneindige mainboard tick-loop zodat de schermen live blijven renderen
    def live_mainboard_ticks():
        ioc.tick()
        root.after(33, live_mainboard_ticks) # ~30 Hz verversing

    root.after(10, live_mainboard_ticks)
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("\n[HARDWARE] Systeem handmatig stopgezet. Tot ziens!")
        root.destroy()
        sys.exit(0)
```

## `InmosZ32A.py`
```py
# Inmos_Z32A.py 
# Start of the new Context based parrallel CPU

from collections import deque
import time
# from CIUcontrollerV2r2 import CIU  # <-- 1. IMPORT CIU CONTROLLER
from CIUbusV2r1 import CIU
# from memory import Memory
from memoryMMU import MMU 
from ucore  import Ucore

from ExecuterZ32AV2r2 import _execute_cycleZ32 


# Importeer de STERN-boekhouding uit het andere bestand
from opcodes import Op, FORMAT_ZERO, FORMAT_ONE_ADDR, FORMAT_ONE_REG, FORMAT_TWO_REG_REG, FORMAT_TWO_REG_VAL

class CPU:
    def __init__(self, cpu_id=0, memory=None):
        ## Hardeware countertimers
        self.time_ucore = 0.0      # Pure uCore microsteps
        self.time_gc = 0.0         # Garbage collection ("wezen check")
        self.time_context = 0.0    # RCONTEXT thread scheduler
        self.time_main = 0.0       # Hoofd-CPU pipeline execution
        self.max_contexts = 0      # Maimaal aantal gelijktijdige contexten

        self.ID = cpu_id
        self.parent_id = cpu_id

        # self.memory = Memory(size=1024)
        # self.memory = Memory(Page0=1024, Private=512, Shared=1024, block_size=64)
        # Als er geen MMU wordt meegegeven, maken we een stand-alone instantie aan.
        # Als er wél een MMU wordt meegegeven (zoals door het Mainboard), gebruiken we die!
        self.memory = (
            memory
            if memory is not None
            else MMU(Page0=1024, Private=512, Shared=1024, block_size=64)
        )

        # --- CIU INTEGRATIE (ON-CHIP SILICON) ---
        self.ciu = CIU(self)  # <-- 2. KOOPPEL CIU AAN DEZE CPU

        # --- HARDWARE RESET STATE ---
        if self.ID == 0:
            self.fsm_state = "FETCH"  # Master start direct met de main-loop
        else:
            self.fsm_state = (
                "WAIT_FOR_WORK"  # Worker CPU's staan stil tot een CIU-signaal
            )

        self._execute_cycle = _execute_cycleZ32

        # Stap 1: Maak alle cores onafhankelijk aan
        self.cores = [Ucore() for _ in range(32)]

        # Stap 2: Koppel ze aan de matrix-omgeving (de lijst zelf)
        for core in self.cores:
            core.initCoreMatrix(self.cores)

        # self.last_active_core = None      # Buitengebruik sind 20sept26
        self.last_test_core   = None        # Slaat specifiek de Core-ID op van de LAATSTE test/vergelijking


        # register setup
        self.PC  = 0                           # Program counter
        self.SP  = self.memory.memSize() - 1   # Stackpointer
        self.status = 1                        # Status flag is true

        self.contexts = []                     # <-- De order-safe lijst voor actieve threads
        self.current_context_index = 0         # <-- Start de round-robin pointer op index 0

        # self.fsm_state = 'FETCH'             # FETCH, DECODE, EXECUTE
        self.MIR       = None                # Memory Instruction Register (onze huidige integer)

        # Tijdelijk gedecodede variabelen die we bewaren tussen de ticks door
        self.decoded_opcode = 0
        self.decoded_reg1   = 0
        self.decoded_arg2   = 0

        # Registers bevatten de Core-ID die de waarde vertegenwoordigt
        self.registers = {i: None for i in range(10)}      

        # --- DYNAMISCH CORE BEHEER ---
        # We stoppen alle Core ID's (0 t/m 15) in de vrije wachtrij
        self.free_cores = deque(range(32))
        self.io_bus = None

    def IO(self, io_controller):
        """De soldeerjumper methode die door het mainboard wordt aangeroepen"""
        self.io_bus = io_controller
        print("[CPU] Inmos-Z32: IO-Controller succesvol gekoppeld via interne bus.")


    
    def tick(self):
        """Voert één volledige kloksnelheid-cyclus uit voor het hele systeem."""
        
        # Lokale referenties voor snelheid (vermijdt 'self.' lookup in loops)
        current_cores = self.cores
        current_free_cores = self.free_cores

        # ==========================================================
        # 1. uCORE MATRIX TICKS
        # ==========================================================
        t0 = time.perf_counter()
        
        # Gebruik bereik in plaats van enumerate als we core_id niet direct nodig hebben
        # of als we lokale refs gebruiken.
        for core in current_cores:
            core.tick()
                
        self.time_ucore += (time.perf_counter() - t0)

        # ==========================================================
        # 2. GARBAGE COLLECTION / WEZEN-CHECK (Geoptimaliseerd)
        # ==========================================================
        t0 = time.perf_counter()
        
        # --- PRE-BEREKENING: Bouw een set van álle actieve referenties ---
        # Lookups in een set zijn O(1). Dit is de sleutel tot de versnelling.
        claimed_cores = set()
        
        # 1. Verzamel Master CPU registers
        for reg_id in self.registers.values():
            if reg_id is not None:
                claimed_cores.add(reg_id)
        
        # 2. Verzamel referenties uit ALLE actieve threads
        for ctx in self.contexts:
            # Platgeslagen loop is vaak sneller dan set(ctx.registers.values()) onder PyPy
            for reg_id in ctx.registers.values():
                if reg_id is not None:
                    claimed_cores.add(reg_id)
        
        # 3. Voeg de speciale test_core toe
        if self.last_test_core is not None:
            claimed_cores.add(self.last_test_core)
            
        # 4. Verzamel dependencies van WORKING cores
        for core in current_cores:
            if core.coreStatus == 'WORKING':
                if core.arg1 is not None:
                    claimed_cores.add(core.arg1)
                if core.arg2 is not None:
                    claimed_cores.add(core.arg2)

        # --- HOOFD GC LOOP: Scann de cores ---
        for core_id, core in enumerate(current_cores):
            status = core.coreStatus
            
            # --- Geïntegreerde Stap A: IDLE cores teruggeven ---
            if status == 'IDLE':
                # Gebruikmakend van het feit dat free_cores nu waarschijnlijk een set of 
                # efficiënte queue is. Als het een set is, is 'in' O(1).
                if core_id not in current_free_cores:
                    current_free_cores.append(core_id)
                continue # Direct door naar de volgende core

            # --- Stap B: Wezen-check voor VALID cores ---
            if status == 'VALID':
                # O(1) lookup in de pre-berekende set
                if core_id not in claimed_cores:
                    core.coreStatus = 'IDLE'
                    # Optioneel: direct toevoegen aan free_cores, 
                    # maar dat gebeurt de volgende tick via Stap A ook.
                    # current_free_cores.append(core_id)
                    
        self.time_gc += (time.perf_counter() - t0)

        # ==========================================================
        # 3. CONTEXT SCHEDULER (RCONTEXT THREADS)
        # ==========================================================
        # t0 = time.perf_counter()
        active_running_contexts = [c for c in self.contexts if c.fsm_state in ('FETCH', 'DECODE', 'EXECUTE', 'RUNNING')]

        # # --- HIER BIJHOUDEN VAN DE CONCURRENTIE-PIEK ---
        # if len(active_running_contexts) > self.max_contexts:
        #     self.max_contexts = len(active_running_contexts)
        
        if active_running_contexts:
            t0 = time.perf_counter()
            # --- HIER BIJHOUDEN VAN DE CONCURRENTIE-PIEK ---
            if len(active_running_contexts) > self.max_contexts:
                self.max_contexts = len(active_running_contexts)

            if self.current_context_index >= len(active_running_contexts):
                self.current_context_index = 0
                
            target_context = active_running_contexts[self.current_context_index]

            if target_context.fsm_state == 'FETCH':
                self._execute_cycle(self, target_context)
                self._execute_cycle(self, target_context)
            else:
                self._execute_cycle(self, target_context)
        
            self.current_context_index = (self.current_context_index + 1) % len(active_running_contexts)
            
        # t1 = time.perf_counter()
        # self.time_context += (t1 - t0)
            self.time_context += (time.perf_counter() - t0)

        # ==========================================================
        # 4. HOOFD-CPU PIPELINE
        # ==========================================================
        if self.fsm_state == "WAIT_FOR_WORK":
            return

        t0 = time.perf_counter()
        self._execute_cycle(self, self)
        t1 = time.perf_counter()
        self.time_main += (t1 - t0)



    def is_completely_idle(self):
        """Controleert of de CPU volledig in rust is."""
        # 1. Als er nog actieve hardware-threads in de lijst zitten, zijn we NIET idle!
        if len(self.contexts) > 0:
            return False

        # 2. Als de hoofd-pijplijn nog draait (niet op HALT of WAIT_FOR_WORK), zijn we NIET idle!
        if self.fsm_state not in ["HALT", "WAIT_FOR_WORK"]:
            return False

        # 3. Als er nog minstens 1 micro-core aan het rekenen is, zijn we NIET idle!
        for core in self.cores:
            if core.coreStatus == "WORKING":
                return False

        # Pas als er GEEN contexts zijn, FSM in rust is én alle cores stilstaan, zijn we idle!
        return True
```

## `InmosZ32NT.py`
```py
# Inmos_Z32A.py 
# Start of the new Context based parrallel CPU

from collections import deque
import time
# from CIUcontrollerV2r2 import CIU  # <-- 1. IMPORT CIU CONTROLLER
from CIUbusV2r1 import CIU
# from memory import Memory
from memoryMMU import MMU 
from ucore  import Ucore

from ExecuterZ32AV2r2 import _execute_cycleZ32 


# Importeer de STERN-boekhouding uit het andere bestand
from opcodes import Op, FORMAT_ZERO, FORMAT_ONE_ADDR, FORMAT_ONE_REG, FORMAT_TWO_REG_REG, FORMAT_TWO_REG_VAL

class _CoreQueue(deque):
    def __init__(self, cpu, iterable=()):
        super().__init__(iterable)
        self._cpu = cpu

    def popleft(self):
        core_id = super().popleft()
        self._cpu._queued_mask &= ~(1 << core_id)
        return core_id

    def append(self, core_id):
        bit = 1 << core_id
        if not (self._cpu._queued_mask & bit):
            super().append(core_id)
            self._cpu._queued_mask |= bit



class CPU:
    def __init__(self, cpu_id=0, memory=None):
        ## Hardeware countertimers
        self.time_ucore = 0.0      # Pure uCore microsteps
        self.time_gc = 0.0         # Garbage collection ("wezen check")
        self.time_context = 0.0    # RCONTEXT thread scheduler
        self.time_main = 0.0       # Hoofd-CPU pipeline execution
        self.max_contexts = 0      # Maimaal aantal gelijktijdige contexten

        self.ID = cpu_id
        self.parent_id = cpu_id

        # self.memory = Memory(size=1024)
        # self.memory = Memory(Page0=1024, Private=512, Shared=1024, block_size=64)
        # Als er geen MMU wordt meegegeven, maken we een stand-alone instantie aan.
        # Als er wél een MMU wordt meegegeven (zoals door het Mainboard), gebruiken we die!
        self.memory = (
            memory
            if memory is not None
            else MMU(Page0=1024, Private=512, Shared=1024, block_size=64)
        )

        # --- CIU INTEGRATIE (ON-CHIP SILICON) ---
        self.ciu = CIU(self)  # <-- 2. KOOPPEL CIU AAN DEZE CPU

        # --- HARDWARE RESET STATE ---
        if self.ID == 0:
            self.fsm_state = "FETCH"  # Master start direct met de main-loop
        else:
            self.fsm_state = (
                "WAIT_FOR_WORK"  # Worker CPU's staan stil tot een CIU-signaal
            )

        self._execute_cycle = _execute_cycleZ32

        # Stap 1: Maak alle cores onafhankelijk aan
        self.cores = [Ucore() for _ in range(32)]

        # Stap 2: Koppel ze aan de matrix-omgeving (de lijst zelf)
        for core in self.cores:
            core.initCoreMatrix(self.cores)

        # self.last_active_core = None      # Buitengebruik sind 20sept26
        self.last_test_core   = None        # Slaat specifiek de Core-ID op van de LAATSTE test/vergelijking


        # register setup
        self.PC  = 0                           # Program counter
        self.SP  = self.memory.memSize() - 1   # Stackpointer
        self.status = 1                        # Status flag is true

        self.contexts = []                     # <-- De order-safe lijst voor actieve threads
        self.current_context_index = 0         # <-- Start de round-robin pointer op index 0

        # self.fsm_state = 'FETCH'             # FETCH, DECODE, EXECUTE
        self.MIR       = None                # Memory Instruction Register (onze huidige integer)

        # Tijdelijk gedecodede variabelen die we bewaren tussen de ticks door
        self.decoded_opcode = 0
        self.decoded_reg1   = 0
        self.decoded_arg2   = 0

        # Registers bevatten de Core-ID die de waarde vertegenwoordigt
        self.registers = {i: None for i in range(10)}      

        # --- DYNAMISCH CORE BEHEER ---
        # self._queued_mask = (1 << 32) - 1
        self.free_cores = _CoreQueue(self, range(32))
        self._queued_mask = (1 << 32) - 1   # Bitmask van core_id's die in free_cores zitten
        self._claimed_cores = set()         # Herbruikbare mark-set (voorkomt per-tick allocatie)
        self._gc_shadow_verify = False      # Zet op True voor tijdelijke vergelijking met oude scan
        self.io_bus = None

    def IO(self, io_controller):
        """De soldeerjumper methode die door het mainboard wordt aangeroepen"""
        self.io_bus = io_controller
        print("[CPU] Inmos-Z32: IO-Controller succesvol gekoppeld via interne bus.")


    
    def tick(self):
        """Voert één volledige kloksnelheid-cyclus uit voor het hele systeem."""
        
        # Lokale referenties voor snelheid (vermijdt 'self.' lookup in loops)
        current_cores = self.cores
        current_free_cores = self.free_cores

        # ==========================================================
        # 1. uCORE MATRIX TICKS
        # ==========================================================
        t0 = time.perf_counter()
        
        # Gebruik bereik in plaats van enumerate als we core_id niet direct nodig hebben
        # of als we lokale refs gebruiken.
        for core in current_cores:
            core.tick()
                
        self.time_ucore += (time.perf_counter() - t0)

       # ==========================================================
        # 2. GARBAGE COLLECTION / WEZEN-CHECK (Drop-in bitmask + set)
        # ==========================================================
        t0 = time.perf_counter()

        claimed = self._claimed_cores
        claimed.clear()

        # 1. Master CPU registers
        for reg_id in self.registers.values():
            if reg_id is not None:
                claimed.add(reg_id)

        # 2. Registers van alle actieve sub-contexten
        for ctx in self.contexts:
            for reg_id in ctx.registers.values():
                if reg_id is not None:
                    claimed.add(reg_id)

        # 3. Laatste test-core
        last_test = self.last_test_core
        if last_test is not None:
            claimed.add(last_test)

        # 4. Dependencies van WORKING cores & hoofd-sweep
        for core in current_cores:
            if core.coreStatus == 'WORKING':
                arg1 = core.arg1
                arg2 = core.arg2
                if arg1 is not None:
                    claimed.add(arg1)
                if arg2 is not None:
                    claimed.add(arg2)

        queued_mask = self._queued_mask
        for core_id, core in enumerate(current_cores):
            status = core.coreStatus
            bit = 1 << core_id
            if status == 'IDLE':
                if not (queued_mask & bit):
                    current_free_cores.append(core_id)
                    queued_mask = self._queued_mask
            elif status == 'VALID':
                if core_id not in claimed:
                    core.coreStatus = 'IDLE'

        self._queued_mask = queued_mask
        
        if self._gc_shadow_verify:
            expected_mask = 0
            for cid in current_free_cores:
                expected_mask |= (1 << cid)
            assert expected_mask == self._queued_mask, (
                f"GC queued_mask mismatch: expected={expected_mask:#x}, got={self._queued_mask:#x}"
            )

        self.time_gc += (time.perf_counter() - t0)

        # ==========================================================
        # 3. CONTEXT SCHEDULER (RCONTEXT THREADS)
        # ==========================================================
        # t0 = time.perf_counter()
        active_running_contexts = [c for c in self.contexts if c.fsm_state in ('FETCH', 'DECODE', 'EXECUTE', 'RUNNING')]

        # # --- HIER BIJHOUDEN VAN DE CONCURRENTIE-PIEK ---
        # if len(active_running_contexts) > self.max_contexts:
        #     self.max_contexts = len(active_running_contexts)
        
        if active_running_contexts:
            t0 = time.perf_counter()
            # --- HIER BIJHOUDEN VAN DE CONCURRENTIE-PIEK ---
            if len(active_running_contexts) > self.max_contexts:
                self.max_contexts = len(active_running_contexts)

            if self.current_context_index >= len(active_running_contexts):
                self.current_context_index = 0
                
            target_context = active_running_contexts[self.current_context_index]

            if target_context.fsm_state == 'FETCH':
                self._execute_cycle(self, target_context)
                self._execute_cycle(self, target_context)
            else:
                self._execute_cycle(self, target_context)
        
            self.current_context_index = (self.current_context_index + 1) % len(active_running_contexts)
            
        # t1 = time.perf_counter()
        # self.time_context += (t1 - t0)
            self.time_context += (time.perf_counter() - t0)

        # ==========================================================
        # 4. HOOFD-CPU PIPELINE
        # ==========================================================
        if self.fsm_state == "WAIT_FOR_WORK":
            return

        t0 = time.perf_counter()
        self._execute_cycle(self, self)
        t1 = time.perf_counter()
        self.time_main += (t1 - t0)



    def is_completely_idle(self):
        """Controleert of de CPU volledig in rust is."""
        # 1. Als er nog actieve hardware-threads in de lijst zitten, zijn we NIET idle!
        if len(self.contexts) > 0:
            return False

        # 2. Als de hoofd-pijplijn nog draait (niet op HALT of WAIT_FOR_WORK), zijn we NIET idle!
        if self.fsm_state not in ["HALT", "WAIT_FOR_WORK"]:
            return False

        # 3. Als er nog minstens 1 micro-core aan het rekenen is, zijn we NIET idle!
        for core in self.cores:
            if core.coreStatus == "WORKING":
                return False

        # Pas als er GEEN contexts zijn, FSM in rust is én alle cores stilstaan, zijn we idle!
        return True
```

## `SternZ32A.py`
```py
# SternZ32A.py


import os
import sys
import time
import tkinter as tk
import random
from assemblerV2 import assemble
from frontpanelZ32NT import FrontPanel
from InmosZ32NT import CPU
from IOcontroller import IOController
from postmortem_debugger import PostMortemDebugger

from memoryMMU import MMU
from opcodes import context_stress, display_test, encrypt_program

#from CIUcontrollerV2r2 import ChannelLink
from CIUbusV2r1 import CIUBus


class SternZ32Mainboard:

    def __init__(self, num_cpus=1):
        self.num_cpus = num_cpus
        print(
            f"--- INITIALISEER STERN-Z32 PLATFORM ({self.num_cpus} CPU(s) +"
            " MMU) ---"
        )

        # 1. Start de Master GUI Root
        self.root = tk.Tk()
        self.root.title(
            f"STERN-Z32 Mainboard Central Clock - [{self.num_cpus} CPU(s)]"
        )
        self.root.configure(bg="#1e1e1e")

        # 2. Initialiseer de Centrale MMU (Andrew S. geheugenbus)
        self.mmu = MMU(Page0=2048, Private=512, Shared=1024, block_size=64)

        # 3. Dynamische CPU bus aanmaken
        ciu_bus = CIUBus()
        self.cpus = [
            CPU(cpu_id=i, memory=self.mmu) for i in range(self.num_cpus)
        ]
        for cpu in self.cpus:
            cpu.ciu.attach_bus(ciu_bus)

        random.seed(42)  # Optioneel: maakt elke stress-test reproduceerbaar
        self.worker_cpus = self.cpus[1:]

        self.show_log = False

        # 4. Soldeer de IOController op het mainboard en koppel aan Master CPU 0
        self.io_controller = IOController(self.root, tekst=True, kbd=True, xyplot=True)
        self.cpus[0].IO(self.io_controller)

        # 5. Koppel het Frontpanel (toont Edsgar-cores van Master CPU 0)
        # headless
        self.panel = FrontPanel(self.root, num_cores=32)

        # 6. Firmware laden
        test_program = []
        firmware_pad = None

        if len(sys.argv) > 1:
            firmware_pad = sys.argv[1]

        if firmware_pad and os.path.exists(firmware_pad):
            print(f"Firmware gevonden! Laden van: {firmware_pad}")
            try:
                with open(firmware_pad, "r") as f:
                    test_program = [
                        int(line.strip()) for line in f if line.strip()
                    ]
                print(
                    f"Firmware succesvol geladen ({len(test_program)}"
                    " instructies)."
                )
            except ValueError as e:
                print(
                    f"Fout tijdens parsen van {firmware_pad}: {e}",
                    file=sys.stderr,
                )
                sys.exit(1)
        else:
            print(
                "Geen (geldige) externe firmware opgegeven. Fallback naar"
                " 'encrypt_program'..."
            )
            test_program = assemble(encrypt_program)

        print(f"Gegenereerde/Geladen machinecode: {test_program}\n")

        # Schrijf de machinecode in de ROM van de centrale MMU
        self.mmu.write_rom(test_program, start_adres=0)

        # Systeemtellers & Performance Tuning
        self.totale_ticks = 0
        self.cycles_per_frame = 50

        self.time_io = 0.0
        self.time_gui = 0.0

    def is_system_idle(self):
        """Controleert of alle aangesloten CPU's idle/HALT zijn."""
        return all(cpu.is_completely_idle() for cpu in self.cpus)

    def start(self):
        """Start de master clock van de emulator"""
        print(f"--- START SYSTEM SIMULATIE MET {self.num_cpus} CPU(S) ---")
        self.start_tijd = time.perf_counter()
        self.gameloop()
        self.root.mainloop()

    
    def gameloop(self):
        """De centrale klok-pulse die alle CPU's en de MMU synchroon tikt."""
        IO_PRESCALER = 5000

        for _ in range(self.cycles_per_frame):
            if not self.is_system_idle():
                # # A. Tik elke actieve CPU binnen exact dezelfde klokcyclus
                # for cpu in self.cpus:
                #     if not cpu.is_completely_idle():
                #         cpu.tick()
                
                # A1. Master / I/O-consumer CPU 0 altijd eerst
                if not self.cpus[0].is_completely_idle():
                    self.cpus[0].tick()

                # A2. Overige worker-CPU's in willekeurige volgorde per tick
                random.shuffle(self.worker_cpus)
                for cpu in self.worker_cpus:
                    if not cpu.is_completely_idle():
                        cpu.tick()

                # B. Sluit de klokcyclus af op de MMU (wissen van bus-locks)
                self.mmu.tick()

                # C. I/O Controller verversen (Meet I/O tijd!)
                if self.totale_ticks % IO_PRESCALER == 0:
                    t_io_start = time.perf_counter()
                    self.io_controller.tick()
                    self.time_io += time.perf_counter() - t_io_start

                self.totale_ticks += 1

                # D. Optionele logging
                if self.show_log:
                    log_items = [f"Tick {self.totale_ticks:02d}"]
                    for cpu in self.cpus:
                        log_items.append(
                            f"CPU{cpu.ID}: {cpu.fsm_state:<7} (PC: {cpu.PC:<2})"
                        )
                    print(" | ".join(log_items))

            else:
                t_io_start = time.perf_counter()
                self.io_controller.tick()
                self.time_io += time.perf_counter() - t_io_start
                break

        # Interface verversen (Meet GUI / Panel tijd!)
        t_gui_start = time.perf_counter()
        self.panel.update_cores(self.cpus[0].cores)
        self.io_controller.tick()       # Flush the IO-controller
        # self.root.update_idletasks()
        self.time_gui += time.perf_counter() - t_gui_start
        self.root.update_idletasks()

        # Stop-conditie wanneer ALLE CPU's idle zijn
        if self.is_system_idle():
            eind_tijd = time.perf_counter()
            totale_tijd = eind_tijd - self.start_tijd
            khz = (self.totale_ticks / totale_tijd) / 1000
            self.print_eindrapportage(totale_tijd, khz)
            return

        self.root.after(0, self.gameloop)

    
    def print_eindrapportage(self, totale_tijd, khz):
        # Optellen van alle CPU-componenten
        tot_ucore = sum(cpu.time_ucore for cpu in self.cpus)
        tot_gc = sum(cpu.time_gc for cpu in self.cpus)
        tot_context = sum(cpu.time_context for cpu in self.cpus)
        tot_main = sum(cpu.time_main for cpu in self.cpus)

        sum_cpu_time = tot_ucore + tot_gc + tot_context + tot_main
        
        # Wat overblijft na aftrek van CPU, I/O en GUI is pure Python/OS runtime overhead
        gemeten_overhead = sum_cpu_time + self.time_io + self.time_gui
        time_python_overhead = max(0.0, totale_tijd - gemeten_overhead)

        """Drukt de eindrapportage af van het gehele systeem."""
        print("\n==========================================================")
        print("             SIMULATIE SUCCESVOL BEËINDIGD                ")
        print("==========================================================")
        print(f"Aantal CPU's              : {self.num_cpus}")
        print(f"Totale Ticks              : {self.totale_ticks}")
        print(f"Totale Tijd               : {totale_tijd:.4f} seconden")
        print(f"Snelheid                  : {khz:.2f} kHz op de host machine.")
        print("=========================================================")
        print("                        MMU BUS                          ")
        print("==========================================================")
        print(f"Totale Geheugen Reads     : {self.mmu.stats['reads']:,}")
        print(f"Totale Geheugen Writes    : {self.mmu.stats['writes']:,}")
        print(f"Shared Memory Reads       : {self.mmu.stats['shared_reads']:,}")
        print(f"Shared Memory Writes      : {self.mmu.stats['shared_writes']:,}")
        print(f"Totale Bus hits (no-lock) : {self.mmu.stats['hits']:,}")
        print(f"Totale Bus Stalls (Lock)  : {self.mmu.stats['stalls']:,}")
        if self.mmu.stats['writes'] > 0:
            stall_pct = (self.mmu.stats['stalls'] / self.mmu.stats['writes']) * 100
            print(f"Stall-ratio (t.o.v. write): {stall_pct:.2f}%")
        print("==========================================================\n")

        print("\n==========================================================")
        print("             SternZ32 HARDWARE PROFILING REPORT            ")
        print("==========================================================")
        print(f"Totale Verstreken Tijd (Wall-Clock) : {totale_tijd:8.2f} s  (100.0%)")
        print("----------------------------------------------------------")
        print(f"1. uCore Compute Matrix             : {tot_ucore:8.2f} s  ({(tot_ucore/totale_tijd)*100:5.1f}%)")
        print(f"2. Garbage Collection (Wezen-check) : {tot_gc:8.2f} s  ({(tot_gc/totale_tijd)*100:5.1f}%)")
        print(f"3. Context Threads (Scheduler)      : {tot_context:8.2f} s  ({(tot_context/totale_tijd)*100:5.1f}%)")
        print(f"4. Main CPU Pipelines               : {tot_main:8.2f} s  ({(tot_main/totale_tijd)*100:5.1f}%)")
        print(f"5. Emulated I/O Controller          : {self.time_io:8.2f} s  ({(self.time_io/totale_tijd)*100:5.1f}%)")
        print(f"6. Panel Updates                    : {self.time_gui:8.2f} s  ({(self.time_gui/totale_tijd)*100:5.1f}%)")
        print(f"7. Python Runtime & TK-tasks        : {time_python_overhead:8.2f} s  ({(time_python_overhead/totale_tijd)*100:5.1f}%)")
        print("==========================================================\n")

        

        print("==========================================================")
        print("               PER-CPU STATUS & PROFILING                 ")
        print("==========================================================")
        for cpu in self.cpus:
            cpu_total_time = cpu.time_ucore + cpu.time_gc + cpu.time_context + cpu.time_main
            safe_cpu_tot = cpu_total_time if cpu_total_time > 0 else 0.0001
            max_ctx = getattr(cpu, 'max_contexts', 0)
            
            print(
                f"  --- EINDSTATUS CPU {cpu.ID} (Vrije Cores:"
                f" {len(cpu.free_cores)}/32) ---"
            )
            print(
                f"  ├── FSM State: {cpu.fsm_state:<13} | PC: {cpu.PC:<4} |"
                f" Max CTX: {max_ctx:<2} | Actieve Tijd: {cpu_total_time:6.2f} s"
            )
            print(
                f"  ├── uCore Matrix     : {cpu.time_ucore:6.2f} s "
                f" ({(cpu.time_ucore/safe_cpu_tot)*100:5.1f}% van CPU-tijd)"
            )
            print(
                f"  ├── GC (Wezen-check) : {cpu.time_gc:6.2f} s "
                f" ({(cpu.time_gc/safe_cpu_tot)*100:5.1f}% van CPU-tijd)"
            )
            print(
                f"  ├── CTX Scheduler    : {cpu.time_context:6.2f} s "
                f" ({(cpu.time_context/safe_cpu_tot)*100:5.1f}% van CPU-tijd)"
            )
            print(
                f"  └── Main Pipeline    : {cpu.time_main:6.2f} s "
                f" ({(cpu.time_main/safe_cpu_tot)*100:5.1f}% van CPU-tijd)\n"
            )
        print("==========================================================\n")

        # print("\n==========================================================")
        # print("          SHARED GEHEUGEN DUMP (Adres 1024 t/m 1033)      ")
        # print("==========================================================")
        # for addr in range(1024, 1044): # shared range
        # # for addr in range(2048, 2068): # Private range
        # # for addr in range(2212, 2220): # 
        #     waarde = self.mmu.memRead(addr, cpu_id=0)
        #     print(f"Adres {addr:<4} | Waarde: {waarde:>10}")
        # print("==========================================================\n")

        debugger = PostMortemDebugger(self.mmu, self.cpus, default_start=2048, default_count=20)
        debugger.run()


# --- DIRECTE UITVOERING ---
if __name__ == "__main__":
    # Lees optioneel het aantal CPU's als 2e command-line argument
    # Gebruik: python SternZ32A.py [firmware.bin] [aantal_cpus]
    aantal_cpus = 1

    if len(sys.argv) > 2:
        try:
            aantal_cpus = int(sys.argv[2])
        except ValueError:
            print(
                f"Ongeldig aantal CPU's '{sys.argv[2]}', terugval naar 1 CPU."
            )

    mainboard = SternZ32Mainboard(num_cpus=aantal_cpus)
    mainboard.start()
```

## `assemblerV2.py`
```py
# assembler.py
from opcodes import Op

# Handige mapping voor de registernummers van de Inmos-Z32 CPU
REGISTERS = {
    'I': 0, 'R0': 0,
    'A': 1, 'R1': 1,
    'B': 2, 'R2': 2,
    'C': 3, 'R3': 3,
    'K': 4, 'R4': 4,
    'L': 5, 'R5': 5,
    'M': 6, 'R6': 6,
    'X': 7, 'R7': 7,
    'Y': 8, 'R8': 8,
    'Z': 9, 'R9': 9,
}

def assemble(source_code: str) -> list:
    """Vertaalt Inmos-Z32 / STERN assembly tekst naar een lijst met machinecode integers."""
    lines = []
    
    # --- STAP 1: Schoonmaken van de code ---
    for line in source_code.splitlines():
        # Verwijder comments en spaties aan de randen
        line = line.split(';')[0].strip()
        if not line:
            continue
        lines.append(line)

    # --- STAP 2: PASS 1 - Labels verzamelen ---
    labels = {}
    instruction_lines = []
    current_address = 0

    for line in lines:
        if line.endswith(':'):
            # Dit is een label (bijv. "IO_POLL_LOOP:")
            label_name = line[:-1].strip()
            labels[label_name] = current_address
        else:
            # Dit is een daadwerkelijke instructie
            instruction_lines.append(line)
            current_address += 1

    # --- STAP 3: PASS 2 - Vertalen naar Machinecode ---
    machine_code = []

    for current_address, line in enumerate(instruction_lines):
        parts = line.replace(',', ' ').split()
        mnemonic = parts[0].upper()
        
        # Haal de opcode op uit de Op IntEnum
        if not hasattr(Op, mnemonic):
            raise SyntaxError(f"Onbekende instructie '{mnemonic}' op adres {current_address}")
        opcode = int(getattr(Op, mnemonic))

        # FORMAT: ZERO (Geen argumenten, bijv. HALT, NOP en nu ook IOSYNC)
        if len(parts) == 1:
            if mnemonic in ['IOSYNC']:
                # IOSYNC heeft geen argumenten en levert puur de opcode op
                machine_code.append(opcode)
            else:
                machine_code.append(opcode)
            continue

        # FORMAT: ONE_ADDR (Sprongen naar labels of harde adressen)
        if mnemonic in ['JMP', 'JMPF', 'JMPT', 'CALL', 'SUCCES', 'FAIL', 'SYNC']:
            target = parts[1]
            addr = labels[target] if target in labels else int(target)
            val = addr * 100 + opcode
            machine_code.append(val)
            continue

        # FORMAT: ONE_REG (Bijv: INC K of DEC A)
        if mnemonic in ['INC', 'DEC', 'RETURN']:
            reg1_str = parts[1].upper()
            if reg1_str not in REGISTERS:
                raise SyntaxError(f"Onbekend register '{reg1_str}' op adres {current_address}")
            reg1 = REGISTERS[reg1_str]
            val = reg1 * 100 + opcode 
            machine_code.append(val)
            continue

        # FORMAT: TWO_REG_VAL / TWO_REG_ADDR / TWO_REG_REG
        # (Bijv: LDI A 42, maar nu ook: OUT A 1 of IN B 6)
        reg1_str = parts[1].upper()
        if reg1_str not in REGISTERS:
            raise SyntaxError(f"Onbekend register '{reg1_str}' op adres {current_address}")
        reg1 = REGISTERS[reg1_str]

        arg2_str = parts[2].upper()
        
        # Is het tweede argument een CPU-register? (Bijv. ADD A B)
        if arg2_str in REGISTERS:
            reg2 = REGISTERS[arg2_str]
            val = (reg2 * 10 + reg1) * 100 + opcode
        else:
            # Het is een directe waarde, IO-registernummer of een label (Bijv. OUT A 2 of IN B 6)
            arg2 = labels[arg2_str] if arg2_str in labels else int(arg2_str)
            val = (arg2 * 10 + reg1) * 100 + opcode

        machine_code.append(val)

    return machine_code
```

## `frontpanelZ32G.py`
```py

import tkinter as tk

class FrontPanel:
    def __init__(self, master_root, num_cores=32):
        """
        Geïntegreerd Frontpaneel dat meelift op de gedeelde root van het mainboard.
        Dit voorkomt Tkinter-overhead en multi-loop crashes.
        """
        self.root = master_root
        
        # Optioneel: Je kunt de titel van de root hier overschrijven of aanpassen
        self.root.title("STERN-Z32 Central Dashboard & Frontpanel")
        
        self.leds = []
        
        # Dynamische grid-indeling (bijv. 8 kolommen breed voor 32 cores)
        kolommen = 8
        
        # Bouw de LED-matrix op binnen de meegegeven root
        for i in range(num_cores):
            row = i // kolommen
            col = i % kolommen
            
            # Frame voor de layout van deze specifieke core LED
            frame = tk.Frame(self.root, bg="#1e1e1e", padx=10, pady=10)
            frame.grid(row=row, column=col)
            
            # De LED zelf (een Canvas cirkel)
            canvas = tk.Canvas(frame, width=30, height=30, bg="#1e1e1e", highlightthickness=0)
            canvas.pack()
            
            # Teken de initiële rode (IDLE) cirkel
            circle = canvas.create_oval(2, 2, 28, 28, fill="#ff0000", outline="#3a3a3a")
            
            # Label voor het Core ID
            label = tk.Label(frame, text=f"Core {i:02d}", fg="#888888", bg="#1e1e1e", font=("Courier", 8))
            label.pack()
            
            self.leds.append((canvas, circle))
            
    def update_cores(self, cores):
        """Update de kleuren van de LEDs live op basis van de werkelijke uCore statussen."""
        color_map = {
            'IDLE': '#ff0000',     # Fel rood
            'WORKING': '#ffaa00',  # Oranje/Geel
            'VALID': '#00ff00'     # Groen (Data staat klaar!)
        }
        
        for i, core in enumerate(cores):
            # Veiligheidsklepje voor het geval de CPU minder cores heeft dan het paneel
            if i >= len(self.leds):
                break
                
            canvas, circle = self.leds[i]
            color = color_map.get(core.coreStatus, '#555555')
            canvas.itemconfig(circle, fill=color)
```

## `frontpanelZ32NT.py`
```py
import tkinter as tk


class FrontPanel:
    def __init__(self, master_root, num_cores=32):
        self.root = master_root
        self.root.title("STERN-Z32 Central Dashboard & Frontpanel")

        self.leds = []
        self._last_status = [None] * num_cores
        kolommen = 8

        for i in range(num_cores):
            row = i // kolommen
            col = i % kolommen

            frame = tk.Frame(self.root, bg="#1e1e1e", padx=10, pady=10)
            frame.grid(row=row, column=col)

            canvas = tk.Canvas(
                frame, width=30, height=30, bg="#1e1e1e", highlightthickness=0
            )
            canvas.pack()

            circle = canvas.create_oval(
                2, 2, 28, 28, fill="#ff0000", outline="#3a3a3a"
            )

            label = tk.Label(
                frame,
                text=f"Core {i:02d}",
                fg="#888888",
                bg="#1e1e1e",
                font=("Courier", 8),
            )
            label.pack()

            self.leds.append((canvas, circle))

    def update_cores(self, cores):
        color_map = {
            "IDLE": "#ff0000",
            "WORKING": "#ffaa00",
            "VALID": "#00ff00",
        }

        limit = min(len(cores), len(self.leds))
        for i in range(limit):
            status = cores[i].coreStatus
            if status == self._last_status[i]:
                continue
            self._last_status[i] = status
            canvas, circle = self.leds[i]
            canvas.itemconfig(circle, fill=color_map.get(status, "#555555"))
```

## `graphDisplay.py`
```py

import tkinter as tk
import sys


# =========================================================================
# HARDWARE GRAPHICAL DISPLAY PERIPHERAL (480x640)
# =========================================================================

class GraphicalDisplay:
    def __init__(self, master_root):
        """Fysieke Grafische Peripheral met eigen VRAM en hardware clipping."""
        self.window = tk.Toplevel(master_root)
        self.window.title("SternZ32G - Graphical Display Peripheral")
        self.window.configure(bg="#1a1a1a")
        
        self.width = 640
        self.height = 480
        self.command_cache = []
        
        # --- HARDWARE PALETTE LOOKUP TABLE (LUT) - 16 KLEUREN ---
        # Standaard 16-kleuren palet (CGA / EGA geïnspireerd, geoptimaliseerd voor warmtekaarten)
        # self.palette = {
        #     0:  "#000000",  # Zwart (Koud / Achtergrond)
        #     1:  "#000080",  # Donkerblauw
        #     2:  "#0000FF",  # Blauw
        #     3:  "#0080FF",  # Lichtblauw
        #     4:  "#00FFFF",  # Cyan
        #     5:  "#00FF80",  # Turkoois / Mint
        #     6:  "#00FF00",  # Felgroen
        #     7:  "#80FF00",  # Geelgroen
        #     8:  "#FFFF00",  # Geel
        #     9:  "#FFC800",  # Goud / Oranjegeel
        #     10: "#FF8000",  # Oranje
        #     11: "#FF4000",  # Roodoranje
        #     12: "#FF0000",  # Felrood
        #     13: "#FF0080",  # Roze / Magenta
        #     14: "#FF80FF",  # Lichtmagenta
        #     15: "#FFFFFF"   # Helderwit (Maximale hitte)
        # }
        self.palette = {
            0:  "#000000",  # 0: Zwart (Achtergrond / Nul-punt)
            1:  "#000055",  # 1: Zeer donkerblauw (Ijskoud)
            2:  "#0000BB",  # 2: Diepblauw
            3:  "#0055FF",  # 3: Helderblauw
            4:  "#00AAFF",  # 4: Hemelsblauw / Cyan
            5:  "#00FFCC",  # 5: Mint / Aquamarijn
            6:  "#00CC00",  # 6: Diepgroen
            7:  "#88FF00",  # 7: Fel Lime/Geelgroen
            8:  "#FFFF00",  # 8: Puur Geel
            9:  "#FFBB00",  # 9: Goud / Warmgeel
            10: "#FF7700",  # 10: Helder Oranje
            11: "#FF3300",  # 11: Roodoranje
            12: "#D00000",  # 12: Dieprood
            13: "#FF0055",  # 13: Fel Felrood / Crimson
            14: "#FFAA55",  # 14: Gloeiend Oranje-Geel (Zeer heet)
            15: "#FFFFFF"   # 15: Helderwit (Kern van de warmtebron)
}

        # Teken-oppervlak
        self.canvas = tk.Canvas(self.window, width=self.width, height=self.height, bg="#000000", highlightthickness=0)
        self.canvas.pack(padx=10, pady=10)

    def receive_command(self, instruction, value1, value2, value3):
        self.command_cache.append({
            "instruction": instruction,
            "value1": value1,  # Kleur (0 t/m 15)
            "value2": value2,  # X
            "value3": value3   # Y
        })

    def tick(self):
        """Verwerkt gecachte plots en past strikte hardware-clipping toe."""
        while self.command_cache:
            cmd = self.command_cache.pop(0)
            inst = cmd["instruction"]
            
            if inst == "clear":
                self.canvas.delete("all")
                
            elif inst == "plot":
                x = cmd["value2"]
                y = cmd["value3"]
                
                # --- HARDWARE CLIPPING ---
                if 0 <= x < self.width and 0 <= y < self.height:
                    # Modulo 16 dwingt de index af binnen het 16-kleuren palet
                    color_idx = cmd["value1"] % 16
                    color = self.palette[color_idx]
                    
                    # Teken een 1x1 pixel (of groter blok op basis van je pixel-schaal)
                    self.canvas.create_rectangle(x, y, x+0, y+0, outline="", fill=color)
```

## `graphDisplayNT.py`
```py
from collections import deque
import tkinter as tk


class GraphicalDisplay:
    def __init__(self, master_root):
        self.window = tk.Toplevel(master_root)
        self.window.title("SternZ32G - Graphical Display Peripheral")
        self.window.configure(bg="#1a1a1a")

        self.width = 640
        self.height = 480
        self.command_cache = deque()

        self.palette = {
            0: "#000000",
            1: "#000055",
            2: "#0000BB",
            3: "#0055FF",
            4: "#00AAFF",
            5: "#00FFCC",
            6: "#00CC00",
            7: "#88FF00",
            8: "#FFFF00",
            9: "#FFBB00",
            10: "#FF7700",
            11: "#FF3300",
            12: "#D00000",
            13: "#FF0055",
            14: "#FFAA55",
            15: "#FFFFFF",
        }

        self.canvas = tk.Canvas(
            self.window,
            width=self.width,
            height=self.height,
            bg="#000000",
            highlightthickness=0,
        )
        self.canvas.pack(padx=10, pady=10)

        self.image = tk.PhotoImage(width=self.width, height=self.height)
        self.image.put("#000000", to=(0, 0, self.width, self.height))
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.image)

    def receive_command(self, instruction, value1, value2, value3):
        self.command_cache.append(
            {
                "instruction": instruction,
                "value1": value1,
                "value2": value2,
                "value3": value3,
            }
        )

    def tick(self):
        if not self.command_cache:
            return

        pending_rows = {}  # y -> {x: hex_color}
        cleared = False

        while self.command_cache:
            cmd = self.command_cache.popleft()
            inst = cmd["instruction"]

            if inst == "clear":
                pending_rows.clear()
                cleared = True
            elif inst == "plot":
                x = cmd["value2"]
                y = cmd["value3"]
                if 0 <= x < self.width and 0 <= y < self.height:
                    color = self.palette[cmd["value1"] % 16]
                    pending_rows.setdefault(y, {})[x] = color

            if cleared:
                self.image.put("#000000", to=(0, 0, self.width, self.height))

        # Groepeer aangrenzende pixels op dezelfde scanline tot één PhotoImage.put()-regel
        for y in sorted(pending_rows):
            row_map = pending_rows[y]
            xs = sorted(row_map)
            run_start = xs[0]
            run_colors = [row_map[xs[0]]]
            prev_x = xs[0]

            for x in xs[1:]:
                color = row_map[x]
                if x == prev_x + 1:
                    run_colors.append(color)
                else:
                    self._put_run(run_start, y, run_colors)
                    run_start = x
                    run_colors = [color]
                prev_x = x
            self._put_run(run_start, y, run_colors)

    def _put_run(self, x0, y, colors):
        if len(colors) == 1:
            self.image.put(colors[0], to=(x0, y, x0 + 1, y + 1))
        else:
            row_spec = "{" + " ".join(colors) + "}"
            self.image.put(row_spec, to=(x0, y))
```

## `memoryMMU.py`
```py
"""
========================================================================================
INMOS-Z32 CPU MEMORY MAP (Virtueel / Logisch Adresbereik)
========================================================================================

Adresbereik (Decimaal)  | Geheugensegment   | Toegang    | Omschrijving & Kenmerken
----------------------------------------------------------------------------------------
0 tot progEnd           | Program (Page0)   | Read-Only  | Executeerbare machinecode (ROM).
(bijv. 0 - 1023)        |                   |            | Alleen te laden via write_rom().
                        |                   |            |
progEnd + 1 t/m sharedEnd| Shared Memory    | Read/Write | Gedeelde data-ruimte tussen CPU's.
(bijv. 1024 - 2047)     |                   |            | Beveiligd met cyclus-locking (64w).
                        |                   |            |
sharedEnd + 1 t/m memEnd| Private Memory    | Read/Write | Afgeschermd privégeheugen per CPU.
(bijv. 2048 - 2559)     |                   |            | Unieke offset per cpu_id (Lazy Page).
----------------------------------------------------------------------------------------
Totale omvang: memEnd + 1 woorden (bijv. 2560 woorden)

Dynamische Grenzen & Formules:
  - progEnd   = Page0 - 1
  - sharedEnd = progEnd + Shared
  - memEnd    = sharedEnd + Private
========================================================================================
"""



class MMU:

    def __init__(self, Page0=1024, Private=512, Shared=1024, block_size=64):
        self.progMem = [0] * Page0
        self.sharedMem = [0] * Shared

        self.privatedPages = {}
        self.privatePageSize = Private

        self.progEnd = Page0 - 1
        self.sharedEnd = self.progEnd + Shared
        self.memEnd = self.sharedEnd + Private

        # Blok-level bus-locking per klokcyclus
        self.block_size = block_size
        self.cycle_locks = {}           # Onthoudt {block_id: cpu_id} voor de HUIDIGE klokcyclus

        # Geheugen-statistieken / tellers
        self.stats = {
            "reads": 0,
            "writes": 0,
            "stalls": 0,
            "hits": 0,
            "shared_writes": 0,
            "shared_reads": 0
        }

    def create_private_page(self, cpu_id):
        if cpu_id not in self.privatedPages:
            self.privatedPages[cpu_id] = [0] * self.privatePageSize

    def memSize(self):
        return self.memEnd + 1

    def tick(self):
        """Wordt aan het einde van elke centrale klokcyclus aangeroepen.

        Wist alle bus-reservaties zodat in de volgende cyclus iedereen weer
        vrije toegang heeft.
        """
        self.cycle_locks.clear()

    def memRead(self, adres, cpu_id=0):
        self.stats["reads"] += 1
        if 1024 <= adres <= self.sharedEnd: # (of afhankelijk van je grenzen)
            self.stats["shared_reads"] += 1

        if adres < 0 or adres > self.memEnd:
            raise ValueError(
                f"Adres {adres} valt buiten het totale geheugenbereik (0 -"
                f" {self.memEnd})"
            )

        # 1. Read-Only Program memory
        if adres <= self.progEnd:
            return self.progMem[adres]

        # 2. Shared memory
        elif adres <= self.sharedEnd:
            offset = adres - (self.progEnd + 1)
            return self.sharedMem[offset]

        # 3. Private memory
        else:
            offset = adres - (self.sharedEnd + 1)
            if cpu_id not in self.privatedPages:
                self.create_private_page(cpu_id)
            return self.privatedPages[cpu_id][offset]

    def memWrite(self, value, adres, cpu_id=0):
        self.stats["writes"] += 1
        if adres < 0 or adres > self.memEnd:
            raise ValueError(
                f"Adres {adres} valt buiten het totale geheugenbereik (0 -"
                f" {self.memEnd})"
            )

        # 1. Program memory is Read-Only!
        if adres <= self.progEnd:
            raise PermissionError(
                f"Poging tot schrijven naar Read-Only programmageheugen op"
                f" adres {adres}"
            )

        # 2. Shared memory met automatische cyclus-locking
        elif adres <= self.sharedEnd:
            offset = adres - (self.progEnd + 1)
            block_id = offset // self.block_size
            owner = self.cycle_locks.get(block_id)

            # Als het blok vrij is of al geclaimd door DEZE cpu in deze cyclus
            if owner is None or owner == cpu_id:
                self.stats["shared_writes"] += 1
                if owner == cpu_id:
                    self.stats["hits"] +=1
                    
                self.cycle_locks[block_id] = cpu_id
                self.sharedMem[offset] = value
                return "OK"
            else:
                # Een ANDERE CPU was in deze klokcyclus al eerder met schrijven naar dit blok!
                self.stats["stalls"] += 1
                # print(
                #     f"[MMU STALL] cpu={cpu_id} owner={owner} "
                #     f"adres={adres} offset={offset} block={block_id}"
                # )
                return "STALL"

        # 3. Private memory schrijven
        else:
            offset = adres - (self.sharedEnd + 1)
            if cpu_id not in self.privatedPages:
                self.create_private_page(cpu_id)
            self.privatedPages[cpu_id][offset] = value
            return "OK"

    def write_rom(self, code_words, start_adres=0):
        """Bypasst de Read-Only beveiliging om geassembleerde machinecode

        in het programmageheugen te laden voor de start van de simulatie.
        """
        if (
            start_adres < 0
            or (start_adres + len(code_words) - 1) > self.progEnd
        ):
            raise ValueError(
                f"Programma (grootte {len(code_words)}) past niet binnen"
                f" het progMem-bereik (0 t/m {self.progEnd})"
            )

        for i, word in enumerate(code_words):
            self.progMem[start_adres + i] = word
```

## `opcodes.py`
```py

from enum import IntEnum

class Op(IntEnum):
    # --- FORMAT: ZERO ---
    NOP     = 10
    HALT    = 11      # Implemented
    IOSYNC  = 12      # NEW: Non-blocking tick voor de IO-controller
    SUSPEND = 14      # Implemented
    # RTI   = 15

    CLOSE     = 29      # Implemented
    AUTOCLOSE = 13      # Implemented

    # --- FORMAT: ONE_ADDR ---
    JMPF  = 20      # Implemented
    JMPT  = 21      # Implemented
    JMP   = 22      # Implemented
    # CALL  = 24
    # CALLX = 25
    # INT   = 26

    SUCCES  = 16      # Implemented
    FAIL    = 17      # Implemented
    SYNC    = 18      # Implemented
    ALLSYNC = 19      # Cluster-brede Barrier Sync

    # --- NIEUWE ATOMIC LOCK OPCODES ---
    LOCK    = 23      # Atomaire test-and-set op shared memory adres (set SUCCES)
    UNLOCK  = 24      # Geef shared memory mutex weer vrij

    # --- FORMAT: TWO_REG_VAL / TWO_REG_ADDR --- 
    LDI   = 31      # Implemented
    LDM   = 32      # Implemented
    LDX   = 33      # Implemented
    OUT   = 34      # NEW: Schrijf register Rx naar IO reg#
    IN    = 35      # NEW: Lees IO reg# naar register Rx
    STO   = 40      # Implemented
    STX   = 41      # Implemented
    ADDI  = 51      # Implemented
    SUBI  = 53      # Implemented
    MULI  = 61      # Implemented
    DIVI  = 63      # Implemented
    TST   = 70      # Implemented
    ANDI  = 82      # Implemented
    # STACK = 92
    # USTACK= 93

    CONTEXT = 27      # Implemented
    JOIN    = 28      # Implemented
    RCONTEXT= 36      # Remote Context Injection via CIU
    RBOOT   = 37      # Remote CPU Boot via CIU

    SHIFTL   = 43      # Implemented
    SHIFTR   = 46      # Implemented
    ROTL32   = 44      # Implemented
    RND32    = 45      # Implemented

    # --- FORMAT: TWO_REG_REG ---
    LD    = 30      # Implemented 
    ADD   = 50      # Implemented 
    SUB   = 52      # Implemented
    MUL   = 60      # Implemented
    MOD   = 65      # Implemented
    DIV   = 66      # Implemented
    TSTE  = 71      # Implemented
    TSTG  = 72      # Implemented

    XOR    = 42     # Implemented

    # --- CIU MAILBOX API (FORMAT: TWO_REG_REG) ---
    MSG_START = 83  # msg_start Rx, Ry (Rx = TAG, Ry = SIZE -> TxSlotID)
    MSG_WRITE = 84  # msg_write Ry, Rx (Ry = TxSlotID, Rx = Value)
    MSG_READ  = 88  # msg_read Ry, Rx  (Ry = RxSlotID, Rx <- Data)
    

    # --- FORMAT: ONE_REG ---
    # GPU   = 94
    # CALLS = 95
    INC   = 80     # Implemented
    DEC   = 81     # Implemented
    TSTZ  = 73     # Implemented
    CPUID = 96     # Implemented
    PID   = 94     # Implemented
    LOCKP   = 90     # NEW: Register-indirect atomic lock via pointer
    UNLOCKP = 91     # NEW: Register-indirect atomic unlock via pointer

    # --- CIU MAILBOX API (FORMAT: ONE_REG) ---
    MSG_DONE  = 85  # msg_done Ry      (Ry = TxSlotID)
    MSG_OPEN  = 86  # msg_open Rx      (Rx <- RxSlotID)
    MSG_PROBE = 87  # msg_probe Rx     (Rx <- TAG)
    MSG_CLOSE = 89  # msg_close Ry     (Ry = RxSlotID)

# Vaste sets voor de decoder om snel het format te matchen
FORMAT_ZERO        = {Op.NOP, Op.HALT, Op.CLOSE, Op.IOSYNC, Op.AUTOCLOSE, Op.SUSPEND}
FORMAT_ONE_ADDR    = {
    Op.JMPF, Op.JMPT, Op.JMP, Op.SUCCES, Op.FAIL, 
    Op.SYNC, Op.ALLSYNC, Op.LOCK, Op.UNLOCK
}
FORMAT_ONE_REG     = {
    Op.INC, Op.DEC, Op.TSTZ, Op.CPUID, Op.PID, Op.LOCKP, Op.UNLOCKP,
    Op.MSG_DONE, Op.MSG_OPEN, Op.MSG_CLOSE, Op.MSG_PROBE
}
FORMAT_TWO_REG_REG = {
    Op.LD, Op.ADD, Op.SUB, Op.MUL, Op.MOD, Op.DIV, Op.TSTE, Op.TSTG, Op.XOR,
    Op.MSG_START, Op.MSG_WRITE, Op.MSG_READ
}
FORMAT_TWO_REG_VAL = {
    Op.LDI, Op.LDM, Op.LDX, Op.OUT, Op.IN, Op.STO, Op.STX, 
    Op.SHIFTL, Op.SHIFTR, Op.ROTL32, Op.RND32, Op.CONTEXT, Op.JOIN, 
    Op.ADDI, Op.SUBI, Op.MULI, Op.DIVI, Op.TST, Op.ANDI, Op.RCONTEXT,
    Op.RBOOT, 
}


class Reg(IntEnum):
    I  = 0  # Index Register (Vaste hardware-koppeling voor LDX/STX)
    A  = 1  # Accumulator / Algemeen register 1
    B  = 2  # Algemeen register 2
    C  = 3  # Algemeen register 3
    K  = 4  # Algemeen register 4
    L  = 5  # ... enzovoorts tot R9 ...
    M  = 6
    X  = 7
    Y  = 8
    Z  = 9





# ucode instructions rom
# ucode instruction map to ucore primitives
# ucode instructions are called by de CPU intructionn(dispatch)
MICROCODE_ROM = {
    'ldv':    ['mv_tv',  'setResult'],
    'ld':     ['valid_v', 'valid_w', 'mv_wv', 'setResult'],
    'stv':    ['mv_vt',  'setResult'],
    'status': ['status', 'setResult'],

    'add':    ['valid_v', 'valid_w', 'add', 'setResult'],
    'sub':    ['valid_v', 'valid_w', 'sub', 'setResult'],
    'mul':    ['valid_v', 'valid_w', 'mul', 'setResult'],
    'div':    ['valid_v', 'valid_w', 'div', 'setResult'],

    'inc':    ['valid_v', 'inc_v', 'setResult'],
    'dec':    ['valid_v', 'dec_v', 'setResult'],

    'tstz':   ['valid_v', 'tstz', 'setResult'],
    'tstn':   ['valid_v', 'tstn', 'setResult'],
    'tst':    ['valid_v', 'mv_tw', 'cmpe', 'setResult'],

    'cmpe':   ['valid_v', 'valid_w', 'cmpe',  'setResult'],
    'cmpne':  ['valid_v', 'valid_w', 'cmpne', 'setResult'],
    'cmpgt':  ['valid_v', 'valid_w', 'cmpgt', 'setResult'],
    'cmplt':  ['valid_v', 'valid_w', 'cmplt', 'setResult'],

    'andi':   ['valid_v', 'mv_tw',   'and_vw',   'setResult'],
    'xor_vw': ['valid_v', 'valid_w', 'xor_vw',   'setResult'],

    'shftl':  ['valid_v', 'mv_tw',   'shftl_vw', 'setResult'],
    # 'shftr':  ['valid_v', 'abs_v',   'mv_tw',    'shftr_vw',   'setResult'],
    'shftr': ['valid_v', 'abs_v', 'mv_tw', 'shftr_vw', 'sign_vxor', 'setResult'],
    'rol32':  ['valid_v', 'mv_tw',   'rol32_vw', 'setResult'],

    'addi':   ['valid_v', 'mv_tw', 'add', 'setResult'],
    'subi':   ['valid_v', 'mv_tw', 'sub', 'setResult'],
    'muli':   ['valid_v', 'mv_tw', 'mul', 'setResult'],
    'divi':   ['valid_v', 'mv_tw', 'div', 'setResult'],

    


   'slow_mul': [
        'valid_v',             # 0: Wacht op A en onthoud teken
        'valid_w',             # 1: Wacht op B en onthoud teken
        'abs_v',               # 2: Maak V positief voor de lus
        'abs_w',               # 3: Maak W positief voor de lus
        
        # --- SWAP OPTIMALISATIE ---
        'cmplt',               # 4: Is V < W?
        ('bra_true', 4),       # 5: JA? Sla de swap over! Spring +4 verder -> naar clr_t (index 9)
        'mv_vt',               # 6: T = V
        'mv_wv',               # 7: V = W (V is nu de kleinste teller!)
        'mv_tw',               # 8: W = T (W is nu de grootste opteller!)
        
        # --- DE LUS ---
        'clr_t',               # 9: T = 0 (Reset accumulator)
        'tstz',                # 10: Is V == 0?
        ('bra_true', 4),       # 11: JA? Lus klaar! Spring +4 verder -> naar mv_tv (index 15)
        'add_tw',              # 12: T = T + W
        'dec_v',               # 13: V = V - 1
        ('bra_always', -4),    # 14: Spring -4 terug -> naar tstz (index 10)
        
        # --- AFRONDING ---
        'mv_tv',               # 15: Zet het positieve resultaat uit T terug in V
        'sign_vxor',           # 16: Pas het onthouden teken toe op V via XOR!
        'setResult'            # 17: Meld aan de CPU dat de core VALID is
    ],

    'mod' : [
        'valid_v',         # 0: Vacht op invoer V (het grote getal komt in self.value)
        'valid_w',         # 1: Wacht op invoer W (de deler komt in self.work)
        
        # --- HOOFD GUARD: CHECK DELER OP 0 (Puur intern!) ---
        'mv_vt',           # 2: T = V (Sla het grote getal VEILIG op in kluis T)
        'mv_wv',           # 3: V = W (Zet de deler W tijdelijk in V om te kunnen testen)
        'tstz',            # 4: Is V (de deler) gelijk aan 0?
        ('bra_true', 8),   # 5: JA? De deler is 0! Spring direct naar setResult (+8 -> index 13)
        
        # --- NOPE? HERSTEL V EN REKEN-SAFE MAKEN ---
        'mv_tv',           # 6: V = T (Haal het grote getal weer onbeschadigd uit kluis T)
        'abs_v',           # 7: Maak V positief (signed arithmetic safe)
        'abs_w',           # 8: Maak W positief
        
        # --- DE VEILIGE MODULO LUS ---
        'cmplt',           # 9:  self.status = (self.value < self.work)
        ('bra_true', 3),   # 10: JA? Klaar! Spring +3 naar setResult (index 13)
        'sub',             # 11: self.value = self.value - self.work
        ('bra_always', -3),# 12: Spring -3 terug naar cmplt (index 9)
        
        'setResult'        # 13: Meld aan de CPU dat we VALID zijn
    ],


    # 'sm32_rnd': [
    #     'valid_v',         # 0: Wacht op invoer V
    #     'mv_tw',           # 1: Laad de immediate integer (bijv. 7) in W
        
    #     # --- HARDWARE SHUFFLE ---
    #     #'shftl_vw',        # 2: V = V << W (Shift de sleutel met 7)
    #     'rol32_vw', 
    #     'add',             # 3: V = V + W  (Tel de mixer-waarde 7 erbij op)
    #     'rol32_vw',        # 4: V = V ROL32 W (Roteer het resultaat nogmaals met 7)
        
    #     'setResult'        # 5: Klaar!
    # ],
    'rnd32': [
        'valid_v',         # 0: Wacht op de invoerwaarde in V (de seed/state)
        'mv_tw',           # 1: Laad de immediate constante in W
        'rol32_vw',        # 2: Roteer V over W
        'xor_vw',          # 
        'add',             # 3: Tel W op bij V voor de mix
        'rol32_vw',        # 4: Roteer nogmaals voor extra diffusie
        'setResult'        # 5: Geef het nieuwe 32-bit pseudo-random getal vrij
    ],
}








encrypt_program = """
    LDI M 287454020           ; Value of the master key
    STO M 512           ; Store masterkey at 512

    ; ==========================================================
    ;  3 HARDWARE RUIS-BYTES (SALT / IV) - VERANDER DIT PER BERICHT!
    ; ==========================================================
    LDI B 142           ; Ruis byte 1
    STO B 516           ; Openlijk op 516 voor de ontvanger
    LDI B 90            ; Ruis byte 2
    STO B 517           ; Openlijk op 517 voor de ontvanger
    LDI B 203           ; Ruis byte 3
    STO B 518           ; Openlijk op 518 voor de ontvanger

    LDI I 0             ; zet de index register
    ; LDI X 1             ; zet de stap grote
    
    LDI C 72            ; 'H'
    STX C 520
    INC I 
    LDI C 101           ; 'e'
    STX C 520
    INC I 
    LDI C 108           ; 'l'
    STX C 520
    INC I 
    LDI C 108           ; 'l'
    STX C 520
    INC I 
    LDI C 111           ; 'o'
    STX C 520
    INC I 
    LDI C 32            ; ' ' (Spatie) 32
    STX C 520
    INC I 
    LDI C 119           ; 'w'
    STX C 520
    INC I 
    LDI C 111           ; 'o'
    STX C 520
    INC I 
    LDI C 114           ; 'r'
    STX C 520
    INC I 
    LDI C 108           ; 'l'
    STX C 520
    INC I 
    LDI C 100           ; 'd'
    STX C 520
    INC I 
    
    LDI C 0             ; Null-terminator (Einde van het bericht)
    STX C 520

    

    ; ==========================================================
    ;  DE LUS: BEREKEN PIN-CODE SIGNATURE VANAF ADRES 520 TILL 0
    ; ==========================================================
        LDI I 0             ; Reset index register naar begin van de string (0)
        LDI A 0             ; Register A wordt onze PIN-code accumulator
        LDI Z 0             ; Register Z houden we op 0 voor de terminator-check

    PIN_LOOP:
        LDX C 520           ; Laad het karakter op (520 + I) in register C
        TSTE Z C            ; Is het geladen karakter gelijk aan 0 (Null-terminator)?
        JMPT PIN_DONE       ; JA? Dan zijn we klaar met de string! Spring uit de lus.

        ADD A C             ; NEE? Tel de ASCII-waarde van het karakter op bij A
        INC I               ; Verhoog de index I met stapgrootte X (1)
        JMP PIN_LOOP        ; Spring terug naar het begin van de lus

    PIN_DONE:
        STO A 513           ; Store de uiteindelijke PIN-code in 513

    ; --- HASH FUNCTIE: Hash(MasterKey, PIN) ---
        LDM M 512           ; M = Master Key
        LDM A 513           ; A = PIN-code Checksum
        
        XOR M A             ; Stap 1: Meng de PIN-code direct met de Master Key
        ROTL32 M 7          ; Stap 2: Roteer de hele boel 7 bits naar links
        SHIFTL A 3          ; Stap 3: Geef de PIN een extra shift-offset van 3 bits
        ADD M A             ; Stap 4: Smelt de twee gemanipuleerde waarden samen
        
        STO M 514           ; Sla de hash op in adres 514
        
    ; ==========================================================
    ;  ENCRYPTIE: EERST DE GENERATOR 3X KICKEN MET RUIS, DAN DE LUS
    ; ==========================================================
        LDM K 514           ; K = Basis-hash (de start-sleutel)

        LDM B 516           ; Grijp openbare ruis 1 (bijv. een random 32-bit getal)
        ADD K B             ; Meng de ruis direct in de status van K
        SM32_RND K 7        ; Kick 1: Roteer en mix met vaste constante 7

        LDM B 517           ; Grijp openbare ruis 2
        ADD K B             ; Meng ruis 2 in K
        SM32_RND K 7        ; Kick 2: Roteer en mix weer

        LDM B 518           ; Grijp openbare ruis 3
        ADD K B             ; Meng ruis 3 in K
        SM32_RND K 7        ; Kick 3: De ultieme synchronisatie-shake

        LDI I 0             ; Reset index I naar 0
        LDI Z 0             ; Nul-waarde voor terminator-check
        ; LDI X 1             ; Stapgrootte 1

    ENCRYPT_LOOP:
        LDX C 520           ; C = Geheugen[520 + I]
        
        TSTE Z C            ; Vergelijk C met 0
        JMPT ENCRYPT_DONE   ; Als nul, stop
        
        XOR C K             ; C = C XOR K (CPU stalt hier automatisch als K nog werkt!)
        STX C 532           ; Geheugen[532 + I] = C

        SM32_RND K 7        ; Binnen de lus rollen we supersnel door met vaste constante 7!
        
        INC I
        JMP ENCRYPT_LOOP    ; Terug naar start

    ENCRYPT_DONE:


    ; For debugging, change the pincode and/or mastercode here
    ; LDI Y 999
    ; STO Y 513       ; corrupt the pincode
    ; LDI Y 173
    ; STO Y 512       ; guess the mastercode
    
    ; --- RE-HASH FOR DECRYPTOR ---
        LDM M 512           
        LDM A 513           
        XOR M A             
        ROTL32 M 7          
        SHIFTL A 3          
        ADD M A             
        STO M 514           


    ; ==========================================================
    ;  DECRYPTIE: EXACT DEZELFDE 3 KICKS VÓÓR DE LUS START
    ; ==========================================================
        LDM K 514           ; Laad de Hash opnieuw in K

        LDM B 516           ; Grijp openbare ruis 1 (bijv. een random 32-bit getal)
        ADD K B             ; Meng de ruis direct in de status van K
        SM32_RND K 7        ; Kick 1: Roteer en mix met vaste constante 7

        LDM B 517           ; Grijp openbare ruis 2
        ADD K B             ; Meng ruis 2 in K
        SM32_RND K 7        ; Kick 2: Roteer en mix weer

        LDM B 518           ; Grijp openbare ruis 3
        ADD K B             ; Meng ruis 3 in K
        SM32_RND K 7        ; Kick 3: De ultieme synchronisatie-shake

        LDI I 0             ; Reset index I naar 0
        LDI Z 0             ; Nul-waarde voor terminator-check
        ; LDI X 1             ; Step-size

    DECRYPT_LOOP:
        LDX C 532           ; C = Versleutelde data uit [532+I]
        
        TSTE Z C            
        JMPT DECRYPT_DONE   
        
        XOR C K             ; (CPU stalt ook hier puur op de hardware-interlock van K)
        STX C 544           ; De gedecodeerde string komt op 544       

        SM32_RND K 7        ; Rol synchroon door met constante 7
                    
        INC I
        JMP DECRYPT_LOOP    

    DECRYPT_DONE:

        HALT
"""

# some assembly programming here to keep main.py clear and redeble
# assembly_program = """ 
#         ; --- XOR TEST PROGRAMMA ---
#             LDI K 487          ; value of the master key
#             LDI C 72           ; Laad data (72) in register C

#             XOR C K            ; D = D ^ M
#             STO C 520          ; Sla resultaat terug op in geheugen
#             HALT
#             """



assembly_program = """ 
    ;
; ==========================================================
;  TESTPROGRAMMA: SHIFTL EN ROTL32 HARDWARE VERIFICATIE
; ==========================================================
    ; --- DEEL 1: SHIFTL TEST (8-bits overflow check) ---
    LDI A 15            ; Laad getal 15 (binair: 0000 1111) in Register A
    SHIFTL A 4          ; Verschuif 4 posities links -> (binair: 1111 0000 = decimaal 240)
    STO A 520           ; Sla resultaat op op adres 100. Verwacht: 240

    LDI A 240           ; Laad getal 240 (binair: 1111 0000) opnieuw
    SHIFTL A 4          ; Verschuif nogmaals 4 posities links
                        ; In een pure 8-bits grens zou dit 0 worden, maar omdat
                        ; shftl_vw oneindig doorwerkt verwachten we hier:
                        ; binair: 1111 0000 0000 = decimaal 3840
    STO A 521           ; Sla op op adres 101. Verwacht: 3840

    ; --- DEEL 2: ROTL32 TEST (32-bits boundary wrap-around) ---
    LDI B 1             ; Laad getal 1 (binair: 31 nullen en een 1 helemaal rechts)
    ROTL32 B 1          ; Roteer 1 positie naar links
    STO B 522           ; Sla op op adres 102. Verwacht: 2

    ; Nu de ultieme test: we zetten een bit aan de linkerkant van het 32-bits venster
    ; Hexadecimaal 0x80000000 is decimaal 2147483648 (de allerhoogste bit staat aan)
    LDI B 2147483648    ; Hoogste bit (bit 31) is 1, de rest is 0
    ROTL32 B 1          ; Roteer 1 positie naar links. 
                        ; Die linker bit MOET er nu aan de rechterkant (bit 0) weer inrollen!
    STO B 523           ; Sla op op adres 103. Verwacht: 1 (de bit is rond gegaan!)

    ; --- DEEL 3: COMBINATIE TEST (Crypto-stijl mixing) ---
    LDI C 72            ; ASCII 'H' (binair: 0100 1000)
    ROTL32 C 8          ; Roteer 8 posities naar links -> schuift naar het tweede byte
    STO C 524           ; Sla op op adres 104. Verwacht: 18432

    HALT                ; Beëindig de simulatie en stop alle cores
        """



context_test = """
    ; ==========================================================
    ;  HOOFD-CPU CODE (Start vanaf PC = 0)
    ; ==========================================================
    LDI M 287454020     ; Adres 0: Laad de Master Key
    STO M 512           ; Adres 1: Sla op op 512
    LDI A 55            ; Adres 2: Bereid invoerwaarde voor de thread voor
    STO A 513           ; Adres 3: Sla PIN op op 513

    ; Start de parallelle thread! 
    ; Register A (waarde 55) wordt meegegeven als start-uCore.
    ; Het startadres van de thread-code begint exact op Adres 12.
    ; CONTEXT A 12        ; Adres 4: Lanceer THREAD_START op PC=12
    CONTEXT A THREAD_START

    ; Terwijl de thread asynchroon draait, doet de hoofd-CPU hier nuttig werk
    LDI B 10            ; Adres 5: R2 (B) = 10
    LDI X 10
    MUL B X             ; Adres 6: B = 10 * 10 = 100
    STO B 500           ; Adres 7: Sla 100 op op adres 500

    ; Jouw geïntegreerde JOIN-lus:
    ; We proberen te joinen. Als de thread NIET klaar is (fsm_state != 'DONE'),
    ; dan springt de hardware direct terug naar Adres 8 (zichzelf) en faalt de join.
    ; Als de thread WEL klaar is, oogst hij het resultaat in C en loopt de PC door naar 9.
WAIT_FOR_THREAD:
    ; JOIN A 9            ; Adres 8: Probeer te joinen in C. Indien niet klaar, spring naar 8.
    JOIN A WAIT_FOR_THREAD

    STO A 514           ; Adres 9: Succes! Sla het geoogste thread-resultaat op op 501
    HALT                ; Adres 10: Hoofd-CPU stopt.

    ; ==========================================================
    ;  THREAD CONTEXT CODE (Begint exact op PC = 11)
    ; ==========================================================
THREAD_START:
    LDI B 5             ; Adres 11: R2 (B) = 5
    MUL A B             ; Adres 12: R1 (A) = A + B = 55 + 5 = 60
    CLOSE               ; Adres 13: Thread is klaar, uCore in A blijft VALID!
"""

context_test1 = """
; ==========================================================
;  HOOFD-CPU: MULTI-CONTEXT STRESS TEST
; ==========================================================
    ; Stap 1: Bereid de invoerwaarden voor in registers
    LDI A 10            ; Thread 1 invoer = 10
    LDI B 20            ; Thread 2 invoer = 20
    LDI C 30            ; Thread 3 invoer = 30

    ; Stap 2: Lanceer 3 contexten parallel!
    ; De assembler lost de labels THREAD_1, THREAD_2, THREAD_3 direct op.
    CONTEXT A THREAD_1  ; Lanceer Thread 1 (werkt met uCore van A)
    CONTEXT B THREAD_2  ; Lanceer Thread 2 (werkt met uCore van B)
    CONTEXT C THREAD_3  ; Lanceer Thread 3 (werkt met uCore van C)

    ; Terwijl er nu 3 uCores tegelijk vechten om de round-robin ticks,
    ; doet de hoofd-CPU zelf ook nog een flinke achtergrondklus:
    LDI X 5
    LDI Y 5
    MUL X Y             ; X = 5 * 5 = 25
    STO X 500           ; Sla resultaat van hoofd-CPU op op adres 500

    

    ; ==========================================================
    ;  HARDWARE SYNCHRONISATIE BARRIÈRE (The OCCAM Join)
    ; ==========================================================
WAIT_T1:
    JOIN A WAIT_T1      ; Wacht op Thread 1. Indien klaar: oogst resultaat in A.
    STO A 512           ; Sla resultaat Thread 1 op op adres 512

WAIT_T2:
    JOIN B WAIT_T2      ; Wacht op Thread 2. Indien klaar: oogst resultaat in B.
    STO B 513           ; Sla resultaat Thread 2 op op adres 513

WAIT_T3:
    JOIN C WAIT_T3      ; Wacht op Thread 3. Indien klaar: oogst resultaat in C.
    STO C 514           ; Sla resultaat Thread 3 op op adres 514

    LDI Z 0
    LD Z C

    HALT                ; Volledige systeemstop!

; ==========================================================
;  PARALLELLE THREAD CODES (Draaien asynchroon)
; ==========================================================
THREAD_1:
    LDI X 5
    MUL A X             ; A = 10 * 5 = 50 (Zware uCore MUL!)
    CLOSE               ; Beëindig thread, uCore in A blijft VALID

THREAD_2:
    LDI X 10
    MUL B X             ; B = 20 * 10 = 200 (Zware uCore MUL!)
    CLOSE               ; Beëindig thread, uCore in B blijft VALID

THREAD_3:
    LDI X 100
    ADD C X             ; C = 30 + 100 = 130 (Snelle uCore ADD)
    CLOSE               ; Beëindig thread, uCore in C blijft VALID
"""


context_test1a = """
; ==========================================================
;  HOOFD-CPU: MULTI-CONTEXT STRESS TEST
; ==========================================================
    ; Stap 1: Bereid de invoerwaarden voor in registers
    LDI A 10            ; Thread 1 invoer = 10
    LDI B 20            ; Thread 2 invoer = 20
    LDI C 30            ; Thread 3 invoer = 30

    ; Terwijl er nu 3 uCores tegelijk vechten om de round-robin ticks,
    ; doet de hoofd-CPU zelf ook nog een flinke achtergrondklus:
    LDI X 5
    LDI Y 5
    MUL X Y             ; X = 5 * 5 = 25
    
    ; ==========================================================
    ;  HARDWARE SYNCHRONISATIE BARRIÈRE (The OCCAM Join)
    ; ==========================================================

    LDI X 5
    MUL A X             ; A = 10 * 5 = 50 (Zware uCore MUL!)
    

    LDI X 10
    MUL B X             ; B = 20 * 10 = 200 (Zware uCore MUL!)
    
WAIT_T3:
    LDI X 100
    ADD C X             ; C = 30 + 100 = 130 (Snelle uCore ADD)

    STO X 500           ; Sla resultaat van hoofd-CPU op op adres 500
    STO A 512           ; Sla resultaat Thread 1 op op adres 512
    STO B 513           ; Sla resultaat Thread 2 op op adres 513
    STO C 514           ; Sla resultaat Thread 3 op op adres 514
    

    HALT                ; Volledige systeemstop!

;
"""


context_stress = """
; ==========================================================
;  15x CONTEXT STRESSTEST (Gecorrigeerd)
; ==========================================================
    LDI A 5             ; Bronwaarde voor de threads (blijft ALTIJD 1)
    LDI I 0             ; Lus-teller I = 0
    LDI Y 150            ; De doelwaarde (15 iteraties)
    LDI X 0             ; Totaalteller X = 0
    
SPAWN_LOOP:
    TSTE I Y            
    JMPT FLUSH_REMAINING 

    CONTEXT A THREAD_WORKER 
    FAIL MATRIX_FULL_HANDLER  

    INC I   

    JOIN B SPAWN_LOOP
    ADD X B

    JMP SPAWN_LOOP      

MATRIX_FULL_HANDLER:
    ; Oogst in register B in plaats van A! Hierdoor blijft Master-register A intact.
    JOIN B MATRIX_FULL_HANDLER 
    
    ADD X B             ; Tel het resultaat uit B op bij het totaal X

    JMP SPAWN_LOOP

; ==========================================================
;  FINALE FLUSH
; ==========================================================
FLUSH_REMAINING:
    ; Oogst ook hier in register B!
    JOIN B ALL_DONE     

    ADD X B
    JMP FLUSH_REMAINING

ALL_DONE:

    SYNC FLUSH_REMAINING

    STO X 512           ; Sla het eindresultaat op op adres 512
    HALT                

; ==========================================================
;  PARALLELLE WORKER THREAD CODE
; ==========================================================
THREAD_WORKER: 
    LDI M 42
    LDI L 42
    MUL M L

    LDI B 1             
    MUL B A  

    RETURN B
    ;CLOSE
"""


display_test = """
; ==============================================================================
;  STERN-Z32 PLATFORM: FULL PERIPHERAL INTEGRATION TEST
;  Doel: KBD input uitlezen, echoën naar TextDisplay en plotten op GraphDisplay
; ==============================================================================

    LDI Z 0             ; Register Z = 0 (Gebruikt voor de NULL-check van KBD)
    LDI Y 1             ; Register Y = 1 (Constante voor Device Type 1: Karakter)
    LDI X 2             ; Register X = 2 (Constante voor Device Type 2: Grafisch)
    LDI L 27

    CONTEXT Z REFRESH

    ; We zetten alvast een vaste startpositie klaar voor het grafische display
    LDI B 100           ; B = X-as coördinaat (start op 100)
    LDI C 100           ; C = Y-as coördinaat (start op 100)

IO_POLL_LOOP:
    ; IOSYNC              ; Geef de IO-controller een kloktik om buffers te verversen
    
    ; --- STAP 1: LEES KEYBOARD ---
    IN A 6              ; Lees invoerreg6 (KBD) uit naar Register A
    TSTE A Z            ; Vergelijk de ingelezen waarde met 0 (NULL)
    JMPT IO_POLL_LOOP   ; Als A == 0 (geen toets ingedrukt), vlieg direct terug in de lus

    TSTE A L
    JMPT END

    ; --- STAP 2: ECHO NAAR CHARACTER DISPLAY ---
    OUT Y 0             ; Schrijf Devicetype 1 (Karakter) naar reg0
    OUT A 1             ; Schrijf de ASCII-waarde van de toets naar reg1 (value1)
    LDI K 1             ; Instructie 1 = Print karakter
    OUT K 5             ; Schrijf naar reg5 -> activeert de write_flag!

    ; IOSYNC

    ; --- STAP 3: PLOT SYNCHROON OP GRAPHICAL DISPLAY ---
    OUT X 0             ; Schrijf Devicetype 2 (Grafisch) naar reg0
    LDI K 2             ; Kleurcode 2 (Rood) naar Register K
    OUT K 1             ; Schrijf kleur naar reg1 (value1)
    OUT B 2             ; Schrijf huidige X-coördinaat (B) naar reg2 (value2)
    OUT C 3             ; Schrijf huidige Y-coördinaat (C) naar reg3 (value3)
    LDI K 2             ; Instructie 2 = Plot pixel
    OUT K 5             ; Schrijf naar reg5 -> activeert de write_flag!

    ; --- STAP 4: UPDATE PARAMETERS VOOR HET VOLGENDE KARAKTER ---
    INC B               ; Verschuif de X-as voor de volgende plot (schuin lijntje)
    INC C               ; Verschuif de Y-as
    
    JMP IO_POLL_LOOP    ; Spring terug en wacht op de volgende toetsaanslag

END:
    HALT

REFRESH:
    IOSYNC
    JMP REFRESH
"""








context_test2 = """
; ==============================================================================
;  PARALLEL MATRIX ENCRYPTIE & DECRYPTIE PROGRAMMA (INMOS-Z32 EDITION)
;  Strategie: Master-CPU geeft karakter (C) mee via CONTEXT en regelt de opslag.
; ==============================================================================

    LDI M 287454020     ; Master Key
    STO M 512           ; Sla op op adres 512

    ; Hardware ruis-bytes (Salt / IV)
    LDI B 142           
    STO B 516           ; Openlijk op 516 voor de ontvanger
    LDI B 90            
    STO B 517           ; Openlijk op 517 voor de ontvanger
    LDI B 203           
    STO B 518           ; Openlijk op 518 voor de ontvanger

    ; --- DATA INITIALISATIE (Origineel bericht vanaf adres 520) ---
    LDI I 0             
    LDI C 72            ; 'H'
    STX C 520
    INC I 
    LDI C 101           ; 'e'
    STX C 520
    INC I 
    LDI C 108           ; 'l'
    STX C 520
    INC I 
    LDI C 108           ; 'l'
    STX C 520
    INC I 
    LDI C 111           ; 'o'
    STX C 520
    INC I 
    LDI C 32            ; ' ' (Spatie)
    STX C 520
    INC I 
    LDI C 119           ; 'w'
    STX C 520
    INC I 
    LDI C 111           ; 'o'
    STX C 520
    INC I 
    LDI C 114           ; 'r'
    STX C 520
    INC I 
    LDI C 108           ; 'l'
    STX C 520
    INC I 
    LDI C 100           ; 'd'
    STX C 520
    INC I 
    LDI C 0             ; Null-terminator (Einde van het bericht)
    STX C 520

    ; ==========================================================
    ;  FASE 1: BEREKEN PIN-CODE SIGNATURE & PRE-SHARES SLEUTEL (SERIEEL)
    ; ==========================================================
    LDI I 0             ; Reset index register naar begin van de string (0)
    LDI A 0             ; Register A wordt onze PIN-code accumulator
    LDI Z 0             ; Register Z houden we op 0 voor de terminator-check

PIN_LOOP:
    LDX C 520           ; Laad het karakter op (520 + I) in register C
    TSTE Z C            ; Is het geladen karakter gelijk aan 0 (Null-terminator)?
    JMPT PIN_DONE       ; JA? Spring uit de lus.

    ADD A C             ; NEE? Tel de ASCII-waarde op bij A
    INC I               ; Verhoog de index I
    JMP PIN_LOOP        

PIN_DONE:
    STO A 513           ; Store de uiteindelijke PIN-code in 513

    ; --- HASH FUNCTIE: Hash(MasterKey, PIN) ---
    LDM M 512           ; M = Master Key
    LDM A 513           ; A = PIN-code Checksum
    
    XOR M A             ; Meng de PIN-code met de Master Key
    ROTL32 M 7          ; Roteer 7 bits naar links
    SHIFTL A 3          ; Geef de PIN een extra shift-offset van 3 bits
    ADD M A             ; Smelt de twee waarden samen
    STO M 514           ; Sla de basis-hash op in adres 514
    
    ; --- DE 3 OPENBARE RUIS-KICKS ---
    LDM K 514           ; K = Basis-hash

    LDM B 516           ; Grijp openbare ruis 1
    ADD K B             ; Meng de ruis in K
    SM32_RND K 7        ; Kick 1

    LDM B 517           ; Grijp openbare ruis 2
    ADD K B             
    SM32_RND K 7        ; Kick 2

    LDM B 518           ; Grijp openbare ruis 3
    ADD K B             
    SM32_RND K 7        ; Kick 3: Volledig gesynchroniseerd!

    STO K 515           ; Sla deze stabiele basis-keystream op op adres 515 voor de workers


    ; ==========================================================
    ;  FASE 2: ENCRYPTIE LUS (MASTER STUURT DATA, WORKER REKENT)
    ; ==========================================================
    LDI I 0             ; Reset index I naar 0
    LDI Z 0             ; Nul-waarde voor terminator-check

ENCRYPT_LOOP:
    LDX C 520           ; C = Geheugen[520 + I]
    
    TSTE Z C            ; Vergelijk C met 0
    JMPT ENCRYPT_DONE   ; Als nul, stop de encryptie-lus
    
    ; Lanceer de thread. De uCore krijgt de waarde van Register C mee!
    CONTEXT C THREAD_ENCRYPT_WORKER 

    ; De Master-CPU wacht hier op de hardware-interlock tot deze specifieke uCore klaar is.
    ; Zodra de worker 'CLOSE' aanroept, landt de versleutelde byte weer in ons Register C.
WAIT_FOR_ENC_CORE:
    JOIN C WAIT_FOR_ENC_CORE 

    ; Sla het geoogste resultaat op de juiste indexpositie op
    STX C 532           ; Geheugen[532 + I] = Versleutelde byte
    
    INC I               ; Volgende karakter
    JMP ENCRYPT_LOOP    

ENCRYPT_DONE:



    ; ==========================================================
    ;  FASE 3: DECRYPTIE LUS (EXACT DEZELFDE PARALLELLE LOGICA)
    ; ==========================================================
    LDI I 0             ; Reset index I naar 0

DECRYPT_LOOP:
    LDX C 532           ; C = Versleutelde data uit Geheugen[532 + I]
    
    TSTE Z C            ; Vergelijk C met 0 (einde encrypted string)
    JMPT DECRYPT_DONE   ; Als nul, stop de decryptie-lus
    
    ; Lanceer de decryptie worker en geef de encrypted byte mee via C
    CONTEXT C THREAD_DECRYPT_WORKER 

    ; Wacht tot de uCore de SM32_RND en XOR heeft afgerond
WAIT_FOR_DEC_CORE:
    JOIN C WAIT_FOR_DEC_CORE 

    ; Schrijf de herstelde byte weg via de gecontroleerde Master-index
    STX C 544           ; De gedecodeerde string komt op Geheugen[544 + I]       
                
    INC I               
    JMP DECRYPT_LOOP    

DECRYPT_DONE:
    HALT                ; Het programma is succesvol doorlopen!


; ==============================================================================
;  HARDWARE WORKER THREAD CODE BLOKKEN (Draaien autonoom op de uCores matrix)
; ==============================================================================

THREAD_ENCRYPT_WORKER:
    ; Bij de start bevat ons lokale Register A (R1) de waarde van de byte
    ; die de Master CPU via de CONTEXT-instructie heeft meegegeven.

    LDM K 515           ; Haal de pre-shared basis-sleutel op uit het geheugen
    SM32_RND K 7        ; Voer de zware cryptografische transformatie uit

    XOR C K             ; Versleutel de byte: A = A XOR K

    ; We geven de waarde in Register A terug aan de Master via de CLOSE/JOIN hardware.
    CLOSE               ; Lever de uCore terug aan de matrix-pool!


THREAD_DECRYPT_WORKER:
    ; Identiek aan de encryptie-worker, maar herstelt de data
    LDM K 515           
    SM32_RND K 7        

    XOR C K             ; XOR met dezelfde K heft de encryptie weer op

    CLOSE               ; Geef de core vrij en retourneer de waarde in A
"""
```

## `postmortem_debugger.py`
```py
# postmortem_debugger.py


class PostMortemDebugger:
    """Eenvoudige interactieve post-mortem inspector voor MMU en CPU's na HALT."""

    def __init__(self, mmu, cpus, default_start: int = 2048, default_count: int = 24) -> None:
        self.mmu = mmu
        self.cpus = cpus
        self.default_start = default_start
        self.default_count = default_count

    def dump(self, start: int, count: int, cpu_id: int = 0) -> None:
        count = max(1, count)
        end = start + count
        print(f"\n--- GEHEUGEN DUMP [{start} .. {end - 1}] (CPU {cpu_id}) ---")
        for addr in range(start, end):
            waarde = self.mmu.memRead(addr, cpu_id=cpu_id)
            print(f"Adres {addr:<5} | Waarde: {waarde:>10}")

    def cpus_summary(self) -> None:
        print("\n--- CPU OVERZICHT ---")
        for cpu in self.cpus:
            max_ctx = getattr(cpu, "max_contexts", 0)
            print(
                f"CPU {cpu.ID}: state={cpu.fsm_state} | PC={cpu.PC} | "
                f"vrije_cores={len(cpu.free_cores)}/32 | max_ctx={max_ctx}"
            )

    def run(self) -> None:
        print("\n[PostMortemDebugger] Typ 'q' om te stoppen, 'h' voor commando's.")
        self.dump(self.default_start, self.default_count, cpu_id=0)

        while True:
            try:
                raw = input("dbg> ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nAfsluiten debugger.")
                break

            if not raw:
                continue

            parts = raw.split()
            cmd = parts[0].lower()

            if cmd in ("q", "quit", "exit"):
                break
            elif cmd in ("h", "help", "?"):
                print("Commando's:")
                print("  q              - verlaat debugger direct")
                print("  m <start> [n]  - dump geheugen vanaf <start> (standaard n=24 woorden)")
                print("  s [n]          - dump SHARED vanaf 1024 (n woorden)")
                print("  p [n]          - dump PRIVATE vanaf 2048 (n woorden)")
                print("  c              - toon korte CPU-status")
            elif cmd == "c":
                self.cpus_summary()
            elif cmd == "s":
                n = int(parts[1]) if len(parts) > 1 else self.default_count
                self.dump(2048, n, cpu_id=0)
            elif cmd == "p":
                n = int(parts[1]) if len(parts) > 1 else self.default_count
                self.dump(3076, n, cpu_id=0)
            elif cmd == "m":
                if len(parts) < 2:
                    print("Gebruik: m <start_adres> [aantal_woorden]")
                    continue
                try:
                    start = int(parts[1])
                    n = int(parts[2]) if len(parts) > 2 else self.default_count
                except ValueError:
                    print("Ongeldig getal.")
                    continue
                self.dump(start, n, cpu_id=0)
            else:
                print(f"Onbekend commando '{cmd}'. Typ 'q' om te stoppen of 'h' voor hulp.")
```

## `sternZ32_bundele.md`
_(ingekort wegens grootte)_
```markdown
# SternZ32 Context Bundle

Root: `/home/janrutger/git/Multicore/SternZ32A`

## Bestanden
- `CIUbusV2r1.py`
- `ExecuterZ32AV2r2.py`
- `IOcontroller.py`
- `InmosZ32A.py`
- `InmosZ32NT.py`
- `SternZ32A.py`
- `assemblerV2.py`
- `frontpanelZ32G.py`
- `frontpanelZ32NT.py`
- `graphDisplay.py`
- `graphDisplayNT.py`
- `memoryMMU.py`
- `opcodes.py`
- `postmortem_debugger.py`
- `sternZ32_bundele.md`
- `sternz32_hardware_guide.md`
- `tekstdisplay.py`
- `tekstdisplayNT.py`
- `tools/bundel_script.py`
- `ucore.py`

## Recente wijzigingen
### git status --short
```text
M SternZ32A/IOcontroller.py
 M SternZ32A/SternZ32A.py
 M SternZ32A/memoryMMU.py
?? SternZ32A/InmosZ32NT.py
?? SternZ32A/frontpanelZ32NT.py
?? SternZ32A/graphDisplayNT.py
?? SternZ32A/sternZ32_bundele.md
?? SternZ32A/tekstdisplayNT.py
?? SternZ32A/tools/
```

### git diff HEAD --stat
```text
SternZ32A/IOcontroller.py | 4 ++--
 SternZ32A/SternZ32A.py    | 4 ++--
 SternZ32A/memoryMMU.py    | 5 ++++-
 3 files changed, 8 insertions(+), 5 deletions(-)
```

### git diff HEAD
```diff
diff --git a/SternZ32A/IOcontroller.py b/SternZ32A/IOcontroller.py
index 5b2f1da..610af34 100644
--- a/SternZ32A/IOcontroller.py
+++ b/SternZ32A/IOcontroller.py
@@ -2,6 +2,6 @@ import tkinter as tk
 import sys
 
-from tekstdisplay  import textDisplay 
-from graphDisplay  import GraphicalDisplay
+from tekstdisplayNT  import textDisplay 
+from graphDisplayNT  import GraphicalDisplay
 
 class IOController:
diff --git a/SternZ32A/SternZ32A.py b/SternZ32A/SternZ32A.py
index 86bcab4..84dcefc 100644
--- a/SternZ32A/SternZ32A.py
+++ b/SternZ32A/SternZ32A.py
@@ -8,6 +8,6 @@ import tkinter as tk
 import random
 from assemblerV2 import assemble
-from frontpanelZ32G import FrontPanel
-from InmosZ32A import CPU
+from frontpanelZ32NT import FrontPanel
+from InmosZ32NT import CPU
 from IOcontroller import IOController
 from postmortem_debugger import PostMortemDebugger
diff --git a/SternZ32A/memoryMMU.py b/SternZ32A/memoryMMU.py
index 18c9404..888c4b2 100644
--- a/SternZ32A/memoryMMU.py
+++ b/SternZ32A/memoryMMU.py
@@ -128,5 +128,8 @@ class MMU:
                 # Een ANDERE CPU was in deze klokcyclus al eerder met schrijven naar dit blok!
                 self.stats["stalls"] += 1
-                # print(f"Adres {adres} is locked, stalling to next tick")
+                # print(
+                #     f"[MMU STALL] cpu={cpu_id} owner={owner} "
+                #     f"adres={adres} offset={offset} block={block_id}"
+                # )
                 return "STALL"
 

```

## `CIUbusV2r1.py`
```py
from ExecuterZ32AV2r2 import HardwareContext

# --- CIU PACKET OPCODES ---
CMD_CONTEXT = 1          # Remote Context Injection (RCONTEXT)
CMD_BOOT = 2             # Remote CPU Boot / Wakeup
CMD_SYNC = 3             # Barrier Query (ALLSYNC)
CMD_MSG_RESERVE = 4      # Remote Mailbox: Reserveer schrijfslot
CMD_MSG_WRITE_DATA = 5   # Remote Mailbox: Schrijf datawoord
CMD_MSG_VALIDATE = 6     # Remote Mailbox: Zet status op VALID


class CIUBus:
    """Representeert de gedeelde CIU Interconnect Bus op het mainboard.
    Iedere CPU koppelt zijn CIU aan deze bus.
    """

    def __init__(self):
        self.nodes = {}  # Map van cpu_id -> ciu_instance
        self.rr_pointer = 0    # Hardware Round-Robin pointer voor eerlijke werklastverdeling

    def attach(self, ciu):
        """Koppelt een CIU aan de bus."""
        cpu_id = getattr(ciu.cpu, 'ID', None)
        if cpu_id is not None:
            self.nodes[cpu_id] = ciu

    def send_packet(self, target_cpu_id, packet):
        """Punt-naar-punt transmissie via de bus."""
        target_ciu = self.nodes.get(target_cpu_id)
        if target_ciu:
            return target_ciu.receive_packet(packet)
        return False

    def request_round_robin_context(self, sender_ciu, packet):
        """ECHTE ROUND-ROBIN BUS ARBITER:
        Scant alle beschikbare CPU's op de bus, roterend vanaf de laatst succesvolle positie.
        """
        if not self.nodes:
            return False

        cpu_ids = sorted(self.nodes.keys())
        num_nodes = len(cpu_ids)
        my_id = getattr(sender_ciu.cpu, 'ID', None)

        # Scant exact 1 ronde over de bus vanaf de huidige rr_pointer
        for i in range(num_nodes):
            current_idx = (self.rr_pointer + i) % num_nodes
            target_id = cpu_ids[current_idx]

            # Sla de zendende CPU zelf over
            if target_id == my_id:
                continue

            target_ciu = self.nodes[target_id]
            
            # Probeer de context aan te bieden
            if target_ciu.receive_packet(packet):
                # SUCCES! Schuif de Round-Robin pointer op naar de volgende CPU voor de volgende beurt
                self.rr_pointer = (current_idx + 1) % num_nodes
                return True

        return False  # Geen enkele CPU op de bus heeft capaciteit/vrije cores

    def broadcast_sync(self, sender_ciu):
        """Broadcast vraag naar alle ANDERE CPU's op de bus voor ALLSYNC."""
        packet = (CMD_SYNC, 0, 0, 0)
        for cpu_id, ciu in self.nodes.items():
            if ciu == sender_ciu:
                continue
            if not ciu.receive_packet(packet):
                return False  # Zodra één CPU niet idle is, faalt de sync
        return True


class CIU:
    """Channel Interface Unit - Bevindt zich op het CPU-silicon.
    Verbonden met de centrale CIUBus voor directe P2P communicatie
    en voorzien van de hardwarematige 512-slot FIFO Mailbox Controller.
    """

    HIGH_WATERMARK = 12  # Minimaal aantal vrije cores vereist op worker voor ACK
                         # 15 is de veilgige waarde voor ZScripting, 12 voor ZSprog
    MAILBOX_DEPTH = 512  # Hardware capaciteit FIFO

    def __init__(self, cpu, bus=None):
        self.cpu = cpu
        self.bus = bus
        if self.bus:
            self.bus.attach(self)

        # --- FIFO MAILBOX HARDWARE ---
        self.mailbox = [
            {
                "status": "FREE",
                "sender_cpuid": None,
                "msg_size": 0,
                "msg_tag": 0,
                "data": []
            }
            for _ in range(self.MAILBOX_DEPTH)
        ]

        self.write_pointer = 0
        self.read_pointer = 0
        self.active_messages = 0

        # Flow Control
        self.rx_flow_blocked = False
        self.WATERMARK_HIGH = 511
        self.WATERMARK_LOW = 256

        # Transactietabellen
        self.tx_slots = {}
        self.rx_slots = {}

        self.next_tx_id = 1
        self.next_rx_id = 1

    def attach_bus(self, bus):
        """Sluit de CIU achteraf aan op een bus."""
        self.bus = bus
        self.bus.attach(self)

    # =========================================================================
    # BUS-GEBASEERDE FUNCTIONALITEIT (RCONTEXT, RBOOT, ALLSYNC)
    # =========================================================================
    def request_remote_context(self, task_pc, arg_reg, arg_val, target_cpu_id=None):
        my_id = getattr(self.cpu, 'ID', 0)
        packet = (CMD_CONTEXT, arg_reg, arg_val, task_pc, my_id)

        if not self.bus:
            return False

        # 1. Specifieke adressering (Punt-naar-Punt)
        if target_cpu_id is not None:
            return self.bus.send_packet(target_cpu_id, packet)

        # 2. Automatische verdeling via de Echte Round-Robin Bus Arbiter
        return self.bus.request_round_robin_context(self, packet)

    def send_boot_remote(self, target_cpu_id, start_pc):
        """Boot een specifieke CPU via zijn ID over de bus."""
        if self.bus and target_cpu_id in self.bus.nodes:
            my_id = getattr(self.cpu, 'ID', 0)
            packet = (CMD_BOOT, 0, 0, start_pc, my_id)
            return self.bus.send_packet(target_cpu_id, packet)
        return False

    def are_all_neighbors_idle(self):
        """Controleert via de bus of ALLE andere CPU's in ruststand zijn."""
        if not self.bus:
            return True
        return self.bus.broadcast_sync(self)

    # =========================================================================
    # MAILBOX INSTRUCTIES (ZENDER / WRITE API)
    # =========================================================================

    def msg_start(self, rx_msg_tag, ry_msg_size, parent_id):
        my_id = getattr(self.cpu, 'ID', 0)

        # print(f"[DEBUG] msg_start my_id={my_id} parent_id={parent_id} tag={rx_msg_tag} size={ry_msg_size} tx_slots={list(self.tx_slots.keys())}")

        if parent_id == my_id:
            neighbor_ciu = self
        else:
            if not self.bus or parent_id not in self.bus.nodes:
                raise RuntimeError(
                    f"HARD EXIT [UNKNOWN_REMOTE_CPU]: Target CPU {parent_id} "
                    f"is niet aangesloten op de CIU bus."
                )
            neighbor_ciu = self.bus.nodes[parent_id]

        packet = (CMD_MSG_RESERVE, my_id, ry_msg_size, rx_msg_tag)
        remote_write_ptr = neighbor_ciu.receive_packet(packet)

        if remote_write_ptr is False or remote_write_ptr is None:
            return False, 0

        tx_id = self.next_tx_id
        self.next_tx_id = (self.next_tx_id % 65535) + 1

        self.tx_slots[tx_id] = {
            "remote_ciu": neighbor_ciu,
            "write_ptr": remote_write_ptr,
            "offset": 0
        }
        # print(f"[DEBUG] msg_start created tx_id={tx_id} ptr={remote_write_ptr} known={list(self.tx_slots.keys())}")

        return True, tx_id

    def msg_write(self, ry_tx_slot_id, rx_value):
        # print(f"[DEBUG] msg_write tx_id={ry_tx_slot_id} known={list(self.tx_slots.keys())}")
        if ry_tx_slot_id not in self.tx_slots:
            return False


        tx_info = self.tx_slots[ry_tx_slot_id]
        neighbor_ciu = tx_info["remote_ciu"]
        write_ptr = tx_info["write_ptr"]

        packet = (CMD_MSG_WRITE_DATA, write_ptr, rx_value, 0)
        success = neighbor_ciu.receive_packet(packet)

        if success:
            tx_info["offset"] += 1
            return True

        return False

    def msg_done(self, ry_tx_slot_id):
        # print(f"[DEBUG] msg_done tx_id={ry_tx_slot_id} known={list(self.tx_slots.keys())}")
        if ry_tx_slot_id not in self.tx_slots:
            return False


        tx_info = self.tx_slots[ry_tx_slot_id]
        neighbor_ciu = tx_info["remote_ciu"]
        write_ptr = tx_info["write_ptr"]

        packet = (CMD_MSG_VALIDATE, write_ptr, 0, 0)
        success = neighbor_ciu.receive_packet(packet)

        if success:
            del self.tx_slots[ry_tx_slot_id]
            return True

        return False

    # =========================================================================
    # MAILBOX INSTRUCTIES (ONTVANGER / READ API)
    # =========================================================================

    def msg_open(self):
        slot = self.mailbox[self.read_pointer]

        # print("[DEBUG] msg_open")

        if slot["status"] != "VALID":
            return False, 0

        slot["status"] = "READING"

        rx_id = self.next_rx_id
        self.next_rx_id = (self.next_rx_id % 65535) + 1

        self.rx_slots[rx_id] = {
            "fifo_index": self.read_pointer,
            "offset": 0
        }

        self.read_pointer = (self.read_pointer + 1) % self.MAILBOX_DEPTH
        return True, rx_id

    def msg_probe(self, expected_tag):
        # print("[DEBUG] msg_probe")
        slot = self.mailbox[self.read_pointer]
        if slot["status"] == "VALID" and slot["msg_tag"] == expected_tag:
            return True
        return False

    def msg_read(self, ry_read_slot_id):
        # print("[DEBUG] msg_read")
        if ry_read_slot_id not in self.rx_slots:
            return False, 0

        rx_info = self.rx_slots[ry_read_slot_id]
        fifo_idx = rx_info["fifo_index"]
        slot = self.mailbox[fifo_idx]

        if slot["status"] != "READING":
            return False, 0

        offset = rx_info["offset"]
        if offset >= len(slot["data"]):
            return False, 0

        val = slot["data"][offset]
        rx_info["offset"] += 1
        return True, val

    def msg_close(self, ry_read_slot_id):
        # print("[DEBUG] msg_close")
        if ry_read_slot_id not in self.rx_slots:
            return False

        fifo_idx = self.rx_slots[ry_read_slot_id]["fifo_index"]

        self.mailbox[fifo_idx]["status"] = "FREE"
        self.mailbox[fifo_idx]["data"] = []
        self.mailbox[fifo_idx]["sender_cpuid"] = None
        self.mailbox[fifo_idx]["msg_size"] = 0
        self.mailbox[fifo_idx]["msg_tag"] = 0

        if self.active_messages > 0:
            self.active_messages -= 1

        if self.rx_flow_blocked and self.active_messages <= self.WATERMARK_LOW:
            self.rx_flow_blocked = False

            cpu_id = getattr(self.cpu, 'ID', '?')
            print(
                f"\033[32m[CIU INFO    CPU {cpu_id}] ✅ Low Watermark bereikt "
                f"({self.active_messages}/{self.MAILBOX_DEPTH} slots bezet). "
                f"Flow Control opgeheven: inkomende berichten worden weer toegelaten!\033[0m"
            )

        del self.rx_slots[ry_read_slot_id]
        return True

    # =========================================================================
    # CIU PAKKET AFHANDELING
    # =========================================================================

    def receive_packet(self, packet):
        cmd, arg_reg, arg_val, target_pc, *extra = packet 

        if cmd == CMD_CONTEXT:
            # HIGH_WATERMARK aantal vrije cores vereist op worker voor ACK
            # 15 is de veilgige waarde voor ZScripting, 12 voor ZSprog
            if len(self.cpu.free_cores) < self.HIGH_WATERMARK:
            # if len(self.cpu.contexts) >= 3:                   # For debug purpose
                return False
            if self.cpu.fsm_state != "WAIT_FOR_WORK":
                return False

            source_cpu_id = extra[0] if extra else getattr(self.cpu, 'ID', 0)
            nieuwe_ctx = HardwareContext(
                self.cpu,
                source_reg=arg_reg,
                direct_value=arg_val,
                parent_cpu_id=source_cpu_id
            )
            nieuwe_ctx.PC = target_pc
            nieuwe_ctx.fsm_state = "FETCH"
            self.cpu.contexts.append(nieuwe_ctx)
            return True

        elif cmd == CMD_BOOT:
            if self.cpu.fsm_state not in ["WAIT_FOR_WORK", "HALT"]:
                return False
            if len(self.cpu.free_cores) < self.HIGH_WATERMARK:
                self.cpu.fsm_state = "HALT"
                return False

            if extra:
                self.cpu.parent_id = extra[0]

            self.cpu.PC = target_pc
            self.cpu.fsm_state = "FETCH"
            return True

        elif cmd == CMD_SYNC:
            return len(self.cpu.contexts) == 0

        elif cmd == CMD_MSG_RESERVE:
            sender_cpuid = arg_reg
            msg_size     = arg_val
            msg_tag      = target_pc

            if self.rx_flow_blocked:
                return False

            if self.active_messages >= self.WATERMARK_HIGH:
                self.rx_flow_blocked = True

                # --- DIAGNOSTISCHE WAARSCHUWING ---
                cpu_id = getattr(self.cpu, 'ID', '?')
                print(
                    f"\033[33m[CIU WARNING CPU {cpu_id}] ⚠️ High Watermark bereikt "
                    f"({self.active_messages}/{self.MAILBOX_DEPTH} slots bezet). "
                    f"Flow Control geactiveerd: inkomende berichten worden tijdelijk gestald!\033[0m"
                )

            if self.active_messages >= self.MAILBOX_DEPTH:
                raise RuntimeError(f"HARD EXIT [FIFO_OVERFLOW]: CPU {getattr(self.cpu, 'ID', '?')}")

            if self.mailbox[self.write_pointer]["status"] != "FREE":
                raise RuntimeError(f"HARD EXIT [POINTER_COLLISION]: CPU {getattr(self.cpu, 'ID', '?')}")

            reserved_ptr = self.write_pointer
            self.mailbox[reserved_ptr]["status"]       = "WRITING"
            self.mailbox[reserved_ptr]["sender_cpuid"] = sender_cpuid
            self.mailbox[reserved_ptr]["msg_size"]     = msg_size
            self.mailbox[reserved_ptr]["msg_tag"]      = msg_tag
            self.mailbox[reserved_ptr]["data"]         = []

            self.active_messages += 1
            self.write_pointer = (self.write_pointer + 1) % self.MAILBOX_DEPTH

            return reserved_ptr

        elif cmd == CMD_MSG_WRITE_DATA:
            write_ptr = arg_reg
            value     = arg_val

            slot = self.mailbox[write_ptr]
            if slot["status"] != "WRITING":
                return False

            slot["data"].append(value)
            return True

        elif cmd == CMD_MSG_VALIDATE:
            write_ptr = arg_reg
            slot = self.mailbox[write_ptr]

            if slot["status"] == "WRITING":
                slot["status"] = "VALID"

            return True

        return False
```

## `ExecuterZ32AV2r2.py`
```py
# Importeer de STERN-boekhouding uit het andere bestand
from opcodes import Op, FORMAT_ZERO, FORMAT_ONE_ADDR, FORMAT_ONE_REG, FORMAT_TWO_REG_REG, FORMAT_TWO_REG_VAL

class HardwareContext:
    def __init__(self, master_cpu, source_reg, direct_value=None, parent_cpu_id=None):
        self.parent_id = parent_cpu_id
        self.memory    = master_cpu.memory
        self.cores     = master_cpu.cores
        self.registers = {i: None for i in range(10)}

        # Lokale statusvlag per hardware-context
        self.status = 1

        if direct_value is not None:
            source_value = direct_value
        else:
            source_core_id = master_cpu.registers[source_reg]
            if source_core_id is None:
                raise RuntimeError(
                    f"Hardware Fault: Register {source_reg} bevat geen geldige ucore-wijzer!"
                )
            source_value = master_cpu.cores[source_core_id].value

        if not master_cpu.free_cores:
            master_cpu.status = 0
        else:
            allocated_core_id = master_cpu.free_cores.popleft()
            master_cpu.status = 1

            target_core = master_cpu.cores[allocated_core_id]
            target_core.value = source_value
            target_core.coreStatus = "VALID"
            target_core.upc = 0
            target_core.status = True
            target_core.work = 0
            target_core.transfer = 0
            target_core.sign_v = 0
            target_core.sign_w = 0

            self.registers[source_reg] = allocated_core_id

            self.fsm_state = "FETCH"
            self.MIR = None
            self.PC = 0
            self.decoded_opcode = 0
            self.decoded_reg1 = 0
            self.decoded_arg2 = 0
            self.last_test_core = None


# =========================================================================
# HELPER FUNCTIES VOOR UCORE REKENINSTRUCTIES
# =========================================================================

def _exec_binary_ucore(master_cpu, target, op_name, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
    core_id = master_cpu.free_cores.popleft()
    src1_core = target.registers[reg1]
    src2_core = target.registers[arg2]
    master_cpu.cores[core_id].dispatch(op_name, arg1=src1_core, arg2=src2_core)
    target.registers[reg1] = core_id
    target.fsm_state = 'FETCH'

def _exec_imm_ucore(master_cpu, target, op_name, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
    core_id = master_cpu.free_cores.popleft()
    src1_core = target.registers[reg1]
    master_cpu.cores[core_id].transfer = arg2
    master_cpu.cores[core_id].dispatch(op_name, arg1=src1_core, arg2=None)
    target.registers[reg1] = core_id
    target.fsm_state = 'FETCH'


# =========================================================================
# HANDLERS PER INSTRUCTIE (DISPATCH TARGETS)
# =========================================================================

# --- COMPUTE & DATA TRANSFER HANDLERS ---
def _h_ldi(master_cpu, target, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
    core_id = master_cpu.free_cores.popleft()
    master_cpu.cores[core_id].transfer = arg2
    master_cpu.cores[core_id].dispatch('ldv')
    target.registers[reg1] = core_id
    target.fsm_state = 'FETCH'

def _h_ld(master_cpu, target, reg1, arg2):
    _exec_binary_ucore(master_cpu, target, 'ld', reg1, arg2)

def _h_cpu_id(master_cpu, target, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
    core_id = master_cpu.free_cores.popleft()
    master_cpu.cores[core_id].transfer = master_cpu.ID
    master_cpu.cores[core_id].dispatch('ldv')
    target.registers[reg1] = core_id
    target.fsm_state = 'FETCH'

def _h_pid(master_cpu, target, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
    core_id = master_cpu.free_cores.popleft()
    parent_id_value = target.parent_id if target.parent_id is not None else master_cpu.ID
    master_cpu.cores[core_id].transfer = parent_id_value
    master_cpu.cores[core_id].dispatch('ldv')
    target.registers[reg1] = core_id
    target.fsm_state = 'FETCH'

def _h_ldm(master_cpu, target, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
    core_id = master_cpu.free_cores.popleft()
    mem_value = master_cpu.memory.memRead(arg2, master_cpu.ID)
    master_cpu.cores[core_id].transfer = mem_value
    master_cpu.cores[core_id].dispatch('ldv')
    target.registers[reg1] = core_id
    target.fsm_state = 'FETCH'

def _h_ldx(master_cpu, target, reg1, arg2):
    index_core = target.registers[0]
    if index_core is not None and master_cpu.cores[index_core].coreStatus == 'VALID':
        if not master_cpu.free_cores:
            target.fsm_state = 'EXECUTE'
            return
            
        core_id = master_cpu.free_cores.popleft()
        effective_addr = arg2 + master_cpu.cores[index_core].value
        ram_value = master_cpu.memory.memRead(effective_addr, master_cpu.ID)
        
        master_cpu.cores[core_id].transfer = ram_value
        master_cpu.cores[core_id].dispatch('ldv')
        target.registers[reg1] = core_id
        target.fsm_state = 'FETCH'
    else:
        target.fsm_state = 'EXECUTE'

def _h_add(master_cpu, target, reg1, arg2):    _exec_binary_ucore(master_cpu, target, 'add', reg1, arg2)
def _h_sub(master_cpu, target, reg1, arg2):    _exec_binary_ucore(master_cpu, target, 'sub', reg1, arg2)
def _h_mul(master_cpu, target, reg1, arg2):    _exec_binary_ucore(master_cpu, target, 'mul', reg1, arg2)
def _h_div(master_cpu, target, reg1, arg2):    _exec_binary_ucore(master_cpu, target, 'div', reg1, arg2)
def _h_mod(master_cpu, target, reg1, arg2):    _exec_binary_ucore(master_cpu, target, 'mod', reg1, arg2)
def _h_xor(master_cpu, target, reg1, arg2):    _exec_binary_ucore(master_cpu, target, 'xor_vw', reg1, arg2)

def _h_andi(master_cpu, target, reg1, arg2):   _exec_imm_ucore(master_cpu, target, 'andi', reg1, arg2)
def _h_addi(master_cpu, target, reg1, arg2):   _exec_imm_ucore(master_cpu, target, 'addi', reg1, arg2)
def _h_subi(master_cpu, target, reg1, arg2):   _exec_imm_ucore(master_cpu, target, 'subi', reg1, arg2)
def _h_muli(master_cpu, target, reg1, arg2):   _exec_imm_ucore(master_cpu, target, 'muli', reg1, arg2)
def _h_divi(master_cpu, target, reg1, arg2):   _exec_imm_ucore(master_cpu, target, 'divi', reg1, arg2)
def _h_shiftl(master_cpu, target, reg1, arg2): _exec_imm_ucore(master_cpu, target, 'shftl', reg1, arg2)
def _h_shiftr(master_cpu, target, reg1, arg2): _exec_imm_ucore(master_cpu, target, 'shftr', reg1, arg2)
def _h_rnd32(master_cpu, target, reg1, arg2):  _exec_imm_ucore(master_cpu, target, 'rnd32', reg1, arg2)
def _h_rotl32(master_cpu, target, reg1, arg2): _exec_imm_ucore(master_cpu, target, 'rol32', reg1, arg2)

def _h_inc(master_cpu, target, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
    core_id = master_cpu.free_cores.popleft()
    src1_core = target.registers[reg1]
    master_cpu.cores[core_id].dispatch('inc', arg1=src1_core, arg2=None)
    target.registers[reg1] = core_id
    target.fsm_state = 'FETCH'

def _h_dec(master_cpu, target, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
    core_id = master_cpu.free_cores.popleft()
    src1_core = target.registers[reg1]
    master_cpu.cores[core_id].dispatch('dec', arg1=src1_core, arg2=None)
    target.registers[reg1] = core_id
    target.fsm_state = 'FETCH'

# --- COMPARISON & TEST HANDLERS ---
def _h_tst(master_cpu, target, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
    core_id = master_cpu.free_cores.popleft()
    src1_core = target.registers[reg1]
    master_cpu.cores[core_id].transfer = arg2
    master_cpu.cores[core_id].dispatch('tst', arg1=src1_core, arg2=None)
    target.registers[reg1] = core_id
    target.last_test_core = core_id
    target.fsm_state = 'FETCH'

def _h_tste(master_cpu, target, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
    core_id = master_cpu.free_cores.popleft()
    src1_core = target.registers[reg1]
    src2_core = target.registers[arg2]
    master_cpu.cores[core_id].dispatch('cmpe', arg1=src1_core, arg2=src2_core)
    target.registers[reg1] = core_id
    target.last_test_core = core_id
    target.fsm_state = 'FETCH'

def _h_tstg(master_cpu, target, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
    core_id = master_cpu.free_cores.popleft()
    src1_core = target.registers[reg1]
    src2_core = target.registers[arg2]
    master_cpu.cores[core_id].dispatch('cmpgt', arg1=src1_core, arg2=src2_core)
    target.registers[reg1] = core_id
    target.last_test_core = core_id
    target.fsm_state = 'FETCH'

def _h_tstz(master_cpu, target, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
    core_id = master_cpu.free_cores.popleft()
    src1_core = target.registers[reg1]
    master_cpu.cores[core_id].dispatch('tstz', arg1=src1_core, arg2=None)
    target.registers[reg1] = core_id
    target.last_test_core = core_id
    target.fsm_state = 'FETCH'

def _h_lock(master_cpu, target, reg1, arg2):
    # arg2 is het shared memory adres van de mutex
    current_val = master_cpu.memory.memRead(arg2, master_cpu.ID)
    if current_val == 0:
        # Probeer atomair 1 te schrijven (Test-and-Set)
        status = master_cpu.memory.memWrite(1, adres=arg2, cpu_id=master_cpu.ID)
        if status == "STALL":
            target.fsm_state = 'EXECUTE'
            return
        target.status = 1  # Gelukt! Lock is verkregen (SUCCES = True)
    else:
        target.status = 0  # Bezet! Lock is al in gebruik (SUCCES = False)
        # print("DEBUG locked")
    target.fsm_state = 'FETCH'

def _h_unlock(master_cpu, target, reg1, arg2):
    # arg2 is het shared memory adres van de mutex
    status = master_cpu.memory.memWrite(0, adres=arg2, cpu_id=master_cpu.ID)
    if status == "STALL":
        target.fsm_state = 'EXECUTE'
        return
    target.status = 1
    target.fsm_state = 'FETCH'

def _h_lockp(master_cpu, target, reg1, arg2):
    # Haal het werkelijke RAM-adres op uit de waarde van het opgegeven register (reg1)
    core_id = target.registers[reg1]
    if core_id is None or master_cpu.cores[core_id].coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'  # Wacht tot de registerwaarde geldig is
        return

    target_addr = master_cpu.cores[core_id].value
    
    # Lees de huidige waarde van het element uit shared memory
    current_val = master_cpu.memory.memRead(target_addr, master_cpu.ID)
    if current_val == 0:
        # Probeer atomair 1 te schrijven (Test-and-Set)
        status = master_cpu.memory.memWrite(1, adres=target_addr, cpu_id=master_cpu.ID)
        if status == "STALL":
            target.fsm_state = 'EXECUTE'
            return
        target.status = 1  # Gelukt! Lock is verkregen (SUCCES = True)
    else:
        target.status = 0  # Bezet! Lock is al in gebruik door een andere kern (FAIL = True)
        
    target.fsm_state = 'FETCH'

def _h_unlockp(master_cpu, target, reg1, arg2):
    # Haal het RAM-adres op uit het register
    core_id = target.registers[reg1]
    if core_id is None or master_cpu.cores[core_id].coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'
        return

    target_addr = master_cpu.cores[core_id].value
    
    # Zet het geheugenadres atomair weer op 0 (vrijgeven)
    status = master_cpu.memory.memWrite(0, adres=target_addr, cpu_id=master_cpu.ID)
    if status == "STALL":
        target.fsm_state = 'EXECUTE'
        return
        
    target.status = 1
    target.fsm_state = 'FETCH'

# --- MEMORY STORE HANDLERS ---
def _h_sto(master_cpu, target, reg1, arg2):
    core_id = target.registers[reg1]
    if core_id is None:
        raise RuntimeError(f"Hardware Fault: STO op PC={target.PC-1}. Reg {reg1} is leeg!")
    
    if master_cpu.cores[core_id].coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'
        return
        
    status = master_cpu.memory.memWrite(master_cpu.cores[core_id].value, adres=arg2, cpu_id=master_cpu.ID)
    if status == "STALL":
        target.fsm_state = 'EXECUTE'
        return
        
    target.fsm_state = 'FETCH'

def _h_stx(master_cpu, target, reg1, arg2):
    index_core = target.registers[0]
    data_core = target.registers[reg1]
    
    if (index_core is not None and master_cpu.cores[index_core].coreStatus == 'VALID' and
        data_core is not None and master_cpu.cores[data_core].coreStatus == 'VALID'):
        
        effective_addr = arg2 + master_cpu.cores[index_core].value
        status = master_cpu.memory.memWrite(master_cpu.cores[data_core].value, adres=effective_addr, cpu_id=master_cpu.ID)
        if status == "STALL":
            target.fsm_state = 'EXECUTE'
            return
        target.fsm_state = 'FETCH'
    else:
        target.fsm_state = 'EXECUTE'

# --- BRANCHING & CONTROL FLOW ---
def _h_halt(master_cpu, target, reg1, arg2):
    target.fsm_state = 'HALT'

def _h_suspend(master_cpu, target, reg1, arg2):
    target.fsm_state = 'WAIT_FOR_WORK'

def _h_jmp(master_cpu, target, reg1, arg2):
    target.PC = arg2
    target.fsm_state = 'FETCH'

def _h_jmpt(master_cpu, target, reg1, arg2):
    if target.last_test_core is None:
        raise RuntimeError("Hardware Fault: JMPT zonder voorafgaande TSTE!")
        
    test_core = master_cpu.cores[target.last_test_core]
    if test_core.coreStatus == 'WORKING':
        target.fsm_state = 'EXECUTE'
        return
        
    if test_core.status is True:
        target.PC = arg2
    target.fsm_state = 'FETCH'

def _h_jmpf(master_cpu, target, reg1, arg2):
    if target.last_test_core is None:
        raise RuntimeError("Hardware Fault: JMPF zonder voorafgaande TSTE!")
        
    test_core = master_cpu.cores[target.last_test_core]
    if test_core.coreStatus == 'WORKING':
        target.fsm_state = 'EXECUTE'
        return
        
    if test_core.status is False:
        target.PC = arg2
    target.fsm_state = 'FETCH'

def _h_succes(master_cpu, target, reg1, arg2):
    if target.status:
        target.PC = arg2
    target.fsm_state = 'FETCH'

def _h_fail(master_cpu, target, reg1, arg2):
    if not target.status:
        target.PC = arg2
    target.fsm_state = 'FETCH'

# --- THREADING, MULTI-CORE & CLUSTER CONTROL ---
def _h_context(master_cpu, target, reg1, arg2):
    if target != master_cpu:
        raise RuntimeError("Hardware Fault: Een sub-context probeerde zelf een CONTEXT te spawnen!")
    
    src_core_id = target.registers[reg1]
    if src_core_id is None:
        target.fsm_state = 'EXECUTE'
        return
    
    core_src = master_cpu.cores[src_core_id]
    if core_src.coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'
        return

    # Check high-watermark
    if len(master_cpu.free_cores) < 12:     # 15 is de veilgige waarde voor ZScripting, 12 voor ZSprog
        target.status = 0
        target.fsm_state = 'FETCH'
        return

    parent_cpu_id = getattr(target, 'parent_cpu_id', getattr(target, 'ID', 0))
    nieuwe_ctx = HardwareContext(master_cpu, reg1, parent_cpu_id=parent_cpu_id)
    nieuwe_ctx.PC = arg2
    nieuwe_ctx.fsm_state = 'FETCH'
    
    master_cpu.contexts.append(nieuwe_ctx)
    target.status = 1
    target.fsm_state = 'FETCH'

def _h_rcontext(master_cpu, target, reg1, arg2):
    src_core_id = target.registers[reg1]
    if src_core_id is None:
        target.fsm_state = 'EXECUTE'
        return
        
    core_src = master_cpu.cores[src_core_id]
    if core_src.coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'
        return

    ack = master_cpu.ciu.request_remote_context(arg2, reg1, core_src.value)
    target.status = 1 if ack else 0
    target.fsm_state = 'FETCH'

def _h_sync(master_cpu, target, reg1, arg2):
    if len(master_cpu.contexts) > 0:
        target.PC = arg2
        target.status = 0
    else:
        target.status = 1
    target.fsm_state = 'FETCH'

def _h_allsync(master_cpu, target, reg1, arg2):
    lokale_activiteit = len(master_cpu.contexts) > 0
    remote_activiteit = not master_cpu.ciu.are_all_neighbors_idle()

    if lokale_activiteit or remote_activiteit:
        target.PC = arg2
        target.status = 0
    else:
        target.status = 1
    target.fsm_state = 'FETCH'

def _h_rboot(master_cpu, target, reg1, arg2):
    core_id = target.registers[reg1]
    if core_id is None:
        target.fsm_state = 'EXECUTE'
        return
        
    core_link = master_cpu.cores[core_id]
    if core_link.coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'
        return

    ack = master_cpu.ciu.send_boot_remote(core_link.value, arg2)
    target.status = 1 if ack else 0
    target.fsm_state = 'FETCH'

def _h_close(master_cpu, target, reg1, arg2):
    if target == master_cpu:
        raise RuntimeError("Hardware Fault: De master-CPU mag CLOSE niet aanroepen!")
        
    for reg_val in target.registers.values():
        if reg_val is not None:
            if master_cpu.cores[reg_val].coreStatus == 'WORKING':
                target.fsm_state = 'EXECUTE'
                return
                
    target.fsm_state = 'DONE'

def _h_autoclose(master_cpu, target, reg1, arg2):
    if target == master_cpu:
        raise RuntimeError("Hardware Fault: De master-CPU mag AUTOCLOSE niet aanroepen!")
        
    for core_id in target.registers.values():
        if core_id is not None:
            if master_cpu.cores[core_id].coreStatus == 'WORKING':
                target.fsm_state = 'EXECUTE'
                return
                
    for core_id in target.registers.values():
        if core_id is not None:
            master_cpu.cores[core_id].coreStatus = 'IDLE'

    target.fsm_state = 'HALT'
    if target in master_cpu.contexts:
        master_cpu.contexts.remove(target)

def _h_join(master_cpu, target, reg1, arg2):
    if target != master_cpu:
        raise RuntimeError("Hardware Fault: Een sub-context kan geen JOIN uitvoeren!")

    if not master_cpu.contexts:
        target.status = 0
        target.PC = arg2
        target.fsm_state = 'FETCH'
        return

    oudste_thread = master_cpu.contexts[0]
    if oudste_thread.fsm_state not in ['DONE', 'HALT', 'CLOSE']:
        target.status = 0
        target.PC = arg2
        target.fsm_state = 'FETCH'
        return

    thread_result_core = oudste_thread.registers.get(reg1)
    if thread_result_core is None:
        raise RuntimeError(f"Hardware Fault: Thread reg {reg1} bevat geen uCore-pointer!")

    if master_cpu.cores[thread_result_core].coreStatus == 'WORKING':
        target.status = 0
        target.PC = arg2
        target.fsm_state = 'FETCH'
        return

    master_cpu.registers[reg1] = thread_result_core
    for reg_idx, core_id in oudste_thread.registers.items():
        if core_id is not None and core_id != thread_result_core:
            master_cpu.cores[core_id].coreStatus = 'IDLE'

    master_cpu.contexts.pop(0)
    target.status = 1
    target.fsm_state = 'FETCH'

# --- IO CONTROLLER HANDLERS ---
def _h_out(master_cpu, target, reg1, arg2):
    core_id = target.registers[reg1]
    if core_id is None:
        raise RuntimeError(f"Hardware Fault: OUT gebruikt leeg register R{reg1}!")
    if master_cpu.cores[core_id].coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'
        return
        
    if master_cpu.io_bus is not None:
        success = master_cpu.io_bus.cpu_out(reg_num=arg2, value=master_cpu.cores[core_id].value)
        if not success:
            target.fsm_state = 'EXECUTE'
            return
    else:
        raise RuntimeError("Hardware Fault: OUT uitgevoerd maar geen IO-bus gekoppeld!")
        
    target.fsm_state = 'FETCH'

def _h_in(master_cpu, target, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
        
    if master_cpu.io_bus is not None:
        io_value = master_cpu.io_bus.cpu_in(reg_num=arg2)
        core_id = master_cpu.free_cores.popleft()
        master_cpu.cores[core_id].transfer = io_value
        master_cpu.cores[core_id].dispatch('ldv')
        target.registers[reg1] = core_id
        target.fsm_state = 'FETCH'
    else:
        raise RuntimeError("Hardware Fault: IN uitgevoerd maar geen IO-bus gekoppeld!")

def _h_iosync(master_cpu, target, reg1, arg2):
    if master_cpu.io_bus is not None:
        master_cpu.io_bus.cpu_iosync()
    else:
        raise RuntimeError("Hardware Fault: IOSYNC uitgevoerd maar geen IO-bus gekoppeld!")
    target.fsm_state = 'FETCH'

# --- CIU MAILBOX HANDLERS ---
def _h_msg_start(master_cpu, target, reg1, arg2):
    rx_core_id = target.registers[reg1]
    ry_core_id = target.registers[arg2]
    
    if rx_core_id is None or ry_core_id is None:
        target.fsm_state = 'EXECUTE'
        return
        
    core_rx = master_cpu.cores[rx_core_id]
    core_ry = master_cpu.cores[ry_core_id]
    
    if core_rx.coreStatus != 'VALID' or core_ry.coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'
        return
        
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return

    parent_id = getattr(target, 'parent_cpu_id', getattr(target, 'parent_id', getattr(master_cpu, 'parent_id', 0)))
    
    # Probeer bericht te starten via de CIU
    success, tx_id = master_cpu.ciu.msg_start(core_rx.value, core_ry.value, parent_id)
    
    # --- NIEUW: STALL BIJ FULL FIFO (FLOW CONTROL) ---
    if not success:
        target.fsm_state = 'EXECUTE'  # Buurman FIFO is vol: Blijf in EXECUTE en probeer volgende tick opnieuw!
        return

    target.status = 1

    core_id = master_cpu.free_cores.popleft()
    master_cpu.cores[core_id].transfer = tx_id
    master_cpu.cores[core_id].dispatch('ldv')
    target.registers[arg2] = core_id
    target.fsm_state = 'FETCH'

def _h_msg_write(master_cpu, target, reg1, arg2):
    ry_core_id = target.registers[reg1]
    rx_core_id = target.registers[arg2]
    if ry_core_id is None or rx_core_id is None:
        target.fsm_state = 'EXECUTE'
        return
        
    core_ry = master_cpu.cores[ry_core_id]
    core_rx = master_cpu.cores[rx_core_id]
    if core_ry.coreStatus != 'VALID' or core_rx.coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'
        return

    success = master_cpu.ciu.msg_write(core_ry.value, core_rx.value)
    target.status = 1 if success else 0
    target.fsm_state = 'FETCH'

def _h_msg_done(master_cpu, target, reg1, arg2):
    ry_core_id = target.registers[reg1]
    if ry_core_id is None:
        target.fsm_state = 'EXECUTE'
        return
        
    core_ry = master_cpu.cores[ry_core_id]
    if core_ry.coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'
        return

    success = master_cpu.ciu.msg_done(core_ry.value)
    target.status = 1 if success else 0
    target.fsm_state = 'FETCH'

def _h_msg_open(master_cpu, target, reg1, arg2):
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return
        
    success, rx_id = master_cpu.ciu.msg_open()
    target.status = 1 if success else 0

    if success:
        core_id = master_cpu.free_cores.popleft()
        master_cpu.cores[core_id].transfer = rx_id
        master_cpu.cores[core_id].dispatch('ldv')
        target.registers[reg1] = core_id
    target.fsm_state = 'FETCH'

def _h_msg_probe(master_cpu, target, reg1, arg2):
    rx_core_id = target.registers[reg1]
    if rx_core_id is None:
        target.fsm_state = 'EXECUTE'
        return
        
    core_rx = master_cpu.cores[rx_core_id]
    if core_rx.coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'
        return

    match = master_cpu.ciu.msg_probe(core_rx.value)
    target.status = 1 if match else 0
    target.fsm_state = 'FETCH'

def _h_msg_read(master_cpu, target, reg1, arg2):
    ry_core_id = target.registers[reg1]
    if ry_core_id is None:
        target.fsm_state = 'EXECUTE'
        return
        
    core_ry = master_cpu.cores[ry_core_id]
    if core_ry.coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'
        return
        
    if not master_cpu.free_cores:
        target.fsm_state = 'EXECUTE'
        return

    success, data_val = master_cpu.ciu.msg_read(core_ry.value)
    target.status = 1 if success else 0

    if success:
        core_id = master_cpu.free_cores.popleft()
        master_cpu.cores[core_id].transfer = data_val
        master_cpu.cores[core_id].dispatch('ldv')
        target.registers[arg2] = core_id
    target.fsm_state = 'FETCH'

def _h_msg_close(master_cpu, target, reg1, arg2):
    ry_core_id = target.registers[reg1]
    if ry_core_id is None:
        target.fsm_state = 'EXECUTE'
        return
        
    core_ry = master_cpu.cores[ry_core_id]
    if core_ry.coreStatus != 'VALID':
        target.fsm_state = 'EXECUTE'
        return

    success = master_cpu.ciu.msg_close(core_ry.value)
    target.status = 1 if success else 0
    target.fsm_state = 'FETCH'


# =========================================================================
# DISPATCH TABLE MAPPING (O(1) INSTRUCTIE EXECUTIE TABLE)
# =========================================================================

EXEC_DISPATCH = {
    # Compute & Load
    Op.LDI: _h_ldi,       Op.LD: _h_ld,         Op.CPUID: _h_cpu_id,  Op.PID: _h_pid,
    Op.LDM: _h_ldm,       Op.LDX: _h_ldx,
    
    # Arithmetic
    Op.ADD: _h_add,       Op.SUB: _h_sub,       Op.MUL: _h_mul,       Op.DIV: _h_div,
    Op.ADDI: _h_addi,     Op.SUBI: _h_subi,     Op.MULI: _h_muli,     Op.DIVI: _h_divi,
    Op.INC: _h_inc,       Op.DEC: _h_dec,       Op.MOD: _h_mod,       Op.XOR: _h_xor, Op.ANDI: _h_andi,
    Op.SHIFTL: _h_shiftl, Op.SHIFTR: _h_shiftr, Op.RND32: _h_rnd32,   Op.ROTL32: _h_rotl32,

    # Comparisons & Test
    Op.TST: _h_tst,       Op.TSTE: _h_tste,     Op.TSTG: _h_tstg,     Op.TSTZ: _h_tstz,

    # Memory Store
    Op.STO: _h_sto,       Op.STX: _h_stx,

    # Control Flow & Branching
    Op.HALT: _h_halt,     Op.SUSPEND: _h_suspend, Op.JMP: _h_jmp,
    Op.JMPT: _h_jmpt,     Op.JMPF: _h_jmpf,     Op.SUCCES: _h_succes, Op.FAIL: _h_fail,
    Op.LOCK: _h_lock,     Op.UNLOCK: _h_unlock, Op.LOCKP:   _h_lockp, Op.UNLOCKP: _h_unlockp,

    # Threading, Multi-Core & Parallelism
    Op.CONTEXT: _h_context,   Op.RCONTEXT: _h_rcontext, Op.SYNC: _h_sync,
    Op.ALLSYNC: _h_allsync,   Op.RBOOT: _h_rboot,       Op.CLOSE: _h_close,
    Op.AUTOCLOSE: _h_autoclose, Op.JOIN: _h_join,

    # I/O Bus
    Op.OUT: _h_out,       Op.IN: _h_in,         Op.IOSYNC: _h_iosync,

    # CIU Mailbox
    Op.MSG_START: _h_msg_start, Op.MSG_WRITE: _h_msg_write, Op.MSG_DONE: _h_msg_done,
    Op.MSG_OPEN: _h_msg_open,   Op.MSG_PROBE: _h_msg_probe, Op.MSG_READ: _h_msg_read,
    Op.MSG_CLOSE: _h_msg_close,
}


# =========================================================================
# HOOFD EXECUTION CYCLE (STATE MACHINE)
# =========================================================================

def _execute_cycleZ32(master_cpu, target):
    if target.fsm_state == 'FETCH':
        target.MIR = master_cpu.memory.memRead(target.PC)
        target.PC += 1
        target.fsm_state = 'DECODE'

    elif target.fsm_state == 'DECODE':
        if target.MIR == 0:               
            target.fsm_state = 'FETCH'
            return
            
        try:
            opcode = Op(target.MIR % 100)
        except ValueError:
            print(f"Hardware error: Unknown opcode {target.MIR % 100}")
            target.fsm_state = 'FETCH'
            return

        target.decoded_opcode = opcode
        payload = target.MIR // 100

        if opcode in FORMAT_ZERO:  
            target.decoded_reg1 = 0
            target.decoded_arg2 = 0
        elif opcode in FORMAT_ONE_ADDR:  
            target.decoded_reg1 = 0
            target.decoded_arg2 = payload       
        elif opcode in FORMAT_TWO_REG_REG:
            target.decoded_reg1 = payload % 10  
            target.decoded_arg2 = payload // 10 
        elif opcode in FORMAT_TWO_REG_VAL:
            target.decoded_reg1 = payload % 10  
            target.decoded_arg2 = payload // 10 
        elif opcode in FORMAT_ONE_REG:
            target.decoded_reg1 = payload % 10
            target.decoded_arg2 = 0
        else:
            target.decoded_reg1 = payload % 10  
            target.decoded_arg2 = payload // 10 

        target.fsm_state = 'EXECUTE'

    elif target.fsm_state == 'EXECUTE':
        opcode = target.decoded_opcode
        reg1   = target.decoded_reg1
        arg2   = target.decoded_arg2

        handler = EXEC_DISPATCH.get(opcode)
        if handler:
            handler(master_cpu, target, reg1, arg2)
        else:
            raise RuntimeError(f"Hardware Error: Geen handler gedefinieerd voor opcode {opcode}")
```

## `IOcontroller.py`
```py
import tkinter as tk
import sys

from tekstdisplayNT  import textDisplay 
from graphDisplayNT  import GraphicalDisplay

class IOController:
    def __init__(self, master_root, tekst=False, kbd=False, xyplot=False):
        """
        De hardware IO-Controller chip voor het SternZ32 platform.
        Beheert de registers reg0 t/m reg6 en wikkelt communicatie asynchroon af.
        """
        self.root = master_root
        self.tekst = tekst
        self.kbd   = kbd
        self.xyplot = xyplot
        
        # 1. Interne Hardware Registers van de IO-Controller
        self.registers = {
            0: 0,  # reg0: Device Type (1 = Karakter, 2 = Grafisch)
            1: 0,  # reg1: Value 1 (Char of Kleur)
            2: 0,  # reg2: Value 2 (X-coördinaat)
            3: 0,  # reg3: Value 3 (Y-coördinaat)
            4: 0,  # reg4: Value 4 (Gereserveerd)
            5: 0,  # reg5: Instruction / Trigger (1=print, 2=plot, 3=clear, 4=setcursor)
            6: 0   # reg6: KBD Input Data (ASCII waarde)
        }
        
        # 2. Hardware Status Flags
        self.write_flag = 0
        self.read_flag = 0
        
        # 3. Hardware Buffers
        self.kbd_buffer = []
        
        # 4. Koppeling met de fysieke Peripherals (zet de boel aan)
        
        if self.tekst:
            self.text_device      = textDisplay(master_root=self.root)
        if self.xyplot:   
            self.graphical_device = GraphicalDisplay(master_root=self.root)
        
        # Initialiseer Toetsenbord-hardware binding op het hoofdvenster
        if self.kbd:
            self.root.bind("<Key>", self.hardware_keyboard_callback)
        

    def hardware_keyboard_callback(self, event):
        """Achtergrond-tick interceptor: Vangt fysieke sleutels op en buffert ze."""
        if event.char:
            char_code = ord(event.char)
            self.kbd_buffer.append(char_code)


    # --- CPU BUS INTERFACE INSTRUCTIES ---

    def cpu_out(self, reg_num, value):
        """
        Uitvoering van de OUT Rx reg# instructie.
        Returnt True als de schrijfactie slaagt, of False als de core moet STALLEN.
        """
        if self.write_flag == 1:
            return False  # IO-Controller is bezet -> STALL de CPU core!
        
        if reg_num in self.registers:
            self.registers[reg_num] = value
            # Het schrijven naar reg5 triggert direct de hardware write-flag!
            if reg_num == 5:
                self.write_flag = 1
                
        return True

    def cpu_in(self, reg_num):
        """
        Uitvoering van de IN Rx reg# instructie.
        Leest het register (meestal reg6) en reset de read-flag conform specificatie.
        """
        val = self.registers.get(reg_num, 0)
        if reg_num == 6:
            self.read_flag = 0  # CPU heeft data verwerkt, zet flag op 0
        return val

    def cpu_iosync(self):
        """
        Uitvoering van de IOSYNC instructie (Non-blocking tick).
        Verwerkt zowel de write-sectie als de read-sectie van de controller.
        """
        # --- WRITE SECTIE ---
        if self.write_flag == 1:
            dev_type = self.registers[0]
            inst_code = self.registers[5]
            
            # Vertaal hardware instructie-id naar string commando's voor devices
            cmd_map = {1: "print", 2: "plot", 3: "clear", 4: "move_cursor"}
            inst_str = cmd_map.get(inst_code, "unknown")
            
            if dev_type == 1:  # Character Display
                self.text_device.receive_command(
                    instruction=inst_str,
                    value1=self.registers[1],
                    value2=self.registers[2],
                    value3=self.registers[3]
                )
            elif dev_type == 2:  # Graphical Display
                self.graphical_device.receive_command(
                    instruction=inst_str,
                    value1=self.registers[1],
                    value2=self.registers[2],
                    value3=self.registers[3]
                )
            
            self.write_flag = 0  # Command verwerkt en verzonden, vrij voor volgende OUT

        # --- READ SECTIE ---
        if self.read_flag == 0:
            if self.kbd_buffer:
                next_key = self.kbd_buffer.pop(0)
                self.registers[6] = next_key
                self.read_flag = 1
            else:
                self.registers[6] = 0  # NULL: geen input beschikbaar
                self.read_flag = 0

    def tick(self):
        """
        De achtergrond-tick op het mainboard.
        Geeft de aangesloten fysieke schermen een klokpuls om hun caches te renderen.
        """
        if self.tekst:
            self.text_device.tick()
        if self.xyplot:
            self.graphical_device.tick()




# =========================================================================
# HARDWARE IO-CONTROLLER TECHNICAL SELF-TEST (POST)
# =========================================================================

if __name__ == "__main__":
    print("==================================================")
    print("  STERN-Z32G IO-CONTROLLER CHIP - DIAGNOSTIC POST ")
    print("==================================================")
    
    # We starten een onzichtbare master root voor de Tkinter context
    root = tk.Tk()
    root.withdraw() 
    
    print("[POST] STEP 1: Initialiseren IO-Controller & Peripherals...")
    ioc = IOController(root, tekst=True, kbd=True, xyplot=True)
    print("[ OK ] Hardware componenten opgestart.")
    
    # --- TEST 1: Register Lezen/Schrijven ---
    print("[POST] STEP 2: Register Integriteitscontrole...")
    ioc.registers[1] = 0xAA
    if ioc.registers[1] == 0xAA:
        print("[ OK ] Register R/W stabiel.")
    else:
        print("[FAIL] Register corruptie gedetecteerd!"); sys.exit(1)
        
    # --- TEST 2: Bus Protocol & Write-Flag Trigger ---
    print("[POST] STEP 3: Bus Protocol & Write-Flag verificatie...")
    # Schrijf een commando (Type=1 (Karakter), Data='!', Inst=1 (Print))
    ioc.cpu_out(0, 1)
    ioc.cpu_out(1, ord('!'))
    ioc.cpu_out(5, 1) # Schrijven naar reg5 moet write_flag op 1 zetten
    
    if ioc.write_flag == 1:
        print("[ OK ] Write-flag correct getriggerd.")
    else:
        print("[FAIL] Write-flag trigger faalt!"); sys.exit(1)
        
    # Probeer nu nogmaals te schrijven; dit moet weigeren (False / Stall) wegens bezette controller
    if ioc.cpu_out(5, 1) == False:
        print("[ OK ] CPU Core Stall-beveiliging operationeel (Bus Locked).")
    else:
        print("[FAIL] Stall-beveiliging reageert niet!"); sys.exit(1)
        
    # Voer IOSYNC uit om de boel te flushen
    ioc.cpu_iosync()
    if ioc.write_flag == 0:
        print("[ OK ] IOSYNC wist de write-flag succesvol na verwerking.")
    else:
        print("[FAIL] IOSYNC heeft de write-flag niet vrijgegeven!"); sys.exit(1)

    # --- TEST 3: Toetsenbord Read-Flag Logica ---
    print("[POST] STEP 4: KBD Buffer & Read-Flag check...")
    ioc.kbd_buffer.append(65) # Simuleer indrukken van 'A' (ASCII 65)
    ioc.cpu_iosync()          # Laat de read-sectie dit oppikken
    
    if ioc.read_flag == 1 and ioc.registers[6] == 65:
        print("[ OK ] Toetsenbord-data correct doorgesluisd naar reg6 (Read-flag = 1).")
    else:
        print("[FAIL] Toetsenbord input logica defect!"); sys.exit(1)
        
    val = ioc.cpu_in(6) # CPU leest reg6 uit
    if ioc.read_flag == 0 and val == 65:
        print("[ OK ] CPU IN instructie reset de read-flag correct naar 0.")
    else:
        print("[FAIL] CPU IN instructie reset de read-flag niet!"); sys.exit(1)

    # --- TEST 4: Peripherals Visuele Bus Simulatie ---
    print("[POST] STEP 5: Genereren van testpatronen op de schermen via Bus-simulatie...")
    
    # Stuur welkomstboodschap naar TextDisplay via de officiële bus-instructies
    boodschap = "Inmos-Z32 IO-Controller POST: SUCCESS!\r\nLuistert nu actief op de bus..."
    for char in boodschap:
        ioc.cpu_out(0, 1)             # DevType = 1 (Text)
        ioc.cpu_out(1, ord(char))     # Char code
        ioc.cpu_out(5, 1)             # Instruction = 1 (Print)
        ioc.cpu_iosync()              # Verwerk direct
        
    # Teken een groen diagnostisch vierkant op het GraphicalDisplay via de bus
    # We plotten een kader van 100x100 pixels vanaf positie (50, 50)
    for x in range(50, 150):
        # Bovenste en onderste lijn
        for y in [50, 150]:
            ioc.cpu_out(0, 2)         # DevType = 2 (Grafisch)
            ioc.cpu_out(1, 21)        # Kleurcode (21mod8)
            ioc.cpu_out(2, x)         # X-coördinaat
            ioc.cpu_out(3, y)         # Y-coördinaat
            ioc.cpu_out(5, 2)         # Instruction = 2 (Plot)
            ioc.cpu_iosync()
            
    for y in range(50, 151):
        # Linker en rechter lijn
        for x in [50, 150]:
            ioc.cpu_out(0, 2)
            ioc.cpu_out(1, 12)      # kleus is 12MOD8
            ioc.cpu_out(2, x)
            ioc.cpu_out(3, y)
            ioc.cpu_out(5, 2)
            ioc.cpu_iosync()

    print("\n[ STATUS ] ALLE HARDWARE CHECKS: GESLAAGD!")
    print("[ INFO   ] Vensters blijven open ter visuele controle. Druk op Ctrl+C om te stoppen.")

    # Start een oneindige mainboard tick-loop zodat de schermen live blijven renderen
    def live_mainboard_ticks():
        ioc.tick()
        root.after(33, live_mainboard_ticks) # ~30 Hz verversing

    root.after(10, live_mainboard_ticks)
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("\n[HARDWARE] Systeem handmatig stopgezet. Tot ziens!")
        root.destroy()
        sys.exit(0)
```

## `InmosZ32A.py`
```py
# Inmos_Z32A.py 
# Start of the new Context based parrallel CPU

from collections import deque
import time
# from CIUcontrollerV2r2 import CIU  # <-- 1. IMPORT CIU CONTROLLER
from CIUbusV2r1 import CIU
# from memory import Memory
from memoryMMU import MMU 
from ucore  import Ucore

from ExecuterZ32AV2r2 import _execute_cycleZ32 


# Importeer de STERN-boekhouding uit het andere bestand
from opcodes import Op, FORMAT_ZERO, FORMAT_ONE_ADDR, FORMAT_ONE_REG, FORMAT_TWO_REG_REG, FORMAT_TWO_REG_VAL

class CPU:
    def __init__(self, cpu_id=0, memory=None):
        ## Hardeware countertimers
        self.time_ucore = 0.0      # Pure uCore microsteps
        self.time_gc = 0.0         # Garbage collection ("wezen check")
        self.time_context = 0.0    # RCONTEXT thread scheduler
        self.time_main = 0.0       # Hoofd-CPU pipeline execution
        self.max_contexts = 0      # Maimaal aantal gelijktijdige contexten

        self.ID = cpu_id
        self.parent_id = cpu_id

        # self.memory = Memory(size=1024)
        # self.memory = Memory(Page0=1024, Private=512, Shared=1024, block_size=64)
        # Als er geen MMU wordt meegegeven, maken we een stand-alone instantie aan.
        # Als er wél een MMU wordt meegegeven (zoals door het Mainboard), gebruiken we die!
        self.memory = (
            memory
            if memory is not None
            else MMU(Page0=1024, Private=512, Shared=1024, block_size=64)
        )

        # --- CIU INTEGRATIE (ON-CHIP SILICON) ---
        self.ciu = CIU(self)  # <-- 2. KOOPPEL CIU AAN DEZE CPU

        # --- HARDWARE RESET STATE ---
        if self.ID == 0:
            self.fsm_state = "FETCH"  # Master start direct met de main-loop
        else:
            self.fsm_state = (
                "WAIT_FOR_WORK"  # Worker CPU's staan stil tot een CIU-signaal
            )

        self._execute_cycle = _execute_cycleZ32

        # Stap 1: Maak alle cores onafhankelijk aan
        self.cores = [Ucore() for _ in range(32)]

        # Stap 2: Koppel ze aan de matrix-omgeving (de lijst zelf)
        for core in self.cores:
            core.initCoreMatrix(self.cores)

        # self.last_active_core = None      # Buitengebruik sind 20sept26
        self.last_test_core   = None        # Slaat specifiek de Core-ID op van de LAATSTE test/vergelijking


        # register setup
        self.PC  = 0                           # Program counter
        self.SP  = self.memory.memSize() - 1   # Stackpointer
        self.status = 1                        # Status flag is true

        self.contexts = []                     # <-- De order-safe lijst voor actieve threads
        self.current_context_index = 0         # <-- Start de round-robin pointer op index 0

        # self.fsm_state = 'FETCH'             # FETCH, DECODE, EXECUTE
        self.MIR       = None                # Memory Instruction Register (onze huidige integer)

        # Tijdelijk gedecodede variabelen die we bewaren tussen de ticks door
        self.decoded_opcode = 0
        self.decoded_reg1   = 0
        self.decoded_arg2   = 0

        # Registers bevatten de Core-ID die de waarde vertegenwoordigt
        self.registers = {i: None for i in range(10)}      

        # --- DYNAMISCH CORE BEHEER ---
        # We stoppen alle Core ID's (0 t/m 15) in de vrije wachtrij
        self.free_cores = deque(range(32))
        self.io_bus = None

    def IO(self, io_controller):
        """De soldeerjumper methode die door het mainboard wordt aangeroepen"""
        self.io_bus = io_controller
        print("[CPU] Inmos-Z32: IO-Controller succesvol gekoppeld via interne bus.")


    
    def tick(self):
        """Voert één volledige kloksnelheid-cyclus uit voor het hele systeem."""
        
        # Lokale referenties voor snelheid (vermijdt 'self.' lookup in loops)
        current_cores = self.cores
        current_free_cores = self.free_cores

        # ==========================================================
        # 1. uCORE MATRIX TICKS
        # ==========================================================
        t0 = time.perf_counter()
        
        # Gebruik bereik in plaats van enumerate als we core_id niet direct nodig hebben
        # of als we lokale refs gebruiken.
        for core in current_cores:
            core.tick()
                
        self.time_ucore += (time.perf_counter() - t0)

        # ==========================================================
        # 2. GARBAGE COLLECTION / WEZEN-CHECK (Geoptimaliseerd)
        # ==========================================================
        t0 = time.perf_counter()
        
        # --- PRE-BEREKENING: Bouw een set van álle actieve referenties ---
        # Lookups in een set zijn O(1). Dit is de sleutel tot de versnelling.
        claimed_cores = set()
        
        # 1. Verzamel Master CPU registers
        for reg_id in self.registers.values():
            if reg_id is not None:
                claimed_cores.add(reg_id)
        
        # 2. Verzamel referenties uit ALLE actieve threads
        for ctx in self.contexts:
            # Platgeslagen loop is vaak sneller dan set(ctx.registers.values()) onder PyPy
            for reg_id in ctx.registers.values():
                if reg_id is not None:
                    claimed_cores.add(reg_id)
        
        # 3. Voeg de speciale test_core toe
        if self.last_test_core is not None:
            claimed_cores.add(self.last_test_core)
            
        # 4. Verzamel dependencies van WORKING cores
        for core in current_cores:
            if core.coreStatus == 'WORKING':
                if core.arg1 is not None:
                    claimed_cores.add(core.arg1)
                if core.arg2 is not None:
                    claimed_cores.add(core.arg2)

        # --- HOOFD GC LOOP: Scann de cores ---
        for core_id, core in enumerate(current_cores):
            status = core.coreStatus
            
            # --- Geïntegreerde Stap A: IDLE cores teruggeven ---
            if status == 'IDLE':
                # Gebruikmakend van het feit dat free_cores nu waarschijnlijk een set of 
                # efficiënte queue is. Als het een set is, is 'in' O(1).
                if core_id not in current_free_cores:
                    current_free_cores.append(core_id)
                continue # Direct door naar de volgende core

            # --- Stap B: Wezen-check voor VALID cores ---
            if status == 'VALID':
                # O(1) lookup in de pre-berekende set
                if core_id not in claimed_cores:
                    core.coreStatus = 'IDLE'
                    # Optioneel: direct toevoegen aan free_cores, 
                    # maar dat gebeurt de volgende tick via Stap A ook.
                    # current_free_cores.append(core_id)
                    
        self.time_gc += (time.perf_counter() - t0)

        # ==========================================================
        # 3. CONTEXT SCHEDULER (RCONTEXT THREADS)
        # ==========================================================
        # t0 = time.perf_counter()
        active_running_contexts = [c for c in self.contexts if c.fsm_state in ('FETCH', 'DECODE', 'EXECUTE', 'RUNNING')]

        # # --- HIER BIJHOUDEN VAN DE CONCURRENTIE-PIEK ---
        # if len(active_running_contexts) > self.max_contexts:
        #     self.max_contexts = len(active_running_contexts)
        
        if active_running_contexts:
            t0 = time.perf_counter()
            # --- HIER BIJHOUDEN VAN DE CONCURRENTIE-PIEK ---
            if len(active_running_contexts) > self.max_contexts:
                self.max_contexts = len(active_running_contexts)

            if self.current_context_index >= len(active_running_contexts):
                self.current_context_index = 0
                
            target_context = active_running_contexts[self.current_context_index]

            if target_context.fsm_state == 'FETCH':
                self._execute_cycle(self, target_context)
                self._execute_cycle(self, target_context)
            else:
                self._execute_cycle(self, target_context)
        
            self.current_context_index = (self.current_context_index + 1) % len(active_running_contexts)
            
        # t1 = time.perf_counter()
        # self.time_context += (t1 - t0)
            self.time_context += (time.perf_counter() - t0)

        # ==========================================================
        # 4. HOOFD-CPU PIPELINE
        # ==========================================================
        if self.fsm_state == "WAIT_FOR_WORK":
            return

        t0 = time.perf_counter()
        self._execute_cycle(self, self)
        t1 = time.perf_counter()
        self.time_main += (t1 - t0)



    def is_completely_idle(self):
        """Controleert of de CPU volledig in rust is."""
        # 1. Als er nog actieve hardware-threads in de lijst zitten, zijn we NIET idle!
        if len(self.contexts) > 0:
            return False

        # 2. Als de hoofd-pijplijn nog draait (niet op HALT of WAIT_FOR_WORK), zijn we NIET idle!
        if self.fsm_state not in ["HALT", "WAIT_FOR_WORK"]:
            return False

        # 3. Als er nog minstens 1 micro-core aan het rekenen is, zijn we NIET idle!
        for core in self.cores:
            if core.coreStatus == "WORKING":
                return False

        # Pas als er GEEN contexts zijn, FSM in rust is én alle cores stilstaan, zijn we idle!
        return True
```

## `InmosZ32NT.py`
```py
# Inmos_Z32A.py 
# Start of the new Context based parrallel CPU

from collections import deque
import time
# from CIUcontrollerV2r2 import CIU  # <-- 1. IMPORT CIU CONTROLLER
from CIUbusV2r1 import CIU
# from memory import Memory
from memoryMMU import MMU 
from ucore  import Ucore

from ExecuterZ32AV2r2 import _execute_cycleZ32 


# Importeer de STERN-boekhouding uit het andere bestand
from opcodes import Op, FORMAT_ZERO, FORMAT_ONE_ADDR, FORMAT_ONE_REG, FORMAT_TWO_REG_REG, FORMAT_TWO_REG_VAL

class _CoreQueue(deque):
    def __init__(self, cpu, iterable=()):
        super().__init__(iterable)
        self._cpu = cpu

    def popleft(self):
        core_id = super().popleft()
        self._cpu._queued_mask &= ~(1 << core_id)
        return core_id

    def append(self, core_id):
        bit = 1 << core_id
        if not (self._cpu._queued_mask & bit):
            super().append(core_id)
            self._cpu._queued_mask |= bit



class CPU:
    def __init__(self, cpu_id=0, memory=None):
        ## Hardeware countertimers
        self.time_ucore = 0.0      # Pure uCore microsteps
        self.time_gc = 0.0         # Garbage collection ("wezen check")
        self.time_context = 0.0    # RCONTEXT thread scheduler
        self.time_main = 0.0       # Hoofd-CPU pipeline execution
        self.max_contexts = 0      # Maimaal aantal gelijktijdige contexten

        self.ID = cpu_id
        self.parent_id = cpu_id

        # self.memory = Memory(size=1024)
        # self.memory = Memory(Page0=1024, Private=512, Shared=1024, block_size=64)
        # Als er geen MMU wordt meegegeven, maken we een stand-alone instantie aan.
        # Als er wél een MMU wordt meegegeven (zoals door het Mainboard), gebruiken we die!
        self.memory = (
            memory
            if memory is not None
            else MMU(Page0=1024, Private=512, Shared=1024, block_size=64)
        )

        # --- CIU INTEGRATIE (ON-CHIP SILICON) ---
        self.ciu = CIU(self)  # <-- 2. KOOPPEL CIU AAN DEZE CPU

        # --- HARDWARE RESET STATE ---
        if self.ID == 0:
            self.fsm_state = "FETCH"  # Master start direct met de main-loop
        else:
            self.fsm_state = (
                "WAIT_FOR_WORK"  # Worker CPU's staan stil tot een CIU-signaal
            )

        self._execute_cycle = _execute_cycleZ32

        # Stap 1: Maak alle cores onafhankelijk aan
        self.cores = [Ucore() for _ in range(32)]

        # Stap 2: Koppel ze aan de matrix-omgeving (de lijst zelf)
        for core in self.cores:
            core.initCoreMatrix(self.cores)

        # self.last_active_core = None      # Buitengebruik sind 20sept26
        self.last_test_core   = None        # Slaat specifiek de Core-ID op van de LAATSTE test/vergelijking


        # register setup
        self.PC  = 0                           # Program counter
        self.SP  = self.memory.memSize() - 1   # Stackpointer
        self.status = 1                        # Status flag is true

        self.contexts = []                     # <-- De order-safe lijst voor actieve threads
        self.current_context_index = 0         # <-- Start de round-robin pointer op index 0

        # self.fsm_state = 'FETCH'             # FETCH, DECODE, EXECUTE
        self.MIR       = None                # Memory Instruction Register (onze huidige integer)

        # Tijdelijk gedecodede variabelen die we bewaren tussen de ticks door
        self.decoded_opcode = 0
        self.decoded_reg1   = 0
        self.decoded_arg2   = 0

        # Registers bevatten de Core-ID die de waarde vertegenwoordigt
        self.registers = {i: None for i in range(10)}      

        # --- DYNAMISCH CORE BEHEER ---
        self._queued_mask = (1 << 32) - 1
        self.free_cores = _CoreQueue(self, range(32))
        self._queued_mask = (1 << 32) - 1   # Bitmask van core_id's die in free_cores zitten
        self._claimed_cores = set()         # Herbruikbare mark-set (voorkomt per-tick allocatie)
        self._gc_shadow_verify = False      # Zet op True voor tijdelijke vergelijking met oude scan
        self.io_bus = None

    def IO(self, io_controller):
        """De soldeerjumper methode die door het mainboard wordt aangeroepen"""
        self.io_bus = io_controller
        print("[CPU] Inmos-Z32: IO-Controller succesvol gekoppeld via interne bus.")


    
    def tick(self):
        """Voert één volledige kloksnelheid-cyclus uit voor het hele systeem."""
        
        # Lokale referenties voor snelheid (vermijdt 'self.' lookup in loops)
        current_cores = self.cores
        current_free_cores = self.free_cores

        # ==========================================================
        # 1. uCORE MATRIX TICKS
        # ==========================================================
        t0 = time.perf_counter()
        
        # Gebruik bereik in plaats van enumerate als we core_id niet direct nodig hebben
        # of als we lokale refs gebruiken.
        for core in current_cores:
            core.tick()
                
        self.time_ucore += (time.perf_counter() - t0)

       # ==========================================================
        # 2. GARBAGE COLLECTION / WEZEN-CHECK (Drop-in bitmask + set)
        # ==========================================================
        t0 = time.perf_counter()

        claimed = self._claimed_cores
        claimed.clear()

        # 1. Master CPU registers
        for reg_id in self.registers.values():
            if reg_id is not None:
                claimed.add(reg_id)

        # 2. Registers van alle actieve sub-contexten
        for ctx in self.contexts:
            for reg_id in ctx.registers.values():
                if reg_id is not None:
                    claimed.add(reg_id)

        # 3. Laatste test-core
        last_test = self.last_test_core
        if last_test is not None:
            claimed.add(last_test)

        # 4. Dependencies van WORKING cores & hoofd-sweep
        for core in current_cores:
            if core.coreStatus == 'WORKING':
                arg1 = core.arg1
                arg2 = core.arg2
                if arg1 is not None:
                    claimed.add(arg1)
                if arg2 is not None:
                    claimed.add(arg2)

        queued_mask = self._queued_mask
        for core_id, core in enumerate(current_cores):
            status = core.coreStatus
            bit = 1 << core_id
            if status == 'IDLE':
                if not (queued_mask & bit):
                    current_free_cores.append(core_id)
                    queued_mask = self._queued_mask
            elif status == 'VALID':
                if core_id not in claimed:
                    core.coreStatus = 'IDLE'

        self._queued_mask = queued_mask
        
        if self._gc_shadow_verify:
            expected_mask = 0
            for cid in current_free_cores:
                expected_mask |= (1 << cid)
            assert expected_mask == self._queued_mask, (
                f"GC queued_mask mismatch: expected={expected_mask:#x}, got={self._queued_mask:#x}"
            )

        self.time_gc += (time.perf_counter() - t0)

        # ==========================================================
        # 3. CONTEXT SCHEDULER (RCONTEXT THREADS)
        # ==========================================================
        # t0 = time.perf_counter()
        active_running_contexts = [c for c in self.contexts if c.fsm_state in ('FETCH', 'DECODE', 'EXECUTE', 'RUNNING')]

        # # --- HIER BIJHOUDEN VAN DE CONCURRENTIE-PIEK ---
        # if len(active_running_contexts) > self.max_contexts:
        #     self.max_contexts = len(active_running_contexts)
        
        if active_running_contexts:
            t0 = time.perf_counter()
            # --- HIER BIJHOUDEN VAN DE CONCURRENTIE-PIEK ---
            if len(active_running_contexts) > self.max_contexts:
                self.max_contexts = len(active_running_contexts)

            if self.current_context_index >= len(active_running_contexts):
                self.current_context_index = 0
                
            target_context = active_running_contexts[self.current_context_index]

            if target_context.fsm_state == 'FETCH':
                self._execute_cycle(self, target_context)
                self._execute_cycle(self, target_context)
            else:
                self._execute_cycle(self, target_context)
        
            self.current_context_index = (self.current_context_index + 1) % len(active_running_contexts)
            
        # t1 = time.perf_counter()
        # self.time_context += (t1 - t0)
            self.time_context += (time.perf_counter() - t0)

        # ==========================================================
        # 4. HOOFD-CPU PIPELINE
        # ==========================================================
        if self.fsm_state == "WAIT_FOR_WORK":
            return

        t0 = time.perf_counter()
        self._execute_cycle(self, self)
        t1 = time.perf_counter()
        self.time_main += (t1 - t0)



    def is_completely_idle(self):
        """Controleert of de CPU volledig in rust is."""
        # 1. Als er nog actieve hardware-threads in de lijst zitten, zijn we NIET idle!
        if len(self.contexts) > 0:
            return False

        # 2. Als de hoofd-pijplijn nog draait (niet op HALT of WAIT_FOR_WORK), zijn we NIET idle!
        if self.fsm_state not in ["HALT", "WAIT_FOR_WORK"]:
            return False

        # 3. Als er nog minstens 1 micro-core aan het rekenen is, zijn we NIET idle!
        for core in self.cores:
            if core.coreStatus == "WORKING":
                return False

        # Pas als er GEEN contexts zijn, FSM in rust is én alle cores stilstaan, zijn we idle!
        return True
```

## `SternZ32A.py`
```py
# SternZ32A.py


import os
import sys
import time
import tkinter as tk
import random
from assemblerV2 import assemble
from frontpanelZ32NT import FrontPanel
from InmosZ32NT import CPU
from IOcontroller import IOController
from postmortem_debugger import PostMortemDebugger

from memoryMMU import MMU
from opcodes import context_stress, display_test, encrypt_program

#from CIUcontrollerV2r2 import ChannelLink
from CIUbusV2r1 import CIUBus


class SternZ32Mainboard:

    def __init__(self, num_cpus=1):
        self.num_cpus = num_cpus
        print(
            f"--- INITIALISEER STERN-Z32 PLATFORM ({self.num_cpus} CPU(s) +"
            " MMU) ---"
        )

        # 1. Start de Master GUI Root
        self.root = tk.Tk()
        self.root.title(
            f"STERN-Z32 Mainboard Central Clock - [{self.num_cpus} CPU(s)]"
        )
        self.root.configure(bg="#1e1e1e")

        # 2. Initialiseer de Centrale MMU (Andrew S. geheugenbus)
        self.mmu = MMU(Page0=2048, Private=512, Shared=1024, block_size=64)

        # 3. Dynamische CPU bus aanmaken
        ciu_bus = CIUBus()
        self.cpus = [
            CPU(cpu_id=i, memory=self.mmu) for i in range(self.num_cpus)
        ]
        for cpu in self.cpus:
            cpu.ciu.attach_bus(ciu_bus)

        random.seed(42)  # Optioneel: maakt elke stress-test reproduceerbaar
        self.worker_cpus = self.cpus[1:]

        self.show_log = False

        # 4. Soldeer de IOController op het mainboard en koppel aan Master CPU 0
        self.io_controller = IOController(self.root, tekst=True, kbd=True, xyplot=True)
        self.cpus[0].IO(self.io_controller)

        # 5. Koppel het Frontpanel (toont Edsgar-cores van Master CPU 0)
        # headless
        self.panel = FrontPanel(self.root, num_cores=32)

        # 6. Firmware laden
        test_program = []
        firmware_pad = None

        if len(sys.argv) > 1:
            firmware_pad = sys.argv[1]

        if firmware_pad and os.path.exists(firmware_pad):
            print(f"Firmware gevonden! Laden van: {firmware_pad}")
            try:
                with open(firmware_pad, "r") as f:
                    test_program = [
                        int(line.strip()) for line in f if line.strip()
                    ]
                print(
                    f"Firmware succesvol geladen ({len(test_program)}"
                    " instructies)."
                )
            except ValueError as e:
                print(
                    f"Fout tijdens parsen van {firmware_pad}: {e}",
                    file=sys.stderr,
                )
                sys.exit(1)
        else:
            print(
                "Geen (geldige) externe firmware opgegeven. Fallback naar"
                " 'encrypt_program'..."
            )
            test_program = assemble(encrypt_program)

        print(f"Gegenereerde/Geladen machinecode: {test_program}\n")

        # Schrijf de machinecode in de ROM van de centrale MMU
        self.mmu.write_rom(test_program, start_adres=0)

        # Systeemtellers & Performance Tuning
        self.totale_ticks = 0
        self.cycles_per_frame = 50

        self.time_io = 0.0
        self.time_gui = 0.0

    def is_system_idle(self):
        """Controleert of alle aangesloten CPU's idle/HALT zijn."""
        return all(cpu.is_completely_idle() for cpu in self.cpus)

    def start(self):
        """Start de master clock van de emulator"""
        print(f"--- START SYSTEM SIMULATIE MET {self.num_cpus} CPU(S) ---")
        self.start_tijd = time.perf_counter()
        self.gameloop()
        self.root.mainloop()

    
    def gameloop(self):
        """De centrale klok-pulse die alle CPU's en de MMU synchroon tikt."""
        IO_PRESCALER = 5000

        for _ in range(self.cycles_per_frame):
            if not self.is_system_idle():
                # # A. Tik elke actieve CPU binnen exact dezelfde klokcyclus
                # for cpu in self.cpus:
                #     if not cpu.is_completely_idle():
                #         cpu.tick()
                
                # A1. Master / I/O-consumer CPU 0 altijd eerst
                if not self.cpus[0].is_completely_idle():
                    self.cpus[0].tick()

                # A2. Overige worker-CPU's in willekeurige volgorde per tick
                random.shuffle(self.worker_cpus)
                for cpu in self.worker_cpus:
                    if not cpu.is_completely_idle():
                        cpu.tick()

                # B. Sluit de klokcyclus af op de MMU (wissen van bus-locks)
                self.mmu.tick()

                # C. I/O Controller verversen (Meet I/O tijd!)
                if self.totale_ticks % IO_PRESCALER == 0:
                    t_io_start = time.perf_counter()
                    self.io_controller.tick()
                    self.time_io += time.perf_counter() - t_io_start

                self.totale_ticks += 1

                # D. Optionele logging
                if self.show_log:
                    log_items = [f"Tick {self.totale_ticks:02d}"]
                    for cpu in self.cpus:
                        log_items.append(
                            f"CPU{cpu.ID}: {cpu.fsm_state:<7} (PC: {cpu.PC:<2})"
                        )
                    print(" | ".join(log_items))

            else:
                t_io_start = time.perf_counter()
                self.io_controller.tick()
                self.time_io += time.perf_counter() - t_io_start
                break

        # Interface verversen (Meet GUI / Panel tijd!)
        t_gui_start = time.perf_counter()
        self.panel.update_cores(self.cpus[0].cores)
        self.io_controller.tick()       # Flush the IO-controller
        # self.root.update_idletasks()
        self.time_gui += time.perf_counter() - t_gui_start
        self.root.update_idletasks()

        # Stop-conditie wanneer ALLE CPU's idle zijn
        if self.is_system_idle():
            eind_tijd = time.perf_counter()
            totale_tijd = eind_tijd - self.start_tijd
            khz = (self.totale_ticks / totale_tijd) / 1000
            self.print_eindrapportage(totale_tijd, khz)
            return

        self.root.after(0, self.gameloop)

    
    def print_eindrapportage(self, totale_tijd, khz):
        # Optellen van alle CPU-componenten
        tot_ucore = sum(cpu.time_ucore for cpu in self.cpus)
        tot_gc = sum(cpu.time_gc for cpu in self.cpus)
        tot_context = sum(cpu.time_context for cpu in self.cpus)
        tot_main = sum(cpu.time_main for cpu in self.cpus)

        sum_cpu_time = tot_ucore + tot_gc + tot_context + tot_main
        
        # Wat overblijft na aftrek van CPU, I/O en GUI is pure Python/OS runtime overhead
        gemeten_overhead = sum_cpu_time + self.time_io + self.time_gui
        time_python_overhead = max(0.0, totale_tijd - gemeten_overhead)

        """Drukt de eindrapportage af van het gehele systeem."""
        print("\n==========================================================")
        print("             SIMULATIE SUCCESVOL BEËINDIGD                ")
        print("==========================================================")
        print(f"Aantal CPU's              : {self.num_cpus}")
        print(f"Totale Ticks              : {self.totale_ticks}")
        print(f"Totale Tijd               : {totale_tijd:.4f} seconden")
        print(f"Snelheid                  : {khz:.2f} kHz op de host machine.")
        print("=========================================================")
        print("                        MMU BUS                          ")
        print("==========================================================")
        print(f"Totale Geheugen Reads     : {self.mmu.stats['reads']:,}")
        print(f"Totale Geheugen Writes    : {self.mmu.stats['writes']:,}")
        print(f"Shared Memory Reads       : {self.mmu.stats['shared_reads']:,}")
        print(f"Shared Memory Writes      : {self.mmu.stats['shared_writes']:,}")
        print(f"Totale Bus hits (no-lock) : {self.mmu.stats['hits']:,}")
        print(f"Totale Bus Stalls (Lock)  : {self.mmu.stats['stalls']:,}")
        if self.mmu.stats['writes'] > 0:
            stall_pct = (self.mmu.stats['stalls'] / self.mmu.stats['writes']) * 100
            print(f"Stall-ratio (t.o.v. write): {stall_pct:.2f}%")
        print("==========================================================\n")

        print("\n==========================================================")
        print("             SternZ32 HARDWARE PROFILING REPORT            ")
        print("==========================================================")
        print(f"Totale Verstreken Tijd (Wall-Clock) : {totale_tijd:8.2f} s  (100.0%)")
        print("----------------------------------------------------------")
        print(f"1. uCore Compute Matrix             : {tot_ucore:8.2f} s  ({(tot_ucore/totale_tijd)*100:5.1f}%)")
        print(f"2. Garbage Collection (Wezen-check) : {tot_gc:8.2f} s  ({(tot_gc/totale_tijd)*100:5.1f}%)")
        print(f"3. Context Threads (Scheduler)      : {tot_context:8.2f} s  ({(tot_context/totale_tijd)*100:5.1f}%)")
        print(f"4. Main CPU Pipelines               : {tot_main:8.2f} s  ({(tot_main/totale_tijd)*100:5.1f}%)")
        print(f"5. Emulated I/O Controller          : {self.time_io:8.2f} s  ({(self.time_io/totale_tijd)*100:5.1f}%)")
        print(f"6. Panel Updates                    : {self.time_gui:8.2f} s  ({(self.time_gui/totale_tijd)*100:5.1f}%)")
        print(f"7. Python Runtime & TK-tasks        : {time_python_overhead:8.2f} s  ({(time_python_overhead/totale_tijd)*100:5.1f}%)")
        print("==========================================================\n")

        

        print("==========================================================")
        print("               PER-CPU STATUS & PROFILING                 ")
        print("==========================================================")
        for cpu in self.cpus:
            cpu_total_time = cpu.time_ucore + cpu.time_gc + cpu.time_context + cpu.time_main
            safe_cpu_tot = cpu_total_time if cpu_total_time > 0 else 0.0001
            max_ctx = getattr(cpu, 'max_contexts', 0)
            
            print(
                f"  --- EINDSTATUS CPU {cpu.ID} (Vrije Cores:"
                f" {len(cpu.free_cores)}/32) ---"
            )
            print(
                f"  ├── FSM State: {cpu.fsm_state:<13} | PC: {cpu.PC:<4} |"
                f" Max CTX: {max_ctx:<2} | Actieve Tijd: {cpu_total_time:6.2f} s"
            )
            print(
                f"  ├── uCore Matrix     : {cpu.time_ucore:6.2f} s "
                f" ({(cpu.time_ucore/safe_cpu_tot)*100:5.1f}% van CPU-tijd)"
            )
            print(
                f"  ├── GC (Wezen-check) : {cpu.time_gc:6.2f} s "
                f" ({(cpu.time_gc/safe_cpu_tot)*100:5.1f}% van CPU-tijd)"
            )
            print(
                f"  ├── CTX Scheduler    : {cpu.time_context:6.2f} s "
                f" ({(cpu.time_context/safe_cpu_tot)*100:5.1f}% van CPU-tijd)"
            )
            print(
                f"  └── Main Pipeline    : {cpu.time_main:6.2f} s "
                f" ({(cpu.time_main/safe_cpu_tot)*100:5.1f}% van CPU-tijd)\n"
            )
        print("==========================================================\n")

        # print("\n==========================================================")
        # print("          SHARED GEHEUGEN DUMP (Adres 1024 t/m 1033)      ")
        # print("==========================================================")
        # for addr in range(1024, 1044): # shared range
        # # for addr in range(2048, 2068): # Private range
        # # for addr in range(2212, 2220): # 
        #     waarde = self.mmu.memRead(addr, cpu_id=0)
        #     print(f"Adres {addr:<4} | Waarde: {waarde:>10}")
        # print("==========================================================\n")

        debugger = PostMortemDebugger(self.mmu, self.cpus, default_start=2048, default_count=20)
        debugger.run()


# --- DIRECTE UITVOERING ---
if __name__ == "__main__":
    # Lees optioneel het aantal CPU's als 2e command-line argument
    # Gebruik: python SternZ32A.py [firmware.bin] [aantal_cpus]
    aantal_cpus = 1

    if len(sys.argv) > 2:
        try:
            aantal_cpus = int(sys.argv[2])
        except ValueError:
            print(
                f"Ongeldig aantal CPU's '{sys.argv[2]}', terugval naar 1 CPU."
            )

    mainboard = SternZ32Mainboard(num_cpus=aantal_cpus)
    mainboard.start()
```

## `assemblerV2.py`
```py
# assembler.py
from opcodes import Op

# Handige mapping voor de registernummers van de Inmos-Z32 CPU
REGISTERS = {
    'I': 0, 'R0': 0,
    'A': 1, 'R1': 1,
    'B': 2, 'R2': 2,
    'C': 3, 'R3': 3,
    'K': 4, 'R4': 4,
    'L': 5, 'R5': 5,
    'M': 6, 'R6': 6,
    'X': 7, 'R7': 7,
    'Y': 8, 'R8': 8,
    'Z': 9, 'R9': 9,
}

def assemble(source_code: str) -> list:
    """Vertaalt Inmos-Z32 / STERN assembly tekst naar een lijst met machinecode integers."""
    lines = []
    
    # --- STAP 1: Schoonmaken van de code ---
    for line in source_code.splitlines():
        # Verwijder comments en spaties aan de randen
        line = line.split(';')[0].strip()
        if not line:
            continue
        lines.append(line)

    # --- STAP 2: PASS 1 - Labels verzamelen ---
    labels = {}
    instruction_lines = []
    current_address = 0

    for line in lines:
        if line.endswith(':'):
            # Dit is een label (bijv. "IO_POLL_LOOP:")
            label_name = line[:-1].strip()
            labels[label_name] = current_address
        else:
            # Dit is een daadwerkelijke instructie
            instruction_lines.append(line)
            current_address += 1

    # --- STAP 3: PASS 2 - Vertalen naar Machinecode ---
    machine_code = []

    for current_address, line in enumerate(instruction_lines):
        parts = line.replace(',', ' ').split()
        mnemonic = parts[0].upper()
        
        # Haal de opcode op uit de Op IntEnum
        if not hasattr(Op, mnemonic):
            raise SyntaxError(f"Onbekende instructie '{mnemonic}' op adres {current_address}")
        opcode = int(getattr(Op, mnemonic))

        # FORMAT: ZERO (Geen argumenten, bijv. HALT, NOP en nu ook IOSYNC)
        if len(parts) == 1:
            if mnemonic in ['IOSYNC']:
                # IOSYNC heeft geen argumenten en levert puur de opcode op
                machine_code.append(opcode)
            else:
                machine_code.append(opcode)
            continue

        # FORMAT: ONE_ADDR (Sprongen naar labels of harde adressen)
        if mnemonic in ['JMP', 'JMPF', 'JMPT', 'CALL', 'SUCCES', 'FAIL', 'SYNC']:
            target = parts[1]
            addr = labels[target] if target in labels else int(target)
            val = addr * 100 + opcode
            machine_code.append(val)
            continue

        # FORMAT: ONE_REG (Bijv: INC K of DEC A)
        if mnemonic in ['INC', 'DEC', 'RETURN']:
            reg1_str = parts[1].upper()
            if reg1_str not in REGISTERS:
                raise SyntaxError(f"Onbekend register '{reg1_str}' op adres {current_address}")
            reg1 = REGISTERS[reg1_str]
            val = reg1 * 100 + opcode 
            machine_code.append(val)
            continue

        # FORMAT: TWO_REG_VAL / TWO_REG_ADDR / TWO_REG_REG
        # (Bijv: LDI A 42, maar nu ook: OUT A 1 of IN B 6)
        reg1_str = parts[1].upper()
        if reg1_str not in REGISTERS:
            raise SyntaxError(f"Onbekend register '{reg1_str}' op adres {current_address}")
        reg1 = REGISTERS[reg1_str]

        arg2_str = parts[2].upper()
        
        # Is het tweede argument een CPU-register? (Bijv. ADD A B)
        if arg2_str in REGISTERS:
            reg2 = REGISTERS[arg2_str]
            val = (reg2 * 10 + reg1) * 100 + opcode
        else:
            # Het is een directe waarde, IO-registernummer of een label (Bijv. OUT A 2 of IN B 6)
            arg2 = labels[arg2_str] if arg2_str in labels else int(arg2_str)
            val = (arg2 * 10 + reg1) * 100 + opcode

        machine_code.append(val)

    return machine_code
```

## `frontpanelZ32G.py`
```py

import tkinter as tk

class FrontPanel:
    def __init__(self, master_root, num_cores=32):
        """
        Geïntegreerd Frontpaneel dat meelift op de gedeelde root van het mainboard.
        Dit voorkomt Tkinter-overhead en multi-loop crashes.
        """
        self.root = master_root
        
        # Optioneel: Je kunt de titel van de root hier overschrijven of aanpassen
        self.root.title("STERN-Z32 Central Dashboard & Frontpanel")
        
        self.leds = []
        
        # Dynamische grid-indeling (bijv. 8 kolommen breed voor 32 cores)
        kolommen = 8
        
        # Bouw de LED-matrix op binnen de meegegeven root
        for i in range(num_cores):
            row = i // kolommen
            col = i % kolommen
            
            # Frame voor de layout van deze specifieke core LED
            frame = tk.Frame(self.root, bg="#1e1e1e", padx=10, pady=10)
            frame.grid(row=row, column=col)
            
            # De LED zelf (een Canvas cirkel)
            canvas = tk.Canvas(frame, width=30, height=30, bg="#1e1e1e", highlightthickness=0)
            canvas.pack()
            
            # Teken de initiële rode (IDLE) cirkel
            circle = canvas.create_oval(2, 2, 28, 28, fill="#ff0000", outline="#3a3a3a")
            
            # Label voor het Core ID
            label = tk.Label(frame, text=f"Core {i:02d}", fg="#888888", bg="#1e1e1e", font=("Courier", 8))
            label.pack()
            
            self.leds.append((canvas, circle))
            
    def update_cores(self, cores):
        """Update de kleuren van de LEDs live op basis van de werkelijke uCore statussen."""
        color_map = {
            'IDLE': '#ff0000',     # Fel rood
            'WORKING': '#ffaa00',  # Oranje/Geel
            'VALID': '#00ff00'     # Groen (Data staat klaar!)
        }
        
        for i, core in enumerate(cores):
            # Veiligheidsklepje voor het geval de CPU minder cores heeft dan het paneel
            if i >= len(self.leds):
                break
                
            canvas, circle = self.leds[i]
            color = color_map.get(core.coreStatus, '#555555')
            canvas.itemconfig(circle, fill=color)
```

## `frontpanelZ32NT.py`
```py
import tkinter as tk


class FrontPanel:
    def __init__(self, master_root, num_cores=32):
        self.root = master_root
        self.root.title("STERN-Z32 Central Dashboard & Frontpanel")

        self.leds = []
        self._last_status = [None] * num_cores
        kolommen = 8

        for i in range(num_cores):
            row = i // kolommen
            col = i % kolommen

            frame = tk.Frame(self.root, bg="#1e1e1e", padx=10, pady=10)
            frame.grid(row=row, column=col)

            canvas = tk.Canvas(
                frame, width=30, height=30, bg="#1e1e1e", highlightthickness=0
            )
            canvas.pack()

            circle = canvas.create_oval(
                2, 2, 28, 28, fill="#ff0000", outline="#3a3a3a"
            )

            label = tk.Label(
                frame,
                text=f"Core {i:02d}",
                fg="#888888",
                bg="#1e1e1e",
                font=("Courier", 8),
            )
            label.pack()

            self.leds.append((canvas, circle))

    def update_cores(self, cores):
        color_map = {
            "IDLE": "#ff0000",
            "WORKING": "#ffaa00",
            "VALID": "#00ff00",
        }

        limit = min(len(cores), len(self.leds))
        for i in range(limit):
            status = cores[i].coreStatus
            if status == self._last_status[i]:
                continue
            self._last_status[i] = status
            canvas, circle = self.leds[i]
            canvas.itemconfig(circle, fill=color_map.get(status, "#555555"))
```

## `graphDisplay.py`
```py

import tkinter as tk
import sys


# =========================================================================
# HARDWARE GRAPHICAL DISPLAY PERIPHERAL (480x640)
# =========================================================================

class GraphicalDisplay:
    def __init__(self, master_root):
        """Fysieke Grafische Peripheral met eigen VRAM en hardware clipping."""
        self.window = tk.Toplevel(master_root)
        self.window.title("SternZ32G - Graphical Display Peripheral")
        self.window.configure(bg="#1a1a1a")
        
        self.width = 640
        self.height = 480
        self.command_cache = []
        
        # --- HARDWARE PALETTE LOOKUP TABLE (LUT) - 16 KLEUREN ---
        # Standaard 16-kleuren palet (CGA / EGA geïnspireerd, geoptimaliseerd voor warmtekaarten)
        # self.palette = {
        #     0:  "#000000",  # Zwart (Koud / Achtergrond)
        #     1:  "#000080",  # Donkerblauw
        #     2:  "#0000FF",  # Blauw
        #     3:  "#0080FF",  # Lichtblauw
        #     4:  "#00FFFF",  # Cyan
        #     5:  "#00FF80",  # Turkoois / Mint
        #     6:  "#00FF00",  # Felgroen
        #     7:  "#80FF00",  # Geelgroen
        #     8:  "#FFFF00",  # Geel
        #     9:  "#FFC800",  # Goud / Oranjegeel
        #     10: "#FF8000",  # Oranje
        #     11: "#FF4000",  # Roodoranje
        #     12: "#FF0000",  # Felrood
        #     13: "#FF0080",  # Roze / Magenta
        #     14: "#FF80FF",  # Lichtmagenta
        #     15: "#FFFFFF"   # Helderwit (Maximale hitte)
        # }
        self.palette = {
            0:  "#000000",  # 0: Zwart (Achtergrond / Nul-punt)
            1:  "#000055",  # 1: Zeer donkerblauw (Ijskoud)
            2:  "#0000BB",  # 2: Diepblauw
            3:  "#0055FF",  # 3: Helderblauw
            4:  "#00AAFF",  # 4: Hemelsblauw / Cyan
            5:  "#00FFCC",  # 5: Mint / Aquamarijn
            6:  "#00CC00",  # 6: Diepgroen
            7:  "#88FF00",  # 7: Fel Lime/Geelgroen
            8:  "#FFFF00",  # 8: Puur Geel
            9:  "#FFBB00",  # 9: Goud / Warmgeel
            10: "#FF7700",  # 10: Helder Oranje
            11: "#FF3300",  # 11: Roodoranje
            12: "#D00000",  # 12: Dieprood
            13: "#FF0055",  # 13: Fel Felrood / Crimson
            14: "#FFAA55",  # 14: Gloeiend Oranje-Geel (Zeer heet)
            15: "#FFFFFF"   # 15: Helderwit (Kern van de warmtebron)
}

        # Teken-oppervlak
        self.canvas = tk.Canvas(self.window, width=self.width, height=self.height, bg="#000000", highlightthickness=0)
        self.canvas.pack(padx=10, pady=10)

    def receive_command(self, instruction, value1, value2, value3):
        self.command_cache.append({
            "instruction": instruction,
            "value1": value1,  # Kleur (0 t/m 15)
            "value2": value2,  # X
            "value3": value3   # Y
        })

    def tick(self):
        """Verwerkt gecachte plots en past strikte hardware-clipping toe."""
        while self.command_cache:
            cmd = self.command_cache.pop(0)
            inst = cmd["instruction"]
            
            if inst == "clear":
                self.canvas.delete("all")
                
            elif inst == "plot":
                x = cmd["value2"]
                y = cmd["value3"]
                
                # --- HARDWARE CLIPPING ---
                if 0 <= x < self.width and 0 <= y < self.height:
                    # Modulo 16 dwingt de index af binnen het 16-kleuren palet
                    color_idx = cmd["value1"] % 16
                    color = self.palette[color_idx]
                    
                    # Teken een 1x1 pixel (of groter blok op basis van je pixel-schaal)
                    self.canvas.create_rectangle(x, y, x+0, y+0, outline="", fill=color)
```

## `graphDisplayNT.py`
```py
from collections import deque
import tkinter as tk


class GraphicalDisplay:
    def __init__(self, master_root):
        self.window = tk.Toplevel(master_root)
        self.window.title("SternZ32G - Graphical Display Peripheral")
        self.window.configure(bg="#1a1a1a")

        self.width = 640
        self.height = 480
        self.command_cache = deque()

        self.palette = {
            0: "#000000",
            1: "#000055",
            2: "#0000BB",
            3: "#0055FF",
            4: "#00AAFF",
            5: "#00FFCC",
            6: "#00CC00",
            7: "#88FF00",
            8: "#FFFF00",
            9: "#FFBB00",
            10: "#FF7700",
            11: "#FF3300",
            12: "#D00000",
            13: "#FF0055",
            14: "#FFAA55",
            15: "#FFFFFF",
        }

        self.canvas = tk.Canvas(
            self.window,
            width=self.width,
            height=self.height,
            bg="#000000",
            highlightthickness=0,
        )
        self.canvas.pack(padx=10, pady=10)

        self.image = tk.PhotoImage(width=self.width, height=self.height)
        self.image.put("#000000", to=(0, 0, self.width, self.height))
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.image)

    def receive_command(self, instruction, value1, value2, value3):
        self.command_cache.append(
            {
                "instruction": instruction,
                "value1": value1,
                "value2": value2,
                "value3": value3,
            }
        )

    def tick(self):
        if not self.command_cache:
            return

        pending_rows = {}  # y -> {x: hex_color}
        cleared = False

        while self.command_cache:
            cmd = self.command_cache.popleft()
            inst = cmd["instruction"]

            if inst == "clear":
                pending_rows.clear()
                cleared = True
            elif inst == "plot":
                x = cmd["value2"]
                y = cmd["value3"]
                if 0 <= x < self.width and 0 <= y < self.height:
                    color = self.palette[cmd["value1"] % 16]
                    pending_rows.setdefault(y, {})[x] = color

            if cleared:
                self.image.put("#000000", to=(0, 0, self.width, self.height))

        # Groepeer aangrenzende pixels op dezelfde scanline tot één PhotoImage.put()-regel
        for y in sorted(pending_rows):
            row_map = pending_rows[y]
            xs = sorted(row_map)
            run_start = xs[0]
            run_colors = [row_map[xs[0]]]
            prev_x = xs[0]

            for x in xs[1:]:
                color = row_map[x]
                if x == prev_x + 1:
                    run_colors.append(color)
                else:
                    self._put_run(run_start, y, run_colors)
                    run_start = x
                    run_colors = [color]
                prev_x = x
            self._put_run(run_start, y, run_colors)

    def _put_run(self, x0, y, colors):
        if len(colors) == 1:
            self.image.put(colors[0], to=(x0, y, x0 + 1, y + 1))
        else:
            row_spec = "{" + " ".join(colors) + "}"
            self.image.put(row_spec, to=(x0, y))
```

## `memoryMMU.py`
```py
"""
========================================================================================
INMOS-Z32 CPU MEMORY MAP (Virtueel / Logisch Adresbereik)
========================================================================================

Adresbereik (Decimaal)  | Geheugensegment   | Toegang    | Omschrijving & Kenmerken
----------------------------------------------------------------------------------------
0 tot progEnd           | Program (Page0)   | Read-Only  | Executeerbare machinecode (ROM).
(bijv. 0 - 1023)        |                   |            | Alleen te laden via write_rom().
                        |                   |            |
progEnd + 1 t/m sharedEnd| Shared Memory    | Read/Write | Gedeelde data-ruimte tussen CPU's.
(bijv. 1024 - 2047)     |                   |            | Beveiligd met cyclus-locking (64w).
                        |                   |            |
sharedEnd + 1 t/m memEnd| Private Memory    | Read/Write | Afgeschermd privégeheugen per CPU.
(bijv. 2048 - 2559)     |                   |            | Unieke offset per cpu_id (Lazy Page).
----------------------------------------------------------------------------------------
Totale omvang: memEnd + 1 woorden (bijv. 2560 woorden)

Dynamische Grenzen & Formules:
  - progEnd   = Page0 - 1
  - sharedEnd = progEnd + Shared
  - memEnd    = sharedEnd + Private
========================================================================================
"""



class MMU:

    def __init__(self, Page0=1024, Private=512, Shared=1024, block_size=64):
        self.progMem = [0] * Page0
        self.sharedMem = [0] * Shared

        self.privatedPages = {}
        self.privatePageSize = Private

        self.progEnd = Page0 - 1
        self.sharedEnd = self.progEnd + Shared
        self.memEnd = self.sharedEnd + Private

        # Blok-level bus-locking per klokcyclus
        self.block_size = block_size
        self.cycle_locks = {}           # Onthoudt {block_id: cpu_id} voor de HUIDIGE klokcyclus

        # Geheugen-statistieken / tellers
        self.stats = {
            "reads": 0,
            "writes": 0,
            "stalls": 0,
            "hits": 0,
            "shared_writes": 0,
            "shared_reads": 0
        }

    def create_private_page(self, cpu_id):
        if cpu_id not in self.privatedPages:
            self.privatedPages[cpu_id] = [0] * self.privatePageSize

    def memSize(self):
        return self.memEnd + 1

    def tick(self):
        """Wordt aan het einde van elke centrale klokcyclus aangeroepen.

        Wist alle bus-reservaties zodat in de volgende cyclus iedereen weer
        vrije toegang heeft.
        """
        self.cycle_locks.clear()

    def memRead(self, adres, cpu_id=0):
        self.stats["reads"] += 1
        if 1024 <= adres <= self.sharedEnd: # (of afhankelijk van je grenzen)
            self.stats["shared_reads"] += 1

        if adres < 0 or adres > self.memEnd:
            raise ValueError(
                f"Adres {adres} valt buiten het totale geheugenbereik (0 -"
                f" {self.memEnd})"
            )

        # 1. Read-Only Program memory
        if adres <= self.progEnd:
            return self.progMem[adres]

        # 2. Shared memory
        elif adres <= self.sharedEnd:
            offset = adres - (self.progEnd + 1)
            return self.sharedMem[offset]

        # 3. Private memory
        else:
            offset = adres - (self.sharedEnd + 1)
            if cpu_id not in self.privatedPages:
                self.create_private_page(cpu_id)
            return self.privatedPages[cpu_id][offset]

    def memWrite(self, value, adres, cpu_id=0):
        self.stats["writes"] += 1
        if adres < 0 or adres > self.memEnd:
            raise ValueError(
                f"Adres {adres} valt buiten het totale geheugenbereik (0 -"
                f" {self.memEnd})"
            )

        # 1. Program memory is Read-Only!
        if adres <= self.progEnd:
            raise PermissionError(
                f"Poging tot schrijven naar Read-Only programmageheugen op"
                f" adres {adres}"
            )

        # 2. Shared memory met automatische cyclus-locking
        elif adres <= self.sharedEnd:
            offset = adres - (self.progEnd + 1)
            block_id = offset // self.block_size
            owner = self.cycle_locks.get(block_id)

            # Als het blok vrij is of al geclaimd door DEZE cpu in deze cyclus
            if owner is None or owner == cpu_id:
                self.stats["shared_writes"] += 1
                if owner == cpu_id:
                    self.stats["hits"] +=1
                    
                self.cycle_locks[block_id] = cpu_id
                self.sharedMem[offset] = value
                return "OK"
            else:
                # Een ANDERE CPU was in deze klokcyclus al eerder met schrijven naar dit blok!
                self.stats["stalls"] += 1
                # print(
                #     f"[MMU STALL] cpu={cpu_id} owner={owner} "
                #     f"adres={adres} offset={offset} block={block_id}"
                # )
                return "STALL"

        # 3. Private memory schrijven
        else:
            offset = adres - (self.sharedEnd + 1)
            if cpu_id not in self.privatedPages:
                self.create_private_page(cpu_id)
            self.privatedPages[cpu_id][offset] = value
            return "OK"

    def write_rom(self, code_words, start_adres=0):
        """Bypasst de Read-Only beveiliging om geassembleerde machinecode

        in het programmageheugen te laden voor de start van de simulatie.
        """
        if (
            start_adres < 0
            or (start_adres + len(code_words) - 1) > self.progEnd
        ):
            raise ValueError(
                f"Programma (grootte {len(code_words)}) past niet binnen"
                f" het progMem-bereik (0 t/m {self.progEnd})"
            )

        for i, word in enumerate(code_words):
            self.progMem[start_adres + i] = word
```

## `opcodes.py`
```py

from enum import IntEnum

class Op(IntEnum):
    # --- FORMAT: ZERO ---
    NOP     = 10
    HALT    = 11      # Implemented
    IOSYNC  = 12      # NEW: Non-blocking tick voor de IO-controller
    SUSPEND = 14      # Implemented
    # RTI   = 15

    CLOSE     = 29      # Implemented
    AUTOCLOSE = 13      # Implemented

    # --- FORMAT: ONE_ADDR ---
    JMPF  = 20      # Implemented
    JMPT  = 21      # Implemented
    JMP   = 22      # Implemented
    # CALL  = 24
    # CALLX = 25
    # INT   = 26

    SUCCES  = 16      # Implemented
    FAIL    = 17      # Implemented
    SYNC    = 18      # Implemented
    ALLSYNC = 19      # Cluster-brede Barrier Sync

    # --- NIEUWE ATOMIC LOCK OPCODES ---
    LOCK    = 23      # Atomaire test-and-set op shared memory adres (set SUCCES)
    UNLOCK  = 24      # Geef shared memory mutex weer vrij

    # --- FORMAT: TWO_REG_VAL / TWO_REG_ADDR --- 
    LDI   = 31      # Implemented
    LDM   = 32      # Implemented
    LDX   = 33      # Implemented
    OUT   = 34      # NEW: Schrijf register Rx naar IO reg#
    IN    = 35      # NEW: Lees IO reg# naar register Rx
    STO   = 40      # Implemented
    STX   = 41      # Implemented
    ADDI  = 51      # Implemented
    SUBI  = 53      # Implemented
    MULI  = 61      # Implemented
    DIVI  = 63      # Implemented
    TST   = 70      # Implemented
    ANDI  = 82      # Implemented
    # STACK = 92
    # USTACK= 93

    CONTEXT = 27      # Implemented
    JOIN    = 28      # Implemented
    RCONTEXT= 36      # Remote Context Injection via CIU
    RBOOT   = 37      # Remote CPU Boot via CIU

    SHIFTL   = 43      # Implemented
    SHIFTR   = 46      # Implemented
    ROTL32   = 44      # Implemented
    RND32    = 45      # Implemented

    # --- FORMAT: TWO_REG_REG ---
    LD    = 30      # Implemented 
    ADD   = 50      # Implemented 
    SUB   = 52      # Implemented
    MUL   = 60      # Implemented
    MOD   = 65      # Implemented
    DIV   = 66      # Implemented
    TSTE  = 71      # Implemented
    TSTG  = 72      # Implemented

    XOR    = 42     # Implemented

    # --- CIU MAILBOX API (FORMAT: TWO_REG_REG) ---
    MSG_START = 83  # msg_start Rx, Ry (Rx = TAG, Ry = SIZE -> TxSlotID)
    MSG_WRITE = 84  # msg_write Ry, Rx (Ry = TxSlotID, Rx = Value)
    MSG_READ  = 88  # msg_read Ry, Rx  (Ry = RxSlotID, Rx <- Data)
    

    # --- FORMAT: ONE_REG ---
    # GPU   = 94
    # CALLS = 95
    INC   = 80     # Implemented
    DEC   = 81     # Implemented
    TSTZ  = 73     # Implemented
    CPUID = 96     # Implemented
    PID   = 94     # Implemented
    LOCKP   = 90     # NEW: Register-indirect atomic lock via pointer
    UNLOCKP = 91     # NEW: Register-indirect atomic unlock via pointer

    # --- CIU MAILBOX API (FORMAT: ONE_REG) ---
    MSG_DONE  = 85  # msg_done Ry      (Ry = TxSlotID)
    MSG_OPEN  = 86  # msg_open Rx      (Rx <- RxSlotID)
    MSG_PROBE = 87  # msg_probe Rx     (Rx <- TAG)
    MSG_CLOSE = 89  # msg_close Ry     (Ry = RxSlotID)

# Vaste sets voor de decoder om snel het format te matchen
FORMAT_ZERO        = {Op.NOP, Op.HALT, Op.CLOSE, Op.IOSYNC, Op.AUTOCLOSE, Op.SUSPEND}
FORMAT_ONE_ADDR    = {
    Op.JMPF, Op.JMPT, Op.JMP, Op.SUCCES, Op.FAIL, 
    Op.SYNC, Op.ALLSYNC, Op.LOCK, Op.UNLOCK
}
FORMAT_ONE_REG     = {
    Op.INC, Op.DEC, Op.TSTZ, Op.CPUID, Op.PID, Op.LOCKP, Op.UNLOCKP,
    Op.MSG_DONE, Op.MSG_OPEN, Op.MSG_CLOSE, Op.MSG_PROBE
}
FORMAT_TWO_REG_REG = {
    Op.LD, Op.ADD, Op.SUB, Op.MUL, Op.MOD, Op.DIV, Op.TSTE, Op.TSTG, Op.XOR,
    Op.MSG_START, Op.MSG_WRITE, Op.MSG_READ
}
FORMAT_TWO_REG_VAL = {
    Op.LDI, Op.LDM, Op.LDX, Op.OUT, Op.IN, Op.STO, Op.STX, 
    Op.SHIFTL, Op.SHIFTR, Op.ROTL32, Op.RND32, Op.CONTEXT, Op.JOIN, 
    Op.ADDI, Op.SUBI, Op.MULI, Op.DIVI, Op.TST, Op.ANDI, Op.RCONTEXT,
    Op.RBOOT, 
}


class Reg(IntEnum):
    I  = 0  # Index Register (Vaste hardware-koppeling voor LDX/STX)
    A  = 1  # Accumulator / Algemeen register 1
    B  = 2  # Algemeen register 2
    C  = 3  # Algemeen register 3
    K  = 4  # Algemeen register 4
    L  = 5  # ... enzovoorts tot R9 ...
    M  = 6
    X  = 7
    Y  = 8
    Z  = 9





# ucode instructions rom
# ucode instruction map to ucore primitives
# ucode instructions are called by de CPU intructionn(dispatch)
MICROCODE_ROM = {
    'ldv':    ['mv_tv',  'setResult'],
    'ld':     ['valid_v', 'valid_w', 'mv_wv', 'setResult'],
    'stv':    ['mv_vt',  'setResult'],
    'status': ['status', 'setResult'],

    'add':    ['valid_v', 'valid_w', 'add', 'setResult'],
    'sub':    ['valid_v', 'valid_w', 'sub', 'setResult'],
    'mul':    ['valid_v', 'valid_w', 'mul', 'setResult'],
    'div':    ['valid_v', 'valid_w', 'div', 'setResult'],

    'inc':    ['valid_v', 'inc_v', 'setResult'],
    'dec':    ['valid_v', 'dec_v', 'setResult'],

    'tstz':   ['valid_v', 'tstz', 'setResult'],
    'tstn':   ['valid_v', 'tstn', 'setResult'],
    'tst':    ['valid_v', 'mv_tw', 'cmpe', 'setResult'],

    'cmpe':   ['valid_v', 'valid_w', 'cmpe',  'setResult'],
    'cmpne':  ['valid_v', 'valid_w', 'cmpne', 'setResult'],
    'cmpgt':  ['valid_v', 'valid_w', 'cmpgt', 'setResult'],
    'cmplt':  ['valid_v', 'valid_w', 'cmplt', 'setResult'],

    'andi':   ['valid_v', 'mv_tw',   'and_vw',   'setResult'],
    'xor_vw': ['valid_v', 'valid_w', 'xor_vw',   'setResult'],

    'shftl':  ['valid_v', 'mv_tw',   'shftl_vw', 'setResult'],
    # 'shftr':  ['valid_v', 'abs_v',   'mv_tw',    'shftr_vw',   'setResult'],
    'shftr': ['valid_v', 'abs_v', 'mv_tw', 'shftr_vw', 'sign_vxor', 'setResult'],
    'rol32':  ['valid_v', 'mv_tw',   'rol32_vw', 'setResult'],

    'addi':   ['valid_v', 'mv_tw', 'add', 'setResult'],
    'subi':   ['valid_v', 'mv_tw', 'sub', 'setResult'],
    'muli':   ['valid_v', 'mv_tw', 'mul', 'setResult'],
    'divi':   ['valid_v', 'mv_tw', 'div', 'setResult'],

    


   'slow_mul': [
        'valid_v',             # 0: Wacht op A en onthoud teken
        'valid_w',             # 1: Wacht op B en onthoud teken
        'abs_v',               # 2: Maak V positief voor de lus
        'abs_w',               # 3: Maak W positief voor de lus
        
        # --- SWAP OPTIMALISATIE ---
        'cmplt',               # 4: Is V < W?
        ('bra_true', 4),       # 5: JA? Sla de swap over! Spring +4 verder -> naar clr_t (index 9)
        'mv_vt',               # 6: T = V
        'mv_wv',               # 7: V = W (V is nu de kleinste teller!)
        'mv_tw',               # 8: W = T (W is nu de grootste opteller!)
        
        # --- DE LUS ---
        'clr_t',               # 9: T = 0 (Reset accumulator)
        'tstz',                # 10: Is V == 0?
        ('bra_true', 4),       # 11: JA? Lus klaar! Spring +4 verder -> naar mv_tv (index 15)
        'add_tw',              # 12: T = T + W
        'dec_v',               # 13: V = V - 1
        ('bra_always', -4),    # 14: Spring -4 terug -> naar tstz (index 10)
        
        # --- AFRONDING ---
        'mv_tv',               # 15: Zet het positieve resultaat uit T terug in V
        'sign_vxor',           # 16: Pas het onthouden teken toe op V via XOR!
        'setResult'            # 17: Meld aan de CPU dat de core VALID is
    ],

    'mod' : [
        'valid_v',         # 0: Vacht op invoer V (het grote getal komt in self.value)
        'valid_w',         # 1: Wacht op invoer W (de deler komt in self.work)
        
        # --- HOOFD GUARD: CHECK DELER OP 0 (Puur intern!) ---
        'mv_vt',           # 2: T = V (Sla het grote getal VEILIG op in kluis T)
        'mv_wv',           # 3: V = W (Zet de deler W tijdelijk in V om te kunnen testen)
        'tstz',            # 4: Is V (de deler) gelijk aan 0?
        ('bra_true', 8),   # 5: JA? De deler is 0! Spring direct naar setResult (+8 -> index 13)
        
        # --- NOPE? HERSTEL V EN REKEN-SAFE MAKEN ---
        'mv_tv',           # 6: V = T (Haal het grote getal weer onbeschadigd uit kluis T)
        'abs_v',           # 7: Maak V positief (signed arithmetic safe)
        'abs_w',           # 8: Maak W positief
        
        # --- DE VEILIGE MODULO LUS ---
        'cmplt',           # 9:  self.status = (self.value < self.work)
        ('bra_true', 3),   # 10: JA? Klaar! Spring +3 naar setResult (index 13)
        'sub',             # 11: self.value = self.value - self.work
        ('bra_always', -3),# 12: Spring -3 terug naar cmplt (index 9)
        
        'setResult'        # 13: Meld aan de CPU dat we VALID zijn
    ],


    # 'sm32_rnd': [
    #     'valid_v',         # 0: Wacht op invoer V
    #     'mv_tw',           # 1: Laad de immediate integer (bijv. 7) in W
        
    #     # --- HARDWARE SHUFFLE ---
    #     #'shftl_vw',        # 2: V = V << W (Shift de sleutel met 7)
    #     'rol32_vw', 
    #     'add',             # 3: V = V + W  (Tel de mixer-waarde 7 erbij op)
    #     'rol32_vw',        # 4: V = V ROL32 W (Roteer het resultaat nogmaals met 7)
        
    #     'setResult'        # 5: Klaar!
    # ],
    'rnd32': [
        'valid_v',         # 0: Wacht op de invoerwaarde in V (de seed/state)
        'mv_tw',           # 1: Laad de immediate constante in W
        'rol32_vw',        # 2: Roteer V over W
        'xor_vw',          # 
        'add',             # 3: Tel W op bij V voor de mix
        'rol32_vw',        # 4: Roteer nogmaals voor extra diffusie
        'setResult'        # 5: Geef het nieuwe 32-bit pseudo-random getal vrij
    ],
}








encrypt_program = """
    LDI M 287454020           ; Value of the master key
    STO M 512           ; Store masterkey at 512

    ; ==========================================================
    ;  3 HARDWARE RUIS-BYTES (SALT / IV) - VERANDER DIT PER BERICHT!
    ; ==========================================================
    LDI B 142           ; Ruis byte 1
    STO B 516           ; Openlijk op 516 voor de ontvanger
    LDI B 90            ; Ruis byte 2
    STO B 517           ; Openlijk op 517 voor de ontvanger
    LDI B 203           ; Ruis byte 3
    STO B 518           ; Openlijk op 518 voor de ontvanger

    LDI I 0             ; zet de index register
    ; LDI X 1             ; zet de stap grote
    
    LDI C 72            ; 'H'
    STX C 520
    INC I 
    LDI C 101           ; 'e'
    STX C 520
    INC I 
    LDI C 108           ; 'l'
    STX C 520
    INC I 
    LDI C 108           ; 'l'
    STX C 520
    INC I 
    LDI C 111           ; 'o'
    STX C 520
    INC I 
    LDI C 32            ; ' ' (Spatie) 32
    STX C 520
    INC I 
    LDI C 119           ; 'w'
    STX C 520
    INC I 
    LDI C 111           ; 'o'
    STX C 520
    INC I 
    LDI C 114           ; 'r'
    STX C 520
    INC I 
    LDI C 108           ; 'l'
    STX C 520
    INC I 
    LDI C 100           ; 'd'
    STX C 520
    INC I 
    
    LDI C 0             ; Null-terminator (Einde van het bericht)
    STX C 520

    

    ; ==========================================================
    ;  DE LUS: BEREKEN PIN-CODE SIGNATURE VANAF ADRES 520 TILL 0
    ; ==========================================================
        LDI I 0             ; Reset index register naar begin van de string (0)
        LDI A 0             ; Register A wordt onze PIN-code accumulator
        LDI Z 0             ; Register Z houden we op 0 voor de terminator-check

    PIN_LOOP:
        LDX C 520           ; Laad het karakter op (520 + I) in register C
        TSTE Z C            ; Is het geladen kar
```

## `sternz32_hardware_guide.md`
```markdown
# SternZ32 Hardware Guide (Inmos-Z32 Architectuur)

Welkom bij de officiële hardwaregids voor het **SternZ32** parallelle computersysteem (gebaseerd op de **Inmos-Z32** architectuur). Dit document beschrijft de interne werking van het moederbord, de CPU-cores, de 32-core uCore-rekenmatrix, de Memory Management Unit (MMU), de Channel Interface Unit (CIU) en de randapparatuur.

---

## Inhoudsopgave

1. [Systeemoverzicht & Moederbordarchitectuur](#1-systeemoverzicht--moederbordarchitectuur)
2. [De Inmos-Z32 CPU & Executiepijplijn](#2-de-inmos-z32-cpu--executiepijplijn)
3. [De uCore Matrix & Microcode-architectuur](#3-de-ucore-matrix--microcode-architectuur)
4. [Memory Management Unit (MMU) & Geheugenindeling](#4-memory-management-unit-mmu--geheugenindeling)
5. [Channel Interface Unit (CIU) & Inter-CPU Bus](#5-channel-interface-unit-ciu--inter-cpu-bus)
6. [I/O-Controller & Randapparatuur](#6-io-controller--randapparatuur)
7. [Instructie-encoding & Machinecodeformaat](#7-instructie-encoding--machinecodeformaat)

---

## 1. Systeemoverzicht & Moederbordarchitectuur

Het **SternZ32 Mainboard** (`SternZ32Mainboard`) is een synchroon geklokt multi-CPU platform dat schaalt van 1 tot $N$ Inmos-Z32 CPU's.

```
+-------------------------------------------------------------------------+
|                        STERN-Z32 MAINBOARD                              |
|                                                                         |
|  +-------------------+   +-------------------+   +-------------------+  |
|  |   CPU 0 (Master)  |   |   CPU 1 (Worker)  |   |   CPU N (Worker)  |  |
|  |  - 32 uCores      |   |  - 32 uCores      |   |  - 32 uCores      |  |
|  |  - 10 Registers   |   |  - 10 Registers   |   |  - 10 Registers   |  |
|  |  - On-Chip CIU    |   |  - On-Chip CIU    |   |  - On-Chip CIU    |  |
|  +----+----+----+----+   +----+---------+----+   +----+---------+----+  |
|       |    |    |             |         |             |         |       |
|       |    |    +-------------+---------+-------------+---------+       |
|       |    |                  |                                         |
|       |    |          [ CIU Interconnect Bus ] (P2P, RR-Arbiter, FIFO)  |
|       |    |                                                            |
|       |    +------------------+-----------------------+                 |
|       |                       |                                         |
|       |               [ Centrale MMU Bus ] (Page0, Shared, Private)     |
|       |                                                                 |
|  +----+--------------+                                                  |
|  |  IO-Controller    |---> Graphical Display (640x480, 16-kleuren)      |
|  |  (reg0 .. reg6)   |---> Character Display (80x24 VT100)              |
|  +-------------------+---> Keyboard Buffer (ASCII)                      |
|                                                                         |
|  [ FrontPanel LED Matrix ] (Live status van 32 uCores op CPU 0)         |
+-------------------------------------------------------------------------+
```

### Standaard Mainboard-configuratie
* **Kloksnelheid & Batching:** De centrale klok (`gameloop`) voert standaard **50 klokcycli per GUI-frame** (`cycles_per_frame = 50`) uit. Binnen elke klokcyclus worden alle actieve CPU's synchroon getikt, gevolgd door een `mmu.tick()` om bus-locks vrij te geven.
* **Bootgedrag:** **CPU 0** is de Master CPU en start na reset direct in de `FETCH`-status op `PC = 0`. Alle overige CPU's (`CPU 1..N`) starten in de energiezuinige `WAIT_FOR_WORK`-status totdat zij via de CIU-bus worden gewekt (`RBOOT` of `RCONTEXT`).
* **I/O-koppeling:** De `IOController` is standaard gekoppeld aan Master **CPU 0**. In de standaard mainboard-configuratie staat het grafische display ingeschakeld (`xyplot=True`), terwijl het tekstscherm en toetsenbord standaard uitgeschakeld zijn (`tekst=False, kbd=False`). De schermverversing (`io_controller.tick()`) draait op een prescaler van **1 op 5000** hoofdkloktikken (`IO_PRESCALER = 5000`).
* **FrontPanel:** Een visuele 8×4 LED-matrix toont live de status van de 32 uCores van CPU 0:
  * **Rood (`#ff0000`):** `IDLE` (vrij in de pool)
  * **Oranje/Geel (`#ffaa00`):** `WORKING` (bezig met microcode-executie)
  * **Groen (`#00ff00`):** `VALID` (resultaat staat gereed in de core)
* **Data-breedte:** Onderliggend werken registers en geheugenwoorden met willekeurige integer-precisie (Python integers). Specifieke bitwise- en cryptografische instructies (`ROTL32`, `RND32`) dwingen expliciet een **32-bit resultaatbreedte** (`0xFFFFFFFF`) af.

---

## 2. De Inmos-Z32 CPU & Executiepijplijn

Elke Inmos-Z32 CPU is een hybride processor die traditionele instructie-executie combineert met **dataflow-achtige register-abstractie** en **hardware-multithreading**.

### 2.1 Architecturale Registers & Pointer-model
Een CPU (en elke sub-context) beschikt over **10 registers** (`0` t/m `9`). In tegenstelling tot klassieke CPU's slaan deze registers **geen directe datawaarden** op, maar een **uCore-ID pointer** (`0..31`) naar de rekenunit die de waarde beheert.

| Index | Naam | Hardware-functie |
| :--- | :--- | :--- |
| `0` | **`I`** | **Index Register** (vaste hardware-koppeling voor `LDX` en `STX`) |
| `1` – `9` | **`A`, `B`, `C`, `K`, `L`, `M`, `X`, `Y`, `Z`** | Algemene registers (wijzen naar uCore-ID's) |

*(Opmerking: Een hardware stack-pointer `SP` wordt geïnitialiseerd op het hoogste geheugenadres, maar hardwarematige stack-instructies zoals `PUSH`/`POP` zijn nog niet geïmplementeerd.)*

### 2.2 De Klokcyclus (4-Fasige CPU Tick)
Binnen één enkele `cpu.tick()` voert elke CPU vier stappen uit:
1. **uCore Matrix Tick:** Alle 32 uCores voeren één micro-instructie uit.
2. **Hardware Garbage Collection ("Wezen-check"):** De CPU scant alle registers van de hoofd-CPU, alle actieve sub-contexten, `last_test_core` en de `arg1`/`arg2`-afhankelijkheden van `WORKING` cores. Elke `VALID` uCore waarnaar geen enkele actieve referentie meer verwijst, wordt direct teruggezet naar `IDLE` en toegevoegd aan de vrije wachtrij (`free_cores`).
3. **Sub-context Scheduler (Round-Robin):** Actieve lokale threads (`HardwareContext`) worden round-robin ingepland. Om sub-contexten te versnellen worden `FETCH` en `DECODE` binnen dezelfde tik gecombineerd uitgevoerd, gevolgd door `EXECUTE` in de volgende tik.
4. **Hoofd-CPU Pijplijn:** De hoofd-CPU doorloopt een 3-fasige Finite State Machine (`FETCH` $\rightarrow$ `DECODE` $\rightarrow$ `EXECUTE`), één fase per kloktik.

### 2.3 Hardware Contexts & High-Watermark Beveiliging
* Met `CONTEXT Rx, target_pc` start de hoofd-CPU een parallelle `HardwareContext` met een eigen `PC`, eigen statusvlag en eigen registerset. De waarde van `Rx` wordt gekopieerd naar een nieuw gealloceerde uCore in register `Rx` van de sub-context.
* **High-Watermark (`15` vrije cores):** Om deadlock door uCore-uitputting te voorkomen, weigert de hardware nieuwe `CONTEXT`- en `RCONTEXT`-aanvragen zodra er minder dan **15 vrije uCores** (`len(free_cores) < 15`) beschikbaar zijn. De statusvlag wordt dan op `0` gezet (`FAIL`).
* Sub-contexten mogen zelf geen nieuwe sub-contexten spawnen (dit genereert een `Hardware Fault`).

---

## 3. De uCore Matrix & Microcode-architectuur

Elke Inmos-Z32 CPU bevat een matrix van **32 asynchrone uCores** (`Ucore`). Zodra een reken- of laadinstructie wordt gedecodeerd, claimt de CPU een vrije uCore, koppelt deze aan het doelregister en gaat direct door met de volgende instructie zonder te wachten tot de berekening klaar is (**non-blocking dispatch**).

### 3.1 Interne uCore Architectuur
Een uCore beschikt over minimale interne hardware:
* **`V` (Value):** Primair invoer- en uitvoerregister (bevat het eindresultaat zodra `coreStatus == 'VALID'`).
* **`W` (Work):** Secundair operandregister voor ALU-operaties.
* **`T` (Transfer):** Accumulator en doorgangsregister vanuit de hoofd-CPU.
* **`Status`:** Interne boolean vlag voor vergelijkingen en micro-branches.
* **`sign_v` / `sign_w`:** Hardware-latches die het oorspronkelijke teken (`< 0`) van invoeroperanden vasthouden.
* **`upc`:** Interne Micro-Program Counter.

### 3.2 Hardware Interlock & Synchronisatie (`valid_v` / `valid_w`)
Data-afhankelijkheden worden volledig in hardware opgelost. Wanneer een uCore een microprogramma start (bijv. `add`), voert zij eerst `valid_v` en `valid_w` uit. De uCore controleert of de bron-uCores (`arg1` en `arg2`) al de status `'VALID'` hebben. Zolang een bron-core nog `'WORKING'` is, blokkeert de ontvangende uCore automatisch op die micro-instructie zonder de hoofd-CPU te vertragen.

### 3.3 Microcode ROM (`MICROCODE_ROM`)
Alle ALU- en testinstructies zijn geïmplementeerd als microprogramma's in de `MICROCODE_ROM`:
* **Data & Conversie:** `ldv` (laad transfer naar V), `ld` (kopieer tussen cores), `stv`, `status`.
* **Rekenkunde:** `add`, `sub`, `mul` (single-cycle hardware vermenigvuldiging; `slow_mul` is enkel aanwezig voor testdoeleinden), `div` (deling door 0 geeft veilig `0` terug), `mod`, `inc`, `dec`.
* **Bitwise & Crypto:** `andi`, `xor_vw`, `shftl`, `shftr`, `rol32` (32-bit circulaire rotatie), `rnd32` (32-bit PRNG-mixer bestaande uit `rol32` $\rightarrow$ `xor` $\rightarrow$ `add` $\rightarrow$ `rol32`).
* **Vergelijkingen:** `tst`, `tstz`, `tstn`, `cmpe`, `cmpne`, `cmpgt`, `cmplt`.

---

## 4. Memory Management Unit (MMU) & Geheugenindeling

De centrale `MMU` (`memoryMMU.py`) voorziet alle CPU's op het moederbord van een uniform logisch adresbereik. De standaardindeling omvat **2560 geheugenwoorden** (`0` t/m `2559`):

| Adresbereik (Standaard) | Segment | Toegang | Beschrijving & Hardware-gedrag |
| :--- | :--- | :--- | :--- |
| **`0` – `1023`** | **Program (`Page0`)** | Read-Only | Bevat geassembleerde machinecode. Wordt vooraf geladen via `write_rom()`. Schrijfpogingen veroorzaken een `PermissionError`. |
| **`1024` – `2047`** | **Shared Memory** | Read / Write | Gedeeld werkgeheugen voor alle CPU's. Voorzien van automatische **cyclus-locking**. |
| **`2048` – `2559`** | **Private Memory** | Read / Write | Fysiek gescheiden geheugenpagina's per `cpu_id` (*Lazy Page Allocation*). CPU 0 en CPU 1 lezen/schrijven op hetzelfde logische adres (bijv. `2048`) ieder hun eigen privé-data. |

### Bus-arbitrage & Cyclus-locking (64-woord blokken)
Om geheugenconflicten in **Shared Memory** te voorkomen zonder globale bus-bottlenecks, verdeelt de MMU het gedeelde geheugen in blokken van **64 woorden** (`block_size = 64`):
* Wanneer een CPU naar een adres in blok $B$ schrijft, wordt blok $B$ voor de duur van de huidige klokcyclus geclaimd door die `cpu_id`.
* Als een **andere** CPU binnen dezelfde klokcyclus naar hetzelfde 64-woord blok probeert te schrijven, retourneert de MMU `"STALL"`. De vragende CPU blijft in de `EXECUTE`-fase staan en probeert de schrijfactie in de volgende klokcyclus automatisch opnieuw.
* Aan het einde van elke klokcyclus wist `mmu.tick()` alle blok-locks.

---

## 5. Channel Interface Unit (CIU) & Inter-CPU Bus

Elke Inmos-Z32 CPU beschikt over een on-chip **CIU** die is aangesloten op de gedeelde **`CIUBus`**. De CIU verzorgt zowel taakdistributie als berichtenverkeer tussen CPU's.

### 5.1 Taakdistributie & Cluster-synchronisatie
* **Round-Robin Bus Arbiter (`RCONTEXT`):** Wanneer een CPU een remote context aanvraagt zonder specifiek doel-ID, scant de `CIUBus` alle andere aangesloten CPU's vanaf een roterende hardware-pointer (`rr_pointer`). De eerste CPU die in `WAIT_FOR_WORK` staat én minstens 15 vrije uCores heeft, accepteert de taak.
* **Remote Boot (`RBOOT`):** Stuurt een `CMD_BOOT`-pakket naar een specifieke `target_cpu_id` om diens hoofd-pijplijn te starten op een opgegeven `PC`.
* **Barrier Sync (`ALLSYNC`):** Stuurt een `CMD_SYNC`-broadcast over de bus om te verifiëren of alle andere CPU's geen actieve sub-contexten meer draaien.

### 5.2 Hardware FIFO Mailbox & Flow Control
Elke CIU bevat een inkomende ringbuffer (**FIFO Mailbox**) met een capaciteit van **512 bericht-slots** (`MAILBOX_DEPTH = 512`):
* **Transactie-protocol (Zender):**
  1. `MSG_START`: Reserveert via `CMD_MSG_RESERVE` een slot in de mailbox van de doel-CPU (geeft `TxSlotID` terug). Als de doel-FIFO vol zit, stalt de zendende CPU automatisch in `EXECUTE`.
  2. `MSG_WRITE`: Schrijft één 32-bit woord per keer naar het gereserveerde slot (`CMD_MSG_WRITE_DATA`).
  3. `MSG_DONE`: Markeert het slot als `VALID` (`CMD_MSG_VALIDATE`), waardoor het zichtbaar wordt voor de ontvanger.
* **Ontvangst-protocol (Ontvanger):**
  1. `MSG_PROBE`: Inspecteert non-destructief het slot op `read_pointer` en controleert of `status == "VALID"` en `msg_tag` overeenkomt.
  2. `MSG_OPEN`: Claimt het bericht (`status = "READING"`), schuift `read_pointer` op en geeft een `RxSlotID` terug.
  3. `MSG_READ`: Leest sequentieel de datawoorden uit het bericht.
  4. `MSG_CLOSE`: Geeft het slot weer vrij (`status = "FREE"`) en verlaagt `active_messages`.
* **Hysteresis Flow Control:** Zodra het aantal actieve berichten in een mailbox oploopt tot de **High Watermark (`511` slots)**, blokkeert de CIU nieuwe inkomende reserveringen (`rx_flow_blocked = True`). Pas wanneer de ontvangende CPU berichten heeft verwerkt tot de **Low Watermark (`256` slots)**, wordt de blokkade opgeheven.

---

## 6. I/O-Controller & Randapparatuur

De `IOController` verbindt de CPU via 7 geheugen-geïsoleerde I/O-registers (`reg0` t/m `reg6`) en twee hardware-vlaggen (`write_flag` en `read_flag`) met de randapparatuur.

### 6.1 I/O-Registermap & Handshake-protocol

| Register | Naam | Toegang | Functie |
| :--- | :--- | :--- | :--- |
| **`reg0`** | `DEV` | `OUT` | Doelapparaat: `1` = Character Display, `2` = Graphical Display |
| **`reg1`** | `VAL` | `OUT` | Karaktercode (ASCII) bij Device `1`, of Kleurindex (`0..15`) bij Device `2` |
| **`reg2`** | `X_POS` | `OUT` | X-coördinaat (kolom of pixel-X) |
| **`reg3`** | `Y_POS` | `OUT` | Y-coördinaat (rij of pixel-Y) |
| **`reg4`** | — | — | Gereserveerd |
| **`reg5`** | `CMD` | `OUT` | Instructie-trigger: `1` = Print, `2` = Plot, `3` = Clear, `4` = Move Cursor |
| **`reg6`** | `KBD` | `IN` | Inkomende ASCII-toetscode (`0` indien buffer leeg) |

**Handshake-werking:**
1. Schrijven naar `reg5` via `OUT` zet hardwarematig **`write_flag = 1`**. Zolang `write_flag == 1`, blokkeert elke volgende `OUT`-instructie de CPU (`STALL`).
2. De instructie `IOSYNC` voert een verwerkingsslag uit op de controller: het commando in `reg0..reg5` wordt in de FIFO-cache van het doelapparaat geplaatst en `write_flag` wordt gereset naar `0`. Tegelijkertijd wordt de eerstvolgende toets uit de `kbd_buffer` in `reg6` geplaatst (`read_flag = 1`).
3. Het uitlezen van `reg6` via `IN` reset `read_flag` terug naar `0`.

### 6.2 Randapparatuur Specificaties

#### Graphical Display (`graphDisplay.py`)
* **Resolutie:** **640 × 480 pixels** met hardwarematige clipping (coördinaten buiten `0..639` en `0..479` worden genegeerd).
* **Kleurdiepte:** 16-kleuren Hardware Palette Lookup Table (LUT). Inkomende kleurwaarden worden automatisch gemapt via `color_idx % 16`:
  * `0`: Zwart (`#000000`) | `1..4`: Blauwtinten (Donkerblauw tot Hemelsblauw) | `5..7`: Mint/Groentinten | `8..10`: Geel tot Oranje | `11..14`: Roodtinten | `15`: Helderwit (`#FFFFFF`).
* **Ondersteunde commando's:** `plot` (`CMD = 2`, tekent 1×1 pixel op `(reg2, reg3)` met kleur `reg1`) en `clear` (`CMD = 3`).

#### Character Display (`tekstdisplay.py`)
* **Resolutie:** **80 kolommen × 24 rijen** (VT100-verhouding, groen fosfor-thema `#00ff00` op `#000000`).
* **Besturingstekens & Scrolling:**
  * **ASCII `13` (`\r`):** Voert een gecombineerde **Carriage Return + Line Feed** uit (`cursor_x = 0`, `cursor_y += 1`).
  * **ASCII `10` (`\n`):** Voert een verticale Line Feed uit (`cursor_y += 1`).
  * Bij het bereiken van kolom `80` wrapt de cursor automatisch naar de volgende regel; bij rij `24` schuift het scherm automatisch één regel omhoog (`scroll_screen`).
* **Ondersteunde commando's:** `print` (`CMD = 1`), `clear` (`CMD = 3`) en `move_cursor` (`CMD = 4`, verplaatst cursor naar `(reg2, reg3)` met clamping binnen schermgrenzen).

---

## 7. Instructie-encoding & Machinecodeformaat

Elke instructie in het programmageheugen (`Page0`) wordt gecodeerd als één **decimaal geheel getal** (`MIR`). De decoder ontleedt dit getal met behulp van modulo- en gehele deling (`opcode = MIR % 100`, `payload = MIR // 100`).

| Instructieformaat | Wiskundige Encoding | Omschrijving | Voorbeelden |
| :--- | :--- | :--- | :--- |
| **`ZERO`** | $\text{opcode}$ | Geen operanden | `HALT` (`11`), `IOSYNC` (`12`), `AUTOCLOSE` (`13`), `CLOSE` (`29`) |
| **`ONE_ADDR`** | $\text{addr} \times 100 + \text{opcode}$ | Eén geheugen- of sprongadres | `JMP` (`22`), `JMPT` (`21`), `JMPF` (`20`), `LOCK` (`23`), `UNLOCK` (`24`) |
| **`ONE_REG`** | $R_1 \times 100 + \text{opcode}$ | Eén register ($0 \dots 9$) | `INC` (`80`), `DEC` (`81`), `TSTZ` (`73`), `CPUID` (`96`), `PID` (`94`) |
| **`TWO_REG_REG`** | $(R_2 \times 10 + R_1) \times 100 + \text{opcode}$ | Twee registers ($R_1, R_2 \in 0 \dots 9$) | `LD` (`30`), `ADD` (`50`), `SUB` (`52`), `MUL` (`60`), `TSTE` (`71`), `XOR` (`42`) |
| **`TWO_REG_VAL`** | $(\text{val} \times 10 + R_1) \times 100 + \text{opcode}$ | Doelregister $R_1$ + directe waarde/adres | `LDI` (`31`), `LDM` (`32`), `STO` (`40`), `CONTEXT` (`27`), `RCONTEXT` (`36`), `OUT` (`34`) |

> **Voorbeeld:** De instructie `LDI A, 42` (waarbij `LDI` = `31` en register `A` = `1`) wordt geassembleerd tot:  
> $(42 \times 10 + 1) \times 100 + 31 = 42131$.
```

## `tekstdisplay.py`
```py
import tkinter as tk
import sys

class textDisplay:
    def __init__(self, master_root=None):
        """
        De fysieke Karakter-Display Peripheral (24x80).
        Nu uitgerust met een hardware Command Cache (FIFO Queue).
        """
        # Als er geen master is, maken we een standalone root aan
        self.window = tk.Toplevel(master_root) if master_root else tk.Tk()
        self.window.title("SternZ32G - Character Display Peripheral")
        self.window.configure(bg="#111111")
        
        # Gekoppelde root onthouden voor shutdown-events
        self.master_root = master_root
        
        # Hardware shutdown interceptor (Zorgt dat sluiten de boel echt stopt!)
        self.window.protocol("WM_DELETE_WINDOW", self.hardware_power_down)
        
        # Fysieke specificaties (Standaard VT100 verhouding)
        self.rows = 24
        self.cols = 80
        
        # Hardware Command Cache (FIFO Queue voor de IO-controller)
        self.command_cache = []
        
        # Interne hardware-buffer (VRAM)
        self.screen_buffer = [[" " for _ in range(self.cols)] for _ in range(self.rows)]
        
        # Fysieke hardware cursor
        self.cursor_x = 0
        self.cursor_y = 0
        
        # GUI Component: Het retro groene tekstscherm
        self.text_area = tk.Text(
            self.window, 
            width=self.cols, 
            height=self.rows, 
            bg="#000000", 
            fg="#00ff00", 
            insertbackground="#00ff00",
            font=("Courier", 16, "bold"),
            padx=10,
            pady=10,
            state=tk.DISABLED
        )
        self.text_area.pack(padx=15, pady=15)
        
        # Eerste render van het lege scherm
        self.render_buffer()

    def hardware_power_down(self):
        """Fysieke noodstop: Vernietig de vensters en breek de event-loop af."""
        print("[HARDWARE] Power-down gedetecteerd op display peripheral. Systeem stopt...")
        if self.master_root:
            self.master_root.destroy()
        else:
            self.window.destroy()
        sys.exit(0)

    def receive_command(self, instruction, value1=None, value2=None, value3=None):
        """
        Interface voor de IO-Controller:
        Dempt een command-blok rechtstreeks in de hardware cache van dit device.
        """
        cmd_block = {
            "instruction": instruction,
            "value1": value1, 
            "value2": value2, 
            "value3": value3  
        }
        self.command_cache.append(cmd_block)

    def write_char(self, char):
        """
        De fysieke hardware-decoder voor de SternZ32G periferie.
        Verwerkt ASCII 13 nu direct als een gecombineerde CR + LF (New Line).
        """
        if isinstance(char, int):
            char_code = char
            char_str = chr(char)
        else:
            char_str = str(char)
            char_code = ord(char_str) if len(char_str) == 1 else 0

        # --- HARDWARE INTERCEPTOR VOOR STURINGSKARAKTERS ---
        
        # Gecombineerde CR + LF op ASCII 13 conform jouw specificatie
        if char_code == 13 or char_str == '\r':
            self.cursor_x = 0        # Carriage Return: naar het begin van de regel
            self.cursor_y += 1       # Line Feed: naar de volgende regel
            if self.cursor_y >= self.rows:
                self.scroll_screen() # Hardwarematige scroll indien buiten beeld
            return  # Hardware-actie voltooid, schrijf geen teken in VRAM

        # Optioneel: vang een losse ASCII 10 op als pure verticale sprong (zonder cursor_x = 0)
        if char_code == 10 or char_str == '\n':
            self.cursor_y += 1
            if self.cursor_y >= self.rows:
                self.scroll_screen()
            return

        # --- REGULIERE KARAKTER VERWERKING ---
        if self.cursor_y >= self.rows:
            self.scroll_screen()

        # Schrijf karakter naar de huidige cursorpositie in VRAM
        self.screen_buffer[self.cursor_y][self.cursor_x] = char_str
        self.cursor_x += 1

        # Hardwarematige automatische wrap-around bij het bereiken van de rechterrand
        if self.cursor_x >= self.cols:
            self.cursor_x = 0
            self.cursor_y += 1

        if self.cursor_y >= self.rows:
            self.scroll_screen()

    def scroll_screen(self):
        self.screen_buffer.pop(0)
        self.screen_buffer.append([" " for _ in range(self.cols)])
        self.cursor_y = self.rows - 1

    def clear_screen(self):
        self.screen_buffer = [[" " for _ in range(self.cols)] for _ in range(self.rows)]
        self.cursor_x = 0
        self.cursor_y = 0

    def move_cursor(self, x, y):
        try:
            nx = int(x) if x is not None else 0
            ny = int(y) if y is not None else 0
            self.cursor_x = max(0, min(nx, self.cols - 1))
            self.cursor_y = max(0, min(ny, self.rows - 1))
        except ValueError:
            pass 

    def render_buffer(self):
        try:
            self.text_area.config(state=tk.NORMAL)
            self.text_area.delete("1.0", tk.END)
            full_text = "\n".join(["".join(row) for row in self.screen_buffer])
            self.text_area.insert(tk.END, full_text)
            self.text_area.config(state=tk.DISABLED)
        except tk.TclError:
            pass # Voorkomt crashes tijdens het sluiten van het venster

    def tick(self):
        while self.command_cache:
            cmd = self.command_cache.pop(0) 
            inst = cmd["instruction"]
            
            if inst == "print":
                self.write_char(cmd["value1"])
            elif inst == "clear":
                self.clear_screen()
            elif inst == "move_cursor":
                self.move_cursor(cmd["value2"], cmd["value3"])
            
        self.render_buffer()


# =========================================================================
# GEÏSOLEERDE TEXT-DISPLAY PERIPHERAL TECHNICAL SELF-TEST
# =========================================================================

if __name__ == "__main__":
    print("[TEST] Initialiseren standalone tekstdisplay-test...")
    print("[INFO] Druk op Control-C in de terminal of sluit het venster om te stoppen.")
    
    root = tk.Tk()
    root.withdraw() 
    
    display = textDisplay(master_root=root)
    
    test_phase = 0
    char_index = 0
    test_string = "--- STERN Z32G HARDWARE \n TEXT DISPLAY SELF-TEST \r OPERATIONAL --- "

    def bus_clock_simulator():
        global test_phase, char_index
        
        try:
            # --- FASE 0: Schrijf de teststring ---
            if test_phase == 0:
                if char_index < len(test_string):
                    display.receive_command("print", value1=test_string[char_index])
                    char_index += 1
                else:
                    test_phase = 1
                    char_index = 0
            
            # --- FASE 1: Hardware Cursor Jump ---
            elif test_phase == 1:
                display.receive_command("move_cursor", value2=10, value3=5)
                display.receive_command("print", value1="[")
                display.receive_command("print", value1="X")
                display.receive_command("print", value1="]")
                test_phase = 2
                
            # --- FASE 2: Stress-test Auto-Scroll ---
            elif test_phase == 2:
                display.receive_command("move_cursor", value2=0, value3=23)
                fill_msg = "Dit is de bodem-regel. Volgende karakters moeten scrollen veroorzaken!    >>>>>>"
                for char in fill_msg:
                    display.receive_command("print", value1=char)
                test_phase = 3
                
            # --- FASE 3: Scroll-trigger ---
            elif test_phase == 3:
                extra_msg = "SCHERM SCROLLT NU!"
                for char in extra_msg:
                    display.receive_command("print", value1=char)
                test_phase = 4 
                print("[TEST] Technische testcyclus voltooid. Display luistert nu puur op de bus.")

            # Voer hardware TICK uit
            display.tick()
            
            # Altijd de klok blijven herhalen, ook na de testfases (zodat het scherm reresponsief blijft)
            root.after(100, bus_clock_simulator)
            
        except tk.TclError:
            # Als de root is vernietigd via de window sluitknop, breekt de loop hier stil af
            pass

    # Start de gesimuleerde hardware-klok
    root.after(500, bus_clock_simulator)
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("\n[HARDWARE] Control-C ontvangen. Systeem wordt direct halt toegeroepen.")
        root.destroy()
        sys.exit(0)
```

## `tekstdisplayNT.py`
```py
from collections import deque
import sys
import tkinter as tk


class textDisplay:
    def __init__(self, master_root=None):
        self.window = tk.Toplevel(master_root) if master_root else tk.Tk()
        self.window.title("SternZ32G - Character Display Peripheral")
        self.window.configure(bg="#111111")

        self.master_root = master_root
        self.window.protocol("WM_DELETE_WINDOW", self.hardware_power_down)

        self.rows = 24
        self.cols = 80

        self.command_cache = deque()
        self.screen_buffer = [[" " for _ in range(self.cols)] for _ in range(self.rows)]
        self._last_rendered_text = None
        self._dirty = True

        self.cursor_x = 0
        self.cursor_y = 0

        self.text_area = tk.Text(
            self.window,
            width=self.cols,
            height=self.rows,
            bg="#000000",
            fg="#00ff00",
            insertbackground="#00ff00",
            font=("Courier", 16, "bold"),
            padx=10,
            pady=10,
            state=tk.DISABLED,
        )
        self.text_area.pack(padx=15, pady=15)

        self.render_buffer()

    def hardware_power_down(self):
        print("[HARDWARE] Power-down gedetecteerd op display peripheral. Systeem stopt...")
        if self.master_root:
            self.master_root.destroy()
        else:
            self.window.destroy()
        sys.exit(0)

    def receive_command(self, instruction, value1=None, value2=None, value3=None):
        self.command_cache.append(
            {
                "instruction": instruction,
                "value1": value1,
                "value2": value2,
                "value3": value3,
            }
        )

    def write_char(self, char):
        if isinstance(char, int):
            char_code = char
            char_str = chr(char)
        else:
            char_str = str(char)
            char_code = ord(char_str) if len(char_str) == 1 else 0

        if char_code == 13 or char_str == "\r":
            self.cursor_x = 0
            self.cursor_y += 1
            if self.cursor_y >= self.rows:
                self.scroll_screen()
            self._dirty = True
            return

        if char_code == 10 or char_str == "\n":
            self.cursor_y += 1
            if self.cursor_y >= self.rows:
                self.scroll_screen()
            self._dirty = True
            return

        if self.cursor_y >= self.rows:
            self.scroll_screen()

        self.screen_buffer[self.cursor_y][self.cursor_x] = char_str
        self.cursor_x += 1

        if self.cursor_x >= self.cols:
            self.cursor_x = 0
            self.cursor_y += 1

        if self.cursor_y >= self.rows:
            self.scroll_screen()

        self._dirty = True

    def scroll_screen(self):
        self.screen_buffer.pop(0)
        self.screen_buffer.append([" " for _ in range(self.cols)])
        self.cursor_y = self.rows - 1
        self._dirty = True

    def clear_screen(self):
        self.screen_buffer = [[" " for _ in range(self.cols)] for _ in range(self.rows)]
        self.cursor_x = 0
        self.cursor_y = 0
        self._dirty = True

    def move_cursor(self, x, y):
        try:
            nx = int(x) if x is not None else 0
            ny = int(y) if y is not None else 0
            self.cursor_x = max(0, min(nx, self.cols - 1))
            self.cursor_y = max(0, min(ny, self.rows - 1))
            self._dirty = True
        except ValueError:
            pass

    def render_buffer(self):
        full_text = "\n".join("".join(row) for row in self.screen_buffer)
        if full_text == self._last_rendered_text:
            self._dirty = False
            return
        try:
            self.text_area.config(state=tk.NORMAL)
            self.text_area.delete("1.0", tk.END)
            self.text_area.insert(tk.END, full_text)
            self.text_area.config(state=tk.DISABLED)
            self._last_rendered_text = full_text
            self._dirty = False
        except tk.TclError:
            pass

    def tick(self):
        had_cmds = bool(self.command_cache)
        while self.command_cache:
            cmd = self.command_cache.popleft()
            inst = cmd["instruction"]
            if inst == "print":
                self.write_char(cmd["value1"])
            elif inst == "clear":
                self.clear_screen()
            elif inst == "move_cursor":
                self.move_cursor(cmd["value2"], cmd["value3"])

        if had_cmds or self._dirty:
            self.render_buffer()
```

## `tools/bundel_script.py`
```py
from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

SKIP_DIRS = {
    "__pycache__",
    ".git",
    "build",
    "docs",
    "archive",
    "WASTE",
    "OLD-FILES",
    ".pytest_cache",
    ".mypy_cache",
}
SKIP_FILES = set[str]()
DEFAULT_EXTS = {".py", ".lark", ".zsp", ".zs", ".txt", ".md"}
MAX_BYTES_PER_FILE = 120_000


def iter_files(root: Path, include_exts: set[str], excludes: set[str]) -> list[Path]:
    files: list[Path] = []
    for path in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        rel_str = path.relative_to(root).as_posix()
        if path.name in SKIP_FILES or rel_str in excludes:
            continue
        if path.is_file() and path.suffix in include_exts:
            files.append(path)
    return files


def git_diff(root: Path) -> str:
    try:
        top_res = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        if top_res.returncode != 0 or not top_res.stdout.strip():
            return ""
        repo_root = Path(top_res.stdout.strip()).resolve()
        try:
            rel_root = root.relative_to(repo_root).as_posix()
        except ValueError:
            rel_root = "."
        pathspec = [] if rel_root in ("", ".") else ["--", rel_root]

        status_res = subprocess.run(
            ["git", "status", "--short", *pathspec],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=False,
        )
        stat_res = subprocess.run(
            ["git", "diff", "HEAD", "--stat", *pathspec],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=False,
        )
        diff_res = subprocess.run(
            ["git", "diff", "HEAD", "--unified=2", *pathspec],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=False,
        )

        parts: list[str] = []
        if status_res.stdout.strip():
            parts.append(f"### git status --short\n```text\n{status_res.stdout.strip()}\n```")
        if stat_res.stdout.strip():
            parts.append(f"### git diff HEAD --stat\n```text\n{stat_res.stdout.strip()}\n```")
        if diff_res.stdout.strip():
            parts.append(f"### git diff HEAD\n```diff\n{diff_res.stdout[:20_000]}\n```")
        return "\n\n".join(parts)
    except OSError:
        return ""


def _fence_lang(path: Path) -> str:
    ext = path.suffix.lstrip(".").lower()
    mapping = {
        "lark": "ebnf",
        "md": "markdown",
        "zsp": "text",
        "zs": "text",
        "txt": "text",
    }
    return mapping.get(ext, ext or "text")


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Bundel SternZ32 virtuele hardware-bestanden tot een Markdown contextbundel"
    )
    ap.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "SternZ32A",
        help="Map van SternZ32 (standaard: ../SternZ32A)",
    )
    ap.add_argument(
        "-o",
        "--out",
        type=Path,
        default=Path("build/sternz32_bundle.md"),
        help="Uitvoerbestand (standaard: build/sternz32_bundle.md)",
    )
    ap.add_argument(
        "--ext",
        action="append",
        default=[],
        help="Extra extensie om mee te nemen (bijv. --ext .json)",
    )
    ap.add_argument(
        "--no-md",
        action="store_true",
        help="Sluit Markdown-bestanden uit",
    )
    ap.add_argument(
        "--exclude",
        action="append",
        default=[],
        help="Relatief pad om uit te sluiten (meerdere keren te gebruiken)",
    )
    ap.add_argument(
        "--max-bytes",
        type=int,
        default=MAX_BYTES_PER_FILE,
        help="Max bytes per bestand vóór afkappen (standaard: 120000)",
    )
    ap.add_argument(
        "--with-diff",
        action="store_true",
        help="Voeg recente git status/diff binnen --root toe",
    )
    args = ap.parse_args()

    root = args.root.resolve()
    if not root.exists():
        raise SystemExit(f"Doelmap bestaat niet: {root}")

    include_exts = set(DEFAULT_EXTS)
    if args.no_md:
        include_exts.discard(".md")
    for ext in args.ext:
        include_exts.add(ext if ext.startswith(".") else f".{ext}")

    excludes = {p.replace("\\", "/").lstrip("./") for p in args.exclude}
    files = iter_files(root, include_exts, excludes)

    chunks: list[str] = [
        "# SternZ32 Context Bundle",
        "",
        f"Root: `{root}`",
        "",
        "## Bestanden",
        *(f"- `{p.relative_to(root).as_posix()}`" for p in files),
        "",
    ]

    if args.with_diff:
        diff_md = git_diff(root)
        if diff_md:
            chunks.extend(["## Recente wijzigingen", diff_md, ""])

    for path in files:
        rel = path.relative_to(root).as_posix()
        raw = path.read_text(encoding="utf-8", errors="replace")
        truncated = False
        encoded = raw.encode("utf-8")
        if len(encoded) > args.max_bytes:
            raw = encoded[: args.max_bytes].decode("utf-8", errors="ignore")
            truncated = True
        lang = _fence_lang(path)
        chunks.append(f"## `{rel}`")
        if truncated:
            chunks.append("_(ingekort wegens grootte)_")
        chunks.append(f"```{lang}\n{raw.rstrip()}\n```\n")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(chunks), encoding="utf-8")
    print(f"Bundel geschreven naar {args.out} ({len(files)} bestanden)")


if __name__ == "__main__":
    main()
```

## `ucore.py`
```py
# Multicore/devices/ucore.py
"""
===============================================================================
                       MICROPROGRAMMERING GIDS VOOR DE UCORE
===============================================================================

De Ucore is een minimalistische, asynchrone execution unit binnen de STERN-matrix.
In plaats van een grote traditionele registerset, programmeer je de Ucore direct
op microcode-niveau (`self.ucode`) met behulp van drie interne registers, een 
status-vlag en dedicated hardware-registers voor signed arithmetic (teken-bewustzijn).

1. DE INTERNE ARCHITECTUUR (REGISTERS)
--------------------------------------
* `V` (Value)   : De primaire invoer/uitvoer voor data en buren-communicatie.
* `W` (Work)    : De secundaire invoer voor ALU-operaties (rekenwerk).
* `T` (Transfer): De accumulator waar tussenstanden en loops in worden opgebouwd.
* `Status`      : Een boolean vlag (True/False) die het resultaat van tests bevat.
* `sign_v / sign_w` : Interne hardware-latches die het oorspronkelijke teken (+/-)
                      van de invoerdata onthouden voor signed operaties.

2. INSTRUCTIE-SYNTAX & SYSTEMATIEK
----------------------------------
Micro-instructies worden opeenvolgend uitgevoerd via de interne micro-PC (`upc`).
Instructies kunnen een platte string zijn, of een tuple `(instructie, operand)`
wanneer er een sprong-offset (micro-branch) nodig is.

Datatransport gebruikt de strikte systematiek: `mv_[bron][doel]`
* `mv_tv` : Kopieer data van Transfer (T) naar Value (V).
* `mv_vt` : Kopieer data van Value    (V) naar Transfer (T).
* `mv_wt` : Kopieer data van Work     (W) naar Transfer (T).
* `mv_vw` : Kopieer data van Value    (V) naar Work     (W).
* `mv_tw` : Kopieer data van Transfer (T) naar Work     (W).

3. MICROCODE INSTRUCTIESET
--------------------------
De decoder ondersteunt de volgende low-level operaties:

AANSTURING & SYNCHRONISATIE:
* `valid_v`   : Blokkeer de core (stall) tot Arg1/A geldig is. Slaat het teken op.
* `valid_w`   : Blokkeer de core (stall) tot Arg2/B geldig is. Slaat het teken op.
* `setResult` : Activeert de output-fase: zet coreStatus op 'VALID'.

ALU / REKENWERK (DIRECT EN INDIRECT):
* `add` / `sub` / `mul` / `div` : Voer operatie uit op V en W, sla op in V.
* `clr_t`     : Reset de accumulator (`T = 0`).
* `dec_v`     : Verlaag de teller direct met één (`V = V - 1`).
* `add_tw`    : Accumuleer: tel de waarde van Work op bij Transfer (`T = T + W`).

SIGNED OPERATIONS (TEKEN-LOGICA):
* `abs_v`     : Maak de waarde in V absoluut (`V = abs(V)`).
* `abs_w`     : Maak de waarde in W absoluut (`W = abs(W)`).
* `sign_vxor` : Pas het correcte eindteken toe op basis van vermenigvuldigings-
                wetten: als `sign_v != sign_w`, wordt V negatief (`V = -abs(V)`).

TESTS (BEÏNVLOEDEN DE self.status VLAG):
* `tstz`      : Controleer of V nul is (`V == 0`).
* `tstn`      : Controleer of V negatief is (`V < 0`).
* `cmplt`     : Controleer of V kleiner is dan W (`V < W`).
* `cmpe` / `cmpne` / `cmpgt` : Traditionele vergelijkingen tussen V en W.

MICRO-BRANCHING (SPRONG-LOGICA):
* `bra_always`: Spring direct met de opgegeven relatieve operand-offset.
* `bra_true`  : Spring alleen als `self.status` WAAR (True) is.
* `bra_false` : Spring alleen als `self.status` ONWAAR (False) is.

===============================================================================
"""

from opcodes import MICROCODE_ROM

class Ucore:
    def __init__(self):
        self.value    = 0       
        self.work     = 0
        self.transfer = 0
        self.status   = True
        self.matrix   = None

        self.instruction = None
        self.upc    = 0                 # Program counter

        self.coreStatus = 'IDLE'        # IDLE, WORKING, VALID

        self.arg1 = None                # Ucore ID
        self.arg2 = None                # Ucore ID

        self.sign_v = False  # Onthoudt of de originele V negatief was
        self.sign_w = False  # Onthoudt of de originele W negatief was

        # Verwijs simpelweg naar de centrale ROM in plaats van een eigen dict bouwen!
        self.ucode = MICROCODE_ROM


    def initCoreMatrix(self, matrix):
        self.matrix = matrix
        self.coreStatus = 'IDLE'

    def dispatch(self, instruction, arg1=None, arg2=None):
        """Wordt aangeroepen door de hoofd-CPU om deze core aan het werk te zetten."""
        self.instruction = instruction
        self.arg1 = arg1
        self.arg2 = arg2
        self.upc = 0
        self.coreStatus = 'WORKING'

    def tick(self):

        if self.coreStatus != 'WORKING':               # check if the core is active
            return
        
        # Haal de huidige instructie op
        ucode        = self.ucode[self.instruction]    
        current_uinst = ucode[self.upc]                 

        # Splits op in opcode en operand
        if isinstance(current_uinst, tuple):
            uinstruction, uoperand = current_uinst
        else:
            uinstruction, uoperand = current_uinst, None

        

        # --- CPU <-> CORE DIRECT I/O ---
        if uinstruction == 'mv_tv':
            self.value = self.transfer
            self.upc += 1

        elif uinstruction == 'mv_vt':
            self.transfer = self.value
            self.upc += 1

        elif uinstruction == 'mv_wt':
            self.transfer = self.work
            self.upc += 1

        elif uinstruction == 'mv_tw':
            self.work = self.transfer
            self.upc += 1

        elif uinstruction == 'mv_wv':
            self.value = self.work      # Destination = Value, Source = Work
            self.upc += 1

        elif uinstruction == 'status':
            self.transfer = self.status
            self.upc += 1

        # --- BUS DATA-DESK (Wachten op andere cores) ---
        elif uinstruction == 'valid_v':            
            # arg1 is het ID van de bron-core. Check of die al VALID is
            if self.matrix[self.arg1].coreStatus == 'VALID':
                # self.value = self.matrix[self.arg1].value
                # self.matrix[self.arg1].coreStatus = 'IDLE'
                # self.upc += 1  # Alleen door naar de volgende stap als de data er is!
                raw_val = self.matrix[self.arg1].value
                self.sign_v = (raw_val < 0)  # HIER registreren we het teken!
                self.value = raw_val
                # self.matrix[self.arg1].coreStatus = 'IDLE'
                self.upc += 1

        elif uinstruction == 'valid_w':
            # arg2 is het ID van de bron-core. Check of die al VALID is
            if self.matrix[self.arg2].coreStatus == 'VALID':
                # self.work = self.matrix[self.arg2].value
                # self.upc += 1  # Alleen door naar de volgende stap als de data er is!
                raw_val = self.matrix[self.arg2].value
                self.sign_w = (raw_val < 0)  # HIER registreren we het teken!
                self.work = raw_val
                self.upc += 1

        # --- ALU REKENWERK ---
        elif uinstruction == 'add':
            self.value = self.value + self.work           # Sla direct op in value voor de buren
            self.upc += 1

        elif uinstruction == 'sub':
            self.value = self.value - self.work
            self.upc += 1

        elif uinstruction == 'mul':
            self.value = self.value * self.work
            self.upc += 1

        elif uinstruction == 'div':                       # devide by zero, results in 0, not an error
            self.value = self.value // self.work if self.work != 0 else 0
            self.upc += 1

        # --- ALU STATUS & VERGELIJKINGEN (Schrijft direct naar status/boolean) ---
        elif uinstruction == 'tstz':
            self.status = (self.value == 0)     # V en W blijven 100% intact!
            self.upc += 1

        elif uinstruction == 'tstn':
            self.status = (self.value < 0)
            self.upc += 1

        elif uinstruction == 'cmpe':
            self.status = (self.value == self.work)
            self.upc += 1

        elif uinstruction == 'cmpne':
            self.status = (self.value != self.work)
            self.upc += 1

        elif uinstruction == 'cmpgt':
            self.status = (self.value > self.work)
            self.upc += 1

        elif uinstruction == 'cmplt':
            self.status = (self.value < self.work)
            self.upc += 1

        # logische functies
        elif uinstruction == 'xor_vw':
            self.value = self.value ^ self.work
            self.upc += 1

        elif uinstruction == 'and_vw':
            self.value = self.value & self.work
            self.upc += 1


            

        elif uinstruction == 'shftl_vw':        # shift left V, W times
            self.value = self.value << self.work
            self.upc += 1

        elif uinstruction == 'shftr_vw':        # shift right V, W times
                    self.value = self.value >> self.work
                    self.upc += 1

        elif uinstruction == 'rol32_vw':
            shift = self.work & 0x1F          # Beperk shift strikt tot 0 t/m 31 (modulo 32)
            val   = self.value & 0xFFFFFFFF   # maak Val 32 bits (high numbers loose precision)
            self.value = ((val << shift) | (val >> (32 - shift))) & 0xFFFFFFFF
            self.upc += 1

        # --- MICRO BRANCHING LOGICA ---
        elif uinstruction == 'bra_always':
            self.upc += uoperand  # Overschrijf de upc direct met het doeladres
            return                # Zorg dat de upc += 1 aan het einde wordt overgeslagen!

        elif uinstruction == 'bra_false':
            if not self.status:  # Als de test False heeft opgeleverd
                self.upc += uoperand
                return
            else:
                self.upc += 1    # Conditie niet waar? Loop gewoon door naar de volgende stap

        elif uinstruction == 'bra_true':
            if self.status:  # Spring als de test WAAR was (bijv. V == 0)
                self.upc += uoperand
                return
            else:
                self.upc += 1
        
        # --- NIEUWE DIRECTE REGISTER MANIPULATIE ---
        elif uinstruction == 'clr_t':
            self.transfer = 0
            self.upc += 1

        elif uinstruction == 'dec_v':
            self.value -= 1
            self.upc += 1

        elif uinstruction == 'inc_v':
            self.value += 1
            self.upc +=1

        elif uinstruction == 'add_tw':
            # De pure accumulator actie: tel W op bij T
            self.transfer = self.transfer + self.work
            self.upc += 1

        elif uinstruction == 'abs_v':
            self.value = abs(self.value)
            self.upc += 1

        elif uinstruction == 'abs_w':
            self.work = abs(self.work)
            self.upc += 1

        elif uinstruction == 'sign_vxor':
            # Conditional Negate: als de originele tekens ongelijk waren, xor ze
            if self.sign_v != self.sign_w:
                self.value = -abs(self.value)
            self.upc += 1

        

        # --- AFRONDING EN PUBLICATIE ---
        elif uinstruction == 'setResult':
            self.coreStatus = 'VALID'
            self.upc = 0
```
