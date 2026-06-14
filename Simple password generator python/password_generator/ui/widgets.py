"""
ui/widgets.py
-------------
Reusable custom Tkinter widgets used by the main application window.

Widgets defined here:
    - RoundedFrame    : Canvas-backed frame with a rounded rectangle border.
    - AnimatedButton  : ttk.Button replacement with hover animation.
    - StrengthMeter   : Canvas-drawn progress bar with colour transitions.
    - TooltipMixin    : Adds hover tooltips to any widget.
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional

from ui.theme import (
    BG_CARD, BG_HOVER, BORDER_DEFAULT, BORDER_FOCUS,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_ACCENT,
    ACCENT_CYAN, ACCENT_PURPLE, ACCENT_RED, ACCENT_AMBER, ACCENT_GREEN,
    STRENGTH_COLORS, METER_HEIGHT, CORNER_RADIUS,
    FONT_BODY, FONT_HEADING, FONT_SMALL,
)


# ---------------------------------------------------------------------------
# RoundedFrame
# ---------------------------------------------------------------------------

class RoundedFrame(tk.Canvas):
    """
    A Canvas widget that draws a rounded rectangle as its own background,
    then acts as a container by placing child widgets inside it.

    Usage::

        card = RoundedFrame(parent, width=400, height=200)
        card.pack(...)
        ttk.Label(card.inner, text="Hello").pack()
    """

    def __init__(
        self,
        parent: tk.Widget,
        radius: int = CORNER_RADIUS,
        bg: str = BG_CARD,
        border_color: str = BORDER_DEFAULT,
        border_width: int = 1,
        **kwargs,
    ) -> None:
        super().__init__(
            parent,
            bg=parent.cget("bg") if hasattr(parent, "cget") else BG_CARD,
            highlightthickness=0,
            **kwargs,
        )
        self._radius       = radius
        self._fill         = bg
        self._border_color = border_color
        self._border_width = border_width

        # Inner frame hosted inside the canvas for child widgets
        self.inner = tk.Frame(self, bg=bg)

        self.bind("<Configure>", self._on_resize)

    # ------------------------------------------------------------------
    # Drawing
    # ------------------------------------------------------------------

    def _draw_rounded_rect(self) -> None:
        """Redraw the rounded rectangle to fill the current canvas size."""
        self.delete("bg_shape")
        w, h, r = self.winfo_width(), self.winfo_height(), self._radius

        # Build a polygon with rounded corners using smooth arcs
        points = [
            r, 0,
            w - r, 0,
            w, 0,
            w, r,
            w, h - r,
            w, h,
            w - r, h,
            r, h,
            0, h,
            0, h - r,
            0, r,
            0, 0,
        ]
        self.create_polygon(
            points,
            smooth=True,
            fill=self._fill,
            outline=self._border_color,
            width=self._border_width,
            tags="bg_shape",
        )
        # Keep inner frame on top
        self.create_window(
            w // 2, h // 2,
            window=self.inner,
            width=w - 4,
            height=h - 4,
            tags="inner_frame",
        )

    def _on_resize(self, _event: tk.Event) -> None:  # noqa: ANN001
        self._draw_rounded_rect()


# ---------------------------------------------------------------------------
# AnimatedButton
# ---------------------------------------------------------------------------

class AnimatedButton(tk.Canvas):
    """
    A custom button with a gradient-like hover animation.

    The button is drawn entirely on a Canvas so we can control every pixel.
    Supports 'primary' and 'secondary' styles.
    """

    _STYLES = {
        "primary": {
            "normal_fill":  "#1F4E8C",
            "hover_fill":   "#2563B0",
            "active_fill":  "#1A3F72",
            "text_color":   "#FFFFFF",
            "border_normal": ACCENT_CYAN,
            "border_hover":  "#58A6FF",
        },
        "secondary": {
            "normal_fill":  "#1C2128",
            "hover_fill":   "#21262D",
            "active_fill":  "#161B22",
            "text_color":   TEXT_PRIMARY,
            "border_normal": BORDER_DEFAULT,
            "border_hover":  BORDER_FOCUS,
        },
        "danger": {
            "normal_fill":  "#3D1010",
            "hover_fill":   "#5C1A1A",
            "active_fill":  "#2D0B0B",
            "text_color":   "#FFFFFF",
            "border_normal": ACCENT_RED,
            "border_hover":  "#FF7A85",
        },
        "success": {
            "normal_fill":  "#0D3321",
            "hover_fill":   "#154D32",
            "active_fill":  "#0A2919",
            "text_color":   "#FFFFFF",
            "border_normal": ACCENT_GREEN,
            "border_hover":  "#5EF0A0",
        },
    }

    def __init__(
        self,
        parent: tk.Widget,
        text: str,
        command=None,
        style: str = "primary",
        width: int = 160,
        height: int = 40,
        font=FONT_HEADING,
        **kwargs,
    ) -> None:
        bg = parent.cget("bg") if hasattr(parent, "cget") else "#0D1117"
        super().__init__(
            parent,
            width=width,
            height=height,
            bg=bg,
            highlightthickness=0,
            cursor="hand2",
            **kwargs,
        )
        self._text    = text
        self._command = command
        self._font    = font
        self._height  = height
        self._width   = width
        self._style   = self._STYLES.get(style, self._STYLES["primary"])
        self._pressed = False

        self._draw("normal")
        self._bind_events()

    # ------------------------------------------------------------------
    # Drawing helpers
    # ------------------------------------------------------------------

    def _draw(self, state: str) -> None:
        """Draw the button in the given state."""
        self.delete("all")
        w, h, r = self._width, self._height, 8
        style = self._style

        fill   = style[f"{state}_fill"]
        border = style["border_hover"] if state == "hover" else style["border_normal"]
        color  = style["text_color"]

        # Rounded rectangle
        points = [
            r, 0, w - r, 0, w, 0, w, r,
            w, h - r, w, h, w - r, h,
            r, h, 0, h, 0, h - r,
            0, r, 0, 0,
        ]
        self.create_polygon(points, smooth=True, fill=fill, outline=border, width=2)
        self.create_text(w // 2, h // 2, text=self._text, fill=color, font=self._font)

    # ------------------------------------------------------------------
    # Event handlers
    # ------------------------------------------------------------------

    def _bind_events(self) -> None:
        self.bind("<Enter>",        lambda _e: self._draw("hover"))
        self.bind("<Leave>",        lambda _e: self._draw("normal"))
        self.bind("<ButtonPress-1>",   self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    def _on_press(self, _e: tk.Event) -> None:
        self._pressed = True
        self._draw("active")

    def _on_release(self, _e: tk.Event) -> None:
        if self._pressed:
            self._draw("hover")
            self._pressed = False
            if self._command:
                self._command()

    def configure_text(self, text: str) -> None:
        """Update the button label at runtime."""
        self._text = text
        self._draw("normal")


# ---------------------------------------------------------------------------
# StrengthMeter
# ---------------------------------------------------------------------------

class StrengthMeter(tk.Canvas):
    """
    An animated strength meter rendered as a Canvas rectangle.

    The fill transitions from red → amber → green depending on the
    current score (0-100) and the supplied label.
    """

    def __init__(self, parent: tk.Widget, height: int = METER_HEIGHT, **kwargs) -> None:
        bg = parent.cget("bg") if hasattr(parent, "cget") else "#161B22"
        super().__init__(
            parent,
            height=height,
            bg=bg,
            highlightthickness=0,
            **kwargs,
        )
        self._height      = height
        self._score       = 0
        self._label       = ""
        self._bar_id: Optional[int] = None
        self._bg_id:  Optional[int] = None
        self._label_id: Optional[int] = None

        self.bind("<Configure>", self._on_resize)

    def _draw(self) -> None:
        """Redraw the full meter."""
        self.delete("all")
        w = self.winfo_width()
        h = self._height

        if w < 2:
            return

        r = h // 2  # radius for the pill shape

        # Background track
        self._draw_pill(0, 0, w, h, r, fill="#21262D", outline="")

        # Filled portion
        fill_w = max(2 * r, int(w * self._score / 100))
        color  = STRENGTH_COLORS.get(self._label, "#39D0D8")
        self._draw_pill(0, 0, fill_w, h, r, fill=color, outline="")

    def _draw_pill(
        self, x1: int, y1: int, x2: int, y2: int,
        r: int, fill: str, outline: str,
    ) -> None:
        """Draw a pill-shaped rounded rectangle."""
        if x2 - x1 < 2 * r:
            x2 = x1 + 2 * r
        points = [
            x1 + r, y1,
            x2 - r, y1,
            x2, y1,
            x2, y1 + r,
            x2, y2 - r,
            x2, y2,
            x2 - r, y2,
            x1 + r, y2,
            x1, y2,
            x1, y2 - r,
            x1, y1 + r,
            x1, y1,
        ]
        self.create_polygon(points, smooth=True, fill=fill, outline=outline)

    def set_value(self, score: int, label: str) -> None:
        """
        Update the strength meter.

        Args:
            score: 0-100 integer representing password strength.
            label: Human-readable strength label.
        """
        self._score = max(0, min(100, score))
        self._label = label
        self.after_idle(self._draw)

    def _on_resize(self, _e: tk.Event) -> None:
        self.after_idle(self._draw)


# ---------------------------------------------------------------------------
# Tooltip mixin
# ---------------------------------------------------------------------------

class Tooltip:
    """
    Attach a hover tooltip to any Tkinter widget.

    Usage::

        Tooltip(widget, "This is a helpful hint")
    """

    def __init__(self, widget: tk.Widget, text: str, delay_ms: int = 500) -> None:
        self._widget   = widget
        self._text     = text
        self._delay_ms = delay_ms
        self._id: Optional[str]       = None
        self._popup: Optional[tk.Tk]  = None

        widget.bind("<Enter>", self._schedule)
        widget.bind("<Leave>", self._cancel)

    def _schedule(self, _e: tk.Event) -> None:
        self._id = self._widget.after(self._delay_ms, self._show)

    def _cancel(self, _e: tk.Event) -> None:
        if self._id:
            self._widget.after_cancel(self._id)
            self._id = None
        if self._popup:
            self._popup.destroy()
            self._popup = None

    def _show(self) -> None:
        x = self._widget.winfo_rootx() + 20
        y = self._widget.winfo_rooty() + self._widget.winfo_height() + 4

        self._popup = tw = tk.Toplevel(self._widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        tw.configure(bg="#21262D")

        tk.Label(
            tw, text=self._text,
            bg="#21262D", fg=TEXT_PRIMARY,
            font=FONT_SMALL,
            padx=8, pady=4,
            relief="flat",
            wraplength=240,
        ).pack()
