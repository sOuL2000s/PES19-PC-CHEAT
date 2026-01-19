# memory.py

import pymem
import pymem.process
from threading import Lock
from typing import Optional, List, Union

PROCESS_NAME = "pes2019.exe"
GAME_MODULE_NAME = "pes2019.exe"

class ProcessManager:
    """
    Handles process attachment, base address retrieval, and safe memory R/W operations.
    Uses a mutex lock to ensure thread-safe memory access.
    """
    def __init__(self):
        self.pm: Optional[pymem.Pymem] = None
        self.game_base: int = 0
        self.lock = Lock()
        self.is_attached = False

    def attach(self) -> bool:
        """Attempts to attach to the PES 2019 process."""
        try:
            # If already attached, check if the process is still alive
            if self.is_attached and self.pm:
                self.pm.read_int(self.pm.base_address)
                return True
        except:
            self.is_attached = False
            self.pm = None
            self.game_base = 0

        # Attempt fresh attachment
        try:
            self.pm = pymem.Pymem(PROCESS_NAME)
            module = pymem.process.module_from_name(self.pm.process_handle, GAME_MODULE_NAME)
            self.game_base = module.lpBaseOfDll
            self.is_attached = True
            return True
        except pymem.exception.ProcessNotFound:
            self.is_attached = False
            return False
        except Exception:
            # Catch other potential errors during attachment (e.g., permissions)
            self.is_attached = False
            return False

    def resolve_pointer(self, pointer_chain: List[int]) -> Optional[int]:
        """
        Resolves a multi-level pointer chain relative to the module base.
        Pointer chain format: [Base_Offset_from_module, Offset1, Offset2, ...]
        Returns the final memory address, or None if resolution fails.
        """
        if not self.is_attached or not pointer_chain:
            return None

        address = self.game_base + pointer_chain[0]

        try:
            for offset in pointer_chain[1:]:
                # Read 64-bit pointer (8 bytes)
                address = self.pm.read_longlong(address) + offset
            return address
        except Exception:
            return None

    def write_memory(self, address: int, value: Union[int, float], data_type: str) -> bool:
        """Safely writes various data types to a specific address."""
        if not self.is_attached:
            return False

        with self.lock:
            try:
                if data_type == 'int':
                    self.pm.write_int(address, int(value))
                elif data_type == 'float':
                    self.pm.write_float(address, float(value))
                elif data_type == 'byte':
                    self.pm.write_bytes(address, bytes([int(value)]), 1)
                elif data_type == 'longlong':
                    # Used for very large integer budgets
                    self.pm.write_longlong(address, int(value))
                return True
            except Exception:
                # Catch exceptions caused by memory protection/unmapping
                return False

    def set_game_speed(self, multiplier: float) -> bool:
        """Sets the process speed multiplier using pymem's built-in functionality."""
        if not self.is_attached or not self.pm:
            return False
        try:
            self.pm.set_speed(multiplier)
            return True
        except Exception:
            return False

# Global instance for cheat logic to use
PM = ProcessManager()