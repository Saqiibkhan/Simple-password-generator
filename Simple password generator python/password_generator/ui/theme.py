"""
ui/theme.py
-----------
Centralised design tokens for the dark-mode UI.
All colours, fonts, and spacing constants live here so that the
GUI module stays clean and changes can be applied in one place.
"""

# ---------------------------------------------------------------------------
# Color Palette  (dark-mode inspired by VS Code / cyberpunk aesthetics)
# ---------------------------------------------------------------------------

# Backgrounds
BG_ROOT      = "#0D1117"   # window root
BG_CARD      = "#161B22"   # card / panel surface
BG_INPUT     = "#1C2128"   # entry / text widgets
BG_HOVER     = "#21262D"   # hover state

# Accents
ACCENT_CYAN  = "#39D0D8"   # primary accent (neon cyan)
ACCENT_PURPLE= "#9B59F5"   # secondary accent
ACCENT_GREEN = "#3DD68C"   # success / strong
ACCENT_AMBER = "#F0A500"   # warning / fair
ACCENT_RED   = "#FF4C5E"   # error / weak

# Text
TEXT_PRIMARY  = "#E6EDF3"   # main content
TEXT_SECONDARY= "#8B949E"   # captions / labels
TEXT_ACCENT   = "#39D0D8"   # highlighted text

# Borders
BORDER_DEFAULT = "#30363D"
BORDER_FOCUS   = "#58A6FF"

# Strength-meter colours (mapped by label)
STRENGTH_COLORS = {
    "Weak":       ACCENT_RED,
    "Fair":       ACCENT_AMBER,
    "Strong":     "#4ADE80",
    "Very Strong": ACCENT_GREEN,
}

# ---------------------------------------------------------------------------
# Typography
# ---------------------------------------------------------------------------

FONT_FAMILY_UI   = "Segoe UI"      # system sans-serif (Windows)
FONT_FAMILY_MONO = "Consolas"      # monospace for the password display

FONT_TITLE   = (FONT_FAMILY_UI, 22, "bold")
FONT_HEADING = (FONT_FAMILY_UI, 12, "bold")
FONT_BODY    = (FONT_FAMILY_UI, 10)
FONT_SMALL   = (FONT_FAMILY_UI, 9)
FONT_PASSWORD= (FONT_FAMILY_MONO, 16, "bold")
FONT_ENTROPY = (FONT_FAMILY_MONO, 10)

# ---------------------------------------------------------------------------
# Spacing / Sizing
# ---------------------------------------------------------------------------

PAD_OUTER = 24    # outer window padding
PAD_INNER = 16    # inner card padding
PAD_SM    = 8     # small gap

CORNER_RADIUS = 12          # Canvas-drawn rounded rectangles
METER_HEIGHT  = 14          # strength meter bar height (px)
BUTTON_HEIGHT = 40          # action button height

WINDOW_WIDTH  = 620
WINDOW_HEIGHT = 760
