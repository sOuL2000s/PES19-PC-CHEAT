# gui.py

import tkinter as tk
from tkinter import ttk
import ctypes
import threading
from typing import Dict
import time
from cheats import Trainer

# --- Windows API Hotkey Setup (ctypes) ---
user32 = ctypes.windll.user32
HOTKEY_ID_BASE = 100 # Starting ID for hotkey messages

# Modifiers (MOD_NONE for F-keys without Ctrl/Alt/Shift)
MOD_NONE = 0x0
# Virtual Key Codes
VK_F1, VK_F2, VK_F3, VK_F4 = 0x70, 0x71, 0x72, 0x73

HOTKEY_MAPPINGS: Dict[int, str] = {
    HOTKEY_ID_BASE + 0: "transfer",
    HOTKEY_ID_BASE + 1: "salary",
    HOTKEY_ID_BASE + 2: "difficulty",
    HOTKEY_ID_BASE + 3: "speed",
}
HOTKEY_VK_CODES = [VK_F1, VK_F2, VK_F3, VK_F4]

class TrainerGUI(tk.Tk):
    def __init__(self, trainer: Trainer):
        super().__init__()
        self.trainer = trainer
        self.title("PES 2019 Master League Trainer")
        self.geometry("450x300")
        self.resizable(False, False)
        
        # Ensure cleanup function runs when window is closed
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

        # State Variables
        self.var_transfer = tk.BooleanVar()
        self.var_salary = tk.BooleanVar()
        self.var_difficulty = tk.BooleanVar()
        self.var_speed = tk.BooleanVar()
        self.var_speed_multiplier = tk.DoubleVar(value=2.0)

        self.status_label = None
        self.speed_label = None
        
        self._setup_ui()
        self.trainer.start_polling_loop()
        self._start_hotkey_listener()

    # --- UI Setup ---

    def _setup_ui(self):
        main_frame = ttk.Frame(self, padding="15")
        main_frame.pack(fill="both", expand=True)

        # 1. Status Bar
        self.status_label = ttk.Label(main_frame, text="Initializing...", foreground="blue", font=('Arial', 10, 'bold'))
        self.status_label.pack(fill='x', pady=(0, 10))

        # 2. Cheats Frame
        cheats_frame = ttk.LabelFrame(main_frame, text="Master League Cheats", padding="10")
        cheats_frame.pack(fill='x', pady=5)

        ttk.Checkbutton(cheats_frame, text="[F1] Infinite Transfer Budget", 
                        variable=self.var_transfer, command=lambda: self.toggle_cheat("transfer")).grid(row=0, column=0, sticky='w', pady=2)
        
        ttk.Checkbutton(cheats_frame, text="[F2] Infinite Salary Budget", 
                        variable=self.var_salary, command=lambda: self.toggle_cheat("salary")).grid(row=1, column=0, sticky='w', pady=2)

        ttk.Checkbutton(cheats_frame, text="[F3] Force Beginner Difficulty (Simulations)", 
                        variable=self.var_difficulty, command=lambda: self.toggle_cheat("difficulty")).grid(row=2, column=0, sticky='w', pady=2)

        # 3. Speedhack Frame
        speed_frame = ttk.LabelFrame(main_frame, text="Game Speed Multiplier", padding="10")
        speed_frame.pack(fill='x', pady=5)
        
        ttk.Checkbutton(speed_frame, text="[F4] Enable Speedhack", 
                        variable=self.var_speed, command=lambda: self.toggle_cheat("speed")).grid(row=0, column=0, sticky='w', padx=5, pady=5, columnspan=2)
        
        self.speed_label = ttk.Label(speed_frame, text="Speed (2.0x):")
        self.speed_label.grid(row=1, column=0, sticky='w', padx=5)

        def update_speed_label(val):
            speed = float(val)
            self.speed_label.config(text=f"Speed ({speed:.1f}x):")
            self.trainer.set_speed_multiplier(speed)

        ttk.Scale(speed_frame, from_=1.0, to=10.0, orient='horizontal', 
                  variable=self.var_speed_multiplier, command=update_speed_label).grid(row=1, column=1, sticky='ew', padx=5)
        
        speed_frame.grid_columnconfigure(1, weight=1)

    # --- Communication and Control ---

    def update_status(self, message: str, color: str):
        """Thread-safe callback to update the GUI status."""
        self.status_label.config(text=message, foreground=color)
            
        # If the game process dies, reset all checkboxes to visually sync
        if color == "red":
            for var in [self.var_transfer, self.var_salary, self.var_difficulty, self.var_speed]:
                if var.get():
                    var.set(False)
                    
    def toggle_cheat(self, cheat_name: str):
        """Called when a checkbox (or hotkey) is toggled."""
        if cheat_name == "transfer":
            state = self.var_transfer.get()
        elif cheat_name == "salary":
            state = self.var_salary.get()
        elif cheat_name == "difficulty":
            state = self.var_difficulty.get()
        elif cheat_name == "speed":
            state = self.var_speed.get()
            multiplier = self.var_speed_multiplier.get() if state else 1.0
            self.trainer.set_cheat_state("speed", state, value=multiplier)
            return

        self.trainer.set_cheat_state(cheat_name, state)
            
    # --- Hotkey Handling (Windows API) ---
    
    def _register_hotkeys(self):
        """Registers global hotkeys."""
        # Get the HWND for the main window handle
        hwnd = self.winfo_id() 
        
        try:
            for i, vk_code in enumerate(HOTKEY_VK_CODES):
                user32.RegisterHotKey(hwnd, HOTKEY_ID_BASE + i, MOD_NONE, vk_code)
        except Exception as e:
            print(f"Warning: Hotkey registration failed. {e}")
            
    def _unregister_hotkeys(self):
        """Cleans up registered hotkeys."""
        hwnd = self.winfo_id()
        for hk_id in HOTKEY_MAPPINGS.keys():
            user32.UnregisterHotKey(hwnd, hk_id)
            
    def _hotkey_listener(self):
        """Dedicated thread to run the Windows message loop for hotkeys."""
        # Define necessary ctypes structures
        class MSG(ctypes.Structure):
            _fields_ = [
                ("hwnd", ctypes.wintypes.HWND), ("message", ctypes.wintypes.UINT),
                ("wParam", ctypes.wintypes.WPARAM), ("lParam", ctypes.wintypes.LPARAM),
                ("time", ctypes.wintypes.DWORD), ("pt", ctypes.wintypes.POINT),
                ("lPrivate", ctypes.wintypes.DWORD)
            ]

        self._register_hotkeys()
        msg = MSG()
        WM_HOTKEY = 0x0312

        while self.winfo_exists():
            # GetMessageA blocks until a message is received
            if user32.GetMessageA(ctypes.byref(msg), 0, 0, 0) != 0:
                if msg.message == WM_HOTKEY:
                    hotkey_id = msg.wParam
                    if hotkey_id in HOTKEY_MAPPINGS:
                        # Schedule the GUI update in the main Tkinter thread
                        self.after(0, lambda: self._handle_hotkey_event(hotkey_id))
                user32.TranslateMessage(ctypes.byref(msg))
                user32.DispatchMessageA(ctypes.byref(msg))
            else:
                break

    def _handle_hotkey_event(self, hotkey_id: int):
        """Handles the hotkey toggle event on the main GUI thread."""
        cheat_name = HOTKEY_MAPPINGS.get(hotkey_id)
        if not cheat_name:
            return

        # Toggle the corresponding Tkinter variable
        var = getattr(self, f"var_{cheat_name}")
        var.set(not var.get())
        
        # Trigger the main toggle logic
        self.toggle_cheat(cheat_name)

    def _start_hotkey_listener(self):
        """Starts the background hotkey thread."""
        self.hotkey_thread = threading.Thread(target=self._hotkey_listener, daemon=True)
        self.hotkey_thread.start()

    # --- Shutdown ---
    
    def on_closing(self):
        """Handles graceful shutdown when the window is closed."""
        self.trainer.shutdown()
        self._unregister_hotkeys()
        self.destroy()