"""Dependency-free SVG primitives, orbital animations, and vector icons."""

from html import escape

WIDTH = 1200

# Exact deep-space palette matched to the reference orbital aesthetic
BG = "#080c18"
WELL = "#050811"
PANEL = "#0c1222"
PANEL_ALT = "#10182c"
LINE = "#19233c"
DASH = "#1c2742"
WHITE = "#edf4ff"
MUTED = "#6e7d96"
DIM = "#46536b"

# Restrained semantic accents (no neon rainbow glow)
BLUE = "#58a6ff"
INDIGO = "#6878c6"
GOLD = "#f1e05a"
EMERALD = "#3fb950"
ORANGE = "#da5b0b"

# Backward-compatible aliases
CYAN = BLUE
PURPLE = INDIGO
GREEN = EMERALD
AMBER = GOLD
SILVER = "#9aa8c2"

FONT = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = FONT

LANG_COLORS = {
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "Python": "#3572a5",
    "Jupyter Notebook": "#da5b0b",
    "HTML": "#e34c26",
    "CSS": "#5686c2",
    "PLpgSQL": "#4a82b0",
    "Solidity": "#8b95b8",
    "C#": "#3fb950",
    "C++": "#cf6a76",
    "C": "#8b9bb4",
    "Java": "#d29922",
    "Shell": "#3fb950",
    "Open source": "#6878c6",
}

_STARS = (
    (78, 34, 1.0, .24, 0),
    (214, 62, 1.2, .18, 1.4),
    (388, 28, .9, .28, 2.7),
    (532, 54, 1.1, .20, .8),
    (718, 36, 1.3, .26, 3.1),
    (894, 66, .9, .18, 1.9),
    (1068, 32, 1.1, .25, 4.0),
    (1142, 88, 1.0, .20, 2.2),
    (96, 196, 1.1, .22, 3.5),
    (342, 168, .9, .16, 1.1),
    (664, 148, 1.0, .18, 2.9),
    (1118, 224, 1.2, .22, .5),
    (64, 382, 1.0, .18, 2.4),
    (448, 412, 1.1, .20, 1.7),
    (812, 438, .9, .16, 3.8),
    (1134, 404, 1.1, .24, 1.2),
)


def lang_color(name, fallback=INDIGO):
    return LANG_COLORS.get(name, fallback)


def text(x, y, value, size=16, color=WHITE, weight=500, anchor="start", mono=True, extra=""):
    family = MONO if mono else SANS
    return (f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}" '
            f'font-family="{family}" {extra}>{escape(str(value))}</text>')


def rect(x, y, width, height, fill=PANEL, stroke=LINE, radius=16, extra=""):
    return (f'<rect x="{x}" y="{y}" width="{width}" height="{height}" '
            f'rx="{radius}" fill="{fill}" stroke="{stroke}" {extra}/>')


def pill(x, y, label, color=BLUE, width=None):
    width = width or len(label) * 8 + 28
    return (rect(x, y, width, 28, BG, color, 14, f'fill-opacity=".6" stroke-opacity=".42"')
            + text(x + width / 2, y + 18.5, label, 11.5, color, 600, "middle", mono=True))


def dashed_rule(y=108, x1=58, x2=1142):
    return (f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" '
            f'stroke="{DASH}" stroke-width="1.5" stroke-dasharray="9 15" stroke-linecap="round"/>')


def heading(kicker, title, note="", divider=True):
    out = text(48, 40, kicker.upper(), 12, MUTED, 600, mono=True, extra='letter-spacing="3.2"')
    out += text(48, 80, title, 29, WHITE, 600, mono=True)
    if note:
        out += text(1152, 40, note.upper(), 10.5, DIM, 500, anchor="end", mono=True, extra='letter-spacing="1.8"')
    if divider:
        out += dashed_rule(108)
    return out


def lang_icon(name, cx, cy, scale=1.0, color=None):
    """Render a clean vector emblem for programming languages centered at (cx, cy)."""
    tone = color or lang_color(name)
    transform = f'transform="translate({cx} {cy}) scale({scale:.3f})"'
    if name == "JavaScript":
        return (
            f'<g {transform} aria-hidden="true">'
            f'<rect x="-15" y="-15" width="30" height="30" rx="4" fill="{tone}"/>'
            f'<text x="11" y="11" fill="{BG}" font-size="14.5" font-weight="800" '
            f'text-anchor="end" font-family="{SANS}">JS</text>'
            f'</g>'
        )
    if name == "TypeScript":
        return (
            f'<g {transform} aria-hidden="true">'
            f'<rect x="-15" y="-15" width="30" height="30" rx="4" fill="{tone}"/>'
            f'<text x="11.5" y="11" fill="{WHITE}" font-size="14" font-weight="800" '
            f'text-anchor="end" font-family="{SANS}">TS</text>'
            f'</g>'
        )
    if name == "Python":
        return (
            f'<g {transform} aria-hidden="true">'
            # Top/left snake + bottom/right snake stylized cleanly in 32x32 space
            f'<path d="M-1 -14c-6 0-6 2.8-6 5.5v2.5h6.5v1.3H-10c-3.2 0-5.5 2.3-5.5 6.2s2.1 6 5 6h2.7v-3.2c0-2.8 2.2-5 5-5h6.8c2.4 0 4.3-1.9 4.3-4.3v-4.5C8.3-12.2 5.3-14-1-14z" fill="{tone}"/>'
            f'<circle cx="-3.6" cy="-10.3" r="1.25" fill="{BG}"/>'
            f'<path d="M1 14c6 0 6-2.8 6-5.5V6H.5V4.7H10c3.2 0 5.5-2.3 5.5-6.2s-2.1-6-5-6H7.8v3.2c0 2.8-2.2 5-5 5h-6.8c-2.4 0-4.3 1.9-4.3 4.3v4.5C-8.3 12.2-5.3 14 1 14z" fill="{tone}" fill-opacity=".82"/>'
            f'<circle cx="3.6" cy="10.3" r="1.25" fill="{BG}"/>'
            f'</g>'
        )
    if name == "Jupyter Notebook":
        return (
            f'<g {transform} aria-hidden="true">'
            f'<ellipse cx="0" cy="0" rx="14" ry="5.5" transform="rotate(-22)" fill="none" stroke="{tone}" stroke-width="2.3"/>'
            f'<circle cx="9.5" cy="-10.5" r="2.4" fill="{tone}"/>'
            f'<circle cx="-11" cy="9.5" r="2.9" fill="{tone}" fill-opacity=".85"/>'
            f'<circle cx="-8.5" cy="-9" r="1.7" fill="{MUTED}"/>'
            f'</g>'
        )
    if name == "HTML":
        return (
            f'<g {transform} aria-hidden="true" fill="none" stroke="{tone}" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="M-6 -7l-7 7 7 7M6 -7l7 7-7 7M2.5 -10l-5 20"/>'
            f'</g>'
        )
    if name == "CSS":
        return (
            f'<g {transform} aria-hidden="true" fill="none" stroke="{tone}" stroke-width="2.1" stroke-linecap="round">'
            f'<path d="M-5 -10l-3 20M5 -10l-3 20M-11 -4h21M-12 4h21"/>'
            f'</g>'
        )
    if name == "PLpgSQL":
        return (
            f'<g {transform} aria-hidden="true" fill="none" stroke="{tone}" stroke-width="2">'
            f'<ellipse cx="0" cy="-8" rx="10" ry="4"/>'
            f'<path d="M-10 -8v8c0 2.2 4.5 4 10 4s10-1.8 10-4v-8"/>'
            f'<path d="M-10 0v8c0 2.2 4.5 4 10 4s10-1.8 10-4V0"/>'
            f'</g>'
        )
    if name == "Solidity":
        return (
            f'<g {transform} aria-hidden="true" fill="{tone}">'
            f'<polygon points="0,-14 10,-2 0,3 -10,-2" fill-opacity=".95"/>'
            f'<polygon points="0,14 10,1 0,6 -10,1" fill-opacity=".68"/>'
            f'</g>'
        )
    # Default rounded-square monogram badge (matches the [OP] emblem in the reference)
    code = name[:2].upper()
    return (
        f'<g {transform} aria-hidden="true">'
        f'<rect x="-14" y="-14" width="28" height="28" rx="6.5" fill="{tone}" fill-opacity=".12" '
        f'stroke="{tone}" stroke-opacity=".75" stroke-width="1.6"/>'
        f'<text x="0" y="4.2" fill="{tone}" font-size="11.5" font-weight="700" '
        f'text-anchor="middle" font-family="{MONO}">{escape(code)}</text>'
        f'</g>'
    )


def orbital_node(cx, cy, radius, color, icon_name, clockwise=True, icon_scale=1.0, delay=0.0):
    """Render a translucent planetary node with rotating outer dashed orbit ring, orbiting moon, and center icon."""
    orbit_r = radius + max(11, round(radius * .22))
    spin_class = "orbit-cw" if clockwise else "orbit-ccw"
    dash = "16 12" if radius >= 60 else "13 10"
    moon_r = 2.6 if radius >= 40 else 2.2
    return (
        f'<g class="float" style="animation-delay:{delay:.1f}s">'
        f'<g transform="translate({cx} {cy})">'
        f'<g class="{spin_class}" style="animation-delay:{delay:.1f}s">'
        f'<circle r="{orbit_r}" fill="none" stroke="{color}" stroke-opacity=".38" '
        f'stroke-width="1.2" stroke-dasharray="{dash}"/>'
        f'<circle cx="{orbit_r}" cy="0" r="{moon_r}" fill="{color}" opacity=".9"/>'
        f'<circle cx="{orbit_r}" cy="0" r="{moon_r + 2.2:.1f}" fill="{color}" opacity=".22"/>'
        f'</g>'
        f'</g>'
        f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="{BG}"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="{color}" fill-opacity=".19" '
        f'stroke="{color}" stroke-opacity=".82" stroke-width="1.4"/>'
        + lang_icon(icon_name, cx, cy, scale=icon_scale, color=color)
        + '</g>'
    )


def _starfield(height):
    out = '<g aria-hidden="true">'
    for x, y, r, opacity, delay in _STARS:
        if y < height - 18:
            out += (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{MUTED}" opacity="{opacity}" '
                    f'class="twinkle" style="animation-delay:-{delay}s"/>')
    # Occasional subtle shooting star gliding across the deep-space backdrop
    sy = min(130, round(height * .32))
    out += (f'<g class="comet">'
            f'<line x1="0" y1="0" x2="72" y2="20" stroke="url(#comet-grad)" stroke-width="1.4" stroke-linecap="round"/>'
            f'<circle cx="72" cy="20" r="1.8" fill="{WHITE}"/>'
            f'</g>')
    return out + '</g>'


def svg(height, body, title, description):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1200" height="{height}" viewBox="0 0 1200 {height}" role="img" aria-labelledby="title desc">
<title id="title">{escape(title)}</title>
<desc id="desc">{escape(description)}</desc>
<defs>
  <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0"><stop stop-color="{BLUE}"/><stop offset=".5" stop-color="{INDIGO}"/><stop offset="1" stop-color="{GOLD}"/></linearGradient>
  <linearGradient id="comet-grad" x1="0" y1="0" x2="1" y2="0"><stop stop-color="{BLUE}" stop-opacity="0"/><stop offset="1" stop-color="{WHITE}" stop-opacity=".85"/></linearGradient>
  <radialGradient id="nebula"><stop stop-color="#1d2d50" stop-opacity=".24"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></radialGradient>
  <clipPath id="bounds"><rect x="1" y="1" width="1198" height="{height - 2}" rx="18"/></clipPath>
</defs>
<style>
  .float{{animation:float 6.5s ease-in-out infinite}}
  .pulse{{animation:pulse 3.2s ease-in-out infinite}}
  .twinkle{{animation:twinkle 4.5s ease-in-out infinite}}
  .flow{{stroke-dasharray:4 9;animation:flow 9s linear infinite}}
  .orbit-cw{{transform-box:fill-box;transform-origin:center;animation:spin-cw 20s linear infinite}}
  .orbit-ccw{{transform-box:fill-box;transform-origin:center;animation:spin-ccw 16s linear infinite}}
  .radar-ping{{transform-box:fill-box;transform-origin:center;animation:radar-ping 2.8s cubic-bezier(0,.2,.8,1) infinite}}
  .comet{{opacity:0;animation:comet 11s ease-in-out infinite}}
  .blink{{animation:blink 1.1s step-end infinite}}
  @keyframes float{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-5px)}}}}
  @keyframes pulse{{0%,100%{{opacity:.38}}50%{{opacity:1}}}}
  @keyframes twinkle{{0%,100%{{opacity:.12}}50%{{opacity:.52}}}}
  @keyframes flow{{to{{stroke-dashoffset:-156}}}}
  @keyframes spin-cw{{to{{transform:rotate(360deg)}}}}
  @keyframes spin-ccw{{to{{transform:rotate(-360deg)}}}}
  @keyframes radar-ping{{0%{{transform:scale(.6);opacity:.8}}75%,100%{{transform:scale(3.1);opacity:0}}}}
  @keyframes comet{{0%,78%{{opacity:0;transform:translate(160px,22px)}}82%{{opacity:.65}}91%{{opacity:.55}}96%,100%{{opacity:0;transform:translate(1060px,250px)}}}}
  @keyframes blink{{50%{{opacity:0}}}}
  @media (prefers-reduced-motion:reduce){{.float,.pulse,.twinkle,.flow,.orbit-cw,.orbit-ccw,.radar-ping,.comet,.blink{{animation:none}}.comet{{display:none}}}}
</style>
<g clip-path="url(#bounds)">
<rect width="1200" height="{height}" fill="{BG}"/>
<ellipse cx="600" cy="{round(height * .55)}" rx="520" ry="{round(height * .48)}" fill="url(#nebula)"/>
{_starfield(height)}
{body}
</g>
<rect x="1" y="1" width="1198" height="{height - 2}" rx="18" fill="none" stroke="{LINE}" stroke-width="1.2"/>
</svg>
'''
