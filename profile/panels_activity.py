"""Locally rendered profile statistics and an illustrative energy field."""

from svg_common import CYAN, GREEN, LINE, MUTED, PURPLE, WHITE, heading, rect, svg, text


def _icon(kind, x, y, color):
    paths = {
        "repos": '<path d="M3 2h18v22H3z M8 2v22 M12 8h5 M12 13h5"/>',
        "stars": '<path d="m13 1 3.5 7.5 8.3 1.1-6 5.8 1.5 8.2-7.3-3.9-7.3 3.9 1.5-8.2-6-5.8 8.3-1.1z"/>',
        "contributions": '<path d="m9 5-8 8 8 8 M17 5l8 8-8 8 M15 2l-4 22"/>',
        "followers": '<circle cx="10" cy="8" r="4"/><path d="M1 24v-3a9 9 0 0 1 18 0v3 M20 5a4 4 0 0 1 0 8 M22 17a7 7 0 0 1 4 7"/>',
    }
    return (f'<g transform="translate({x} {y})" stroke="{color}" stroke-width="1.7" '
            f'fill="none" stroke-linecap="round" stroke-linejoin="round">{paths[kind]}</g>')


def _stats(data):
    values = data["snapshot"]
    body = heading("PROFILE SNAPSHOT", "Momentum, made visible", "SUPPLIED VALUES / MANUAL REFRESH")
    colors = [CYAN, PURPLE, GREEN, CYAN]
    labels = ["Repositories", "Stars earned", "Contributions", "Followers"]
    keys = ["repos", "stars", "contributions", "followers"]
    for i, (key, label, color) in enumerate(zip(keys, labels, colors)):
        x = 44 + i * 282
        body += rect(x, 117, 266, 143, "#0d1728", LINE, 17)
        body += f'<path d="M{x + 18} 118h230" stroke="{color}" stroke-opacity=".6"/>'
        body += _icon(key, x + 21, 136, color)
        body += text(x + 24, 216, values[key], 46, WHITE, 700, mono=True)
        body += text(x + 242, 216, label, 14, MUTED, anchor="end")
        body += f'<circle cx="{x + 242}" cy="148" r="3" fill="{color}" class="pulse" style="animation-delay:-{i}s"/>'
    body += text(44, 290, "A snapshot of the work shared in public.", 13, MUTED)
    body += text(1156, 290, f"@{data['username']}", 13, CYAN, anchor="end", mono=True)
    return svg(314, body, f"{data['name']} profile statistics",
               "Manually maintained snapshot: " + ", ".join(f"{values[key]} {label.lower()}" for key, label in zip(keys, labels)) + ".")


def _heatmap(data):
    values = data["snapshot"]
    body = heading("ACTIVITY ENERGY", "The trail behind the work", "ABSTRACT FIELD / NO CALENDAR DATA")
    # This is deliberately not a calendar: exact daily activity was not supplied.
    # A deterministic permutation lights the supplied number of active-day markers.
    columns, rows = 38, 7
    total = columns * rows
    active_count = min(max(int(values["active_days"]), 0), total)
    lit = {(i * 67 + 19) % total: i for i in range(active_count)}
    body += rect(44, 116, 856, 151, "#0b1425", LINE, 16)
    shades = ["#286975", "#42a3ad", CYAN, PURPLE, GREEN]
    for column in range(columns):
        for row in range(rows):
            index = column * rows + row
            x, y = 62 + column * 21.5, 134 + row * 17
            if index in lit:
                rank = lit[index]
                color = shades[rank % len(shades)]
                body += rect(x, y, 14, 12, color, "none", 3,
                             f'class="pulse" style="animation-delay:-{rank % 9}s;animation-duration:{3 + rank % 4}s"')
            else:
                body += rect(x, y, 14, 12, "#16253a", "none", 3)
    body += rect(920, 116, 236, 151, "#101a2c", LINE, 16)
    body += text(940, 145, "SUPPLIED SNAPSHOT", 11, MUTED, 600, mono=True)
    body += text(942, 193, values["current_streak"], 37, CYAN, 700, mono=True)
    body += text(988, 189, "day current streak", 13, WHITE)
    body += text(942, 239, values["active_days"], 37, GREEN, 700, mono=True)
    body += text(1009, 235, "active days", 13, WHITE)
    body += text(44, 300, "Illustrative energy field · daily activity not supplied", 12, MUTED)
    body += text(1156, 300, f"{values['contributions']} contributions in supplied preview", 12, MUTED, anchor="end")
    return svg(328, body, f"{data['name']} illustrative contribution energy field",
               f"Decorative activity field, not a daily contribution calendar. Supplied snapshot: {values['current_streak']}-day current streak and {values['active_days']} active days. Daily activity data was not supplied.")


def build(data):
    return {"stats.svg": _stats(data), "heatmap.svg": _heatmap(data)}
