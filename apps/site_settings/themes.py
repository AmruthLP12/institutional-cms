"""
Theme definitions — single source of truth for every colour on the site.

Edit a palette here, then run `python manage.py build_theme_css` to regenerate
theme/static_src/src/themes.generated.css (a test fails if it is stale).
Badge / feedback tints are derived in styles.css with color-mix(), not listed here.
"""

from typing import Any

DEFAULT_THEME = "ink-vermilion"

# Every theme must define exactly these keys.
THEMES: dict[str, dict[str, Any]] = {
    "ink-vermilion": {
        "id": "ink-vermilion",
        "name": "Ink & Vermilion",
        "label": "Ink & Vermilion (Default)",
        "description": "Warm paper, deep ink indigo and a bold vermilion accent. Editorial, confident, highly readable.",
        "scheme": "light",
        "colors": {
            "primary": "#1D2340",
            "primary_hover": "#11152B",
            "primary_fg": "#FFFFFF",
            "secondary": "#4A56A6",
            "secondary_hover": "#39438A",
            "secondary_fg": "#FFFFFF",
            "accent": "#E4572E",
            "accent_hover": "#CF4720",
            "accent_fg": "#1A0E08",
            "page_bg": "#FAF7F0",
            "surface": "#FFFFFF",
            "surface_secondary": "#F1ECE0",
            "nav_band": "#1D2340",
            "nav_band_fg": "#FFFFFF",
            "text_main": "#1C1917",
            "text_secondary": "#3F3A35",
            "text_muted": "#645D55",
            "text_heading": "#1D2340",
            "link": "#2B3590",
            "link_hover": "#C2410C",
            "border_default": "#E6DFD0",
            "border_strong": "#CFC5B0",
            "hover_bg": "#F4EFE4",
            "selected_bg": "#E9E2D1",
            "focus_ring": "#2B3590",
            "inverse": "#12152B",
            "inverse_text": "#D4D7E6",
            "success": "#1E6B43",
            "warning": "#92400E",
            "error": "#991B1B",
            "info": "#1D4ED8",
            "on_feedback": "#FFFFFF",
        },
    },
    "forest-brass": {
        "id": "forest-brass",
        "name": "Forest & Brass",
        "label": "Forest & Brass",
        "description": "Deep forest green on a soft linen canvas with polished brass highlights. Grounded and scholarly.",
        "scheme": "light",
        "colors": {
            "primary": "#0F4C3A",
            "primary_hover": "#093628",
            "primary_fg": "#FFFFFF",
            "secondary": "#2F7A5F",
            "secondary_hover": "#23604B",
            "secondary_fg": "#FFFFFF",
            "accent": "#D9A21B",
            "accent_hover": "#BF8D12",
            "accent_fg": "#1A1608",
            "page_bg": "#F5F2E9",
            "surface": "#FFFFFF",
            "surface_secondary": "#EBE6D6",
            "nav_band": "#0F4C3A",
            "nav_band_fg": "#FFFFFF",
            "text_main": "#1A2420",
            "text_secondary": "#34423B",
            "text_muted": "#5A6860",
            "text_heading": "#0F4C3A",
            "link": "#0F5A44",
            "link_hover": "#8A6508",
            "border_default": "#E0DAC8",
            "border_strong": "#C6BFA8",
            "hover_bg": "#EFEBDD",
            "selected_bg": "#E2DCC8",
            "focus_ring": "#0F5A44",
            "inverse": "#0A2B22",
            "inverse_text": "#CFE0D8",
            "success": "#1E6B43",
            "warning": "#92400E",
            "error": "#991B1B",
            "info": "#1D4ED8",
            "on_feedback": "#FFFFFF",
        },
    },
    "midnight": {
        "id": "midnight",
        "name": "Midnight",
        "label": "Midnight (Dark)",
        "description": "Dark mode: deep navy surfaces, soft periwinkle actions and a warm amber accent. Easy on the eyes at night.",
        "scheme": "dark",
        "colors": {
            "primary": "#9DB2FF",
            "primary_hover": "#BCCBFF",
            "primary_fg": "#0B1020",
            "secondary": "#7C93F5",
            "secondary_hover": "#99ABF8",
            "secondary_fg": "#0B1020",
            "accent": "#F4A261",
            "accent_hover": "#F7B885",
            "accent_fg": "#1A1008",
            "page_bg": "#0E1322",
            "surface": "#151C30",
            "surface_secondary": "#1C2540",
            "nav_band": "#1C2540",
            "nav_band_fg": "#E7EAF3",
            "text_main": "#E7EAF3",
            "text_secondary": "#C3C9DC",
            "text_muted": "#A0A9C2",
            "text_heading": "#FFFFFF",
            "link": "#A9BBFF",
            "link_hover": "#F4A261",
            "border_default": "#28324F",
            "border_strong": "#3A4670",
            "hover_bg": "#1A2340",
            "selected_bg": "#232E50",
            "focus_ring": "#9DB2FF",
            "inverse": "#070A14",
            "inverse_text": "#C5CBDD",
            "success": "#4ADE80",
            "warning": "#FBBF24",
            "error": "#F87171",
            "info": "#60A5FA",
            "on_feedback": "#08101F",
        },
    },
}

VALID_THEMES = set(THEMES)

THEME_CHOICES = [
    (theme_id, f"{meta['name']} — {meta['description']}")
    for theme_id, meta in THEMES.items()
]


def get_theme(theme_id: str | None) -> dict[str, Any]:
    """Theme metadata for an id; falls back to DEFAULT_THEME if invalid."""
    return THEMES.get(theme_id or "", THEMES[DEFAULT_THEME])


def get_active_theme_identifier(theme_id: str | None) -> str:
    """Validated theme id (DEFAULT_THEME if invalid)."""
    return get_theme(theme_id)["id"]


def render_theme_css() -> str:
    """CSS custom properties for every theme, generated from THEMES."""
    out = ["/* GENERATED by `manage.py build_theme_css` from apps/site_settings/themes.py. Do not edit. */\n"]
    for tid, meta in THEMES.items():
        c = {k: v for k, v in meta["colors"].items()}
        sel = f':root,\n[data-theme="{tid}"]' if tid == DEFAULT_THEME else f'[data-theme="{tid}"]'
        lines = [f"  color-scheme: {meta['scheme']};"]
        for k, v in c.items():
            lines.append(f"  --color-{k.replace('_', '-')}: {v};")
        # aliases used by DaisyUI and older templates
        for name in ("primary", "secondary", "accent", "success", "warning", "error", "info"):
            fg = c["on_feedback"] if name in ("success", "warning", "error", "info") else c[f"{name}_fg"]
            lines.append(f"  --color-{name}-content: {fg};")
            lines.append(f"  --color-{name}-fg: {fg};")
        lines += [
            f"  --color-base-100: {c['surface']};",
            f"  --color-base-200: {c['page_bg']};",
            f"  --color-base-300: {c['border_default']};",
            f"  --color-base-content: {c['text_main']};",
            f"  --color-surface-elevated: {c['surface']};",
            f"  --color-nav-bg: {c['surface']};",
            f"  --color-header-bg: {c['surface']};",
            f"  --color-divider: color-mix(in srgb, {c['border_default']} 60%, {c['surface']});",
            f"  --color-header-utility-bg: {c['inverse']};",
            f"  --color-header-utility-text: {c['inverse_text']};",
            f"  --color-footer-bg: {c['inverse']};",
            f"  --color-footer-text: {c['inverse_text']};",
            f"  --color-footer-border: {c['accent']};",
        ]
        out.append(f"{sel} {{\n" + "\n".join(lines) + "\n}\n")
    return "\n".join(out)
