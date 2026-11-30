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
        f'<g class="{spin}">'
        f'<circle r="24" fill="none" stroke="{color}" stroke-opacity=".4" stroke-dasharray="10 8"/>'
        f'<circle cx="24" cy="0" r="2.2" fill="{color}" opacity=".9"/>'
        f'</g>'
        f'<circle r="18" fill="{color}" fill-opacity=".18" stroke="{color}" stroke-opacity=".75" stroke-width="1.2"/>'
        f'<g stroke="{color}" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round">{paths[kind]}</g>'
        f'</g>'
    )


def _stats(data):
    live = _from_github(data)
    body = '''<defs>
<linearGradient id="stat-sheen" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#edf4ff" stop-opacity="0"/><stop offset=".5" stop-color="#edf4ff" stop-opacity=".07"/><stop offset="1" stop-color="#edf4ff" stop-opacity="0"/></linearGradient>
<clipPath id="stat-cards-clip"><rect x="48" y="132" width="1104" height="150" rx="16"/></clipPath>
</defs>
<style>
.eq-bar{transform-box:fill-box;transform-origin:bottom center;animation:eq-pulse 2.2s ease-in-out infinite}
.stat-beam{stroke-dasharray:52 240;animation:stat-beam 4.5s linear infinite}
.stat-sheen{animation:stat-sheen 7.5s ease-in-out infinite}
.stat-meter{transform-box:fill-box;transform-origin:left center;animation:stat-meter 5.5s ease-in-out infinite}
@keyframes eq-pulse{0%,100%{transform:scaleY(.35);opacity:.45}50%{transform:scaleY(1);opacity:.95}}
@keyframes stat-beam{from{stroke-dashoffset:292}to{stroke-dashoffset:0}}
@keyframes stat-sheen{0%,55%{transform:translateX(-260px);opacity:0}65%{opacity:1}85%{opacity:1}100%{transform:translateX(1220px);opacity:0}}
@keyframes stat-meter{0%,100%{transform:scaleX(.58);opacity:.5}50%{transform:scaleX(1);opacity:.95}}
@media(prefers-reduced-motion:reduce){.eq-bar,.stat-beam,.stat-sheen,.stat-meter{animation:none}.stat-sheen{display:none}}
</style>'''
    body += heading("GITHUB SIGNAL", "Momentum, made visible",
                    "REFRESHED FROM GITHUB" if live else "AWAITING FIRST GITHUB REFRESH")
    # Traveling telemetry pulse along the header dashed rule
    body += (f'<circle r="2.2" fill="{BLUE}" opacity=".85" aria-hidden="true">'
             f'<animateMotion dur="6.5s" repeatCount="indefinite" path="M58 108H1142"/></circle>')

    colors = (BLUE, GOLD, EMERALD, INDIGO)
    labels = ("Repositories", "Stars earned", "Contributions", "Followers")
    keys = ("repos", "stars", "contributions", "followers")
    bar_heights = (
        (10, 18, 13, 21, 14),
        (14, 11, 20, 15, 19),
        (12, 22, 16, 24, 18),
        (15, 13, 19, 12, 17),
    )

    for i, (key, label, color) in enumerate(zip(keys, labels, colors)):
        x = 48 + i * 280
        body += f'<g class="float" style="animation-delay:-{i * 1.1:.1f}s">'
        body += rect(x, 132, 264, 150, PANEL, LINE, 16)
        # Animated light beam tracing the top edge of each card
        body += (f'<path d="M{x + 16} 132.5H{x + 248}" stroke="{color}" stroke-width="1.5" '
                 f'stroke-linecap="round" opacity=".8" class="stat-beam" style="animation-delay:-{i * 1.05:.2f}s"/>')
        body += _icon_badge(key, x + 42, 170, color, clockwise=(i % 2 == 0))

        # Live telemetry equalizer bars in the right half of each card
        body += '<g aria-hidden="true">'
        for b_idx, bh in enumerate(bar_heights[i]):
            bx = x + 194 + b_idx * 9
            by = 258 - bh
            body += (f'<rect x="{bx}" y="{by}" width="4.5" height="{bh}" rx="2" fill="{color}" '
                     f'class="eq-bar" style="animation-delay:-{(i * 0.4 + b_idx * 0.28):.2f}s"/>')
        body += '</g>'

        value = _metric(data, key)
        body += text(x + 24, 236, value, 40 if len(value) < 7 else 32,
                     WHITE, 700, mono=True, extra=f'id="metric-{key}"')
        body += text(x + 24, 261, label, 13, MUTED, 400, mono=True)

        # Subtle animated progress trace at bottom of card
        body += f'<rect x="{x + 24}" y="271" width="136" height="2" rx="1" fill="{LINE}"/>'
        body += (f'<rect x="{x + 24}" y="271" width="102" height="2" rx="1" fill="{color}" '
                 f'class="stat-meter" style="animation-delay:-{i * 0.9:.1f}s"/>')

        # Radar ping beacon
        beacon_color = color if live else MUTED
        body += (f'<circle cx="{x + 238}" cy="156" r="3" fill="none" stroke="{beacon_color}" '
                 f'stroke-width="1.2" class="radar-ping" style="animation-delay:-{i * 0.65:.2f}s"/>')
        body += f'<circle cx="{x + 238}" cy="156" r="3" fill="{beacon_color}" class="pulse" style="animation-delay:-{i}s"/>'
        body += '</g>'

    # Subtle periodic light sheen across the 4 cards
    body += ('<g clip-path="url(#stat-cards-clip)" aria-hidden="true">'
             '<polygon points="0,132 140,132 70,282 -70,282" fill="url(#stat-sheen)" class="stat-sheen"/>'
             '</g>')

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
    body = f'''<defs>
<clipPath id="heatmap-well"><rect x="48" y="130" width="852" height="152" rx="16"/></clipPath>
<linearGradient id="heatmap-sweep" x1="0" y1="0" x2="1" y2="0"><stop stop-color="{EMERALD}" stop-opacity="0"/><stop offset=".86" stop-color="{EMERALD}" stop-opacity=".11"/><stop offset="1" stop-color="#39d353" stop-opacity=".55"/></linearGradient>
</defs>
<style>
.hm-scan{{animation:hm-scan 7.5s linear infinite}}
.hm-live{{animation:hm-live 3.8s ease-in-out infinite}}
.hm-bar{{transform-box:fill-box;transform-origin:left center;animation:hm-bar 4.6s ease-in-out infinite}}
@keyframes hm-scan{{0%{{transform:translateX(-110px);opacity:0}}8%{{opacity:1}}88%{{opacity:1}}100%{{transform:translateX(890px);opacity:0}}}}
@keyframes hm-live{{0%,100%{{opacity:.62}}50%{{opacity:1}}}}
@keyframes hm-bar{{0%,100%{{transform:scaleX(.65);opacity:.55}}50%{{transform:scaleX(1);opacity:1}}}}
@media(prefers-reduced-motion:reduce){{.hm-scan,.hm-live,.hm-bar{{animation:none}}.hm-scan{{display:none}}.hm-live{{opacity:1}}}}
</style>'''
    body += heading("CONTRIBUTION CALENDAR", "The trail behind the work",
                    "GITHUB · SUNDAY → SATURDAY" if days else "AWAITING FIRST GITHUB REFRESH")
    body += (f'<circle r="2.2" fill="{EMERALD}" opacity=".85" aria-hidden="true">'
             f'<animateMotion dur="7s" repeatCount="indefinite" path="M58 108H1142"/></circle>')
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
                extra_cls = ""
                if day in days:
                    count = days[day]
                    level = min(4, max(1, (count * 4 + maximum - 1) // maximum)) if count else 0
                    label = f"{day.isoformat()}: {count} contributions"
                    attributes = f'data-date="{day.isoformat()}" data-count="{count}"'
                    color = shades[level]
                    if level > 0:
                        delay = ((column * 0.14) + (row * 0.22)) % 3.8
                        extra_cls = f' class="hm-live" style="animation-delay:-{delay:.2f}s"'
                else:
                    label = f"{day.isoformat()}: no data in this refresh"
                    attributes = f'data-date="{day.isoformat()}" data-missing="true"'
                    color = BG
                body += (f'<rect x="{x:.3f}" y="{y}" width="10" height="10" rx="2" '
                         f'fill="{color}" {attributes}{extra_cls}><title>{label}</title></rect>')
        # Emerald radar beam sweeping continuously across the calendar matrix
        body += ('<g clip-path="url(#heatmap-well)" aria-hidden="true">'
                 '<g class="hm-scan">'
                 '<rect x="48" y="130" width="96" height="152" fill="url(#heatmap-sweep)"/>'
                 '<line x1="144" y1="132" x2="144" y2="280" stroke="#39d353" stroke-opacity=".55" stroke-width="1.2"/>'
                 '</g></g>')
        description = (f"Actual GitHub contributions from {first.isoformat()} through {last.isoformat()}, "
                       f"{sum(days.values())} contributions. Columns are weeks, rows Sunday through Saturday. "
                       "Each cell contains its date and count. Dates absent from the refresh are marked unknown. "
                       + _updated(data) + ".")
    else:
        body += text(474, 198, "Awaiting first GitHub refresh", 21, WHITE, 600, "middle", mono=True)
        body += text(474, 230, "Actual dated contributions will appear here.", 13, MUTED, anchor="middle", mono=True)

    body += rect(918, 130, 234, 152, PANEL, LINE, 16)
    # Dual concentric counter-rotating orbital widget with orbiting satellite dot
    body += (f'<g transform="translate(1118 164)" aria-hidden="true">'
             f'<g class="orbit-cw">'
             f'<circle r="19" fill="none" stroke="{GOLD}" stroke-opacity=".38" stroke-dasharray="8 7"/>'
             f'<circle cx="19" cy="0" r="2.1" fill="{GOLD}"/>'
             f'</g>'
             f'<g class="orbit-ccw">'
             f'<circle r="11" fill="none" stroke="{EMERALD}" stroke-opacity=".42" stroke-dasharray="5 5"/>'
             f'<circle cx="-11" cy="0" r="1.7" fill="{EMERALD}"/>'
             f'</g>'
             f'</g>')
    body += f'<circle cx="942" cy="154" r="2.8" fill="none" stroke="{EMERALD}" stroke-width="1.1" class="radar-ping"/>'
    body += f'<circle cx="942" cy="154" r="2.8" fill="{EMERALD}" class="pulse"/>'
    body += text(954, 158, "GITHUB ACTIVITY", 10.5, MUTED, 600, mono=True, extra='letter-spacing="1.4"')
    body += text(940, 206, _metric(data, "current_streak"), 30, GOLD, 700, mono=True,
                 extra='id="metric-current-streak"')
    body += text(1132, 202, "day streak", 12.5, MUTED, anchor="end", mono=True)
    body += f'<rect x="940" y="214" width="192" height="2" rx="1" fill="{LINE}"/>'
    body += f'<rect x="940" y="214" width="118" height="2" rx="1" fill="{GOLD}" class="hm-bar"/>'
    body += text(940, 254, _metric(data, "active_days"), 30, EMERALD, 700, mono=True,
                 extra='id="metric-active-days"')
    body += text(1132, 250, "active days", 12.5, MUTED, anchor="end", mono=True)
    body += f'<rect x="940" y="262" width="192" height="2" rx="1" fill="{LINE}"/>'
    body += f'<rect x="940" y="262" width="154" height="2" rx="1" fill="{EMERALD}" class="hm-bar" style="animation-delay:-1.8s"/>'
    body += text(48, 312, _updated(data) if live else "Awaiting first GitHub refresh", 11.5, MUTED, mono=True)
    body += text(1152, 312, "Public GitHub contributions · last year", 11.5, MUTED, anchor="end", mono=True)
    description += (f" Current streak: {_metric(data, 'current_streak')} days. "
                    f"Active days in the last year: {_metric(data, 'active_days')}.")
    return svg(340, body, f"{data['name']} GitHub contribution calendar", description)


def build(data):
    return {"stats.svg": _stats(data), "heatmap.svg": _heatmap(data)}
