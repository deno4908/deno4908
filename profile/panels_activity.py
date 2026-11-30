"""Render refreshed GitHub telemetry statistics and dated contribution matrix."""

from datetime import date, datetime, timedelta, timezone

from svg_common import (
    BG,
    BLUE,
    EMERALD,
    GOLD,
    INDIGO,
    LINE,
    MUTED,
    PANEL,
    WELL,
    WHITE,
    heading,
    rect,
    svg,
    text,
)


def _from_github(data):
    return str(data.get("snapshot", {}).get("source", "")).casefold() == "github"


def _updated(data):
    value = data.get("updated_at") or data.get("snapshot", {}).get("updated_at")
    if not value:
        return "Awaiting first GitHub refresh"
    try:
        timestamp = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if timestamp.tzinfo is None:
            timestamp = timestamp.replace(tzinfo=timezone.utc)
        return "Updated " + timestamp.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    except ValueError:
        return "Update time unavailable"


def _metric(data, key):
    value = data.get("snapshot", {}).get(key)
    if not _from_github(data) or value is None:
        return "—"
    return f"{int(value):,}"


def _calendar(data):
    """Keep supplied dates and counts; missing dates remain explicitly unknown."""
    if not _from_github(data):
        return {}
    days = {}
    for entry in data.get("calendar", {}).get("days", []):
        day = date.fromisoformat(entry["date"])
        count = entry["count"]
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            raise ValueError(f"Invalid contribution count for {day.isoformat()}.")
        if day in days:
            raise ValueError(f"Duplicate contribution date: {day.isoformat()}.")
        days[day] = count
    return days


def _icon_badge(kind, cx, cy, color, clockwise=True):
    paths = {
        "repos": '<path d="M-7 -9h14v18H-7z M-3 -9v18 M1 -4h4 M1 1h4"/>',
        "stars": '<path d="m0 -10 2.7 5.8 6.4.8-4.6 4.5 1.1 6.3L0 4.4l-5.6 3 1.1-6.3-4.6-4.5 6.4-.8z"/>',
        "contributions": '<path d="m-4 -6-6 6 6 6 M4 -6l6 6-6 6 M2 -9l-4 18"/>',
        "followers": '<circle cx="-1" cy="-4" r="3.5"/><path d="M-8 9v-2a7 7 0 0 1 14 0v2 M6 -6a3 3 0 0 1 0 6 M8 3a5.5 5.5 0 0 1 3 6"/>',
    }
    spin = "orbit-cw" if clockwise else "orbit-ccw"
    return (
        f'<g transform="translate({cx} {cy})" aria-hidden="true">'
        f'<circle r="24" fill="none" stroke="{color}" stroke-opacity=".34" stroke-dasharray="10 8" class="{spin}"/>'
        f'<circle r="18" fill="{color}" fill-opacity=".18" stroke="{color}" stroke-opacity=".72" stroke-width="1.2"/>'
        f'<g stroke="{color}" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round">{paths[kind]}</g>'
        f'</g>'
    )


def _stats(data):
    live = _from_github(data)
    body = heading("GITHUB SIGNAL", "Momentum, made visible",
                   "REFRESHED FROM GITHUB" if live else "AWAITING FIRST GITHUB REFRESH")
    colors = (BLUE, GOLD, EMERALD, INDIGO)
    labels = ("Repositories", "Stars earned", "Contributions", "Followers")
    keys = ("repos", "stars", "contributions", "followers")
    for i, (key, label, color) in enumerate(zip(keys, labels, colors)):
        x = 48 + i * 280
        body += rect(x, 132, 264, 150, PANEL, LINE, 16)
        body += _icon_badge(key, x + 42, 170, color, clockwise=(i % 2 == 0))
        value = _metric(data, key)
        body += text(x + 24, 238, value, 40 if len(value) < 7 else 32,
                     WHITE, 700, mono=True, extra=f'id="metric-{key}"')
        body += text(x + 24, 264, label, 13, MUTED, 400, mono=True)
        body += f'<circle cx="{x + 238}" cy="156" r="3" fill="{color if live else MUTED}" class="pulse" style="animation-delay:-{i}s"/>'
    body += text(48, 312, _updated(data) if live else "Awaiting first GitHub refresh", 12, MUTED, mono=True)
    body += text(1152, 312, f"@{data['username']}", 12.5, BLUE, anchor="end", mono=True)
    return svg(
        336,
        body,
        f"{data['name']} profile statistics",
        ("Statistics refreshed from GitHub: " + ", ".join(f"{_metric(data, key)} {label.lower()}" for key, label in zip(keys, labels))
         + ". " + _updated(data) + ".") if live else
        "Awaiting the first GitHub refresh. Unknown metrics are shown as dashes.",
    )


def _heatmap(data):
    days = _calendar(data)
    live = _from_github(data)
    body = heading("CONTRIBUTION CALENDAR", "The trail behind the work",
                   "GITHUB · SUNDAY → SATURDAY" if days else "AWAITING FIRST GITHUB REFRESH")
    body += rect(48, 130, 852, 152, WELL, LINE, 16)
    description = "Awaiting the first GitHub refresh. No contribution history has been invented."
    if days:
        first, last = min(days), max(days)
        start = first - timedelta(days=(first.weekday() + 1) % 7)
        columns = (last - start).days // 7 + 1
        if columns > 54:
            raise ValueError("Contribution calendar exceeds 54 weeks; provide a one-year window.")
        pitch = min(15, 782 / max(columns, 53))
        maximum = max(days.values(), default=0)
        shades = ["#0f1628", "#0e4429", "#006d32", "#26a641", "#39d353"]
        body += text(92, 153, f"{first.isoformat()} → {last.isoformat()}", 10, MUTED, mono=True)
        body += text(880, 153, f"{sum(days.values()):,} contributions", 10, EMERALD, anchor="end", mono=True)
        for row, label in ((1, "M"), (3, "W"), (5, "F")):
            body += text(68, 173 + row * 14, label, 9, MUTED, mono=True)
        for column in range(columns):
            for row in range(7):
                day = start + timedelta(days=column * 7 + row)
                x, y = 92 + column * pitch, 165 + row * 14
                if day in days:
                    count = days[day]
                    level = min(4, max(1, (count * 4 + maximum - 1) // maximum)) if count else 0
                    label = f"{day.isoformat()}: {count} contributions"
                    attributes = f'data-date="{day.isoformat()}" data-count="{count}"'
                    color = shades[level]
                else:
                    label = f"{day.isoformat()}: no data in this refresh"
                    attributes = f'data-date="{day.isoformat()}" data-missing="true"'
                    color = BG
                body += (f'<rect x="{x:.3f}" y="{y}" width="10" height="10" rx="2" '
                         f'fill="{color}" {attributes}><title>{label}</title></rect>')
        description = (f"Actual GitHub contributions from {first.isoformat()} through {last.isoformat()}, "
                       f"{sum(days.values())} contributions. Columns are weeks, rows Sunday through Saturday. "
                       "Each cell contains its date and count. Dates absent from the refresh are marked unknown. "
                       + _updated(data) + ".")
    else:
        body += text(474, 198, "Awaiting first GitHub refresh", 21, WHITE, 600, "middle", mono=True)
        body += text(474, 230, "Actual dated contributions will appear here.", 13, MUTED, anchor="middle", mono=True)

    body += rect(918, 130, 234, 152, PANEL, LINE, 16)
    body += (f'<g transform="translate(1118 164)" aria-hidden="true">'
             f'<circle r="18" fill="none" stroke="{GOLD}" stroke-opacity=".28" stroke-dasharray="8 8" class="orbit-cw"/>'
             f'</g>')
    body += text(938, 158, "GITHUB ACTIVITY", 10.5, MUTED, 600, mono=True, extra='letter-spacing="1.4"')
    body += text(940, 206, _metric(data, "current_streak"), 30, GOLD, 700, mono=True,
                 extra='id="metric-current-streak"')
    body += text(1132, 202, "day streak", 12.5, MUTED, anchor="end", mono=True)
    body += text(940, 252, _metric(data, "active_days"), 30, EMERALD, 700, mono=True,
                 extra='id="metric-active-days"')
    body += text(1132, 248, "active days", 12.5, MUTED, anchor="end", mono=True)
    body += text(48, 312, _updated(data) if live else "Awaiting first GitHub refresh", 11.5, MUTED, mono=True)
    body += text(1152, 312, "Public GitHub contributions · last year", 11.5, MUTED, anchor="end", mono=True)
    description += (f" Current streak: {_metric(data, 'current_streak')} days. "
                    f"Active days in the last year: {_metric(data, 'active_days')}.")
    return svg(340, body, f"{data['name']} GitHub contribution calendar", description)


def build(data):
    return {"stats.svg": _stats(data), "heatmap.svg": _heatmap(data)}
