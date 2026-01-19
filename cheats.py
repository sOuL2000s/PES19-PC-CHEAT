# cheats.py

import time
import threading
from typing import List, Dict, Callable, Optional
from memory import PM

# =========================================================================
# ⚠️ USER CONFIGURATION SECTION ⚠️
# Insert your resolved pointer chains here.
# =========================================================================

# --- POINTER CHAINS ---
# Replace these placeholder chains with the actual chains found for your game version.
# Example format: [Base_Offset_from_pes2019.exe, Offset1, Offset2, ...]

# Placeholder chains (MUST be replaced by the user):
TRANSFER_BUDGET_POINTER_CHAIN: List[int] = [0xDEADBEEF, 0x10, 0x24] 
SALARY_BUDGET_POINTER_CHAIN: List[int] = [0xCAFEBABE, 0x8]         
DIFFICULTY_POINTER_CHAIN: List[int] = [0xBADF00D, 0x1C]             

# --- CHEAT VALUES & TYPES ---
# The target value for the budgets (set high).
MAX_BUDGET_VALUE_FLOAT = 999999999.0 
MAX_BUDGET_VALUE_LONG = 999999999999 

# Beginner Difficulty Value (usually 0 in PES/FIFA)
BEGINNER_DIFFICULTY_VALUE = 0 

# Determine the data type for the budgets (typically 'float' or 'longlong' for large currency)
BUDGET_DATA_TYPE = 'float'
# Determine the data type for difficulty (typically 'byte' or 'int')
DIFFICULTY_DATA_TYPE = 'byte'

# =========================================================================
# END OF USER CONFIGURATION
# =========================================================================

class Trainer:
    def __init__(self, status_callback: Callable[[str, str], None]):
        self.status_callback = status_callback
        self.running = threading.Event()
        self.cheat_states: Dict[str, bool] = {
            "transfer": False,
            "salary": False,
            "difficulty": False,
            "speed": False,
        }
        self.cheat_threads: Dict[str, threading.Thread] = {}
        self.current_speed_multiplier = 1.0

        # Resolved addresses (set to 0 initially)
        self.transfer_addr = 0
        self.salary_addr = 0
        self.difficulty_addr = 0

    def _resolve_addresses(self):
        """Resolves target memory addresses using the configured pointer chains."""
        self.transfer_addr = PM.resolve_pointer(TRANSFER_BUDGET_POINTER_CHAIN)
        self.salary_addr = PM.resolve_pointer(SALARY_BUDGET_POINTER_CHAIN)
        self.difficulty_addr = PM.resolve_pointer(DIFFICULTY_POINTER_CHAIN)

    def start_polling_loop(self):
        """Starts the main background loop to monitor game status."""
        if not self.running.is_set():
            self.running.set()
            self.main_loop_thread = threading.Thread(target=self._main_polling_loop, daemon=True)
            self.main_loop_thread.start()

    def _main_polling_loop(self):
        """Checks process status and manages continuous cheat activation."""
        while self.running.is_set():
            if PM.attach():
                self.status_callback("Attached to PES 2019", "green")
                
                # Resolve addresses only once upon successful attachment
                if self.transfer_addr == 0:
                    self._resolve_addresses()
                
                # Ensure continuous cheats are running if enabled
                if self.cheat_states["transfer"]:
                    self._start_cheat_thread("transfer", self._cheat_transfer_budget)
                if self.cheat_states["salary"]:
                    self._start_cheat_thread("salary", self._cheat_salary_budget)
                if self.cheat_states["difficulty"]:
                    self._start_cheat_thread("difficulty", self._cheat_force_difficulty)
                
                # Apply speedhack if enabled (must be reapplied sometimes)
                if self.cheat_states["speed"]:
                    PM.set_game_speed(self.current_speed_multiplier)

            else:
                self.status_callback("Waiting for PES 2019...", "red")
                # Reset addresses if process died
                self.transfer_addr = self.salary_addr = self.difficulty_addr = 0
                
            time.sleep(1.0) # Poll status every second

    def _start_cheat_thread(self, name: str, target_func: Callable):
        """Starts a persistent cheat thread if it's not already running."""
        # Check if the thread object exists and is alive
        if name not in self.cheat_threads or not self.cheat_threads[name].is_alive():
            thread = threading.Thread(target=target_func, daemon=True, name=f"Cheat_{name}")
            self.cheat_threads[name] = thread
            thread.start()
        
    # --- Continuous Cheat Loops ---

    def _cheat_transfer_budget(self):
        """Locks the transfer budget value."""
        target_addr = self.transfer_addr
        target_value = MAX_BUDGET_VALUE_FLOAT if BUDGET_DATA_TYPE == 'float' else MAX_BUDGET_VALUE_LONG
        
        if not target_addr:
            # If pointer resolution failed, automatically disable the cheat
            print("Transfer Budget address unresolved. Disabling cheat.")
            self.set_cheat_state("transfer", False)
            return

        while self.running.is_set() and self.cheat_states["transfer"] and PM.is_attached:
            # Continuously write to prevent game logic from decreasing the value
            PM.write_memory(target_addr, target_value, data_type=BUDGET_DATA_TYPE)
            time.sleep(0.5)

    def _cheat_salary_budget(self):
        """Locks the salary/wage budget value."""
        target_addr = self.salary_addr
        target_value = MAX_BUDGET_VALUE_FLOAT if BUDGET_DATA_TYPE == 'float' else MAX_BUDGET_VALUE_LONG
        
        if not target_addr:
            print("Salary Budget address unresolved. Disabling cheat.")
            self.set_cheat_state("salary", False)
            return

        while self.running.is_set() and self.cheat_states["salary"] and PM.is_attached:
            PM.write_memory(target_addr, target_value, data_type=BUDGET_DATA_TYPE)
            time.sleep(0.5)

    def _cheat_force_difficulty(self):
        """Forces the difficulty to Beginner (0), crucial for simulation safety."""
        target_addr = self.difficulty_addr
        target_value = BEGINNER_DIFFICULTY_VALUE
        
        if not target_addr:
            print("Difficulty address unresolved. Disabling cheat.")
            self.set_cheat_state("difficulty", False)
            return

        while self.running.is_set() and self.cheat_states["difficulty"] and PM.is_attached:
            # Fast write frequency (100ms) to override game checks during calendar advancement/sim
            PM.write_memory(target_addr, target_value, data_type=DIFFICULTY_DATA_TYPE)
            time.sleep(0.1) 

    # --- Public Control Methods ---

    def set_cheat_state(self, cheat_name: str, enabled: bool, value: Optional[float] = None):
        """Toggles a cheat state and manages its thread lifecycle."""

        self.cheat_states[cheat_name] = enabled
        
        if cheat_name == "speed":
            if enabled and PM.is_attached:
                self.current_speed_multiplier = value if value is not None else 2.0
                PM.set_game_speed(self.current_speed_multiplier)
            elif not enabled and PM.is_attached:
                PM.set_game_speed(1.0)
                self.current_speed_multiplier = 1.0
        
        elif enabled and PM.is_attached:
            # Start persistent thread only if the game is attached
            self._resolve_addresses()
            if cheat_name == "transfer":
                self._start_cheat_thread("transfer", self._cheat_transfer_budget)
            elif cheat_name == "salary":
                self._start_cheat_thread("salary", self._cheat_salary_budget)
            elif cheat_name == "difficulty":
                self._start_cheat_thread("difficulty", self._cheat_force_difficulty)

    def set_speed_multiplier(self, multiplier: float):
        """Updates the stored speed multiplier and applies it if speedhack is active."""
        self.current_speed_multiplier = multiplier
        if self.cheat_states["speed"] and PM.is_attached:
            PM.set_game_speed(multiplier)

    def shutdown(self):
        """Stops all threads and resets the speedhack."""
        self.running.clear()
        
        # Reset speed on exit
        if PM.is_attached:
            PM.set_game_speed(1.0)
            
        # Passive stop: set cheat flags to False so running loops exit gracefully
        for key in self.cheat_states.keys():
            self.cheat_states[key] = False 
        
        print("Trainer exiting. All threads terminating.")
