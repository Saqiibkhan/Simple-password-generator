"""
ui/app.py
---------
Main application window — assembles all UI panels and wires them
to the password-generation core.

Layout (top → bottom):
    ┌──────────────────────────────────────┐
    │            Title / Header            │
    ├──────────────────────────────────────┤
    │          Password Display            │
    │          Strength Meter              │
    ├──────────────────────────────────────┤
    │        Options / Controls            │
    │  Length slider  |  Checkboxes        │
    ├──────────────────────────────────────┤
    │      Generate   |   Copy buttons     │
    ├──────────────────────────────────────┤
    │         History (last 5)             │
    └──────────────────────────────────────┘
"""

import tkinter as tk
from tkinter import ttk, messagebox
import pyperclip
from datetime import datetime
from collections import deque
from typing import Optional

from core.generator import PasswordOptions, PasswordResult, generate_password
from ui.theme import (
    BG_ROOT, BG_CARD, BG_INPUT, BG_HOVER,
    ACCENT_CYAN, ACCENT_PURPLE, ACCENT_GREEN, ACCENT_RED, ACCENT_AMBER,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_ACCENT,
    BORDER_DEFAULT, STRENGTH_COLORS,
    FONT_TITLE, FONT_HEADING, FONT_BODY, FONT_SMALL, FONT_PASSWORD, FONT_ENTROPY,
    PAD_OUTER, PAD_INNER, PAD_SM,
    WINDOW_WIDTH, WINDOW_HEIGHT, METER_HEIGHT,
)
from ui.widgets import AnimatedButton, StrengthMeter, Tooltip


# Maximum number of passwords kept in history
_HISTORY_LIMIT = 5


class PasswordGeneratorApp(tk.Tk):
    """
    Root Tkinter window that hosts all UI components.

    Responsibilities:
        - Build and layout every widget.
        - React to user interactions (generate, copy, clear history).
        - Delegate password generation to :mod:`core.generator`.
    """

    def __init__(self) -> None:
        super().__init__()

        # ----------------------------------------------------------------
        # Window meta-data
        # ----------------------------------------------------------------
        self.title("🔐 SecurePass — Password Generator")
        self.configure(bg=BG_ROOT)
        self.resizable(False, False)

        # Centre on screen
        self.geometry(
            f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}"
            f"+{(self.winfo_screenwidth()  - WINDOW_WIDTH)  // 2}"
            f"+{(self.winfo_screenheight() - WINDOW_HEIGHT) // 2}"
        )

        # ----------------------------------------------------------------
        # State variables (Tkinter-aware)
        # ----------------------------------------------------------------
        self._password_var    = tk.StringVar(value="")
        self._length_var      = tk.IntVar(value=16)
        self._use_upper_var   = tk.BooleanVar(value=True)
        self._use_lower_var   = tk.BooleanVar(value=True)
        self._use_digits_var  = tk.BooleanVar(value=True)
        self._use_special_var = tk.BooleanVar(value=True)
        self._excl_ambig_var  = tk.BooleanVar(value=False)
        self._result: Optional[PasswordResult] = None
        self._history: deque[str] = deque(maxlen=_HISTORY_LIMIT)

        # ----------------------------------------------------------------
        # Build UI
        # ----------------------------------------------------------------
        self._build_ui()

        # ----------------------------------------------------------------
        # Keyboard shortcuts
        # ----------------------------------------------------------------
        self.bind("<Return>",    lambda _e: self._on_generate())
        self.bind("<Control-c>", lambda _e: self._on_copy())
        self.bind("<Control-g>", lambda _e: self._on_generate())

        # Generate an initial password on startup
        self._on_generate()

    # ====================================================================
    # UI Construction
    # ====================================================================

    def _build_ui(self) -> None:
        """Assemble all panels in sequence."""
        outer = tk.Frame(self, bg=BG_ROOT, padx=PAD_OUTER, pady=PAD_OUTER)
        outer.pack(fill=tk.BOTH, expand=True)

        self._build_header(outer)
        self._build_display_card(outer)
        self._build_options_card(outer)
        self._build_actions(outer)
        self._build_history_card(outer)
        self._build_footer(outer)

    # ------------------------------------------------------------------
    # Header
    # ------------------------------------------------------------------

    def _build_header(self, parent: tk.Frame) -> None:
        header = tk.Frame(parent, bg=BG_ROOT)
        header.pack(fill=tk.X, pady=(0, PAD_INNER))

        # Icon + title on left
        left = tk.Frame(header, bg=BG_ROOT)
        left.pack(side=tk.LEFT)

        tk.Label(
            left, text="🔐", font=(None, 28),
            bg=BG_ROOT, fg=ACCENT_CYAN,
        ).pack(side=tk.LEFT, padx=(0, 8))

        title_frame = tk.Frame(left, bg=BG_ROOT)
        title_frame.pack(side=tk.LEFT)

        tk.Label(
            title_frame, text="SecurePass",
            font=FONT_TITLE, bg=BG_ROOT, fg=TEXT_PRIMARY,
        ).pack(anchor=tk.W)

        tk.Label(
            title_frame, text="Cryptographically Secure Password Generator",
            font=FONT_SMALL, bg=BG_ROOT, fg=TEXT_SECONDARY,
        ).pack(anchor=tk.W)

        # Version badge on right
        badge = tk.Label(
            header, text="v1.0",
            font=FONT_SMALL, bg="#1F4E8C", fg=ACCENT_CYAN,
            padx=8, pady=3, relief="flat",
        )
        badge.pack(side=tk.RIGHT, padx=(0, 4))

    # ------------------------------------------------------------------
    # Password display card
    # ------------------------------------------------------------------

    def _build_display_card(self, parent: tk.Frame) -> None:
        card = self._make_card(parent)
        card.pack(fill=tk.X, pady=(0, PAD_SM))

        # ── Password display row ──────────────────────────────────────
        row = tk.Frame(card, bg=BG_CARD)
        row.pack(fill=tk.X, padx=PAD_INNER, pady=(PAD_INNER, 6))

        entry_frame = tk.Frame(row, bg=BG_INPUT, pady=4, padx=8)
        entry_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self._password_entry = tk.Entry(
            entry_frame,
            textvariable=self._password_var,
            font=FONT_PASSWORD,
            bg=BG_INPUT, fg=ACCENT_CYAN,
            insertbackground=ACCENT_CYAN,
            relief="flat",
            state="readonly",
            readonlybackground=BG_INPUT,
            cursor="arrow",
            width=26,
        )
        self._password_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Eye / hide toggle
        self._show_pass = True
        self._toggle_btn = tk.Label(
            entry_frame, text="👁", font=(None, 13),
            bg=BG_INPUT, fg=TEXT_SECONDARY, cursor="hand2",
        )
        self._toggle_btn.pack(side=tk.RIGHT, padx=4)
        self._toggle_btn.bind("<Button-1>", self._toggle_visibility)
        Tooltip(self._toggle_btn, "Show / Hide password")

        # Refresh mini-button
        refresh_btn = tk.Label(
            row, text="↻", font=(None, 18, "bold"),
            bg=BG_CARD, fg=ACCENT_CYAN, cursor="hand2",
            padx=8,
        )
        refresh_btn.pack(side=tk.RIGHT)
        refresh_btn.bind("<Button-1>", lambda _e: self._on_generate())
        refresh_btn.bind("<Enter>",    lambda _e: refresh_btn.configure(fg=TEXT_PRIMARY))
        refresh_btn.bind("<Leave>",    lambda _e: refresh_btn.configure(fg=ACCENT_CYAN))
        Tooltip(refresh_btn, "Generate new password  (Enter / Ctrl+G)")

        # ── Strength row ──────────────────────────────────────────────
        strength_row = tk.Frame(card, bg=BG_CARD)
        strength_row.pack(fill=tk.X, padx=PAD_INNER, pady=(0, PAD_INNER))

        self._strength_label_var = tk.StringVar(value="—")
        self._entropy_var        = tk.StringVar(value="")

        left_info = tk.Frame(strength_row, bg=BG_CARD)
        left_info.pack(side=tk.LEFT)

        tk.Label(
            left_info, text="Strength:", font=FONT_SMALL,
            bg=BG_CARD, fg=TEXT_SECONDARY,
        ).pack(side=tk.LEFT)

        self._strength_label_widget = tk.Label(
            left_info, textvariable=self._strength_label_var,
            font=(FONT_SMALL[0], FONT_SMALL[1], "bold"),
            bg=BG_CARD, fg=ACCENT_GREEN,
        )
        self._strength_label_widget.pack(side=tk.LEFT, padx=(4, 0))

        self._entropy_label = tk.Label(
            strength_row, textvariable=self._entropy_var,
            font=FONT_ENTROPY, bg=BG_CARD, fg=TEXT_SECONDARY,
        )
        self._entropy_label.pack(side=tk.RIGHT)

        # Strength meter bar
        self._strength_meter = StrengthMeter(card, height=METER_HEIGHT)
        self._strength_meter.pack(
            fill=tk.X, padx=PAD_INNER, pady=(0, PAD_INNER),
        )

    # ------------------------------------------------------------------
    # Options card
    # ------------------------------------------------------------------

    def _build_options_card(self, parent: tk.Frame) -> None:
        card = self._make_card(parent)
        card.pack(fill=tk.X, pady=(0, PAD_SM))

        # Card title
        tk.Label(
            card, text="⚙  Configuration",
            font=FONT_HEADING, bg=BG_CARD, fg=TEXT_ACCENT,
        ).pack(anchor=tk.W, padx=PAD_INNER, pady=(PAD_INNER, 6))

        separator = tk.Frame(card, bg=BORDER_DEFAULT, height=1)
        separator.pack(fill=tk.X, padx=PAD_INNER)

        body = tk.Frame(card, bg=BG_CARD)
        body.pack(fill=tk.X, padx=PAD_INNER, pady=PAD_INNER)

        # ── Left column: Length slider ────────────────────────────────
        left_col = tk.Frame(body, bg=BG_CARD)
        left_col.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 16))

        self._build_length_section(left_col)

        # Vertical divider
        tk.Frame(body, bg=BORDER_DEFAULT, width=1).pack(side=tk.LEFT, fill=tk.Y)

        # ── Right column: Checkboxes ──────────────────────────────────
        right_col = tk.Frame(body, bg=BG_CARD)
        right_col.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(16, 0))

        self._build_checkbox_section(right_col)

    def _build_length_section(self, parent: tk.Frame) -> None:
        """Render the password-length slider with live value display."""
        tk.Label(
            parent, text="Password Length",
            font=FONT_HEADING, bg=BG_CARD, fg=TEXT_PRIMARY,
        ).pack(anchor=tk.W)

        # Value display
        val_frame = tk.Frame(parent, bg=BG_CARD)
        val_frame.pack(fill=tk.X, pady=(4, 0))

        self._length_display = tk.Label(
            val_frame,
            text=str(self._length_var.get()),
            font=(None, 28, "bold"),
            bg=BG_CARD, fg=ACCENT_CYAN,
            width=3, anchor="e",
        )
        self._length_display.pack(side=tk.LEFT)

        tk.Label(
            val_frame, text="chars",
            font=FONT_SMALL, bg=BG_CARD, fg=TEXT_SECONDARY,
        ).pack(side=tk.LEFT, padx=(4, 0), anchor="s", pady=(0, 6))

        # Slider
        self._length_slider = tk.Scale(
            parent,
            variable=self._length_var,
            from_=4, to=128,
            orient=tk.HORIZONTAL,
            showvalue=False,
            command=self._on_length_change,
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            troughcolor=BG_INPUT,
            activebackground=ACCENT_CYAN,
            highlightthickness=0,
            sliderrelief="flat",
            sliderlength=20,
            bd=0,
        )
        self._length_slider.pack(fill=tk.X)

        # Quick-preset buttons
        preset_frame = tk.Frame(parent, bg=BG_CARD)
        preset_frame.pack(fill=tk.X, pady=(8, 0))

        tk.Label(
            preset_frame, text="Quick: ",
            font=FONT_SMALL, bg=BG_CARD, fg=TEXT_SECONDARY,
        ).pack(side=tk.LEFT)

        for length in (8, 12, 16, 24, 32):
            btn = tk.Label(
                preset_frame,
                text=str(length),
                font=FONT_SMALL,
                bg=BG_INPUT,
                fg=TEXT_ACCENT,
                padx=6, pady=2,
                cursor="hand2",
            )
            btn.pack(side=tk.LEFT, padx=2)
            btn.bind("<Button-1>", lambda _e, v=length: self._set_length(v))
            btn.bind("<Enter>",    lambda _e, b=btn: b.configure(bg=BG_HOVER))
            btn.bind("<Leave>",    lambda _e, b=btn: b.configure(bg=BG_INPUT))

    def _build_checkbox_section(self, parent: tk.Frame) -> None:
        """Render the character-type checkboxes."""
        tk.Label(
            parent, text="Character Types",
            font=FONT_HEADING, bg=BG_CARD, fg=TEXT_PRIMARY,
        ).pack(anchor=tk.W)

        checkboxes = [
            (self._use_upper_var,   "Uppercase  (A-Z)",       "ABC",  ACCENT_CYAN),
            (self._use_lower_var,   "Lowercase  (a-z)",       "abc",  ACCENT_PURPLE),
            (self._use_digits_var,  "Numbers    (0-9)",       "123",  ACCENT_AMBER),
            (self._use_special_var, "Symbols    (!@#...)",    "@#$",  ACCENT_GREEN),
            (self._excl_ambig_var,  "Exclude ambiguous chars","0Ol",  ACCENT_RED),
        ]

        for i, (var, label, badge_text, color) in enumerate(checkboxes):
            row = tk.Frame(parent, bg=BG_CARD)
            row.pack(fill=tk.X, pady=2)

            # Colour badge
            badge = tk.Label(
                row, text=badge_text,
                font=(FONT_SMALL[0], 8, "bold"),
                bg=BG_INPUT, fg=color,
                padx=4, pady=1, width=3, anchor="center",
            )
            badge.pack(side=tk.LEFT, padx=(0, 6))

            cb = tk.Checkbutton(
                row,
                variable=var,
                text=label,
                font=FONT_BODY,
                bg=BG_CARD, fg=TEXT_PRIMARY,
                selectcolor=BG_INPUT,
                activebackground=BG_CARD,
                activeforeground=TEXT_PRIMARY,
                highlightthickness=0,
                relief="flat",
                cursor="hand2",
                command=self._on_option_change,
            )
            cb.pack(side=tk.LEFT)

            # Separator after 4th checkbox
            if i == 3:
                sep = tk.Frame(parent, bg=BORDER_DEFAULT, height=1)
                sep.pack(fill=tk.X, pady=4)

    # ------------------------------------------------------------------
    # Action buttons
    # ------------------------------------------------------------------

    def _build_actions(self, parent: tk.Frame) -> None:
        row = tk.Frame(parent, bg=BG_ROOT)
        row.pack(fill=tk.X, pady=(0, PAD_SM))

        self._gen_btn = AnimatedButton(
            row,
            text="⚡  Generate Password",
            command=self._on_generate,
            style="primary",
            width=260, height=44,
        )
        self._gen_btn.pack(side=tk.LEFT, padx=(0, PAD_SM))
        Tooltip(self._gen_btn, "Generate a new password  (Enter / Ctrl+G)")

        self._copy_btn = AnimatedButton(
            row,
            text="📋  Copy to Clipboard",
            command=self._on_copy,
            style="success",
            width=220, height=44,
        )
        self._copy_btn.pack(side=tk.LEFT, padx=(0, PAD_SM))
        Tooltip(self._copy_btn, "Copy password  (Ctrl+C)")

        self._clear_btn = AnimatedButton(
            row,
            text="🗑  Clear",
            command=self._on_clear,
            style="secondary",
            width=100, height=44,
        )
        self._clear_btn.pack(side=tk.LEFT)

    # ------------------------------------------------------------------
    # History card
    # ------------------------------------------------------------------

    def _build_history_card(self, parent: tk.Frame) -> None:
        card = self._make_card(parent)
        card.pack(fill=tk.X, pady=(0, PAD_SM))

        header_row = tk.Frame(card, bg=BG_CARD)
        header_row.pack(fill=tk.X, padx=PAD_INNER, pady=(PAD_INNER, 6))

        tk.Label(
            header_row, text="🕓  Recent Passwords",
            font=FONT_HEADING, bg=BG_CARD, fg=TEXT_ACCENT,
        ).pack(side=tk.LEFT)

        clear_hist = tk.Label(
            header_row, text="Clear",
            font=FONT_SMALL, bg=BG_CARD, fg=ACCENT_RED,
            cursor="hand2",
        )
        clear_hist.pack(side=tk.RIGHT)
        clear_hist.bind("<Button-1>", lambda _e: self._clear_history())

        sep = tk.Frame(card, bg=BORDER_DEFAULT, height=1)
        sep.pack(fill=tk.X, padx=PAD_INNER)

        self._history_frame = tk.Frame(card, bg=BG_CARD)
        self._history_frame.pack(fill=tk.X, padx=PAD_INNER, pady=(6, PAD_INNER))

        self._no_history_label = tk.Label(
            self._history_frame,
            text="No passwords generated yet.",
            font=FONT_SMALL, bg=BG_CARD, fg=TEXT_SECONDARY,
        )
        self._no_history_label.pack(anchor=tk.W)

    # ------------------------------------------------------------------
    # Footer
    # ------------------------------------------------------------------

    def _build_footer(self, parent: tk.Frame) -> None:
        footer = tk.Frame(parent, bg=BG_ROOT)
        footer.pack(fill=tk.X)

        tk.Label(
            footer,
            text="Uses Python secrets module  •  Cryptographically secure  •  No data stored",
            font=FONT_SMALL, bg=BG_ROOT, fg=TEXT_SECONDARY,
        ).pack(side=tk.LEFT)

        tk.Label(
            footer, text="Ctrl+G · Enter = Generate   |   Ctrl+C = Copy",
            font=FONT_SMALL, bg=BG_ROOT, fg=TEXT_SECONDARY,
        ).pack(side=tk.RIGHT)

    # ====================================================================
    # Helper: card factory
    # ====================================================================

    def _make_card(self, parent: tk.Frame) -> tk.Frame:
        """Return a styled card frame."""
        frame = tk.Frame(
            parent,
            bg=BG_CARD,
            highlightthickness=1,
            highlightbackground=BORDER_DEFAULT,
            highlightcolor=BORDER_DEFAULT,
        )
        return frame

    # ====================================================================
    # Event handlers
    # ====================================================================

    def _on_generate(self) -> None:
        """
        Build :class:`PasswordOptions` from the current UI state,
        call the generator, and refresh all display widgets.
        """
        try:
            options = PasswordOptions(
                length=self._length_var.get(),
                use_upper=self._use_upper_var.get(),
                use_lower=self._use_lower_var.get(),
                use_digits=self._use_digits_var.get(),
                use_special=self._use_special_var.get(),
                exclude_ambiguous=self._excl_ambig_var.get(),
            )
            self._result = generate_password(options)
        except ValueError as exc:
            messagebox.showerror(
                "Configuration Error",
                str(exc),
                parent=self,
            )
            return

        # Update password display
        self._password_var.set(self._result.password)
        self._show_pass = True
        self._password_entry.config(
            show="",
            fg=ACCENT_CYAN,
        )

        # Update strength meter
        self._update_strength_display(self._result)

        # Add to history
        self._add_to_history(self._result.password)

        # Flash the entry border briefly to indicate update
        self._flash_entry()

    def _on_copy(self) -> None:
        """Copy the current password to the system clipboard."""
        password = self._password_var.get()
        if not password:
            messagebox.showwarning(
                "Nothing to Copy",
                "Please generate a password first.",
                parent=self,
            )
            return

        try:
            pyperclip.copy(password)
            # Temporarily update button text as feedback
            self._copy_btn.configure_text("✓  Copied!")
            self.after(1800, lambda: self._copy_btn.configure_text("📋  Copy to Clipboard"))
        except Exception as exc:
            messagebox.showerror(
                "Clipboard Error",
                f"Could not copy to clipboard:\n{exc}",
                parent=self,
            )

    def _on_clear(self) -> None:
        """Clear the current password display."""
        self._password_var.set("")
        self._result = None
        self._strength_label_var.set("—")
        self._entropy_var.set("")
        self._strength_label_widget.configure(fg=TEXT_SECONDARY)
        self._strength_meter.set_value(0, "")

    def _on_length_change(self, _val: str) -> None:
        """Called when the slider moves — update the numeric label."""
        self._length_display.configure(text=str(self._length_var.get()))

    def _on_option_change(self) -> None:
        """Automatically regenerate when an option checkbox is toggled."""
        self._on_generate()

    def _toggle_visibility(self, _e: tk.Event) -> None:
        """Toggle between showing and masking the password characters."""
        if self._show_pass:
            self._password_entry.config(show="●")
            self._toggle_btn.configure(text="🙈")
            self._show_pass = False
        else:
            self._password_entry.config(show="")
            self._toggle_btn.configure(text="👁")
            self._show_pass = True

    # ====================================================================
    # Display helpers
    # ====================================================================

    def _update_strength_display(self, result: PasswordResult) -> None:
        """Refresh strength label, colour, entropy text, and meter bar."""
        color = STRENGTH_COLORS.get(result.strength_label, ACCENT_CYAN)

        self._strength_label_var.set(result.strength_label)
        self._strength_label_widget.configure(fg=color)
        self._entropy_var.set(
            f"Pool: {result.pool_size} chars  |  Entropy: {result.entropy_bits:.1f} bits"
        )
        self._strength_meter.set_value(result.strength_score, result.strength_label)

    def _add_to_history(self, password: str) -> None:
        """
        Prepend *password* to the history deque and rebuild the
        history list in the UI.
        """
        self._history.appendleft(password)
        self._refresh_history_ui()

    def _refresh_history_ui(self) -> None:
        """Destroy and recreate history row widgets from the current deque."""
        for widget in self._history_frame.winfo_children():
            widget.destroy()

        if not self._history:
            tk.Label(
                self._history_frame,
                text="No passwords generated yet.",
                font=FONT_SMALL, bg=BG_CARD, fg=TEXT_SECONDARY,
            ).pack(anchor=tk.W)
            return

        for idx, pwd in enumerate(self._history):
            row = tk.Frame(self._history_frame, bg=BG_CARD)
            row.pack(fill=tk.X, pady=1)

            # Index badge
            tk.Label(
                row, text=f"#{idx + 1}",
                font=FONT_SMALL, bg=BG_INPUT, fg=TEXT_SECONDARY,
                padx=4, pady=1, width=3, anchor="center",
            ).pack(side=tk.LEFT, padx=(0, 6))

            # Password text (truncated for display)
            display = pwd if len(pwd) <= 40 else pwd[:37] + "…"
            pwd_label = tk.Label(
                row, text=display,
                font=(None, 9, "bold"),
                bg=BG_CARD, fg=TEXT_PRIMARY,
                cursor="hand2",
            )
            pwd_label.pack(side=tk.LEFT)

            # Copy mini-button
            copy_mini = tk.Label(
                row, text="⧉",
                font=(None, 11),
                bg=BG_CARD, fg=TEXT_SECONDARY,
                cursor="hand2", padx=4,
            )
            copy_mini.pack(side=tk.RIGHT)
            copy_mini.bind("<Button-1>", lambda _e, p=pwd: self._copy_specific(p))
            copy_mini.bind("<Enter>", lambda _e, w=copy_mini: w.configure(fg=ACCENT_CYAN))
            copy_mini.bind("<Leave>", lambda _e, w=copy_mini: w.configure(fg=TEXT_SECONDARY))
            Tooltip(copy_mini, "Copy this password")

            # Click row to restore
            pwd_label.bind("<Button-1>", lambda _e, p=pwd: self._restore_from_history(p))
            Tooltip(pwd_label, "Click to restore this password")

    def _clear_history(self) -> None:
        """Clear the password history."""
        self._history.clear()
        self._refresh_history_ui()

    def _copy_specific(self, password: str) -> None:
        """Copy a specific history password to clipboard."""
        try:
            pyperclip.copy(password)
        except Exception as exc:
            messagebox.showerror("Clipboard Error", str(exc), parent=self)

    def _restore_from_history(self, password: str) -> None:
        """Restore a history password into the main display."""
        self._password_var.set(password)
        self._show_pass = True
        self._password_entry.config(show="")

    def _set_length(self, value: int) -> None:
        """Set the length slider to a preset value and regenerate."""
        self._length_var.set(value)
        self._length_display.configure(text=str(value))
        self._on_generate()

    def _flash_entry(self) -> None:
        """
        Briefly highlight the password entry field in the accent colour
        to give visual feedback that a new password was generated.
        """
        self._password_entry.config(fg="#FFFFFF")
        self.after(120, lambda: self._password_entry.config(fg=ACCENT_CYAN))
