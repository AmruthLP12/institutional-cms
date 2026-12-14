# Theme & Styling Guide

## Themes

| id | Name | Notes |
|---|---|---|
| `ink-vermilion` | Ink & Vermilion | Default. Warm paper, ink indigo, vermilion accent |
| `forest-brass` | Forest & Brass | Forest green on linen with brass accent |
| `midnight` | Midnight | Dark mode |

An editor picks the theme per site in **Settings → Site Settings**. The id is rendered as
`<html data-theme="...">`; an unknown id falls back to `ink-vermilion`.

## Single source of colours

All colours live in `apps/site_settings/themes.py` (`THEMES[...]["colors"]`, ~32 keys each).
After editing, regenerate and rebuild:

```bash
uv run python manage.py build_theme_css      # writes theme/static_src/src/themes.generated.css
cd theme/static_src && npm run build          # compiles Tailwind + DaisyUI
```

`tests/test_institutional_themes.py` fails if `themes.generated.css` is stale.

Badge and alert tints (`--color-badge-*`, `--color-success-bg`, ...) are **derived** in
`styles.css` with `color-mix()` from the theme colours, so they are not listed per theme.

## Using colours in templates

Use Tailwind token classes, never hex values: `bg-primary text-primary-content`,
`bg-surface`, `bg-page-bg`, `text-text-main`, `text-text-muted`, `border-border-strong`,
`bg-nav-band text-nav-band-fg`, `text-accent`, `bg-header-utility-bg` (the dark inverse band).
Text on a coloured fill must use its matching `*-content` colour so dark themes stay readable.

Tailwind only sees complete class names, so never build them with template tags
(`lg:col-span-{{ n }}` will not be generated).

## Adding a theme

1. Copy a block in `themes.py`, give it a new id and set `scheme` to `light` or `dark`.
2. Run `build_theme_css`, `npm run build`, and `makemigrations site_settings` (choices change).
3. Check contrast: primary on page background, `primary_fg` on primary, `text_muted` on
   `page_bg`, `inverse_text` on `inverse`.

## Typography

Inter (body) and Fraunces (headings) are self-hosted variable fonts in `static/fonts/`,
declared in `static/css/fonts.css`. Latin glyphs only; other scripts fall back to system fonts.

## Components

Buttons, cards, badges and form inputs are styled in `theme/static_src/src/styles.css`
(`@layer components`). DaisyUI themes are disabled (`themes: false`), so its shape tokens
(`--border`, `--radius-*`, `--size-*`) are defined at the top of that file.
