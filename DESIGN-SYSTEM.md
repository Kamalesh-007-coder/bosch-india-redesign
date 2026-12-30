# Bosch in India redesign — design system

This design system is the rule book for the Bosch in India home page concept.
It keeps every page, screen and team member consistent.

All values live in one place: the `:root` block in `styles.css`.
Change a value there, and the whole site updates.

---

## 1. What is a design system?

A design system is a shared set of parts and rules for making pages.

It has three layers:

1. **Tokens** — the small decisions: colors, type sizes, spacing, radius, motion timing.
2. **Components** — the repeated parts built from tokens: buttons, cards, badges, labels, sections, footer.
3. **Guidelines** — how and when to use them: grid, accessibility, tone, motion.

A design system is not a server or a backend.
It is files: CSS, HTML, docs and a Figma library.
This site uses plain HTML and CSS, so the design system needs **no server** to work.
You only need a place to host the web page (a static host such as GitHub Pages).

---

## 2. Tokens

### Color

One accent color (Bosch red). All other colors are warm neutrals toward red and black.

| Token | Value | Use |
| --- | --- | --- |
| `--accent` | `#E2001A` | Main call to action, key links, focus ring |
| `--accent-hover` | `#C40010` | Button hover |
| `--bg` | `#FCF6F1` | Page background (cream) |
| `--bg-warm` | `#F3E4DA` | Warm section background |
| `--ink` | `#1F1210` | Main text |
| `--ink-soft` | `#6B544E` | Secondary text (checked for 4.5:1 contrast) |
| `--line` | `#E7D5C8` | Lines and borders |
| `--dark` | `#1A0E0D` | Hero, news band, footer |
| `--dark-2` | `#2A1512` | Dark gradient |
| `--oxblood` | `#4A1214` | Ticker stripe |
| `--oxblood-2` | `#6B1A1F` | Oxblood badge |
| `--terracotta` | `#D4854A` | Warm tag, hero glow, hover on dark |
| `--clay` | `#C4603C` | Hero background path |
| `--on-dark` | `#FFFFFF` | Text on dark |
| `--on-dark-soft` | `#D8C3BE` | Secondary text on dark |
| `--on-dark-warm` | `#E9B48F` | Warm text on dark (ticker) |

### Type

Font: Inter (variable, one file, loaded locally).

| Token | Size | Use |
| --- | --- | --- |
| `--fs-display` | 44 → 88 px (clamp) | Hero title |
| `--fs-heading` | 24 → 36 px (clamp) | Section headings, card titles |
| `--fs-stat` | 32 → 56 px (clamp) | Big numbers (at a glance) |
| `--fs-body` | 17 px | Paragraphs, links |
| `--fs-small` | 13 px | Labels, badges, captions |

Line height and tracking tokens: `--lh-tight`, `--lh-heading`, `--lh-body`, `--track-tight`, `--track-snug`, `--track-label`.

### Spacing

Use only these steps: `4`, `8`, `16`, `24`, `48`, `96` px (`--sp-1` … `--sp-6`).

### Grid

- Desktop: 12 columns, 24 px gap, 72 px side margins.
- Phone (≤ 700 px): 4 columns, 20 px gap, 20 px side margins.
- Every item starts and ends on a column line (`col-1-6`, `col-6-13`, `col-1-13` …).
- Press `G` on the page to show the grid overlay.

### Radius and motion

- Radius: `--radius: 16px` for images, cards and panels.
- Durations: `--dur: 150ms` (small), `--dur-soft: 260ms` (medium), `--dur-long: 600ms` (reveal).
- One curve: `--ease: cubic-bezier(0.2, 0.6, 0.2, 1)`.
- Press scale: `--press: 0.97`.
- Reduced motion: all motion turns off and content becomes static.

---

## 3. Components

| Component | Class | Notes |
| --- | --- | --- |
| Button | `.btn` | Red, loading and error states |
| Text link | `.text-link` | Underline, arrow moves 2 px on hover |
| Badge | `.badge`, `.badge-accent`, `.badge-warm`, `.badge-oxblood`, `.badge-ghost` | Small uppercase tags |
| Section | `.section`, `.section-warm` | 96 px top and bottom padding |
| Card | `.card`, `.card-media`, `.card-title` | Image, title, text, link |
| Ticker | `.ticker` | Moving warm stripe |
| News panel | `.pin-panel` | Pinned on desktop, stacked on phone |
| At a glance | `.hero-glance` | Numbers and "What's new" row |
| Milestone | `.milestone` | Year, title, text |
| Footer | `.site-footer` | Dark block |

---

## 4. Rules

1. Use tokens, not raw values.
2. Use one accent color. Do not add a second accent.
3. Keep text contrast at 4.5:1 or more.
4. Show a visible focus ring on every link and button.
5. Every image has alt text. Decorative images are hidden from screen readers.
6. All motion has a static version for users who ask for reduced motion.
7. On phones, content stacks in one column.

---

## 5. Files

| File | Role |
| --- | --- |
| `styles.css` | Tokens and all component styles |
| `index.html` | One-page markup |
| `app.js` | Scroll story, reveal, CTA states, grid overlay |
| `hero3d.js` | Three.js card fan in the hero (loads late, pauses off screen) |
| `design-tokens.json` | Same tokens as a JSON file for Figma Tokens Studio |
| `DESIGN-SYSTEM.md` | This document |
| `design-system/` | Five SVG boards for Figma (colours, type, components, page map, pitch) |
| `design-system.html` | One page that shows all five boards (use it with html.to.design) |
| `tools/build_ds_svg.py` | Script that builds the SVG boards |

---

## 6. How to add a page or component

1. Pick tokens from this document. Do not make new values.
2. Reuse the grid classes and spacing steps.
3. Build from an existing component before making a new one.
4. Check desktop (1440 px) and phone (390 px).
5. Check keyboard focus and reduced motion.
6. Add the new part to this document.

---

## 7. Pitch notes for the company

### Short pitch (about 60 seconds)

> We built one design system for the Bosch in India home page. It stores every
> color, type size, spacing step, grid rule and motion timing in one file.
> Every new page reuses the same parts, so the brand stays consistent and pages
> ship faster. It also meets accessibility rules by default: contrast, keyboard
> focus and reduced motion. It is plain HTML and CSS. It needs no server and no
> licence. Today it runs on free static hosting.

### Common questions

- **Do we need a server?** No. The design system is a set of files. The website
  only needs a static host (any web server that sends files).
- **Is it a backend or a database?** No. It has no data and no login.
- **What do we need to run it?** A repository, a static host and the `:root`
  tokens file. Optional: a Figma library and a docs page.
- **How does it save money?** One change to a token updates every page. New
  pages start from ready parts. Fewer design reviews and fewer bugs.
- **How does it help the brand?** One red accent, one warm palette, one type
  scale and one grid on every screen.
- **What comes next?** Move the tokens into a shared library, add the rest of
  the main pages, and link Figma components to the code.
