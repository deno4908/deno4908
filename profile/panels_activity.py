"""Render refreshed GitHub statistics and a dated contribution calendar."""

from datetime import date, datetime, timedelta, timezone

from svg_common import CYAN, GREEN, LINE, MUTED, PURPLE, WHITE, heading, rect, svg, text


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
    live = _from_github(data)
    body = heading("GITHUB SIGNAL", "Momentum, made visible",
                   "REFRESHED FROM GITHUB" if live else "AWAITING FIRST GITHUB REFRESH")
    colors = [CYAN, PURPLE, GREEN, CYAN]
    labels = ["Repositories", "Stars earned", "Contributions", "Followers"]
    keys = ["repos", "stars", "contributions", "followers"]
    for i, (key, label, color) in enumerate(zip(keys, labels, colors)):
        x = 44 + i * 282
        body += rect(x, 117, 266, 143, "#0d1728", LINE, 17)
        body += f'<path d="M{x + 18} 118h230" stroke="{color}" stroke-opacity=".6"/>'
        body += _icon(key, x + 21, 136, color)
        value = _metric(data, key)
        body += text(x + 24, 211, value, 46 if len(value) < 7 else 35,
                     WHITE, 700, mono=True)
        body += text(x + 24, 241, label, 14, MUTED)
        body += f'<circle cx="{x + 242}" cy="148" r="3" fill="{color if live else MUTED}" class="pulse" style="animation-delay:-{i}s"/>'
    body += text(44, 290, _updated(data) if live else "Awaiting first GitHub refresh", 13, MUTED)
    body += text(1156, 290, f"@{data['username']}", 13, CYAN, anchor="end", mono=True)
    return svg(314, body, f"{data['name']} profile statistics",
               ("Statistics refreshed from GitHub: " + ", ".join(f"{_metric(data, key)} {label.lower()}" for key, label in zip(keys, labels))
                + ". " + _updated(data) + ".") if live else
               "Awaiting the first GitHub refresh. Unknown metrics are shown as dashes.")


def _heatmap(data):
    days = _calendar(data)
    body = heading("CONTRIBUTION CALENDAR", "The trail behind the work",
                   "GITHUB / SUNDAY → SATURDAY" if days else "AWAITING FIRST GITHUB REFRESH")
    body += rect(44, 116, 856, 151, "#0b1425", LINE, 16)
    description = "Awaiting the first GitHub refresh. No contribution history has been invented."
    if days:
        first, last = min(days), max(days)
        start = first - timedelta(days=(first.weekday() + 1) % 7)
        columns = (last - start).days // 7 + 1
        if columns > 54:
            raise ValueError("Contribution calendar exceeds 54 weeks; provide a one-year window.")
        pitch = min(15, 786 / max(columns, 53))
        maximum = max(days.values(), default=0)
        shades = ["#16253a", "#285c6a", "#368f9e", "#52c7cf", GREEN]
        body += text(90, 139, f"{first.isoformat()} → {last.isoformat()}", 10, MUTED, mono=True)
        body += text(881, 139, f"{sum(days.values()):,} contributions", 10, CYAN, anchor="end", mono=True)
        for row, label in ((1, "M"), (3, "W"), (5, "F")):
            body += text(65, 159 + row * 14, label, 9, MUTED, mono=True)
        for column in range(columns):
            for row in range(7):
                day = start + timedelta(days=column * 7 + row)
                x, y = 90 + column * pitch, 151 + row * 14
                if day in days:
                    count = days[day]
                    level = min(4, max(1, (count * 4 + maximum - 1) // maximum)) if count else 0
                    label = f"{day.isoformat()}: {count} contributions"
                    attributes = f'data-date="{day.isoformat()}" data-count="{count}"'
                    color = shades[level]
                else:
                    label = f"{day.isoformat()}: no data in this refresh"
                    attributes = f'data-date="{day.isoformat()}" data-missing="true"'
                    color = "#080f1c"
                body += (f'<rect x="{x:.3f}" y="{y}" width="10" height="10" rx="2" '
                         f'fill="{color}" {attributes}><title>{label}</title></rect>')
        description = (f"Actual GitHub contributions from {first.isoformat()} through {last.isoformat()}, "
                       f"{sum(days.values())} contributions. Columns are weeks, rows Sunday through Saturday. "
                       "Each cell contains its date and count. Dates absent from the refresh are marked unknown. "
                       + _updated(data) + ".")
    else:
        body += text(472, 183, "Awaiting first GitHub refresh", 23, WHITE, 600, "middle")
        body += text(472, 219, "Actual dated contributions will appear here.", 14, MUTED, anchor="middle")
    body += rect(920, 116, 236, 151, "#101a2c", LINE, 16)
    body += text(940, 145, "GITHUB ACTIVITY", 11, MUTED, 600, mono=True)
    body += text(942, 193, _metric(data, "current_streak") if days else "—", 32, CYAN, 700, mono=True)
    body += text(1136, 189, "day streak", 13, WHITE, anchor="end")
    body += text(942, 239, _metric(data, "active_days") if days else "—", 32, GREEN, 700, mono=True)
    body += text(1136, 235, "active days", 13, WHITE, anchor="end")
    body += text(44, 300, _updated(data) if days else "Awaiting first GitHub refresh", 12, MUTED)
    body += text(1156, 300, "Public GitHub contributions · last year", 12, MUTED, anchor="end")
    return svg(328, body, f"{data['name']} GitHub contribution calendar", description)


def build(data):
    return {"stats.svg": _stats(data), "heatmap.svg": _heatmap(data)}
