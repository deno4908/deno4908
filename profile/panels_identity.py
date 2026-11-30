"""Orbital deep-space identity, focus, tech stack, and social panels."""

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
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01110"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "N": ("10001", "11001", "11001", "10101", "10011", "10011", "10001"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    " ": ("000",) * 7,
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
}


def _wordmark(value, x, y, width):
    """Render an extruded seven-row block signature without embedded fonts."""
    rows = [" ".join(_GLYPHS.get(char, _GLYPHS["?"])[row] for char in value)
            .replace("1", "█").replace("0", " ") for row in range(7)]
    body = '<g aria-hidden="true">'
    for depth, color in ((8, "#0f1629"), (5, "#18233e"), (2, "#283960"), (0, WHITE)):
        for row, line in enumerate(rows):
            body += text(x + depth, y + row * 14.8 + depth, line, 17, color, 700,
                         mono=True, extra=f'xml:space="preserve" textLength="{width}" lengthAdjust="spacingAndGlyphs"')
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
<clipPath id="identity-name-mask"><rect x="506" y="132" width="645" height="255" class="identity-name-reveal"/></clipPath>
<linearGradient id="identity-scan" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{BLUE}" stop-opacity="0"/><stop offset="1" stop-color="{BLUE}" stop-opacity=".28"/></linearGradient>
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
    body += '<g clip-path="url(#identity-name-mask)"><g class="identity-wordmark">'
    body += _wordmark(first_line, 506, 152, 614)
    body += _wordmark(second_line, 506, 272, 614)
    body += '</g></g>'
    body += text(506, 412, data["name"], 28, WHITE, 600, mono=True)
    body += text(506, 444, data["role"], 17, BLUE, 500, mono=True)
    body += text(506, 474, data["bio"], 15, MUTED, 400, mono=False)
    body += dashed_rule(496, 506, 1152)
    body += text(506, 520, "CRAFT · CONTEXT · USEFUL OPEN SOURCE", 10.5, DIM, 600, mono=True, extra='letter-spacing="2"')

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

    # Subtle horizontal orbital tracks for the two 4-node rows
    for row_index in range(2):
        ry = 192 + row_index * 144
        if len(items) > row_index * 4 + 1:
            body += f'<line x1="174" y1="{ry}" x2="1026" y2="{ry}" stroke="{DASH}" stroke-width="1.3" stroke-dasharray="3 10"/>'

    for index, name in enumerate(items):
        col, row = index % 4, index // 4
        cx = 174 + col * 284
        cy = 192 + row * 144
        color = lang_color(name, INDIGO)
        body += orbital_node(cx, cy, 33, color, name,
                             clockwise=((col + row) % 2 == 0),
                             icon_scale=.92,
                             delay=-index * .9)
        size = 15.5 if len(name) > 13 else 17
        body += text(cx, cy + 66, name, size, WHITE, 600, "middle", mono=True)
        body += text(cx, cy + 86, f"0{index + 1} · ACTIVE", 10.5, MUTED, 500, "middle", mono=True, extra='letter-spacing="1.2"')

    live = data.get("snapshot", {}).get("source") == "GitHub"
    caption = "Observed primary languages in public repositories." if live else "Waiting for GitHub language data."
    body += dashed_rule(428)
    body += text(600, 456, caption, 13, MUTED, 400, "middle", mono=True)
    return svg(
        482,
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


def build(data, avatar: Path | None):
    return {
        "hero.svg": hero(data, avatar),
        "highlights.svg": highlights(data),
        "stack.svg": stack(data),
        "social.svg": social(data),
    }
