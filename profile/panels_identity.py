"""Orbital deep-space identity, focus, tech stack, and social panels."""

from html import escape
from pathlib import Path
import unicodedata

from PIL import Image

from svg_common import (
    BLUE,
    DASH,
    DIM,
    EMERALD,
    GOLD,
    INDIGO,
    LINE,
    MUTED,
    PANEL,
    WELL,
    WHITE,
    dashed_rule,
    heading,
    lang_color,
    orbital_node,
    pill,
    rect,
    svg,
    text,
)


_GLYPHS = {
    "A": (
        " █████╗ ",
        "██╔══██╗",
        "███████║",
        "██╔══██║",
        "██║  ██║",
        "╚═╝  ╚═╝",
    ),
    "B": (
        "██████╗ ",
        "██╔══██╗",
        "██████╔╝",
        "██╔══██╗",
        "██████╔╝",
        "╚═════╝ ",
    ),
    "C": (
        " ██████╗",
        "██╔════╝",
        "██║     ",
        "██║     ",
        "╚██████╗",
        " ╚═════╝",
    ),
    "D": (
        "██████╗ ",
        "██╔══██╗",
        "██║  ██║",
        "██║  ██║",
        "██████╔╝",
        "╚═════╝ ",
    ),
    "E": (
        "███████╗",
        "██╔════╝",
        "█████╗  ",
        "██╔══╝  ",
        "███████╗",
        "╚══════╝",
    ),
    "F": (
        "███████╗",
        "██╔════╝",
        "█████╗  ",
        "██╔══╝  ",
        "██║     ",
        "╚═╝     ",
    ),
    "G": (
        " ██████╗ ",
        "██╔════╝ ",
        "██║  ███╗",
        "██║   ██║",
        "╚██████╔╝",
        " ╚═════╝ ",
    ),
    "H": (
        "██╗  ██╗",
        "██║  ██║",
        "███████║",
        "██╔══██║",
        "██║  ██║",
        "╚═╝  ╚═╝",
    ),
    "I": (
        "██╗",
        "██║",
        "██║",
        "██║",
        "██║",
        "╚═╝",
    ),
    "J": (
        "     ██╗",
        "     ██║",
        "     ██║",
        "██   ██║",
        "╚█████╔╝",
        " ╚════╝ ",
    ),
    "K": (
        "██╗  ██╗",
        "██║ ██╔╝",
        "█████╔╝ ",
        "██╔═██╗ ",
        "██║  ██╗",
        "╚═╝  ╚═╝",
    ),
    "L": (
        "██╗     ",
        "██║     ",
        "██║     ",
        "██║     ",
        "███████╗",
        "╚══════╝",
    ),
    "M": (
        "███╗   ███╗",
        "████╗ ████║",
        "██╔████╔██║",
        "██║╚██╔╝██║",
        "██║ ╚═╝ ██║",
        "╚═╝     ╚═╝",
    ),
    "N": (
        "███╗   ██╗",
        "████╗  ██║",
        "██╔██╗ ██║",
        "██║╚██╗██║",
        "██║ ╚████║",
        "╚═╝  ╚═══╝",
    ),
    "O": (
        " ██████╗ ",
        "██╔═══██╗",
        "██║   ██║",
        "██║   ██║",
        "╚██████╔╝",
        " ╚═════╝ ",
    ),
    "P": (
        "██████╗ ",
        "██╔══██╗",
        "██████╔╝",
        "██╔═══╝ ",
        "██║     ",
        "╚═╝     ",
    ),
    "Q": (
        " ██████╗ ",
        "██╔═══██╗",
        "██║   ██║",
        "██║▄▄ ██║",
        "╚██████╔╝",
        " ╚══▀▀═╝ ",
    ),
    "R": (
        "██████╗ ",
        "██╔══██╗",
        "██████╔╝",
        "██╔══██╗",
        "██║  ██║",
        "╚═╝  ╚═╝",
    ),
    "S": (
        "███████╗",
        "██╔════╝",
        "███████╗",
        "╚════██║",
        "███████║",
        "╚══════╝",
    ),
    "T": (
        "████████╗",
        "╚══██╔══╝",
        "   ██║   ",
        "   ██║   ",
        "   ██║   ",
        "   ╚═╝   ",
    ),
    "U": (
        "██╗   ██╗",
        "██║   ██║",
        "██║   ██║",
        "██║   ██║",
        "╚██████╔╝",
        " ╚═════╝ ",
    ),
    "V": (
        "██╗   ██╗",
        "██║   ██║",
        "██║   ██║",
        "╚██╗ ██╔╝",
        " ╚████╔╝ ",
        "  ╚═══╝  ",
    ),
    "W": (
        "██╗    ██╗",
        "██║    ██║",
        "██║ █╗ ██║",
        "██║███╗██║",
        "╚███╔███╔╝",
        " ╚══╝╚══╝ ",
    ),
    "X": (
        "██╗  ██╗",
        "╚██╗██╔╝",
        " ╚███╔╝ ",
        " ██╔██╗ ",
        "██╔╝ ██╗",
        "╚═╝  ╚═╝",
    ),
    "Y": (
        "██╗   ██╗",
        "╚██╗ ██╔╝",
        " ╚████╔╝ ",
        "  ╚██╔╝  ",
        "   ██║   ",
        "   ╚═╝   ",
    ),
    "Z": (
        "███████╗",
        "╚══███╔╝",
        "  ███╔╝ ",
        " ███╔╝  ",
        "███████╗",
        "╚══════╝",
    ),
    " ": ("  ",) * 6,
    "?": (
        "██████╗ ",
        "╚════██╗",
        "  ▄███╔╝",
        "  ▀▀══╝ ",
        "  ██╗   ",
        "  ╚═╝   ",
    ),
}

_SOLID_CHARS = set("█▀▄")


def _wordmark_rows(value):
    return [" ".join(_GLYPHS.get(char, _GLYPHS["?"])[row] for char in value) for row in range(6)]


def _wordmark(rows, x, y, font_size):
    """Render a crisp two-tone ANSI Shadow ASCII wordmark with guaranteed single-flow alignment."""
    line_step = round(font_size * 1.05, 2)
    body = '<g aria-hidden="true">'
    for row_index, line in enumerate(rows):
        row_y = round(y + row_index * line_step, 2)
        spans = []
        buf = []
        mode = None
        for ch in line:
            kind = "space" if ch == " " else ("face" if ch in _SOLID_CHARS else "shadow")
            if kind != mode and buf:
                chunk = "".join(buf)
                if mode == "face":
                    spans.append(f'<tspan fill="url(#wordmark-face)">{chunk}</tspan>')
                elif mode == "shadow":
                    spans.append(f'<tspan fill="#4c78c2">{chunk}</tspan>')
                else:
                    spans.append(chunk)
                buf = []
            mode = kind
            buf.append(ch)
        if buf:
            chunk = "".join(buf)
            if mode == "face":
                spans.append(f'<tspan fill="url(#wordmark-face)">{chunk}</tspan>')
            elif mode == "shadow":
                spans.append(f'<tspan fill="#4c78c2">{chunk}</tspan>')
            else:
                spans.append(chunk)
        body += (f'<text x="{x}" y="{row_y}" font-size="{font_size}" font-weight="600" '
                 f'text-anchor="start" font-family="ui-monospace, SFMono-Regular, \'SF Mono\', Menlo, Consolas, monospace" '
                 f'xml:space="preserve">{"".join(spans)}</text>')
    return body + '</g>'


def _ascii_avatar(avatar):
    """Sample a square avatar into a 64×36 grid over the #080c18 deep-space backdrop."""
    columns, rows = 64, 36
    with Image.open(avatar) as source:
        rgba = source.convert("RGBA")
        side = min(rgba.size)
        left, top = (rgba.width - side) // 2, (rgba.height - side) // 2
        square = rgba.crop((left, top, left + side, top + side))
        backdrop = Image.new("RGBA", square.size, (8, 12, 24, 255))
        backdrop.alpha_composite(square)
        pixels = backdrop.convert("RGB").resize((columns, rows), Image.Resampling.LANCZOS)
    ramp = " .:-=+*#%@"
    body = '<g class="identity-avatar" aria-hidden="true">'
    for row in range(rows):
        body += f'<g class="identity-ascii-row" style="animation-name:identity-row-{row}">'
        for column in range(columns):
            red, green, blue = pixels.getpixel((column, row))
            luminance = (red * .2126 + green * .7152 + blue * .0722) / 255
            char = ramp[min(len(ramp) - 1, int(luminance * (len(ramp) - 1)))]
            if char == " ":
                continue
            tint = (198, 214, 238)
            rgb = tuple(min(255, round(channel * .82 + target * .18))
                        for channel, target in zip((red, green, blue), tint))
            color = "#" + "".join(f"{channel:02x}" for channel in rgb)
            body += text(74 + column * 5.5, 149 + row * 9.1, char, 9.8, color, 600, mono=True)
        body += '</g>'
    return body + '</g>'


def _ascii_identity_block(x, y, ascii_name, data):
    """Render profile name, role, and bio inside a crisp Unicode ASCII terminal box."""
    role_ascii = escape(data["role"].upper())
    bio_raw = data["bio"]
    if len(bio_raw) > 54:
        bio_raw = bio_raw[:51].rstrip() + "..."
    bio_text = escape(bio_raw)
    name_safe = escape(data["name"])
    ascii_safe = escape(ascii_name)
    right_x = 1148
    font_size = 13.2
    mono_family = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"

    def _row(row_y, content):
        return (f'<text x="{x}" y="{row_y}" font-size="{font_size}" font-weight="500" '
                f'text-anchor="start" font-family="{mono_family}" xml:space="preserve">{content}</text>')

    border = "#2c3e66"
    out = '<g aria-hidden="true">'
    # Top ASCII box border with solid dark knock-out behind label for universal font alignment
    out += f'<line x1="{x + 10}" y1="{y - 4.2}" x2="{right_x - 10}" y2="{y - 4.2}" stroke="{border}" stroke-width="1.25"/>'
    out += f'<rect x="{x + 20}" y="{y - 14}" width="218" height="20" fill="#080c18"/>'
    out += _row(
        y,
        f'<tspan fill="{border}">┌─</tspan>'
        f'<tspan fill="{MUTED}"> [ IDENTITY // ASCII SPEC ] </tspan>',
    )
    out += (f'<text x="{right_x}" y="{y}" font-size="{font_size}" font-weight="500" '
            f'text-anchor="end" fill="{border}" font-family="{mono_family}">┐</text>')

    # Row 1: NAME
    out += _row(
        y + 29,
        f'<tspan fill="{border}">│</tspan>  '
        f'<tspan fill="{EMERALD}" font-weight="700">&gt; NAME</tspan>'
        f'<tspan fill="{DIM}"> :: </tspan>'
        f'<tspan fill="{WHITE}" font-weight="700">{ascii_safe}</tspan>'
        f'<tspan fill="{DIM}">  //  </tspan>'
        f'<tspan fill="{MUTED}">{name_safe}</tspan>',
    )
    out += (f'<text x="{right_x}" y="{y + 29}" font-size="{font_size}" font-weight="500" '
            f'text-anchor="end" fill="{border}" font-family="{mono_family}">│</text>')

    # Row 2: ROLE
    out += _row(
        y + 56,
        f'<tspan fill="{border}">│</tspan>  '
        f'<tspan fill="{BLUE}" font-weight="700">&gt; ROLE</tspan>'
        f'<tspan fill="{DIM}"> :: </tspan>'
        f'<tspan fill="{BLUE}">{role_ascii}</tspan>',
    )
    out += (f'<text x="{right_x}" y="{y + 56}" font-size="{font_size}" font-weight="500" '
            f'text-anchor="end" fill="{border}" font-family="{mono_family}">│</text>')

    # Row 3: BIO + blinking ASCII block cursor
    out += _row(
        y + 83,
        f'<tspan fill="{border}">│</tspan>  '
        f'<tspan fill="{GOLD}" font-weight="700">&gt; BIO </tspan>'
        f'<tspan fill="{DIM}"> :: </tspan>'
        f'<tspan fill="#a8b5cc">{bio_text}</tspan> '
        f'<tspan fill="{EMERALD}" class="blink">█</tspan>',
    )
    out += (f'<text x="{right_x}" y="{y + 83}" font-size="{font_size}" font-weight="500" '
            f'text-anchor="end" fill="{border}" font-family="{mono_family}">│</text>')

    # Bottom ASCII box border
    out += f'<line x1="{x + 10}" y1="{y + 107.8}" x2="{right_x - 10}" y2="{y + 107.8}" stroke="{border}" stroke-width="1.25"/>'
    out += f'<rect x="{right_x - 252}" y="{y + 98}" width="234" height="20" fill="#080c18"/>'
    out += _row(y + 112, f'<tspan fill="{border}">└─</tspan>')
    out += (f'<text x="{right_x}" y="{y + 112}" font-size="{font_size}" font-weight="500" '
            f'text-anchor="end" font-family="{mono_family}">'
            f'<tspan fill="{DIM}"> [ CRAFT · OPEN SOURCE · MIT ] </tspan>'
            f'<tspan fill="{border}">─┘</tspan></text>')
    return out + '</g>'


def _loading_sequence():
    body = '<g class="identity-loader" aria-hidden="true">'
    body += text(250, 254, "ASSEMBLING IDENTITY", 12, BLUE, 600, "middle", mono=True,
                 extra='letter-spacing="1.8"')
    for stage, percent in enumerate(("0%", "33%", "67%", "100%")):
        body += f'<g class="identity-load-percent" style="animation-name:identity-percent-{stage}">'
        body += text(250, 298, percent, 28, WHITE, 700, "middle", mono=True) + '</g>'
    body += rect(108, 323, 284, 6, "#131c31", "none", 3)
    body += f'<rect x="108" y="323" width="284" height="6" rx="3" fill="{BLUE}" class="identity-progress"/>'
    body += text(250, 356, "READ · SAMPLE · ASSEMBLE", 10, MUTED, anchor="middle", mono=True)
    return body + '</g>'


def hero(data, avatar: Path | None):
    pending = avatar is None
    body = f'''<defs>
<clipPath id="ascii-avatar-bounds"><rect x="66" y="133" width="370" height="340" rx="12"/></clipPath>
<clipPath id="identity-name-mask"><rect x="506" y="130" width="648" height="258" class="identity-name-reveal"/></clipPath>
<linearGradient id="identity-scan" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{BLUE}" stop-opacity="0"/><stop offset="1" stop-color="{BLUE}" stop-opacity=".28"/></linearGradient>
<linearGradient id="wordmark-face" gradientUnits="userSpaceOnUse" x1="506" y1="140" x2="506" y2="365"><stop stop-color="#ffffff"/><stop offset="1" stop-color="#c6d9f7"/></linearGradient>
</defs>
<style>
.identity-avatar{{animation:identity-breathe 7s ease-in-out infinite}}
.identity-ascii-row{{animation-duration:12s;animation-timing-function:linear;animation-iteration-count:infinite}}
.identity-scan{{animation:identity-scan 12s linear infinite}}
.identity-orbit{{transform-origin:250px 294px;animation:identity-orbit 38s linear infinite}}
.identity-wordmark{{animation:identity-wordmark 9s ease-in-out infinite}}
.identity-name-reveal{{transform-origin:506px 132px;animation:identity-type 12s steps(28,end) infinite}}
.identity-loader{{animation:identity-loader 12s linear infinite}}
.identity-load-percent{{animation-duration:12s;animation-timing-function:step-end;animation-iteration-count:infinite;opacity:0}}
.identity-progress{{transform-origin:108px 323px;animation:identity-progress 12s linear infinite}}
@keyframes identity-breathe{{0%,100%{{opacity:.82}}50%{{opacity:1}}}}
@keyframes identity-loader{{0%,20%{{opacity:1}}24%,100%{{opacity:0}}}}
@keyframes identity-progress{{0%{{transform:scaleX(0)}}20%,100%{{transform:scaleX(1)}}}}
@keyframes identity-percent-0{{0%{{opacity:1}}7%,100%{{opacity:0}}}}
@keyframes identity-percent-1{{0%,6%{{opacity:0}}7%{{opacity:1}}13%,100%{{opacity:0}}}}
@keyframes identity-percent-2{{0%,12%{{opacity:0}}13%{{opacity:1}}19%,100%{{opacity:0}}}}
@keyframes identity-percent-3{{0%,18%{{opacity:0}}19%,23%{{opacity:1}}24%,100%{{opacity:0}}}}
@keyframes identity-type{{0%,18%{{transform:scaleX(0)}}36%,95%{{transform:scaleX(1)}}100%{{transform:scaleX(0)}}}}
@keyframes identity-scan{{0%,19%{{opacity:0;transform:translateY(-42px)}}20%{{opacity:1;transform:translateY(0)}}36%{{opacity:.85;transform:translateY(340px)}}40%,75%{{opacity:0;transform:translateY(-42px)}}76%{{opacity:.6;transform:translateY(0)}}91%{{opacity:.6;transform:translateY(340px)}}95%,100%{{opacity:0;transform:translateY(340px)}}}}
@keyframes identity-orbit{{to{{transform:rotate(360deg)}}}}
@keyframes identity-wordmark{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-3px)}}}}
'''
    for row in range(36):
        start = 20 + row * .35
        body += (f'@keyframes identity-row-{row}' + '{'
                 + f'0%,{start:.2f}%' + '{opacity:0}'
                 + f'{start + 2:.2f}%,95%' + '{opacity:1}100%{opacity:0}}\n')
    body += '''@media(prefers-reduced-motion:reduce){.identity-avatar,.identity-ascii-row,.identity-scan,.identity-orbit,.identity-wordmark,.identity-name-reveal,.identity-loader,.identity-load-percent,.identity-progress{animation:none}.identity-ascii-row{opacity:1}.identity-name-reveal{transform:scaleX(1)}.identity-scan,.identity-loader{display:none}}
</style>'''
    body += f'<circle cx="52" cy="39" r="3.5" fill="{EMERALD}" class="pulse"/>'
    body += text(68, 43, f'{data["username"].upper()} / LIVING IDENTITY', 12, MUTED, 600, mono=True, extra='letter-spacing="2.6"')
    body += pill(976, 25, "ORBITAL SIGNAL", BLUE, 176)
    body += dashed_rule(68)

    body += f'<circle cx="250" cy="294" r="212" fill="none" stroke="{LINE}" opacity=".85"/>'
    body += f'<circle cx="250" cy="294" r="206" fill="none" stroke="{BLUE}" stroke-dasharray="14 18" stroke-opacity=".35" class="identity-orbit"/>'
    body += rect(48, 96, 404, 386, WELL, LINE, 16)
    body += text(68, 121, "00 / GITHUB AVATAR → ASCII", 11, MUTED, 600, mono=True, extra='letter-spacing="1.6"')
    if pending:
        body += '<g class="identity-ascii-row" style="animation-name:identity-row-18">'
        body += f'<circle cx="250" cy="290" r="82" fill="{INDIGO}" fill-opacity=".12" stroke="{INDIGO}" stroke-opacity=".45" stroke-dasharray="12 10"/>'
        body += text(250, 280, "GITHUB AVATAR", 18, WHITE, 600, "middle", mono=True)
        body += text(250, 308, "PENDING", 14, GOLD, 600, "middle", mono=True)
        body += text(250, 348, "Preview / avatar not loaded", 11, MUTED, anchor="middle", mono=True)
        body += '</g>'
    else:
        body += '<g clip-path="url(#ascii-avatar-bounds)">' + _ascii_avatar(avatar)
        body += f'<g class="identity-scan"><rect x="66" y="133" width="370" height="42" fill="url(#identity-scan)"/><path d="M66 175H436" stroke="{BLUE}" stroke-opacity=".75" stroke-width="1.2"/></g>'
        body += '</g>'
    body += _loading_sequence()
    body += text(250, 510, f'@{data["username"]} · ' + ("AVATAR PENDING" if pending else "64 × 36 ASCII SIGNAL"),
                 11, MUTED, anchor="middle", mono=True)

    body += text(506, 114, "A NAME · A FACE · A SIGNAL", 12, MUTED, 600, mono=True, extra='letter-spacing="2.8"')
    ascii_name = "".join(char for char in unicodedata.normalize("NFD", data["name"].upper().replace("Đ", "D"))
                         if not unicodedata.combining(char))
    words = ascii_name.split()
    first_line = words[0] if words else "NGUYEN"
    second_line = " ".join(words[1:]) if len(words) > 1 else "VAN VINH"
    first_rows = _wordmark_rows(first_line)
    second_rows = _wordmark_rows(second_line)
    max_cols = max(len(first_rows[0]), len(second_rows[0]), 1)
    wm_size = min(16.8, round(638 / (max_cols * .615), 2))
    body += '<g clip-path="url(#identity-name-mask)"><g class="identity-wordmark">'
    body += _wordmark(first_rows, 506, 152, wm_size)
    body += _wordmark(second_rows, 506, 274, wm_size)
    body += '</g></g>'
    body += _ascii_identity_block(506, 404, ascii_name, data)

    description = (f'Living Identity for {data["name"]}. The full name {ascii_name} is an extruded block ASCII wordmark. '
                   + ("GitHub avatar pending: the preview deliberately contains no portrait."
                      if pending else f'The left portrait is colored luminance ASCII sampled from the local GitHub avatar for @{data["username"]}, not a bitmap photo. A twelve-second loop displays a loading progress indicator, assembles the portrait row by row, reveals the full-name wordmark and sweeps a bright scanline, then holds the completed identity. Reduced-motion mode displays the complete composition.'))
    return svg(548, body, f'{data["name"]} · Living Identity' + (" · avatar pending" if pending else ""), description)


def highlights(data):
    body = heading("CURRENT FOCUS", "What moves the work", "CURIOSITY · PRACTICE · PROGRESS")
    captions = ("Current focus", "In the build queue", "In the build queue")
    notes = (
        "Explore. Experiment. Understand.",
        "Make the useful version.",
        "Bring structure to the interface.",
    )
    centers = ((224, 214), (600, 200), (976, 214))

    # Curved dotted orbital links connecting the three focus planets
    arc1 = "M224 214 Q412 178 600 200"
    arc2 = "M600 200 Q788 222 976 214"
    for arc, dur in ((arc1, "7.5s"), (arc2, "8.5s")):
        body += f'<path d="{arc}" fill="none" stroke="#253454" stroke-width="1.5" stroke-dasharray="4 9" class="flow"/>'
        body += (f'<circle r="2.1" fill="{BLUE}" opacity=".7" aria-hidden="true">'
                 f'<animateMotion dur="{dur}" repeatCount="indefinite" path="{arc}"/></circle>')

    for index, name in enumerate(data["focus"][:3]):
        cx, cy = centers[index]
        color = lang_color(name, INDIGO)
        radius = 48 if index == 0 else 42
        body += text(cx, cy - radius - 26, f"0{index + 1} · {captions[index].upper()}",
                     10.5, MUTED, 600, "middle", mono=True, extra='letter-spacing="1.6"')
        body += orbital_node(cx, cy, radius, color, name,
                             clockwise=(index % 2 == 0),
                             icon_scale=1.12 if index == 0 else 1.0,
                             delay=-index * 1.6)
        body += text(cx, cy + radius + 42, name, 21, WHITE, 600, "middle", mono=True)
        body += text(cx, cy + radius + 66, notes[index], 13, MUTED, 400, "middle", mono=True)

    return svg(
        356,
        body,
        "Current focus: " + ", ".join(data["focus"][:3]),
        "Three orbital focus nodes highlight the current technical interests supplied in the profile.",
    )


def stack(data):
    body = heading("TECH STACK", "Tools in active orbit", "CHOSEN FOR THE WORK")
    items = data["stack"][:8]
    per_row = 3 if len(items) in (5, 6) else 4
    rows = [items[i:i + per_row] for i in range(0, len(items), per_row)]
    step = 284 if per_row == 4 else 312

    item_index = 0
    for row_index, row_items in enumerate(rows):
        cy = 192 + row_index * 144
        row_width = (len(row_items) - 1) * step
        start_x = 600 - row_width / 2
        if len(row_items) > 1:
            body += (f'<line x1="{start_x:.1f}" y1="{cy}" x2="{start_x + row_width:.1f}" y2="{cy}" '
                     f'stroke="{DASH}" stroke-width="1.3" stroke-dasharray="3 10"/>')
        for col, name in enumerate(row_items):
            cx = round(start_x + col * step, 1)
            color = lang_color(name, INDIGO)
            body += orbital_node(cx, cy, 33, color, name,
                                 clockwise=((col + row_index) % 2 == 0),
                                 icon_scale=.92,
                                 delay=-item_index * .9)
            size = 15.5 if len(name) > 13 else 17
            body += text(cx, cy + 66, name, size, WHITE, 600, "middle", mono=True)
            body += text(cx, cy + 86, f"0{item_index + 1} · ACTIVE", 10.5, MUTED, 500, "middle", mono=True, extra='letter-spacing="1.2"')
            item_index += 1

    live = data.get("snapshot", {}).get("source") == "GitHub"
    caption = "Observed primary languages in public repositories." if live else "Waiting for GitHub language data."
    rule_y = 290 if len(rows) == 1 else 428
    body += dashed_rule(rule_y)
    body += text(600, rule_y + 28, caption, 13, MUTED, 400, "middle", mono=True)
    return svg(
        rule_y + 54,
        body,
        "Technology stack",
        ("Public-repository primary languages: " if live else "Configured technologies pending refresh: ")
        + ", ".join(items) + ".",
    )


def social(data):
    body = '<g aria-hidden="true">'
    body += f'<g transform="translate(600 182)"><circle r="154" fill="none" stroke="{LINE}" stroke-dasharray="14 14" class="orbit-cw"/></g>'
    body += f'<g transform="translate(600 182)"><circle r="222" fill="none" stroke="{LINE}" stroke-opacity=".65" stroke-dasharray="6 16" class="orbit-ccw"/></g>'
    body += '</g>'
    body += text(600, 52, "KEEP THE SIGNAL MOVING", 12, MUTED, 600, "middle", mono=True, extra='letter-spacing="3.2"')
    body += text(600, 106, "Make something worth noticing", 33, WHITE, 600, "middle", mono=True)
    body += text(600, 144, "Thoughtful collaboration · Ambitious products · Useful open source", 14, MUTED, 400, "middle", mono=True)
    body += rect(382, 178, 436, 66, PANEL, BLUE, 33, 'stroke-opacity=".65" stroke-width="1.3"')
    body += f'<circle cx="420" cy="211" r="4" fill="{EMERALD}" class="pulse"/>'
    body += text(612, 218, f'github.com/{data["username"]}', 20, WHITE, 600, "middle", mono=True)
    body += f'<circle cx="342" cy="211" r="3" fill="{GOLD}" class="pulse"/>'
    body += f'<circle cx="858" cy="211" r="3" fill="{BLUE}" class="pulse"/>'
    body += text(600, 290, f'{data["name"]} · @{data["username"]}', 12.5, MUTED, 400, "middle", mono=True)
    return svg(
        328,
        body,
        f'Connect with {data["name"]} on GitHub',
        f'Contact: {data["github"]}. The surrounding README image links to this GitHub profile.',
    )


def terminal(data):
    """Render a macOS-style dark terminal window with animated code typing and live signal chips."""
    username = escape(data["username"])
    bio = escape(data["bio"])
    counts = data.get("snapshot", {})
    is_live = str(counts.get("source", "")).casefold() == "github"
    metric = lambda key: escape(f"{int(counts[key]):,}") if is_live and counts.get(key) is not None else "—"
    updated = escape(str(data.get("updated_at", "")).replace("T", " ").replace("Z", " UTC"))
    sync_note = (f"GitHub data · last change {updated} · checked ~5m"
                 if is_live and updated else "Awaiting first automatic GitHub refresh")

    mono_family = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"
    prompt_user = f"{username}@github"
    # Prompt width estimate at 16.5px mono: "<user>@github:~$ "
    prompt_chars = len(data["username"]) + 11
    cmd_x = round(34 + prompt_chars * 10.0)
    cmd1 = "cat identity.txt && ls focus/"
    cmd2 = "gh signal --live"
    cmd1_w = round(len(cmd1) * 10.1) + 12
    cmd2_w = round(len(cmd2) * 10.1) + 12

    def _prompt(y):
        return (
            f'<text x="34" y="{y}" font-size="16.5" font-family="{mono_family}" xml:space="preserve">'
            f'<tspan fill="#3fb950" font-weight="700">{prompt_user}</tspan>'
            f'<tspan fill="#8b949e">:</tspan>'
            f'<tspan fill="#58a6ff">~</tspan>'
            f'<tspan fill="#e6edf3">$ </tspan></text>'
        )

    # Focus chips matching the screenshot's sleek dark rounded capsules
    focus_chips = ""
    fx = 34
    for idx, item in enumerate(data["focus"][:6]):
        pw = max(112, len(item) * 10 + 42)
        focus_chips += (
            f'<g class="term-out term-f{idx}">'
            f'<rect x="{fx}" y="148" width="{pw}" height="40" rx="8" fill="#15171d" stroke="#2a3038" stroke-width="1.2"/>'
            f'<text x="{fx + pw / 2:.1f}" y="173" fill="#58a6ff" font-size="15" font-weight="500" '
            f'text-anchor="middle" font-family="{mono_family}">{escape(item)}</text>'
            f'</g>'
        )
        fx += pw + 14

    # Live GitHub signal stat chips
    stats_spec = (
        (metric("repos"), "repos", "#58a6ff"),
        (metric("stars"), "stars", "#f1e05a"),
        (metric("contributions"), "contributions", "#3fb950"),
        (metric("followers"), "followers", "#8b9bf4"),
    )
    stat_chips = ""
    sx = 34
    for idx, (val, label, tone) in enumerate(stats_spec):
        full_len = len(val) + 1 + len(label)
        pw = max(136, full_len * 10 + 44)
        stat_chips += (
            f'<g class="term-out term-s{idx}">'
            f'<rect x="{sx}" y="280" width="{pw}" height="42" rx="8" fill="#15171d" stroke="#2a3038" stroke-width="1.2"/>'
            f'<text x="{sx + pw / 2:.1f}" y="306" font-size="15" text-anchor="middle" font-family="{mono_family}">'
            f'<tspan fill="{tone}" font-weight="700">{val}</tspan>'
            f'<tspan fill="#8b949e"> {label}</tspan></text>'
            f'</g>'
        )
        sx += pw + 14

    height = 392
    title = f'{data["name"]} · Terminal Identity & Signal'
    desc = (
        f'Animated macOS terminal window for @{data["username"]}: {data["bio"]} '
        f'Focus: {", ".join(data["focus"])}. '
        f'GitHub signal: {metric("repos")} repos, {metric("stars")} stars, '
        f'{metric("contributions")} contributions, {metric("followers")} followers. {sync_note}.'
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}" role="img" aria-labelledby="title desc">
<title id="title">{escape(title)}</title>
<desc id="desc">{escape(desc)}</desc>
<defs>
  <clipPath id="term-frame"><rect x="1" y="1" width="1198" height="{height - 2}" rx="14"/></clipPath>
  <clipPath id="term-cmd1"><rect x="{cmd_x}" y="66" width="{cmd1_w}" height="32" class="term-type-1"/></clipPath>
  <clipPath id="term-cmd2"><rect x="{cmd_x}" y="236" width="{cmd2_w}" height="32" class="term-type-2"/></clipPath>
</defs>
<style>
  .term-type-1{{transform-origin:{cmd_x}px 66px;animation:term-type-1 15s steps({len(cmd1)},end) infinite}}
  .term-caret-1{{animation:term-caret-1 15s steps({len(cmd1)},end) infinite}}
  .term-out{{opacity:0}}
  .term-bio{{animation:term-show-bio 15s linear infinite}}
  .term-f0{{animation:term-show-f0 15s linear infinite}}
  .term-f1{{animation:term-show-f1 15s linear infinite}}
  .term-f2{{animation:term-show-f2 15s linear infinite}}
  .term-f3,.term-f4,.term-f5{{animation:term-show-f2 15s linear infinite}}
  .term-tag{{animation:term-show-tag 15s linear infinite}}
  .term-p2{{animation:term-show-p2 15s linear infinite}}
  .term-type-2{{transform-origin:{cmd_x}px 236px;animation:term-type-2 15s steps({len(cmd2)},end) infinite}}
  .term-caret-2{{animation:term-caret-2 15s steps({len(cmd2)},end) infinite}}
  .term-s0{{animation:term-show-s0 15s linear infinite}}
  .term-s1{{animation:term-show-s1 15s linear infinite}}
  .term-s2{{animation:term-show-s2 15s linear infinite}}
  .term-s3{{animation:term-show-s3 15s linear infinite}}
  .term-idle{{animation:term-show-idle 15s linear infinite}}
  .term-blink{{animation:term-blink 1.1s step-end infinite}}
  @keyframes term-type-1{{0%{{transform:scaleX(0)}}16%,94%{{transform:scaleX(1)}}100%{{transform:scaleX(0)}}}}
  @keyframes term-caret-1{{0%{{opacity:1;transform:translateX(0)}}16%{{opacity:1;transform:translateX({cmd1_w - 10}px)}}17%,100%{{opacity:0;transform:translateX({cmd1_w - 10}px)}}}}
  @keyframes term-show-bio{{0%,17%{{opacity:0}}19%,94%{{opacity:1}}100%{{opacity:0}}}}
  @keyframes term-show-f0{{0%,20%{{opacity:0}}22%,94%{{opacity:1}}100%{{opacity:0}}}}
  @keyframes term-show-f1{{0%,22.5%{{opacity:0}}24.5%,94%{{opacity:1}}100%{{opacity:0}}}}
  @keyframes term-show-f2{{0%,25%{{opacity:0}}27%,94%{{opacity:1}}100%{{opacity:0}}}}
  @keyframes term-show-tag{{0%,27.5%{{opacity:0}}29.5%,94%{{opacity:1}}100%{{opacity:0}}}}
  @keyframes term-show-p2{{0%,31%{{opacity:0}}32.5%,94%{{opacity:1}}100%{{opacity:0}}}}
  @keyframes term-type-2{{0%,33%{{transform:scaleX(0)}}45%,94%{{transform:scaleX(1)}}100%{{transform:scaleX(0)}}}}
  @keyframes term-caret-2{{0%,32.9%{{opacity:0;transform:translateX(0)}}33%{{opacity:1;transform:translateX(0)}}45%{{opacity:1;transform:translateX({cmd2_w - 10}px)}}46%,100%{{opacity:0;transform:translateX({cmd2_w - 10}px)}}}}
  @keyframes term-show-s0{{0%,47%{{opacity:0}}49%,94%{{opacity:1}}100%{{opacity:0}}}}
  @keyframes term-show-s1{{0%,49.5%{{opacity:0}}51.5%,94%{{opacity:1}}100%{{opacity:0}}}}
  @keyframes term-show-s2{{0%,52%{{opacity:0}}54%,94%{{opacity:1}}100%{{opacity:0}}}}
  @keyframes term-show-s3{{0%,54.5%{{opacity:0}}56.5%,94%{{opacity:1}}100%{{opacity:0}}}}
  @keyframes term-show-idle{{0%,58%{{opacity:0}}60%,94%{{opacity:1}}100%{{opacity:0}}}}
  @keyframes term-blink{{50%{{opacity:0}}}}
  @media (prefers-reduced-motion:reduce){{.term-type-1,.term-type-2,.term-caret-1,.term-caret-2,.term-out,.term-blink{{animation:none}}.term-type-1,.term-type-2{{transform:scaleX(1)}}.term-out{{opacity:1}}.term-caret-1,.term-caret-2{{display:none}}}}
</style>
<g clip-path="url(#term-frame)">
  <rect width="1200" height="{height}" fill="#0b0e14"/>
  <rect width="1200" height="45" fill="#161b22"/>
  <line x1="0" y1="45" x2="1200" y2="45" stroke="#2a3038" stroke-width="1"/>
  <circle cx="26" cy="23" r="6.5" fill="#ff5f56"/>
  <circle cx="48" cy="23" r="6.5" fill="#ffbd2e"/>
  <circle cx="70" cy="23" r="6.5" fill="#27c93f"/>
  <text x="600" y="28" fill="#8b949e" font-size="13.5" font-weight="500" text-anchor="middle" font-family="{mono_family}">{prompt_user}: ~$ ./identity --signal</text>

  {_prompt(88)}
  <g clip-path="url(#term-cmd1)">
    <text x="{cmd_x}" y="88" fill="#e6edf3" font-size="16.5" font-weight="500" font-family="{mono_family}">{escape(cmd1)}</text>
  </g>
  <rect x="{cmd_x}" y="72" width="9" height="19" rx="1.5" fill="#3fb950" class="term-caret-1"/>

  <g class="term-out term-bio">
    <text x="34" y="126" font-size="15.5" font-family="{mono_family}"><tspan fill="#3fb950" font-weight="700">› </tspan><tspan fill="#e6edf3">{bio}</tspan></text>
  </g>
  {focus_chips}
  <g class="term-out term-tag">
    <text x="34" y="216" fill="#6e7d96" font-size="13.5" font-family="{mono_family}"># Thoughtful collaboration, ambitious products, and useful open source.</text>
  </g>

  <g class="term-out term-p2">
    {_prompt(258)}
  </g>
  <g clip-path="url(#term-cmd2)">
    <text x="{cmd_x}" y="258" fill="#e6edf3" font-size="16.5" font-weight="500" font-family="{mono_family}">{escape(cmd2)}</text>
  </g>
  <rect x="{cmd_x}" y="242" width="9" height="19" rx="1.5" fill="#3fb950" class="term-caret-2"/>

  {stat_chips}

  <g class="term-out term-idle">
    {_prompt(360)}
    <rect x="{cmd_x}" y="344" width="9" height="19" rx="1.5" fill="#3fb950" class="term-blink"/>
    <text x="1166" y="360" fill="#6e7d96" font-size="12" text-anchor="end" font-family="{mono_family}">{sync_note}</text>
  </g>
</g>
<rect x="1" y="1" width="1198" height="{height - 2}" rx="14" fill="none" stroke="#2a3038" stroke-width="1.2"/>
</svg>
'''


def build(data, avatar: Path | None):
    return {
        "hero.svg": hero(data, avatar),
        "terminal.svg": terminal(data),
        "highlights.svg": highlights(data),
        "stack.svg": stack(data),
        "social.svg": social(data),
    }
