---
name: liquid-glass-ui
description: >-
  Enforces JyotishVeda's Dawn & Obsidian Liquid Glass design system, frosted
  bento cards, WCAG AA contrast, non-overlapping SVG chart/Orrery padding, and
  the dual-mode reading depth toggle (Plain English | Balanced | Jyotish
  Scholar) with collapsible "Astrological Basis" pills on every insight card.
---

# Liquid Glass UI & Design Standards

Use this skill whenever creating, modifying, or auditing React components, CSS,
SVG charts, the Cosmic Orrery, dropdowns, pickers, modals, or print layouts.

## Visual & Design System Rules

1. **Dawn & Obsidian Liquid Glass (No Flat Opaque Boxes):**
   - Build cards with translucent frosted surfaces (`--glass-bg`, `--glass-bg-soft`, `--glass-menu-bg` for floating overlays), `backdrop-filter: blur(22px–34px) saturate(180%–210%)`, crisp 1px specular inner highlights (`--glass-spec`), soft ambient shadows, and the animated celestial aurora background (`.aurora-canvas`).
   - Do **not** drop in flat opaque white/gray boxes that break depth or ignore theme tokens (`[data-theme="dark"]`).
2. **WCAG AA Contrast:**
   - Use theme tokens (`--text`, `--text-muted`, `--primary`, `--gold`, `--emerald`, `--vermilion`, `--amber`) so headings, body copy, table rows, badges, and buttons stay clearly readable in both **Solar Ivory / Dawn** and **Cosmic Obsidian**.
   - Keep `--glass-menu-bg` high enough opacity (`0.96 / 0.97`) so background text never bleeds through open menus, calendars, or tooltips.
3. **Portal-Only Floating Overlays (Zero Behind-Card Overlap):**
   - `.card`, `.topbar-inner`, and `.glass-nav` use `backdrop-filter: blur(...)`, which creates CSS stacking contexts that bury `position: absolute`/`fixed` children behind sibling cards.
   - Always render dropdowns (`PortalMenu.tsx`), calendars/time pickers (`GlassDatePicker` / `GlassTimePicker` — never native `<input type="date">`/`<input type="time">`), `AuditDrawer`, modals, and `ExplainTerm` popovers via `createPortal(..., document.body)`.
   - Never apply `animation` or `transform` directly on `.main-wrap`.
   - Respect the z-index ladder: `.aurora-canvas: 0` → `.app-shell: 1` → `.glass-nav-wrap: 80` → `.birth-card: 90` → `.topbar: 100` → menus: `2050` → pickers: `2180–2190` → drawers/modals: `2200–2210` → tooltips: `2400`.
4. **Observatory Shell Navigation (No Cramped Horizontal Scrollbars):**
   - Desktop (`> 1024px`) uses a collapsible Liquid Glass left rail (`242px` ↔ `68px` icon rail) separating the `5` Core views from the collapsible `Classical systems` group (`10` advanced traditions), with Reading Depth docked in the rail footer (moving to the slim header when collapsed).
   - Tablet/mobile (`≤ 1024px`) collapses into a sleek top bar trigger opening a portaled left-side glass navigation drawer (`aria-modal="true"`, `Escape` dismiss).
   - Typography uses `Fraunces` (optical-size display serif), `Plus Jakarta Sans` (UI sans), and `JetBrains Mono` (`tabular-nums` reserved strictly for ephemeris degrees, times, Julian Days, and numerical tables), accented with brass `--gold` and celestial teal `--accent-sky`.
5. **Non-Overlapping SVG Charts & Orrery Padding:**
   - Render North Indian chart titles **outside** the diamond SVG so titles never touch house borders or sign numbers; keep South/East titles centered inside the hollow box with zero stray `{ }`.
   - Keep the **Cosmic Orrery** container `aspectRatio: "1 / 1"`, `maxWidth: 460`, generous padding (`padding: 12`), and `viewBox="-16 -16 552 552"` so outer zodiac and Nakshatra rings never clip.
6. **Copy & Typography Accuracy Check:**
   - Guard strictly against known typos: always **`Vimshottari`** (never `Vinshottari`), **`D1 RASHI`** (never `DI RASHI`), and **`D9 NAVAMSA`** (never `{D9 NAVAMSA}`).
   - Always display the actual Lagna sign next to its info popover (e.g., `Lagna: Cancer ⓘ · Moon: Uttara Ashadha`).
7. **Dual-Mode Reading Depth & Safe, Cited Insights:**
   - Support the global **`Plain English | Balanced | Jyotish Scholar`** toggle across Overview, Scorecards, Playbook, and Q&A.
   - Include a collapsible **`Astrological Basis`** pill on every insight, remedy, Do/Don't, wealth, and career card citing exact computed chart triggers.
   - **Never** display fatalistic fear-mongering or unsafe gemstone recommendations (explicitly avoid Dusthana 6/8/12 lord and Nodal gemstones without specialist review).
8. **Responsive & Print Export:**
   - Use responsive grid utilities (`.bento-hero`, `.birth-form-grid`, `.match-form-grid`, `.prashna-form-grid`, `.ai-key-grid`, `.sav-bars-scroll`).
   - Hide interactive chrome with `.no-print` and reveal printable collapsed sections with `.print-show`.
