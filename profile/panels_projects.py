"""Orbital project constellation ('A universe of work') and sequence showcase."""

from svg_common import (
    BG,
    DASH,
    DIM,
    INDIGO,
    LINE,
    MUTED,
    WHITE,
    heading,
    lang_color,
    orbital_node,
    svg,
    text,
)


def _star_label(project):
    stars = project["stars"]
    unit = "star" if stars == 1 else "stars"
    return f'{project["language"]} · {stars} {unit}'


def _constellation(projects):
    body = heading("PROJECT CONSTELLATION", "A universe of work", "SELECTED PUBLIC REPOSITORIES")

    hub_x, hub_y = 594, 282
    satellites = (
        (228, 228, 390, 282, 42, False, -1.2),
        (960, 198, 815, 280, 42, True, -2.6),
        (908, 408, 825, 284, 40, False, -4.1),
    )

    # Render curved dotted orbital trajectories behind the translucent planetary nodes
    curves = []
    for index, (sx, sy, qx, qy, _, _, _) in enumerate(satellites):
        if index + 1 >= len(projects):
            break
        sat_project = projects[index + 1]
        sat_color = lang_color(sat_project["language"], INDIGO)
        path = f"M{hub_x} {hub_y} Q{qx} {qy} {sx} {sy}"
        curves.append((path, sat_color, 6.5 + index * 1.4))
        body += (f'<path d="{path}" fill="none" stroke="#263556" stroke-width="1.5" '
                 f'stroke-dasharray="4 9" stroke-linecap="round" class="flow"/>')

    # Subtle traveling telemetry pulses along each orbital path
    body += '<g aria-hidden="true">'
    for path, color, dur in curves:
        body += (f'<circle r="2.2" fill="{color}" opacity=".75">'
                 f'<animateMotion dur="{dur:.1f}s" repeatCount="indefinite" path="{path}"/>'
                 f'</circle>')
    body += '</g>'

    # Central primary repository planet
    if projects:
        hub = projects[0]
        hub_color = lang_color(hub["language"], INDIGO)
        # Render the hub without vertical float on its connector origin so curves stay anchored,
        # while the outer dashed orbit ring spins and inner aura gently pulses
        body += (
            f'<g transform="translate({hub_x} {hub_y})">'
            f'<g class="orbit-cw">'
            f'<circle r="94" fill="none" stroke="{hub_color}" stroke-opacity=".4" '
            f'stroke-width="1.25" stroke-dasharray="18 13"/>'
            f'<circle cx="94" cy="0" r="3.2" fill="{hub_color}"/>'
            f'<circle cx="94" cy="0" r="7" fill="{hub_color}" opacity=".22"/>'
            f'</g>'
            f'<circle r="83" fill="none" stroke="{hub_color}" stroke-opacity=".18" '
            f'stroke-width="1" class="pulse"/>'
            f'</g>'
            f'<circle cx="{hub_x}" cy="{hub_y}" r="76" fill="{hub_color}" fill-opacity=".19" '
            f'stroke="{hub_color}" stroke-opacity=".82" stroke-width="1.4"/>'
        )
        from svg_common import lang_icon
        body += lang_icon(hub["language"], hub_x, hub_y, scale=1.28, color=hub_color)
        body += text(hub_x, hub_y + 128, hub["name"], 21, WHITE, 600, "middle", mono=True)
        body += text(hub_x, hub_y + 153, _star_label(hub), 13.5, MUTED, 400, "middle", mono=True)

    # Satellite repository planets
    for index, (sx, sy, _, _, radius, cw, delay) in enumerate(satellites):
        if index + 1 >= len(projects):
            break
        project = projects[index + 1]
        color = lang_color(project["language"], INDIGO)
        body += orbital_node(sx, sy, radius, color, project["language"],
                             clockwise=cw, icon_scale=1.02, delay=delay)
        body += text(sx, sy + radius + 44, project["name"], 19, WHITE, 600, "middle", mono=True)
        body += text(sx, sy + radius + 68, _star_label(project), 13, MUTED, 400, "middle", mono=True)

    return svg(
        548,
        body,
        "Selected project constellation",
        "Four selected public repositories connected in an animated orbital constellation: "
        + ", ".join(project["name"] for project in projects)
        + ". Star counts are updated from public GitHub repository data.",
    )


def _timeline(projects):
    body = heading("PROJECT SHOWCASE", "The trail behind the builds", "DISPLAY ORDER · NO RELEASE DATES")
    track_y = 206
    body += (f'<line x1="154" y1="{track_y}" x2="1046" y2="{track_y}" '
             f'stroke="{DASH}" stroke-width="1.6" stroke-dasharray="5 10"/>')
    body += (f'<path class="flow" d="M154 {track_y}H1046" stroke="#364b78" '
             f'stroke-width="1.6" fill="none"/>')
    body += (f'<circle r="2.4" fill="#58a6ff" opacity=".75" aria-hidden="true">'
             f'<animateMotion dur="9s" repeatCount="indefinite" path="M154 {track_y}H1046"/>'
             f'</circle>')

    for index, project in enumerate(projects):
        cx = 186 + index * 276
        color = lang_color(project["language"], INDIGO)
        body += text(cx, 140, f"0{index + 1}", 11, DIM, 600, "middle", mono=True, extra='letter-spacing="1.6"')
        body += orbital_node(cx, track_y, 34, color, project["language"],
                             clockwise=(index % 2 == 0), icon_scale=.92, delay=-index * 1.3)
        name_size = 16.5 if len(project["name"]) > 16 else 18
        body += text(cx, 282, project["name"], name_size, WHITE, 600, "middle", mono=True)
        body += text(cx, 305, _star_label(project), 12.5, MUTED, 400, "middle", mono=True)

    return svg(
        344,
        body,
        "Ordered project showcase",
        "A visual sequence of the four selected repositories in display order. "
        "This sequence does not represent release dates, chronology, or development status.",
    )


def build(data):
    """Return two standalone orbital project panels using only supplied project data."""
    live = data.get("snapshot", {}).get("source") == "GitHub"
    projects = [dict(project, stars=project["stars"] if live else "—") for project in data["projects"][:4]]
    return {"projects.svg": _constellation(projects), "timeline.svg": _timeline(projects)}
