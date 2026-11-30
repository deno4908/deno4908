"""Small, dependency-free SVG helpers shared by the profile panels."""

from html import escape

WIDTH = 1200
BG = "#080d1b"
PANEL = "#101a2c"
LINE = "#283751"
WHITE = "#ecf4ff"
MUTED = "#92a6c4"
CYAN = "#67e8f9"
PURPLE = "#b798ff"
GREEN = "#87f5c6"
FONT = "Arial, Helvetica, sans-serif"
MONO = "Consolas, 'Courier New', monospace"


def text(x, y, value, size=18, color=WHITE, weight=400, anchor="start", mono=False, extra=""):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}" '
            f'font-family="{MONO if mono else FONT}" {extra}>{escape(str(value))}</text>')


def rect(x, y, width, height, fill=PANEL, stroke=LINE, radius=18, extra=""):
    return (f'<rect x="{x}" y="{y}" width="{width}" height="{height}" '
            f'rx="{radius}" fill="{fill}" stroke="{stroke}" {extra}/>')


def pill(x, y, label, color=CYAN, width=None):
    width = width or len(label) * 8 + 28
    return (rect(x, y, width, 30, "#101e31", color, 15, 'stroke-opacity=".45"')
            + text(x + width / 2, y + 20, label, 12, color, 600, "middle", mono=True))


def heading(kicker, title, note=""):
    return (text(44, 42, kicker, 12, CYAN, 600, mono=True, extra='letter-spacing="2.4"')
            + text(44, 86, title, 30, WHITE, 700)
            + (text(1156, 42, note, 11, MUTED, anchor="end", mono=True) if note else ""))


def svg(height, body, title, description):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1200" height="{height}" viewBox="0 0 1200 {height}" role="img" aria-labelledby="title desc">
<title id="title">{escape(title)}</title>
<desc id="desc">{escape(description)}</desc>
<defs>
  <linearGradient id="aurora" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{CYAN}"/><stop offset=".5" stop-color="{PURPLE}"/><stop offset="1" stop-color="{GREEN}"/></linearGradient>
  <radialGradient id="glow"><stop stop-color="{PURPLE}" stop-opacity=".2"/><stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/></radialGradient>
  <radialGradient id="cyan-glow"><stop stop-color="{CYAN}" stop-opacity=".14"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
  <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{LINE}" stroke-width=".7" opacity=".35"/></pattern>
  <clipPath id="bounds"><rect x="1" y="1" width="1198" height="{height - 2}" rx="24"/></clipPath>
</defs>
<style>
  .float{{animation:float 7s ease-in-out infinite}}
  .pulse{{animation:pulse 4s ease-in-out infinite}}
  .flow{{stroke-dasharray:7 12;animation:flow 12s linear infinite}}
  .blink{{animation:blink 1.5s step-end infinite}}
  @keyframes float{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-7px)}}}}
  @keyframes pulse{{0%,100%{{opacity:.45}}50%{{opacity:1}}}}
  @keyframes flow{{to{{stroke-dashoffset:-190}}}}
  @keyframes blink{{50%{{opacity:0}}}}
  @media (prefers-reduced-motion:reduce){{.float,.pulse,.flow,.blink{{animation:none}}}}
</style>
<g clip-path="url(#bounds)">
<rect width="1200" height="{height}" fill="{BG}"/>
<rect width="1200" height="{height}" fill="url(#grid)"/>
<ellipse cx="1060" cy="30" rx="500" ry="340" fill="url(#glow)"/>
<ellipse cx="100" cy="{height}" rx="440" ry="260" fill="url(#cyan-glow)"/>
{body}
</g>
<rect x="1" y="1" width="1198" height="{height - 2}" rx="24" fill="none" stroke="{LINE}"/>
</svg>
'''
