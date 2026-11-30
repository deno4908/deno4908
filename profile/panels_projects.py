"""Local Aurora project constellation and ordered showcase panels."""

from textwrap import wrap

from svg_common import CYAN, GREEN, LINE, MUTED, PURPLE, WHITE, heading, pill, rect, svg, text


COLORS = (CYAN, PURPLE, GREEN, CYAN)


def _project_card(project, index, x, y, width=432):
    color = COLORS[index % len(COLORS)]
    body = rect(x, y, width, 134, "#101a2c", color, 18, 'stroke-opacity=".45"')
    body += rect(x + 18, y + 20, 4, 26, color, "none", 2)
    body += text(x + 36, y + 39, project["name"], 18, WHITE, 700)
    body += text(x + width - 20, y + 36, f"0{index + 1}", 11, color, anchor="end", mono=True)
    for line_index, line in enumerate(wrap(project["description"], width=49)[:2]):
        body += text(x + 22, y + 65 + line_index * 17, line, 13, MUTED)
    body += pill(x + 22, y + 95, project["language"], color)
    body += text(x + width - 22, y + 116, f'{project["stars"]} stars', 12, MUTED, anchor="end", mono=True)
    return f'<g class="float" style="animation-delay:-{index * 1.4}s">{body}</g>'


def _constellation(projects):
    body = heading("PROJECT CONSTELLATION", "Built, shipped, shared", "SELECTED PUBLIC REPOSITORIES")
    body += '<ellipse cx="600" cy="280" rx="210" ry="168" fill="url(#cyan-glow)"/>'
    # All four paths converge on one visual hub; no activity or dates are implied.
    for index, (target_x, target_y) in enumerate(((476, 196), (724, 196), (476, 362), (724, 362))):
        color = COLORS[index]
        path = f'M600 279 Q{target_x} 279 {target_x} {target_y}'
        body += f'<path d="{path}" fill="none" stroke="{color}" stroke-opacity=".2" stroke-width="2"/>'
        body += f'<path class="flow" d="{path}" fill="none" stroke="{color}" stroke-opacity=".65" stroke-width="1.4"/>'
        body += f'<circle cx="{target_x}" cy="{target_y}" r="4" fill="{color}"/>'
    body += f'<circle cx="600" cy="279" r="69" fill="#0b1526" stroke="{LINE}"/>'
    body += '<circle class="pulse" cx="600" cy="279" r="59" fill="none" stroke="url(#aurora)" stroke-width="1.5"/>'
    body += f'<path d="M580 253L566 266L580 279M620 253L634 266L620 279M606 248L594 285" fill="none" stroke="{CYAN}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
    body += text(600, 309, "OPEN SOURCE", 10, MUTED, 600, "middle", mono=True, extra='letter-spacing="1"')
    positions = ((44, 129), (724, 129), (44, 295), (724, 295))
    for index, (project, (x, y)) in enumerate(zip(projects, positions)):
        body += _project_card(project, index, x, y)
    body += text(600, 466, "Ideas connected through code, tools, and public work.", 13, MUTED, anchor="middle")
    return svg(
        492,
        body,
        "Selected project constellation",
        "Four selected public repositories connected in an animated Aurora constellation: "
        + ", ".join(project["name"] for project in projects)
        + ". Star counts are updated from public GitHub repository data.",
    )


def _timeline(projects):
    body = heading("PROJECT SHOWCASE", "The trail behind the builds", "DISPLAY ORDER / NO RELEASE DATES")
    body += f'<path d="M177 143H1023" stroke="{LINE}" stroke-width="2"/>'
    body += '<path class="flow" d="M177 143H1023" stroke="url(#aurora)" stroke-width="2" fill="none"/>'
    for index, project in enumerate(projects):
        x = 44 + index * 282
        cx = x + 133
        color = COLORS[index]
        body += f'<circle class="pulse" cx="{cx}" cy="143" r="20" fill="#101a2c" stroke="{color}" stroke-opacity=".6"/>'
        body += text(cx, 147, f"0{index + 1}", 11, color, 600, "middle", mono=True)
        body += f'<path d="M{cx} 163V178" stroke="{color}" stroke-opacity=".5"/>'
        body += rect(x, 178, 266, 87, "#101a2c", LINE, 14)
        body += text(x + 18, 209, project["name"], 17 if len(project["name"]) > 16 else 18, WHITE, 700)
        body += text(x + 18, 241, project["language"], 12, color, mono=True)
        body += text(x + 248, 241, f'{project["stars"]} stars', 11, MUTED, anchor="end", mono=True)
    return svg(
        300,
        body,
        "Ordered project showcase",
        "A visual sequence of the four selected repositories in display order. "
        "This sequence does not represent release dates, chronology, or development status.",
    )


def build(data):
    """Return two standalone panels using only the supplied project data."""
    live = data.get("snapshot", {}).get("source") == "GitHub"
    projects = [dict(project, stars=project["stars"] if live else "—") for project in data["projects"][:4]]
    return {"projects.svg": _constellation(projects), "timeline.svg": _timeline(projects)}
