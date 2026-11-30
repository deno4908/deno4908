"""Identity, focus, stack and contact panels using only local SVG content."""

from pathlib import Path
import unicodedata

from PIL import Image

from svg_common import CYAN, GREEN, LINE, MUTED, PURPLE, WHITE, heading, pill, rect, svg, text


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
    for depth, color in ((9, "#24204b"), (5, "#3b3b6a"), (2, "#417781"), (0, "url(#aurora)")):
        for row, line in enumerate(rows):
            body += text(x + depth, y + row * 14.8 + depth, line, 17, color, 700,
                         mono=True, extra=f'xml:space="preserve" textLength="{width}" lengthAdjust="spacingAndGlyphs"')
    return body + '</g>'


def _ascii_avatar(avatar):
    """Sample a square avatar into a 64×36 grid with corrected glyph aspect."""
    columns, rows = 64, 36
    with Image.open(avatar) as source:
        rgba = source.convert("RGBA")
        side = min(rgba.size)
        left, top = (rgba.width - side) // 2, (rgba.height - side) // 2
        square = rgba.crop((left, top, left + side, top + side))
        backdrop = Image.new("RGBA", square.size, (8, 13, 27, 255))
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
            # Retain the avatar's hue while tinting its ASCII signal with Aurora.
            tint = (103, 232, 249) if column < 32 else (183, 152, 255)
            rgb = tuple(min(255, round(channel * .65 + target * .35))
                        for channel, target in zip((red, green, blue), tint))
            color = "#" + "".join(f"{channel:02x}" for channel in rgb)
            body += text(74 + column * 5.5, 143 + row * 9.1, char, 9.8, color,
                         600, mono=True)
        body += '</g>'
    return body + '</g>'


def _loading_sequence():
    body = '<g class="identity-loader" aria-hidden="true">'
    body += text(250, 249, "ASSEMBLING IDENTITY", 13, CYAN, 600, "middle", mono=True,
                 extra='letter-spacing="1.2"')
    for stage, percent in enumerate(("0%", "33%", "67%", "100%")):
        body += f'<g class="identity-load-percent" style="animation-name:identity-percent-{stage}">'
        body += text(250, 294, percent, 28, WHITE, 700, "middle", mono=True) + '</g>'
    body += rect(108, 319, 284, 7, "#1a2a41", "none", 3)
    body += '<rect x="108" y="319" width="284" height="7" rx="3" fill="url(#aurora)" class="identity-progress"/>'
    body += text(250, 354, "READ → SAMPLE → ASSEMBLE", 10, MUTED, anchor="middle", mono=True)
    return body + '</g>'


def hero(data, avatar: Path | None):
    pending = avatar is None
    body = '''<defs>
<clipPath id="ascii-avatar-bounds"><rect x="66" y="127" width="370" height="340" rx="12"/></clipPath>
<clipPath id="identity-name-mask"><rect x="506" y="126" width="645" height="255" class="identity-name-reveal"/></clipPath>
<linearGradient id="identity-scan" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#67e8f9" stop-opacity="0"/><stop offset="1" stop-color="#67e8f9" stop-opacity=".45"/></linearGradient>
</defs>
<style>
.identity-avatar{animation:identity-breathe 7s ease-in-out infinite}
.identity-ascii-row{animation-duration:12s;animation-timing-function:linear;animation-iteration-count:infinite}
.identity-scan{animation:identity-scan 12s linear infinite}
.identity-orbit{transform-origin:250px 286px;animation:identity-orbit 38s linear infinite}
.identity-wordmark{animation:identity-wordmark 9s ease-in-out infinite}
.identity-name-reveal{transform-origin:506px 126px;animation:identity-type 12s steps(28,end) infinite}
.identity-loader{animation:identity-loader 12s linear infinite}
.identity-load-percent{animation-duration:12s;animation-timing-function:step-end;animation-iteration-count:infinite;opacity:0}
.identity-progress{transform-origin:108px 319px;animation:identity-progress 12s linear infinite}
@keyframes identity-breathe{0%,100%{opacity:.8}50%{opacity:1}}
@keyframes identity-loader{0%,20%{opacity:1}24%,100%{opacity:0}}
@keyframes identity-progress{0%{transform:scaleX(0)}20%,100%{transform:scaleX(1)}}
@keyframes identity-percent-0{0%{opacity:1}7%,100%{opacity:0}}
@keyframes identity-percent-1{0%,6%{opacity:0}7%{opacity:1}13%,100%{opacity:0}}
@keyframes identity-percent-2{0%,12%{opacity:0}13%{opacity:1}19%,100%{opacity:0}}
@keyframes identity-percent-3{0%,18%{opacity:0}19%,23%{opacity:1}24%,100%{opacity:0}}
@keyframes identity-type{0%,18%{transform:scaleX(0)}36%,95%{transform:scaleX(1)}100%{transform:scaleX(0)}}
@keyframes identity-scan{0%,19%{opacity:0;transform:translateY(-42px)}20%{opacity:1;transform:translateY(0)}36%{opacity:.85;transform:translateY(340px)}40%,75%{opacity:0;transform:translateY(-42px)}76%{opacity:.6;transform:translateY(0)}91%{opacity:.6;transform:translateY(340px)}95%,100%{opacity:0;transform:translateY(340px)}}
@keyframes identity-orbit{to{transform:rotate(360deg)}}
@keyframes identity-wordmark{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}
'''
    for row in range(36):
        start = 20 + row * .35
        body += (f'@keyframes identity-row-{row}' + '{'
                 + f'0%,{start:.2f}%' + '{opacity:0}'
                 + f'{start + 2:.2f}%,95%' + '{opacity:1}100%{opacity:0}}\n')
    body += '''@media(prefers-reduced-motion:reduce){.identity-avatar,.identity-ascii-row,.identity-scan,.identity-orbit,.identity-wordmark,.identity-name-reveal,.identity-loader,.identity-load-percent,.identity-progress{animation:none}.identity-ascii-row{opacity:1}.identity-name-reveal{transform:scaleX(1)}.identity-scan,.identity-loader{display:none}}
</style>'''
    body += '<circle cx="49" cy="41" r="4" fill="#67e8f9" class="pulse"/>'
    body += text(65, 46, f'{data["username"].upper()} / README.md', 13, MUTED, mono=True)
    body += pill(978, 27, "LIVING IDENTITY", GREEN, 177)
    body += '<circle cx="250" cy="286" r="213" fill="none" stroke="url(#aurora)" opacity=".18"/>'
    body += '<circle cx="250" cy="286" r="207" fill="none" stroke="url(#aurora)" stroke-dasharray="3 27" opacity=".6" class="identity-orbit"/>'
    body += rect(44, 90, 410, 386, "#0a1425", LINE, 20)
    body += text(64, 115, "00 / GITHUB AVATAR → ASCII", 11, CYAN, 600, mono=True,
                 extra='letter-spacing="1"')
    if pending:
        body += '<g class="identity-ascii-row" style="animation-name:identity-row-18">'
        body += '<circle cx="250" cy="284" r="84" fill="none" stroke="#283751" stroke-dasharray="3 10"/>'
        body += text(250, 274, "GITHUB AVATAR", 19, MUTED, 600, "middle", mono=True)
        body += text(250, 304, "PENDING", 16, CYAN, 600, "middle", mono=True)
        body += text(250, 347, "Preview / avatar not loaded", 11, MUTED, anchor="middle", mono=True)
        body += '</g>'
    else:
        body += '<g clip-path="url(#ascii-avatar-bounds)">' + _ascii_avatar(avatar)
        body += '<g class="identity-scan"><rect x="66" y="127" width="370" height="42" fill="url(#identity-scan)"/><path d="M66 169H436" stroke="#a9f4ff" stroke-width="1.4"/></g>'
        body += '</g>'
    body += _loading_sequence()
    body += text(250, 504, f'@{data["username"]} / ' + ("AVATAR PENDING" if pending else "64 × 36 ASCII SIGNAL"),
                 11, MUTED, anchor="middle", mono=True)
    body += text(506, 106, "A NAME. A FACE. A SIGNAL.", 12, CYAN, 600, mono=True,
                 extra='letter-spacing="2.2"')
    ascii_name = "".join(char for char in unicodedata.normalize("NFD", data["name"].upper().replace("Đ", "D"))
                         if not unicodedata.combining(char))
    words = ascii_name.split()
    first_line = words[0] if words else "NGUYEN"
    second_line = " ".join(words[1:]) if len(words) > 1 else "VAN VINH"
    body += '<g clip-path="url(#identity-name-mask)"><g class="identity-wordmark">'
    body += _wordmark(first_line, 506, 145, 614)
    body += _wordmark(second_line, 506, 265, 614)
    body += '</g></g>'
    body += text(506, 407, data["name"], 29, WHITE, 700)
    body += text(506, 442, data["role"], 19, PURPLE, 600)
    body += text(506, 472, data["bio"], 16, MUTED)
    body += '<path d="M506 491H1155" stroke="url(#aurora)" opacity=".3"/>'
    body += text(506, 516, "CRAFT / CONTEXT / USEFUL OPEN SOURCE", 10, MUTED, mono=True,
                 extra='letter-spacing="1.4"')
    description = (f'Living Identity for {data["name"]}. The full name {ascii_name} is an extruded block ASCII wordmark. '
                   + ("GitHub avatar pending: the preview deliberately contains no portrait."
                      if pending else f'The left portrait is colored luminance ASCII sampled from the local GitHub avatar for @{data["username"]}, not a bitmap photo. A twelve-second loop displays a loading progress indicator, assembles the portrait row by row, reveals the full-name wordmark and sweeps a bright scanline, then holds the completed identity. Reduced-motion mode displays the complete composition.'))
    return svg(540, body, f'{data["name"]} · Living Identity' + (" · avatar pending" if pending else ""), description)


def highlights(data):
    body = heading("01 / FOCUS", "What moves the work", "CURIOSITY → PRACTICE → PROGRESS")
    captions = ["Current focus", "In the build queue", "In the build queue"]
    notes = ["Explore. Experiment. Understand.", "Make the useful version.", "Bring structure to the interface."]
    colors = [CYAN, PURPLE, GREEN]
    for i, name in enumerate(data["focus"]):
        x = 44 + i * 376
        color = colors[i]
        body += rect(x, 120, 360, 172)
        body += f'<path d="M{x + 18} 121H{x + 342}" stroke="{color}" opacity=".65"/>'
        body += text(x + 24, 154, captions[i].upper(), 11, color, 600, mono=True, extra='letter-spacing="1"')
        body += text(x + 335, 156, f"0{i + 1}", 12, MUTED, anchor="end", mono=True)
        body += text(x + 24, 211, name, 26, WHITE, 700)
        body += text(x + 24, 248, notes[i], 15, MUTED)
        body += f'<circle cx="{x + 320}" cy="267" r="4" fill="{color}" class="pulse"/>'
    return svg(328, body, "Current focus: Jupyter Notebook, Python, TypeScript",
               "Three focus cards show the current interests supplied in the profile.")


def stack(data):
    body = heading("02 / TOOLBOX", "The tools behind the signal", "CHOSEN FOR THE WORK")
    abbreviations = {"Jupyter Notebook": "Jn", "Python": "Py", "TypeScript": "TS", "JavaScript": "JS", "CSS": "#", "PLpgSQL": "Pg", "HTML": "</>", "Solidity": "S", "C#": "C#", "C++": "C++", "C": "C", "Java": "Jv", "Shell": "$_"}
    colors = ["#ffb86b", CYAN, "#86b7ff", "#f7df82", PURPLE, "#91b9e9", "#ffae9d", GREEN]
    for i, name in enumerate(data["stack"]):
        col, row = i % 4, i // 4
        x, y = 44 + col * 282, 118 + row * 114
        color = colors[i]
        body += rect(x, y, 266, 98)
        body += rect(x + 16, y + 23, 50, 50, "#14243a", color, 13, 'stroke-opacity=".35"')
        body += text(x + 41, y + 55, abbreviations.get(name, name[:2]), 22, color, 700, "middle", mono=True)
        body += text(x + 82, y + 48, name, 17 if len(name) < 14 else 15, WHITE, 600)
        body += text(x + 82, y + 70, "BUILD / LEARN / SHARE", 9, MUTED, mono=True)
    body += '<path d="M70 358H1130" stroke="url(#aurora)" class="flow" opacity=".65"/>'
    live = data.get("snapshot", {}).get("source") == "GitHub"
    caption = "Observed primary languages in public repositories." if live else "Waiting for GitHub language data."
    body += text(600, 388, caption, 15, MUTED, anchor="middle")
    return svg(420, body, "Technology stack",
               ("Public-repository primary languages: " if live else "Configured technologies pending refresh: ") + ", ".join(data["stack"]) + ".")


def social(data):
    body = text(600, 48, "KEEP THE SIGNAL MOVING", 12, CYAN, 600, "middle", mono=True, extra='letter-spacing="3"')
    body += text(600, 107, "Make something worth noticing", 38, WHITE, 700, "middle")
    body += text(600, 148, "Thoughtful collaboration. Ambitious products. Useful open source.", 18, MUTED, anchor="middle")
    body += rect(388, 184, 424, 69, "#132238", "url(#aurora)", 34)
    body += text(600, 226, f'github.com/{data["username"]}', 22, WHITE, 600, "middle", mono=True)
    body += '<circle cx="348" cy="218" r="4" fill="#67e8f9" class="pulse"/>'
    body += '<circle cx="852" cy="218" r="4" fill="#b798ff" class="pulse"/>'
    body += text(600, 292, f'{data["name"]} / {data["username"]}', 13, MUTED, anchor="middle", mono=True)
    return svg(328, body, f'Connect with {data["name"]} on GitHub',
               f'Contact: {data["github"]}. The surrounding README image links to this GitHub profile.')


def build(data, avatar: Path | None):
    return {
        "hero.svg": hero(data, avatar),
        "highlights.svg": highlights(data),
        "stack.svg": stack(data),
        "social.svg": social(data),
    }
