"""
main.py
-------
Application entry-point.

Run with:
    python main.py

Or directly on Windows (if .py is associated with the Python launcher):
    python main.py
"""

import sys
import tkinter as tk
from tkinter import messagebox


def main() -> None:
    """Initialise and launch the SecurePass GUI application."""
    try:
        # Deferred import so import errors surface as dialog messages
        from ui.app import PasswordGeneratorApp
    except ImportError as exc:
        # Fallback: show a plain tkinter error if the UI cannot load
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Import Error",
            f"Failed to load application modules:\n\n{exc}\n\n"
            "Please run:  pip install -r requirements.txt",
        )
        root.destroy()
        sys.exit(1)

    try:
        app = PasswordGeneratorApp()
        app.mainloop()
    except Exception as exc:  # noqa: BLE001
        # Catch any unhandled runtime exception and surface it to the user
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Runtime Error",
            f"An unexpected error occurred:\n\n{exc}",
        )
        root.destroy()
        sys.exit(1)


if __name__ == "__main__":
    main()
