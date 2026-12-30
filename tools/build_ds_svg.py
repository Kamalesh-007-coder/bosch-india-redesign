#!/usr/bin/env python3
"""Build the design system boards (SVG) for the Bosch in India redesign concept.
Each board is 1440 px wide and uses the site tokens from styles.css.
Output: design-system/*.svg
"""
import os
from html import escape

OUT = "design-system"
W = 1440
PAD = 72
INK = "#1F1210"
INK_SOFT = "#6B544E"
BG = "#FCF6F1"
BG_WARM = "#F3E4DA"
LINE = "#E7D5C8"
DARK = "#1A0E0D"
OXBLOOD = "#4A1214"
OXBLOOD2 = "#6B1A1F"
RED = "#E2001A"
RED_HOVER = "#C40010"
TERRA = "#D4854A"
ON_DARK = "#FFFFFF"
ON_DARK_SOFT = "#D8C3BE"
ON_DARK_WARM = "#E9B48F"

COLORS = [
    ("--accent", "#E2001A", "Main call to action, key links, focus ring"),
    ("--accent-hover", "#C40010", "Button hover"),
    ("--bg", "#FCF6F1", "Page background (cream)"),
    ("--bg-warm", "#F3E4DA", "Warm section background"),
    ("--ink", "#1F1210", "Main text"),
    ("--ink-soft", "#6B544E", "Secondary text (4.5:1 contrast)"),
    ("--line", "#E7D5C8", "Lines and borders"),
    ("--dark", "#1A0E0D", "Hero, news band, footer"),
    ("--dark-2", "#2A1512", "Dark gradient"),
    ("--oxblood", "#4A1214", "Ticker stripe"),
    ("--oxblood-2", "#6B1A1F", "Oxblood badge"),
    ("--terracotta", "#D4854A", "Warm tag, hero glow, hover on dark"),
    ("--clay", "#C4603C", "Hero background path"),
    ("--on-dark", "#FFFFFF", "Text on dark"),
    ("--on-dark-soft", "#D8C3BE", "Secondary text on dark"),
    ("--on-dark-warm", "#E9B48F", "Warm text on dark (ticker)"),
]


def esc(t):
    return escape(str(t), quote=True)


def text_width(text, size, weight=400):
    factor = 0.57 if weight >= 600 else 0.53
    return len(text) * size * factor


def wrap(text, max_w, size, weight=400):
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if text_width(t, size, weight) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text(x, y, s, size=17, fill=INK, weight=400, spacing=0, anchor="start", opacity=1, upper=False):
    s = str(s).upper() if upper else str(s)
    extra = f' letter-spacing="{spacing}"' if spacing else ""
    op = f' opacity="{opacity}"' if opacity != 1 else ""
    return (
        f'<text x="{x}" y="{y}" font-family="Inter, Arial, sans-serif" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}{op}>{esc(s)}</text>'
    )


def block(x, y, s, max_w, size=17, fill=INK, weight=400, lh=1.5, spacing=0):
    """Wrapped paragraph. y is the baseline of the first line. Returns (svg, next_y)."""
    lines = wrap(s, max_w, size, weight)
    out = []
    cy = y
    for ln in lines:
        out.append(text(x, cy, ln, size, fill, weight, spacing))
        cy += size * lh
    return "\n".join(out), cy


def rect(x, y, w, h, fill, rx=0, stroke=None, sw=1, opacity=1):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    op = f' opacity="{opacity}"' if opacity != 1 else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{st}{op}/>'


def line(x1, y1, x2, y2, stroke=LINE, sw=1):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}"/>'


def arrow(x, y, color=INK, s=1.0):
    """Small right arrow drawn as a path (no font glyph needed). Centered on y."""
    return (
        f'<path d="M{x} {y} h{9 * s} m{-3.4 * s} {-3.4 * s} l{3.4 * s} {3.4 * s} l{-3.4 * s} {3.4 * s}" '
        f'fill="none" stroke="{color}" stroke-width="{1.6 * s}" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def section_title(x, y, kicker, title, dark=False):
    out = [rect(x, y - 9, 16, 2, RED)]
    out.append(text(x + 24, y - 4, kicker, 13, ON_DARK_SOFT if dark else INK_SOFT, 600, 0.78, upper=True))
    out.append(text(x, y + 34, title, 36, ON_DARK if dark else INK, 600, -0.72))
    return "\n".join(out)


def header(title, page, total, sub=""):
    out = [rect(0, 0, W, 168, DARK)]
    out.append(rect(PAD, 44, 16, 2, RED))
    out.append(text(PAD + 24, 49, "Bosch in India — redesign concept", 13, ON_DARK_SOFT, 600, 0.78, upper=True))
    out.append(text(PAD, 104, title, 44, ON_DARK, 600, -1.32))
    if sub:
        out.append(text(PAD, 136, sub, 17, ON_DARK_SOFT))
    out.append(text(W - PAD, 104, f"{page:02d} / {total:02d}", 17, ON_DARK_WARM, 600, 0.78, "end"))
    return "\n".join(out)


def svg_doc(h, body, title):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">\n'
        f'<title>{esc(title)}</title>\n'
        f'<rect width="{W}" height="{h}" fill="{BG}"/>\n'
        f'{body}\n'
        f'</svg>\n'
    )


def finish(name, title, body, end_y):
    """Add the footer note at end_y and save with a height that fits all content."""
    h = int(end_y + 96)
    body = "\n".join(body + [
        line(PAD, end_y, W - PAD, end_y, LINE),
        text(PAD, end_y + 28, "All values live in :root in styles.css. Change a token there and the whole site updates.", 13, INK_SOFT),
    ])
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg_doc(h, body, title))
    print("wrote", path, f"{W}x{h}")


TOTAL = 5


# ---------------------------------------------------------------- Board 01
def board_01():
    b = [header("Foundations — colour", 1, TOTAL, "One accent (Bosch red). Warm neutrals toward red and black.")]
    b.append(section_title(PAD, 250, "Colour tokens", "One accent, warm neutrals."))
    col_w = (W - PAD * 2 - 24 * 3) / 4
    sw_h = 104
    x0, y0 = PAD, 330
    for i, (name, hexv, use) in enumerate(COLORS):
        cx = x0 + (i % 4) * (col_w + 24)
        cy = y0 + (i // 4) * 196
        b.append(rect(cx, cy, col_w, sw_h, hexv, 16, LINE if hexv in ("#FCF6F1", "#FFFFFF") else None))
        b.append(text(cx, cy + sw_h + 30, name, 17, INK, 600))
        b.append(text(cx + col_w, cy + sw_h + 30, hexv, 15, INK_SOFT, 400, 0, "end"))
        b.append(text(cx, cy + sw_h + 54, use, 13, INK_SOFT))

    y = y0 + 4 * 196 + 10
    b.append(line(PAD, y, W - PAD, y, LINE))
    b.append(text(PAD, y + 36, "Rules", 17, INK, 600))
    rules = [
        "Use one accent colour (Bosch red #E2001A). Do not add a second accent.",
        "Use tokens, not raw values. All tokens are in :root in styles.css.",
        "Keep text contrast at 4.5:1 or more. --ink-soft is checked for secondary text.",
        "The hero background moves from --dark through oxblood, terracotta and clay to --bg as you scroll.",
    ]
    yy = y + 66
    for r in rules:
        b.append(rect(PAD, yy - 6, 4, 4, RED, 2))
        b.append(text(PAD + 18, yy, r, 15, INK))
        yy += 28
    finish("01-foundations-colour.svg", "Design system 01 — Foundations: colour", b, yy + 30)


# ---------------------------------------------------------------- Board 02
def board_02():
    b = [header("Foundations — type, spacing, grid, motion", 2, TOTAL, "Font: Inter (variable, one local file). Fixed scale, spacing and motion.")]

    y = 250
    b.append(section_title(PAD, y, "Type tokens", "Five sizes. One family."))
    rows = [
        ("--fs-display", "Display", "44 to 88 px (clamp), weight 600, line height 0.95, tracking -0.03em", 88, "Invented for life.", 600, INK, 0.95, -2.64),
        ("--fs-heading", "Heading", "24 to 36 px (clamp), weight 600, line height 1.1, tracking -0.02em", 36, "Technology for how India moves.", 600, INK, 1.1, -0.72),
        ("--fs-stat", "Stat", "32 to 56 px (clamp), weight 600. Big numbers in “At a glance”.", 56, "₹20,035 cr", 600, INK, 1.1, -0.72),
        ("--fs-body", "Body", "17 px, weight 400, line height 1.5", 17, "Bosch has worked in India since 1922.", 400, INK, 1.5, 0),
        ("--fs-small", "Small / label", "13 px, weight 400 body or 600 uppercase label, tracking 0.06em", 13, "BOSCH IN INDIA", 600, INK_SOFT, 1.3, 0.78),
    ]
    yy = 330
    b.append(text(PAD, yy, "Token", 13, INK_SOFT, 600, 0.78, upper=True))
    b.append(text(PAD + 170, yy, "Spec", 13, INK_SOFT, 600, 0.78, upper=True))
    b.append(text(PAD + 600, yy, "Sample", 13, INK_SOFT, 600, 0.78, upper=True))
    yy += 20
    b.append(line(PAD, yy, W - PAD, yy, LINE))
    yy += 40
    for token, name, spec, size, sample, weight, fill, lh, spacing in rows:
        b.append(text(PAD, yy + 4, token, 15, INK, 600))
        b.append(text(PAD, yy + 26, name, 13, INK_SOFT))
        ssvg, _ = block(PAD + 170, yy + 4, spec, 390, 13, INK_SOFT, 400, 1.5)
        b.append(ssvg)
        b.append(text(PAD + 600, yy + size * 0.82, sample, size, fill, weight, spacing))
        yy += max(size * 1.15, 86) + 28

    b.append(text(PAD, yy, "Line height: --lh-tight 0.95  ·  --lh-heading 1.1  ·  --lh-body 1.5    Tracking: --track-tight -0.03em  ·  --track-snug -0.02em  ·  --track-label 0.06em", 15, INK))
    b.append(text(PAD, yy + 26, "Font stack: --font-main: \"Inter\", system-ui, \"Segoe UI\", Arial, sans-serif", 15, INK))
    yy += 76

    b.append(section_title(PAD, yy, "Spacing, grid, radius, motion", "Use only these steps."))
    yy += 86
    b.append(text(PAD, yy, "Spacing steps (--sp-1 … --sp-6)", 15, INK, 600))
    yy += 24
    ssteps = [("--sp-1", 4), ("--sp-2", 8), ("--sp-3", 16), ("--sp-4", 24), ("--sp-5", 48), ("--sp-6", 96)]
    sx = PAD
    for name, px in ssteps:
        bw = max(px, 8)
        b.append(rect(sx, yy, bw, 96, RED, 2))
        lab = f"{name}  {px} px"
        b.append(text(sx + 96 + 12, yy + 40, lab, 13, INK, 600))
        sx += 96 + 12 + text_width(lab, 13, 600) + 22

    yy += 140
    b.append(text(PAD, yy, "Grid", 15, INK, 600))
    b.append(text(PAD + 70, yy, "Desktop: 12 columns, 24 px gap, 72 px side margins.  Phone (700 px or less): 4 columns, 20 px gap, 20 px margins.", 15, INK))
    yy += 20
    gw = W - PAD * 2
    colw = (gw - 23 * 24) / 12
    for i in range(12):
        b.append(rect(PAD + i * (colw + 24), yy, colw, 44, RED, 2, opacity=0.16))
    b.append(text(PAD, yy + 66, "Every item starts and ends on a column line: col-1-6, col-6-13, col-1-13 …   Press G on the page (dev only) to show the grid overlay.", 13, INK_SOFT))
    yy += 110

    cw = (gw - 24 * 2) / 3
    cards = [
        ("Radius", "--radius: 16px", "Used on images, cards and panels.\nBadges use 999px (pill).\nButton uses 2px."),
        ("Durations", "--dur: 150ms (small)\n--dur-soft: 260ms (medium)\n--dur-long: 600ms (reveal)", "Press scale: --press: 0.97."),
        ("Ease", "--ease:\ncubic-bezier(0.2, 0.6, 0.2, 1)", "One curve everywhere.\nReduced motion: all motion turns off and content becomes static."),
    ]
    card_h = 190
    for i, (t, l1, l2) in enumerate(cards):
        cx = PAD + i * (cw + 24)
        b.append(rect(cx, yy, cw, card_h, BG_WARM, 16))
        b.append(text(cx + 24, yy + 38, t, 17, INK, 600))
        ly = yy + 66
        for ln in l1.split("\n"):
            b.append(text(cx + 24, ly, ln, 15, INK, 600))
            ly += 22
        ly += 6
        for ln in l2.split("\n"):
            s, ly2 = block(cx + 24, ly, ln, cw - 48, 13, INK_SOFT, 400, 1.5)
            b.append(s)
            ly = ly2
    finish("02-foundations-type-grid-motion.svg", "Design system 02 — Type, spacing, grid, motion", b, yy + card_h + 56)


# ---------------------------------------------------------------- Board 03
def board_03():
    b = [header("Components", 3, TOTAL, "Repeated parts built from the tokens. Classes match styles.css.")]
    gw = W - PAD * 2
    y = 240

    # ---- Button
    b.append(section_title(PAD, y, "Button", "Primary call to action."))
    by = y + 80
    b.append(rect(PAD, by, 330, 56, RED, 2))
    b.append(text(PAD + 24, by + 34, "Explore products and services", 17, ON_DARK, 600))
    b.append(arrow(PAD + 24 + text_width("Explore products and services", 17, 600) + 12, by + 29, ON_DARK))
    b.append(rect(PAD + 354, by, 210, 56, RED_HOVER, 2))
    b.append(text(PAD + 378, by + 34, "Hover state", 17, ON_DARK, 600))
    b.append(arrow(PAD + 378 + text_width("Hover state", 17, 600) + 12, by + 29, ON_DARK))
    b.append(rect(PAD + 588, by, 270, 56, INK, 2))
    b.append(text(PAD + 612, by + 34, "Could not open. Try again", 17, ON_DARK, 600))
    b.append(rect(PAD + 882, by, 330, 56, BG_WARM, 2, LINE))
    b.append(text(PAD + 906, by + 34, "Loading: spinner + “Opening”", 17, INK, 600))
    s, ny = block(PAD, by + 92, ".btn — padding 16 px 24 px, radius 2 px, gap 8 px, weight 600, 17 px. Hover: --accent-hover. Press: scale 0.97. Arrow moves 2 px. States: loading, success, error. Focus ring: 2 px solid --accent, offset 3 px.", gw, 15, INK_SOFT)
    b.append(s)
    y = ny + 40

    # ---- Text link and badges
    b.append(section_title(PAD, y, "Text link and badges", "Links and small tags."))
    ly = y + 80
    b.append(text(PAD, ly, "Discover mobility", 17, INK, 400))
    b.append(arrow(PAD + text_width("Discover mobility", 17, 400) + 12, ly - 5, INK))
    b.append(line(PAD, ly + 12, PAD + 200, ly + 12, LINE))
    b.append(text(PAD + 240, ly, "Read the release", 17, RED, 400))
    b.append(arrow(PAD + 240 + text_width("Read the release", 17, 400) + 12, ly - 5, RED))
    s, ny = block(PAD, ly + 46, ".text-link — underline 1 px --line, padding-bottom 4 px. Hover / focus: --accent. Arrow moves 2 px on hover.", gw, 15, INK_SOFT)
    b.append(s)

    # badges: one default on cream, four on a dark strip (as they appear on dark bands)
    dy = ny + 24
    w0 = text_width("Our responsibility".upper(), 13, 600) + 28
    b.append(rect(PAD, dy, w0, 28, "transparent", 999, LINE))
    b.append(text(PAD + 14, dy + 19, "Our responsibility", 13, INK, 600, 0.78, upper=True))
    b.append(text(PAD + w0 + 12, dy + 19, ".badge (default)", 13, INK_SOFT))
    dy += 46
    b.append(rect(PAD, dy, gw, 84, DARK, 16))
    badges = [("Latest", RED, RED, ON_DARK, "badge-accent"), ("Financial results", TERRA, TERRA, INK, "badge-warm"), ("Bosch India", OXBLOOD2, OXBLOOD2, ON_DARK, "badge-oxblood"), ("Quarter 02 FY 2026–27", "rgba(255,255,255,0.06)", "rgba(255,255,255,0.28)", ON_DARK_SOFT, "badge-ghost")]
    bx = PAD + 24
    for name, fill, stroke, col, cls in badges:
        w = text_width(name.upper(), 13, 600) + 28
        b.append(rect(bx, dy + 16, w, 28, fill, 999, stroke))
        b.append(text(bx + 14, dy + 35, name, 13, col, 600, 0.78, upper=True))
        b.append(text(bx, dy + 68, "." + cls, 13, ON_DARK_SOFT))
        bx += w + 22
    s, ny = block(PAD, dy + 84 + 30, ".badge — 13 px, weight 600, uppercase, tracking 0.06em, padding 4 px 8 px, radius 999 px, border 1 px --line. Gap 8 px inside .badge-row.", gw, 15, INK_SOFT)
    b.append(s)
    y = ny + 40

    # ---- Card
    b.append(section_title(PAD, y, "Card", "Products and services."))
    cy = y + 76
    cw = (gw - 48) / 3
    cards = [("01", "Mobility", "Parts, services and solutions for cars and commercial vehicles.", "Discover mobility"),
             ("02", "At home", "Home appliances and tools that make daily life simpler.", "Discover home"),
             ("03", "Industry and trades", "Power tools, drive and control technology for industry and trades.", "Discover industry")]
    bottom = 0
    for i, (num, title, body, link) in enumerate(cards):
        cx = PAD + i * (cw + 24)
        b.append(rect(cx, cy, cw, 190, BG_WARM, 16))
        b.append(rect(cx + 16, cy + 16, 46, 28, TERRA, 999))
        b.append(text(cx + 28, cy + 36, num, 13, INK, 600, 0.78))
        b.append(text(cx + 16, cy + 160, "Image 16 / 10 here", 13, INK_SOFT, 600, 0.78, upper=True, opacity=0.55))
        b.append(text(cx, cy + 228, title, 30, INK, 600, -0.6))
        s, ny = block(cx, cy + 262, body, cw, 17, INK_SOFT, 400, 1.5)
        b.append(s)
        b.append(text(cx, ny + 14, link, 17, INK, 600))
        b.append(arrow(cx + text_width(link, 17, 600) + 12, ny + 9, INK))
        bottom = max(bottom, ny + 30)
    s, ny = block(PAD, bottom + 16, "Card: .card + .card-link (grid span 4, 3 cards on desktop, stack on phone). Media: .card-media, radius 16 px, 16/10 image, zoom 1.05 on hover, 600 ms. Index badge top-left 16 px. Title: --fs-heading. Hover title: --accent.", gw, 15, INK_SOFT)
    b.append(s)
    y = ny + 40

    # ---- Dark band parts
    b.append(section_title(PAD, y, "Dark band parts", "Ticker, at a glance, milestone and footer."))
    dy = y + 76
    b.append(rect(PAD, dy, gw, 48, OXBLOOD, 0))
    tx = PAD + 24
    for t in ["Invented for life", "Bosch in India", "Since 1922", "Mobility", "At home", "Industry and trades"]:
        tw_ = text_width(t.upper(), 13, 600)
        b.append(text(tx, dy + 30, t, 13, ON_DARK_WARM, 600, 0.78, upper=True))
        tx += tw_ + 24
        b.append(f'<circle cx="{tx + 3}" cy="{dy + 25}" r="3" fill="{TERRA}"/>')
        tx += 6 + 34
    b.append(text(PAD, dy + 72, ".ticker — --oxblood background, --on-dark-warm text, 6 px terracotta dots, 13 px uppercase. Scrolls 30 s linear infinite; static with reduced motion.", 13, INK_SOFT))
    dy += 108

    b.append(rect(PAD, dy, gw, 150, DARK, 16))
    b.append(text(PAD + 24, dy + 38, "BOSCH IN INDIA AT A GLANCE", 13, ON_DARK_SOFT, 600, 0.78))
    stats = [("1922", "Started in India"), ("₹20,035 cr", "Revenue, FY 2025–26"), ("37,131", "Associates, March 2026"), ("7", "Development and application centers")]
    sxp = PAD + 24
    for num, cap in stats:
        b.append(text(sxp, dy + 92, num, 36, ON_DARK, 600, -0.72))
        b.append(text(sxp, dy + 122, cap, 13, ON_DARK_SOFT))
        sxp += 310
    b.append(text(PAD, dy + 174, ".hero-glance / .glance-stat — section that rises in as the hero turns cream. Numbers: --fs-stat, weight 600. Captions: 13 px. Note: audited results FY 2025–26; associate count excludes BSH Home Appliances.", 13, INK_SOFT))
    dy += 216

    b.append(line(PAD, dy, W - PAD, dy, LINE))
    b.append(text(PAD, dy + 44, "1922", 36, RED, 600, -0.72))
    b.append(text(PAD + 190, dy + 40, "Bosch comes to India", 17, INK, 600))
    b.append(text(PAD + 560, dy + 40, "Bosch signs an agreement with Illies & Co. to sell its products in India.", 17, INK_SOFT))
    b.append(line(PAD, dy + 70, W - PAD, dy + 70, LINE))
    b.append(text(PAD, dy + 102, ".milestone — year (--fs-heading, --accent) · title (17 px, 600) · text (--ink-soft). Border --line top and bottom, padding 24 px 0, 3 columns 2 / 4 / 6 with 24 px gap.", 13, INK_SOFT))
    dy += 140

    b.append(rect(PAD, dy, gw, 110, DARK, 0))
    b.append(text(PAD + 24, dy + 44, "Bosch Limited, India", 17, ON_DARK, 600))
    b.append(text(PAD + 24, dy + 70, "Invented for life.", 13, ON_DARK_SOFT))
    b.append(text(W - PAD - 24, dy + 44, "Annual Report 2025–26   ·   Our company   ·   Contact   ·   Our store", 13, ON_DARK, 400, 0, "end"))
    b.append(text(PAD, dy + 138, ".site-footer — --dark background, --on-dark text, padding 96 px top / 48 px bottom. Legal line: 13 px --on-dark-soft.", 13, INK_SOFT))
    finish("03-components.svg", "Design system 03 — Components", b, dy + 180)


# ---------------------------------------------------------------- Board 04
def board_04():
    b = [header("Rules, files and page map", 4, TOTAL, "What the rules are, where each part lives, and what the website contains.")]
    gw = W - PAD * 2
    y = 240

    b.append(section_title(PAD, y, "Rules", "Seven rules for every page."))
    rules = [
        "Use tokens, not raw values.",
        "Use one accent colour. Do not add a second accent.",
        "Keep text contrast at 4.5:1 or more.",
        "Show a visible focus ring on every link and button.",
        "Every image has alt text. Decorative images are hidden from screen readers.",
        "All motion has a static version for users who ask for reduced motion.",
        "On phones, content stacks in one column.",
    ]
    ry = y + 74
    for i, r in enumerate(rules, 1):
        b.append(text(PAD, ry, f"{i:02d}", 17, RED, 600))
        b.append(text(PAD + 44, ry, r, 17, INK))
        ry += 32

    y = ry + 36
    left_w = 560

    # ---- Files (left)
    b.append(section_title(PAD, y, "Files", "Six files in the repo."))
    files = [
        ("styles.css", "Tokens and all component styles"),
        ("index.html", "One-page markup"),
        ("app.js", "Scroll story, reveal, CTA states, grid overlay"),
        ("hero3d.js", "Three.js card fan in the hero (loads late, pauses off screen)"),
        ("design-tokens.json", "Same tokens as JSON for Figma Tokens Studio"),
        ("DESIGN-SYSTEM.md", "This document, text version"),
    ]
    fy = y + 72
    b.append(text(PAD, fy, "File", 13, INK_SOFT, 600, 0.78, upper=True))
    b.append(text(PAD + 200, fy, "Role", 13, INK_SOFT, 600, 0.78, upper=True))
    fy += 16
    b.append(line(PAD, fy, PAD + left_w, fy, LINE))
    fy += 32
    for f, role in files:
        b.append(text(PAD, fy, f, 15, INK, 600))
        s, ny = block(PAD + 200, fy, role, left_w - 200, 15, INK_SOFT, 400, 1.45)
        b.append(s)
        fy = max(fy + 26, ny) + 8
    b.append(text(PAD, fy + 18, "Tech: plain HTML, CSS and JavaScript. No build step, no framework, no server.", 15, INK, 600))
    b.append(text(PAD, fy + 44, "Font: Inter (variable, local woff2). 3D: three.module.min.js (local). Both in assets/.", 15, INK_SOFT))

    b.append(text(PAD, fy + 98, "How to add a page or component", 17, INK, 600))
    steps = [
        "Pick tokens from this document. Do not make new values.",
        "Reuse the grid classes and spacing steps.",
        "Build from an existing component before making a new one.",
        "Check desktop (1440 px) and phone (390 px).",
        "Check keyboard focus and reduced motion.",
        "Add the new part to this document.",
    ]
    sy = fy + 128
    for i, s in enumerate(steps, 1):
        b.append(text(PAD, sy, f"{i}.", 15, INK_SOFT, 600))
        b.append(text(PAD + 24, sy, s, 15, INK))
        sy += 26

    # ---- Page map (right)
    rx = PAD + left_w + 80
    rw = W - PAD - rx
    b.append(section_title(rx, y, "Page map", "The one-page website."))
    sections = [
        ("Header (dark, on hero)", "Bosch logo, 5 links: Products and services, News, Careers, History, Contact. 13 px uppercase, gap 24 px."),
        ("Hero (sticky, 150vh stage)", "Label “Bosch in India”, display “Invented for life.”, lede, red CTA button, Scroll cue. Background goes dark to cream as you scroll. 3D glass card fan (5 images) plus still fallback."),
        ("At a glance (in hero)", "4 real numbers: 1922; ₹20,035 cr revenue FY 2025–26; 37,131 associates (March 2026); 7 development and application centers. Plus “What’s new” row with 3 press releases (7680, 7616, 7809)."),
        ("What we make (cream)", "3 cards: Mobility, At home, Industry and trades. Each links to the official Bosch India page."),
        ("Ticker (oxblood)", "6 phrases: Invented for life · Bosch in India · Since 1922 · Mobility · At home · Industry and trades."),
        ("News (pinned dark band)", "3 panels: Q2 FY 2026–27 results (press 8256); Q1 FY 2026–27 profit before tax 16.1% (8129); MLFF tolling (7936)."),
        ("History (cream)", "Milestones: 1922, 1951, 1954, 2008, 2014, 2026. Two links: Bosch India history page, 2026 joint venture release (7616)."),
        ("Careers (warm)", "Heading, text, 2 links (Careers, Our responsibility), 1 image, badges."),
        ("Footer (dark)", "Bosch Limited, India; links: Annual Report 2025–26, Our company, Contact, Our store; concept note."),
    ]
    ry = y + 72
    for name, desc in sections:
        b.append(rect(rx, ry - 11, 6, 6, RED, 3))
        b.append(text(rx + 18, ry - 2, name, 15, INK, 600))
        s, ny = block(rx + 18, ry + 22, desc, rw - 18, 13, INK_SOFT, 400, 1.5)
        b.append(s)
        ry = ny + 16

    y = max(sy, ry) + 44
    b.append(line(PAD, y, W - PAD, y, LINE))
    y += 46
    b.append(section_title(PAD, y, "Content facts", "Numbers and news come from public Bosch sources."))
    facts = [
        ("At a glance", "1922 — Bosch starts to sell its products in India.  ₹20,035 cr — revenue from operations, FY 2025–26, Bosch Limited.  37,131 — associates across Bosch India, March 2026 (excludes BSH Home Appliances).  7 — development and application centers in India.  Note: audited results for FY 2025–26."),
        ("What’s new", "Press 7680 — Bosch Limited to acquire Bosch Chassis Systems India (Corporate news).  Press 7616 — Bosch and Tata AutoComp e-mobility joint venture (E-mobility).  Press 7809 — Bosch, Brakes India and Wheels India joint venture (Commercial vehicles)."),
        ("News panels", "Press 8256 — Quarter 02 FY 2026–27 financial results.  Press 8129 — Profit before tax at 16.1% of total revenue from operations, Q1 FY 2026–27.  Press 7936 — MLFF tolling with IDFC FIRST Bank, digital public infrastructure."),
        ("History", "1922 Illies & Co. agreement · 1951 first licence with Mico · 1954 first stake (~9%) in Mico · 2008 company becomes Bosch Limited · 2014 Research & Technology Center in Bengaluru · 2026 Tata AutoComp joint venture for eAxles and electric motors."),
        ("Brand note", "Bosch owns the name and logo. This is a concept, not an official page. Do not use in production without Bosch approval."),
    ]
    fy = y + 76
    for name, body in facts:
        b.append(text(PAD, fy, name, 15, INK, 600))
        s, ny = block(PAD + 200, fy, body, gw - 200, 15, INK_SOFT, 400, 1.5)
        b.append(s)
        fy = ny + 16
    finish("04-rules-files-page-map.svg", "Design system 04 — Rules, files and page map", b, fy + 20)


# ---------------------------------------------------------------- Board 05
def board_05():
    b = [header("Pitch notes for the company", 5, TOTAL, "Short pitch, common questions and next steps.")]
    gw = W - PAD * 2
    y = 250
    b.append(section_title(PAD, y, "Short pitch (about 60 seconds)", "One design system for the home page."))

    quote = (
        "We built one design system for the Bosch in India home page. It stores every colour, "
        "type size, spacing step, grid rule and motion timing in one file. Every new page reuses "
        "the same parts, so the brand stays consistent and pages ship faster. It also meets "
        "accessibility rules by default: contrast, keyboard focus and reduced motion. It is plain "
        "HTML and CSS. It needs no server and no licence. Today it runs on free static hosting."
    )
    qy = y + 82
    q_w = gw - 300
    q_lines = wrap(quote, q_w - 80, 22, 400)
    q_h = 48 + len(q_lines) * 34 + 8
    b.append(rect(PAD, qy - 30, q_w, q_h, BG_WARM, 16))
    b.append(rect(PAD, qy - 30, 4, q_h, RED, 2))
    s, _ = block(PAD + 40, qy + 4, quote, q_w - 80, 22, INK, 400, 1.55)
    b.append(s)

    y = qy + q_h + 46
    b.append(section_title(PAD, y, "Common questions", "Answers for the team."))
    qa = [
        ("Do we need a server?", "No. The design system is a set of files. The website only needs a static host (any web server that sends files)."),
        ("Is it a backend or a database?", "No. It has no data and no login."),
        ("What do we need to run it?", "A repository, a static host and the :root tokens file. Optional: a Figma library and a docs page."),
        ("How does it save money?", "One change to a token updates every page. New pages start from ready parts. Fewer design reviews and fewer bugs."),
        ("How does it help the brand?", "One red accent, one warm palette, one type scale and one grid on every screen."),
        ("What comes next?", "Move the tokens into a shared library, add the rest of the main pages, and link Figma components to the code."),
    ]
    qw = (gw - 24) / 2
    qyy = y + 80
    for i, (q, a) in enumerate(qa):
        cx = PAD + (i % 2) * (qw + 24)
        cy = qyy + (i // 2) * 138
        b.append(rect(cx, cy, qw, 118, BG_WARM, 16))
        b.append(text(cx + 24, cy + 38, q, 17, INK, 600))
        s, _ = block(cx + 24, cy + 66, a, qw - 48, 15, INK_SOFT, 400, 1.45)
        b.append(s)
    finish("05-pitch-notes.svg", "Design system 05 — Pitch notes", b, qyy + 3 * 138 + 24)


if __name__ == "__main__":
    board_01()
    board_02()
    board_03()
    board_04()
    board_05()
