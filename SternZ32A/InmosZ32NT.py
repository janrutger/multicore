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

