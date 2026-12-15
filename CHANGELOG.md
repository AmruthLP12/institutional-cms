# Changelog

All notable changes to the **Nakashara Institutional Website & Content Management System** are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased] - 2026-12-15

### Added
- Accessibility menu (Aa) in the header: visitors can raise/lower text size (80–150%) and switch font (default, easy-to-read Verdana, serif), and turn on a high-contrast mode (black on white, solid borders, underlined links); choice is remembered. Turn it on/off in Settings → Site settings → Website Design & Accessibility.

### Fixed
- Language switcher listed only registered languages, so English was missing on translated pages; the default language is now always offered.
- Contact page editor crashed (`Unmatched tags: expected br, got p`) on bare `<br>` in rich text. Migration `content.0003_fix_contact_br` repairs the page and its revisions, and pages now normalise `<br>` to `<br/>` on save.
- Footer description no longer raises a 500 when site settings fail to load (e.g. a pending migration). Run `manage.py migrate` for `site_settings.0010_accessibility_menu`.

---

## [Unreleased] - 2026-12-14

### Changed
- **Theme redesign**: replaced the five similar palettes with three distinct themes (`ink-vermilion` default, `forest-brass`, `midnight` dark). Colours now live only in `apps/site_settings/themes.py`; run `python manage.py build_theme_css` to regenerate `theme/static_src/src/themes.generated.css`. Badge and feedback tints are derived with `color-mix()`.
- Bundled Inter and Fraunces variable fonts in `static/fonts/` (previously named but never shipped).
- New header (two rows, solid nav band) and split-layout hero with an accessible carousel (pause/play, reduced-motion aware).
- Footer, cards, quick links and 404/500 pages restyled; large rounded corners replaced with square-edged components.
- Added migration `site_settings.0009_three_themes`. Sites on a removed theme fall back to `ink-vermilion`.

### Added
- Reports → **Translation status**: per-language counts (not translated, draft, in review, source changed, published) and a filterable list of pages needing attention, with Review/Create-draft buttons and "Mark in review" / "Back to draft" actions (POST-only, requires edit permission on the translated page).
- `manage.py setup_languages` (also `seed_cms --languages`): creates Hindi/Kannada locales and unpublished draft translations of every page. Idempotent; never overwrites existing translations.
- `templates/includes/icon.html`: shared outline icons (mail, pin, phone, chevron-right, clock, external); replaces 21 copy-pasted inline SVGs.
- GitHub Actions CI (`.github/workflows/ci.yml`): ruff, theme CSS freshness, Tailwind build, pytest.
- Content images (cards, heroes, profiles) are served as WebP via Wagtail's `format-webp`; OG images and logos are unchanged.
- Staff toolbar on public pages (Edit page, + Add child page, Admin) driven by Wagtail page permissions.

### Fixed
- Language reset to English when browsing: navigation, footer and quick links pointed at the default-language pages; search lived outside the language prefix; the logo and search forms ignored the language; the English home and index pages could list translated items. Links now follow the active language (including fixed links such as the hero "About" button, via the `localized_path` tag; footer policy links now use the real `/policies/` path instead of the dead `/legal/`), `/hi/search/` exists, and listings are scoped to the page's locale.
- Languages could not be added: `wagtail.locales` was not installed, so there was no Settings → Locales screen. It is now enabled, and `LANGUAGES` offers 11 Indian languages (hi, kn, ta, te, ml, mr, bn, pa, ur, ne plus en). The language switcher shows native names and RTL flags from Django.
- `setup_groups` now grants `wagtailadmin.access_admin` to staff groups (re-run it on existing databases).
- Form inputs rendered without borders because DaisyUI shape tokens were undefined with themes disabled.
- HTMX loading indicators no longer reserve blank space.
- Footer link-group grid used a dynamically built Tailwind class that was never generated.
- Person profile contact details and 404/500 numerals were invisible against the new backgrounds.
- `test_meta_tags_and_robots` no longer depends on template line breaks.

## [Previous] - 2026-10-31

### Added
- **Institutional Design Themes & Admin-Managed Dynamic Theme Selection**:
  - Implemented 5 calm, accessible institutional design themes compliant with WCAG 2.2 AA:
    - `academic-blue` (Default): Authoritative scholarly navy with antique gold highlights.
    - `sage-ivory`: Organic botanical green with soft ivory and wheat accents.
    - `slate-steel`: Disciplined modern architectural slate with warm bronze highlights.
    - `burgundy-cream`: Distinguished editorial burgundy with cream surfaces and gold accents.
    - `teal-stone`: Refined intellectual teal with warm sandstone accents.
  - Centralized theme architecture in `apps.site_settings.themes` with metadata, palette definitions, and choice validators.
  - Interactive Wagtail Admin widget `ThemeRadioSelect` (`apps.site_settings.widgets`) with visual selection cards, color swatches, active indicator badges, and compact live component previews (Headings, Body text, Primary/Secondary CTA buttons, Badges, Links, Form Inputs).
  - Multi-site theme isolation ensuring individual Wagtail sites maintain independent active themes.
  - Database migration (`0008_alter_sitesettings_theme`) migrating legacy records from `corporate` to `academic-blue`.
  - Comprehensive automated test suite `tests/test_institutional_themes.py` (8/8 tests passing; 64/64 total regression suite passing).

### Changed
- **DaisyUI Theme System Deprecation & Optimization**:
  - Replaced `@plugin "daisyui" { themes: all; }` with `themes: false;` in `theme/static_src/src/styles.css`, eliminating all 35+ built-in themes and palettes while retaining accessible structural component utilities (`.btn`, `.card`, `.badge`, `.table`, `.tabs`, `.alert`).
  - Reduced compiled CSS bundle from 284 KB to 196 KB.
  - Removed arbitrary inline CSS hex style injection from `templates/base.html`, switching strictly to server-rendered `<html data-theme="...">` with safe default fallback.
  - Replaced hardcoded amber utility classes (`text-amber-*`, `bg-amber-*`, `border-amber-*`) across `footer.html`, `home_page.html`, `social_links.html`, `contact_details.html`, and `person_page.html` with semantic design tokens (`text-accent`, `bg-accent`, `border-accent`).
  - Updated `docs/theming.md` with complete documentation of the five institutional palettes, Wagtail admin selection, CSS tokens, and future theme extension guide.
- **Authoritative Institutional Badge System**:
  - Implemented centralized, pill-shaped badge system (`.badge`, `border-radius: 9999px !important;`) across all public templates, completely replacing DaisyUI default boxy badges.
  - Created theme-aware semantic variants (`.badge-primary`, `.badge-secondary`, `.badge-accent`, `.badge-neutral`, `.badge-ghost`, `.badge-outline`, `.badge-success`, `.badge-warning`, `.badge-error`, `.badge-info`) and size utilities (`.badge-xs`, `.badge-sm`, `.badge-md`, `.badge-lg`).
  - Configured WCAG 2.2 AA compliant token sets (`--color-badge-*`) for all 5 themes with subtle tinted backgrounds, crisp borders, and dark readable foregrounds (> 7:1 contrast on white and tinted surfaces).
  - Eliminated conflicting color combinations (`text-secondary-content/10`, `text-secondary`, `bg-secondary`, `hover:text-white`) across news, events, departments, people, search, documents, and content templates.
- **Homepage Carousel & Component Theme Integration**:
  - Re-architected homepage hero carousel using CSS grid stacking (`[&>*]:col-start-1 [&>*]:row-start-1`), eliminating slide displacement and layout shifts during Alpine.js transitions.
  - Added dual protective scrims (`.hero-carousel-scrim` and `.hero-carousel-scrim-vertical`) using theme tokens (`--color-header-utility-bg`) to guarantee high-contrast text legibility against bright slide imagery on both desktop and mobile.
  - Added safe bottom navigation spacing (`pb-28 sm:pb-24 lg:pb-24`) preventing slide text and CTA buttons from colliding with pagination dots and navigation arrows.
  - Harmonized homepage news cards, event calendar date badges (`bg-primary text-primary-content` with `text-accent`), notice cards, and collaboration banners to dynamically adhere to the active administrator-selected theme without hardcoded slate/amber hex values.

## [Unreleased] - 2026-10-09

### Added
- **Multilingual Content and Translation Management System**:
  - Implemented `apps.translation` application leveraging Wagtail's native internationalization (`Locale`, `TranslatableMixin`, `wagtail.contrib.simple_translation`).
  - Added `LanguageSettings` and `ManagedLanguage` models for managing enabled public languages (English, Kannada, Hindi), default locale, and RTL display flags.
  - Implemented pluggable translation provider architecture with `BaseTranslationProvider`:
    - `GoogleCloudTranslationProvider` for live automated translations.
    - Zero-dependency, offline `MockTranslationProvider` for deterministic testing and local development.
  - Created `TranslationEngine` with safe recursive StreamField parsing that translates text while preserving block structure, block IDs, images, documents, and link choosers.
  - Created `TranslationRecord` tracking translation workflow statuses (`DRAFT`, `IN_REVIEW`, `APPROVED`, `OUTDATED`) and detecting outdated translations via SHA-256 source content hashes.
  - Draft-by-default workflow ensuring machine translations require human editorial review prior to publication.
  - Added one-click "Translate" page listing actions in Wagtail Admin via `wagtail_hooks.py`.
  - Added CLI management command `translate_site` for batch translating pages across locales.
  - Configured multi-locale routing with `i18n_patterns` supporting `/en/`, `/kn/`, and `/hi/`.
  - Added accessible, responsive language switcher to utility bar and mobile drawer.
  - Added dynamic `<html lang="..." dir="...">` attributes and `<link rel="alternate" hreflang="..." />` tags.
  - Added `tests/test_translation.py` (6 tests, all passing; full regression suite 56/56 tests passing).
- **Shared Content Visibility and Scheduling System**:
  - Implemented `ScheduledVisibilityModel` abstract model (`apps.core.models.ScheduledVisibilityModel`) with:
    - `is_active`: boolean flag for manual enable/disable.
    - `display_start`: datetime from which content becomes eligible for display (defaults to `timezone.now`).
    - `display_end`: optional datetime after which content is automatically hidden (exclusive).
    - Validation via `clean()` rejecting `display_end <= display_start`.
    - Calculated helper properties: `is_currently_visible`, `visibility_status` (`INACTIVE`, `SCHEDULED`, `ACTIVE`, `EXPIRED`, `INVALID_SCHEDULE`), `visibility_status_display`, and `visibility_badge_class`.
  - Implemented `ScheduledVisibilityQuerySetMixin`, `ScheduledVisibilityQuerySet`, and `ScheduledVisibilityPageQuerySet` providing:
    - `.visible()` / `.filter_visible()`: filters `is_active=True`, `display_start <= now`, `(display_end IS NULL OR display_end > now)`.
    - `.active()`, `.inactive()`, `.scheduled()`, `.expired()`.
  - Integrated into `BasePage` (`apps.core.models.BasePage`) inherited by all 14 Wagtail page models:
    - `NewsPage`, `EventPage`, `PersonPage`, `DepartmentPage`, `ResearchProjectPage`, `DocumentPage`, `PublicationPage`, `ReportPage`, `TenderPage`, `CareerPage`, `LegalPage`, `StandardPage`, `AnnouncementPage`, `NoticePage`, `ContactPage`, `HomePage`, and all Index pages.
    - Overrode `serve()` to raise `Http404` for non-visible direct URL requests.
    - Overrode `get_sitemap_urls()` to exclude non-visible pages from sitemaps.
    - Integrated Wagtail admin `MultiFieldPanel` for Visibility & Scheduling.
  - Integrated into `AlertBanner` (`apps.site_settings.models.AlertBanner`) and updated global context processor.
  - Updated public view and context queries across all index pages, related content, and homepage aggregations.
  - Updated search view (`apps.search.views.search`) to filter out non-visible pages.
  - Added comprehensive test suite `tests/test_content_visibility.py` (50/50 total tests passing).
- **Centralized Institutional Contact Information & Site Settings Architecture**:
  - Enriched Wagtail `SiteSettings` (`apps.site_settings.models.SiteSettings` / `InstitutionSettings`) with comprehensive institutional fields:
    - Structured Postal Address: `building_or_campus`, `address_line_1`, `address_line_2`, `city`, `state`, `postal_code`, `country`.
    - Extended Contact Lines: `phone_primary`, `phone_secondary`, `phone_toll_free`, `fax_number`.
    - Departmental Inboxes: `email_general`, `email_admissions`, `email_media`, `email_reception`, `email_accessibility`.
    - Operations & Visiting: `office_hours`, `directions_info`, `directions_url`.
    - Footer & Legal: `footer_description`, `footer_copyright_text`, `footer_note`.
  - Added helper properties: `formatted_address` (single-line comma-delimited omitting blanks), `address_lines` (structured list of non-empty lines), `has_address`, `has_contact_info`, `has_social_links`, and `social_links_list`.
  - Created reusable, accessible template partials:
    - `templates/includes/institutional_address.html`: Microdata `PostalAddress` rendering with zero broken empty lines.
    - `templates/includes/contact_details.html`: Structured contact details with accessible `tel:` and `mailto:` links, hours, and direction maps.
    - `templates/includes/social_links.html`: Official social links omitting unconfigured platforms.
    - `templates/includes/footer.html`: Modular 4-column institutional footer partial.
  - Injected `institution_settings` alongside `site_settings` in `apps.core.context_processors.site_context` for seamless template access.
  - Added test suite `tests/test_institution_settings.py` covering model registration, address formatting, social link parsing, context injection, footer rendering, contact page integration, and multi-site isolation (37/37 tests passing).
- **Complete Institutional UI/UX Overhaul**:
  - Implemented authoritative, accessible academic design system across all 50 Django templates.
  - Defined 50-900 tonal color scale in `theme/static_src/src/styles.css` with semantic color tokens: Oxford Navy (`#24466B`), Academic Sage (`#52766F`), Antique Gold (`#B58A48`), Crisp White (`#FFFFFF`), Warm Off-White (`#F5F4EF`), Soft Gray-Green (`#E2E4E1`), and Charcoal Slate (`#202B36`).
  - Added server-side hex color regex validator `^#(?:[0-9a-fA-F]{3}){1,2}$` for `SiteSettings.custom_primary_color` and `custom_accent_color`.
  - Multi-image Hero Carousel in `templates/home/home_page.html` with Alpine.js controls, keyboard navigation, auto-advance, and high-legibility dark gradient scrim overlay.
  - Full print stylesheet rules (`@media print`) and WCAG 2.2 AA compliant contrast ratios across light and dark modes.
  - Schema.org microdata `BreadcrumbList` integration in global `templates/base.html` breadcrumbs.

### Changed
- **Typography & Component Restraint**:
  - Replaced SaaS-style gradients, neon accents, and heavy pill radius overload with restrained `rounded-xl` / `rounded-lg` cards, crisp 1px borders (`border-base-300`), and subtle focus rings.
  - Standardized display headings to Source Serif 4 (`font-serif`) with tight tracking and body text to legible grotesk sans-serif (`font-sans`).
  - Redesigned all StreamField blocks (`templates/blocks/`): `cta_block`, `statistics_block`, `accordion_block`, `document_list_block`, `notice_block`, `quote_block`, `heading_block`, `image_block`, `embed_block`.
  - Redesigned all document, research, content, and legal templates: `career_index_page`, `career_page`, `document_index_page`, `document_page`, `publication_index_page`, `publication_page`, `report_index_page`, `report_page`, `tender_index_page`, `tender_page`, `contact_page`, `contact_page_landing`, `standard_page`, `announcement_index_page`, `announcement_page`, `notice_index_page`, `notice_page`, `research_index_page`, `research_project_page`, `legal_index_page`, `legal_page`, `department_index_page`, `department_page`.
  - Upgraded search templates (`search.html`, `search_results.html`) with clean search input, live HTMX debounced querying, and clear count summaries.

### Fixed
- **Text Selection & Contrast Bug**:
  - Replaced low-contrast selection class with high-contrast amber/neutral selection (`selection:bg-amber-300 selection:text-slate-950` and global `::selection` CSS rule).
- **Duplicate Breadcrumbs**:
  - Removed duplicate `<nav aria-label="Breadcrumb">` bars from interior templates; centralized breadcrumbs into `base.html`'s single, accessible breadcrumbs block.
- **Department Page Header Contrast**:
  - Fixed white text against light background in `templates/departments/department_page.html`.

---

## [Unreleased] - 2026-09-28

### Added
- **Fully Dynamic Navigation Bar**:
  - `base.html` navbar now renders from `NavMenuItem` CMS records (managed in Wagtail Admin → Snippets → Navigation menu items).
  - Desktop dropdown menus for nav items with child entries (Alpine.js animated panel, `rounded-2xl`, shadow).
  - Mobile hamburger menu with animated open/close icon, smooth `x-transition` enter/leave, and child item indentation.
  - Active-page highlight indicator (bottom border accent on the current page link).
- **Fully Dynamic Footer**:
  - Footer link columns now render from `FooterLinkGroup` Snippets (Wagtail Admin → Snippets → Footer link groups).
  - Static fallback columns shown only when no groups are configured yet.
  - Social media icon buttons with hover animation (rounded square pill, `hover:bg-secondary`).
  - Contact address, phone, and email injected from `SiteSettings`.
- **Custom 404 & 500 Error Pages (always rendered)**:
  - Added `apps/core/views.py` with `custom_404` and `custom_500` views that use `render()` instead of Django's default, ensuring branded templates render even when `DEBUG=True`.
  - Registered `handler404` and `handler500` in `config/urls.py`.
  - Added `/test-404/` and `/test-500/` dev-only routes for preview without toggling `DEBUG`.
  - Redesigned `templates/404.html` and `templates/500.html` with decorative large number, icon card, search bar, and action buttons.
- **Design System Upgrade**:
  - Added `@layer components` overrides in `theme/static_src/src/styles.css`:
    - `.btn` — `rounded-xl`, `shadow-md hover:shadow-lg`, subtle lift on hover (`translateY(-1px)`).
    - `.card` — `rounded-2xl`, `shadow-sm hover:shadow-md`.
    - `.badge` — fully pill-shaped (`rounded-full`), bolder weight.
    - `.input`, `.select`, `.textarea` — `rounded-xl` with focus ring.
    - `.modal-box` — `rounded-xl` with deep shadow.
  - Added `.card-lift` utility class for interactive card hover lift effect.
  - Added `.section-rule` utility — secondary-colored pill divider for section headings.
  - Added `.richtext` component styles for prose content (headings, links, lists, blockquote).

### Changed
- **Context Processor** (`apps/core/context_processors.py`):
  - Now injects `footer_groups` (ordered `FooterLinkGroup` with prefetched `links__page`).
  - Filters nav items by `is_visible=True` in the query.
  - Graceful degradation extended to `footer_groups = []`.
- **Breadcrumbs** in `base.html` now use SVG chevron separators instead of plain `/` characters.
- **Utility Bar** tagline now hidden on small screens (only `sm:block`) to reduce mobile clutter.
### Fixed
- **VS Code CSS Diagnostic Warning**:
  - Moved dynamic color custom property declarations from inline `style=""` on the `<html>` tag to a scoped `<style>` block in `<head>`, preventing editor CSS linting false-positives.
- **Tailwind CLI Script Compatibility**:
  - Added `"start": "npx @tailwindcss/cli -i ./src/styles.css -o ../static/css/dist/styles.css --watch"` script to `theme/static_src/package.json` so `uv run python manage.py tailwind start` runs as expected.
- **Custom Error Route Ordering**:
  - Moved `test-404/` and `test-500/` preview routes before Wagtail's catch-all `path("", include(wagtail_urls))` in `config/urls.py`, allowing direct browser testing of branded 404/500 templates in development.

---

## [Unreleased] - 2026-09-27

### Added
- **Global Theme & Palette Switcher**:
  - Added `theme`, `custom_primary_color`, and `custom_accent_color` fields to Wagtail `SiteSettings` with options:
    - `corporate` (Clean Modern Blue & Slate — default)
    - `emerald` (Academic Deep Green & Mint)
    - `nord` (Modern Arctic Slate & Frost)
    - `winter` (Crisp Professional Cyan & Ice)
    - `business` (High-Contrast Corporate Dark)
    - `night` (Deep Modern Dark)
    - `autumn` (Warm Rust, Bronze & Cream)
    - `luxury` (Dark Gold & Deep Obsidian)
    - `light` (Default Clean Bright)
  - Configured `@plugin "daisyui" { themes: all; }` in Tailwind v4 theme source.
  - Dynamic `data-theme` and inline CSS custom property overrides on `<html data-theme="{{ site_settings.theme }}">`.
- **Contact Page (`/contact/`)**:
  - Created `ContactPage` (`apps.content.models.ContactPage`) in CMS seeder with dynamic `ContactFormField`s (Full Name, Email Address, Subject/Department, Message).
  - Seeded contact information, institutional address, and support emails.
- **Developer Tooling**:
  - Added `djlint` to `dependency-groups.dev` with custom Wagtail/Django lint configuration in `pyproject.toml`.
  - Added `django-browser-reload` to dependencies and wired middleware/URLs for instantaneous browser refresh on template edits.
- **Test Suite Expansion**:
  - Created `tests/test_htmx_and_theme.py` testing HTMX partial responses, theme selection, ContactPage rendering/submission, and QuickLinkItem internal foreign keys. (Total tests: 27/27 passing).
- **Theme & Styling Guide Documentation**:
  - Authored comprehensive developer guide in `docs/theming.md` covering the DaisyUI v5 / Tailwind CSS v4 theming architecture, Wagtail `SiteSettings` integration, root `data-theme` and inline CSS variable injection, and step-by-step procedures for adding, removing, or customizing themes.

### Changed
- **HTMX Partial Swapping across Index Pages**:
  - Implemented `get_template()` on `NewsIndexPage` returning `"news/partials/news_grid.html"` for HTMX requests, preventing full document shell nesting.
  - Implemented `get_template()` on `EventIndexPage` returning `"events/_event_list_partial.html"` for tab switching and pagination.
  - Implemented `get_template()` on `PersonIndexPage` returning `"people/partials/people_grid.html"`.
- **Homepage Quick Links Seeder**:
  - Replaced hardcoded external URLs in `QuickLinkItem` with direct `link_page` foreign keys referencing actual Wagtail `Page` objects across all 14 institutional models.
  - Pre-seeded `NavMenuItem` and `FooterLinkGroup` with internal page references.
- **Template Color Modernization**:
  - Eliminated all hardcoded hex color classes (`#1A2B4A` navy, `#C8963E` gold, and `amber-*`) across all 50 templates.
  - Replaced with DaisyUI semantic tokens (`primary`, `secondary`, `accent`, `base-100`, `base-200`, `base-300`, `base-content`).

### Fixed
- **Department Cards Hover Swapping Bug**:
  - Removed accidental `hx-get="{{ dept.url }}" hx-trigger="mouseenter once"` on `<article>` cards in `templates/departments/department_index_page.html` that caused full department pages to inject inside card tiles on mouse hover.
- **Django Test Client Context Recursion**:
  - Inlined `person_card` in `templates/people/partials/people_grid.html` to eliminate deep nested template context recursion during test instrumentation.

---

## [1.0.0] - 2026-09-27

### Added
- Initial release of Nakashara Institutional CMS built with Django 6.1.1 and Wagtail 8.0 modular monolith architecture.
- Modular apps: `core`, `site_settings`, `home`, `content`, `news`, `events`, `people`, `departments`, `research`, `documents`, `legal`, `search`.
- 100% offline static assets: HTMX 2.0.4, Alpine.js 3.14.8, local Google fonts.
- Tailwind CSS v4 + DaisyUI v5 compiled via npm.
- Two-tier statutory governance for `LegalPage` enforcing `approval_status == 'published'`.
- Idempotent management commands: `setup_groups` and `seed_cms`.
