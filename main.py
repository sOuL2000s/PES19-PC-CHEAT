# main.py

import sys
from cheats import Trainer
from gui import TrainerGUI

def main():
    """Application entry point."""
    print("PES 2019 Master League Trainer starting...")

    # Initialize callback placeholder
    gui_manager = None
    
    def status_update_callback(message: str, color: str):
        """Thread-safe update of the GUI status label."""
        if gui_manager:
            # Use after() to run the GUI update in the main Tkinter thread
            gui_manager.after(0, gui_manager.update_status, message, color)

    trainer = Trainer(status_update_callback)

    try:
        gui_manager = TrainerGUI(trainer)
        gui_manager.mainloop()
    except Exception as e:
        print(f"A fatal error occurred: {e}")
    finally:
        # Ensure cleanup runs even if GUI loop crashes
        trainer.shutdown()
        
if __name__ == "__main__":
    main()