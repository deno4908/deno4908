"""Export the GitHub profile README and self-contained animated SVG panels.

Run from the repository root: python profile/build_profile.py
Requires Python 3.12+ and Pillow 11.0.0.
"""

import argparse
import json
import re
import xml.etree.ElementTree as ET
from html import escape
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from avatar import load_avatar
from panels_activity import build as activity_panels
from panels_identity import build as identity_panels
from panels_projects import build as project_panels

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "profile"
ASSETS = ROOT / "assets" / "profile"


def image(name, alt):
    return f'<img src="./assets/profile/{name}.svg" width="100%" alt="{escape(alt, quote=True)}">'


def readme(data):
    name = escape(data["name"])
    username = escape(data["username"])
    github = escape(data["github"], quote=True)
    counts = data["snapshot"]
    focus = " · ".join(f'<code>{escape(item)}</code>' for item in data["focus"])
    stack = " · ".join(escape(item) for item in data["stack"])
    separator = '<p align="center"><sub>✦ ───────────────────────────── ✦</sub></p>'
    projects = []
    for project in data["projects"]:
        projects.append(f'''    <td width="25%" valign="top">
      <p><strong><a href="{escape(project['url'], quote=True)}">{escape(project['name'])}</a></strong></p>
      <p>{escape(project['description'])}</p>
      <p><sub>{escape(project['language'])} · ⭐ {project['stars']}</sub></p>
    </td>''')
    project_table = "\n".join(projects)
    return f'''<div align="center">
  <p><sub>AURORA PROFILE · {username.upper()} · BUILDING IN PUBLIC</sub></p>
  {image("hero", f"{data['name']} animated Living Identity: loading sequence, GitHub avatar in ASCII and dimensional ASCII name")}
  <p><strong>{escape(data['role'])}</strong> · {escape(data['location'])}</p>
  <p>{escape(data['bio'])}</p>
  <p><a href="{github}">GitHub</a> · <a href="{github}?tab=repositories">Explore repositories</a></p>
</div>

{separator}

<h2>Identity, with signal</h2>

<table width="100%">
  <tr>
    <td width="62%" valign="top">
      <p>{escape(data['bio'])}</p>
      <p><strong>Focus:</strong> {focus}</p>
      <p><sub>Thoughtful collaboration, ambitious products, and useful open source.</sub></p>
    </td>
    <td width="38%" valign="top">
      <p><code>PROFILE SNAPSHOT</code></p>
      <p><strong>{counts['repos']}</strong> repos<br><strong>{counts['stars']}</strong> stars<br><strong>{counts['contributions']}</strong> contributions<br><strong>{counts['followers']}</strong> followers</p>
      <p><sub>Values from the supplied profile snapshot.</sub></p>
    </td>
  </tr>
</table>

{separator}

<h2>What moves the work</h2>

{image("highlights", "Focus cards: Jupyter Notebook, Python and TypeScript")}

<p align="center"><sub>Positioning is useful when the proof is close behind it.</sub></p>

{separator}

<h2>The tools behind the signal</h2>

{image("stack", "Technology stack: " + ', '.join(data['stack']))}

<p align="center"><sub>{stack} · chosen for the work</sub></p>

{separator}

<h2>Built, shipped, shared</h2>

{image("projects", "Project constellation: " + ', '.join(project['name'] for project in data['projects']))}

{image("timeline", "Selected projects in display order; no release dates implied")}

<table width="100%">
  <tr>
{project_table}
  </tr>
</table>

{separator}

<h2>Momentum, made visible</h2>

{image("stats", f"Profile snapshot: {counts['repos']} repositories, {counts['stars']} stars, {counts['contributions']} contributions and {counts['followers']} followers")}

{separator}

<h2>The trail behind the work</h2>

{image("heatmap", "Illustrative activity energy field, not a calendar of actual daily contributions")}

<p align="center"><sub>{counts['current_streak']} day streak · {counts['active_days']} active days in the supplied snapshot. The energy field is illustrative.</sub></p>

{separator}

<div align="center">
  <p><sub>KEEP THE SIGNAL MOVING</sub></p>
  <h2>Make something worth noticing</h2>
  <p>I like working with people who care about craft, context, and shipping the useful version.</p>
  <a href="{github}">{image("social", f"Connect with {data['name']} on GitHub: {data['github']}")}</a>
  <p><a href="{github}">GitHub</a></p>
  <p><sub>{name} · {username} · Built with local SVG</sub></p>
</div>
'''


def validate(panels, markdown):
    ns = "{http://www.w3.org/2000/svg}"
    for filename, content in panels.items():
        root = ET.fromstring(content)
        assert root.tag == ns + "svg", filename
        assert root.find(ns + "title") is not None, filename
        assert root.find(ns + "desc") is not None, filename
        for element in root.iter():
            assert element.tag not in {ns + "script", ns + "foreignObject"}, filename
            for attr, value in element.attrib.items():
                assert not attr.lower().startswith("on"), (filename, attr)
                if attr.split("}")[-1] == "href":
                    assert value.startswith(("#", "data:image/png;base64,")), (filename, value)
        assert not re.search(r"url\(\s*['\"]?https?://", content), filename
    refs = re.findall(r'<img src="([^\"]+)"', markdown)
    assert len(refs) == 8, refs
    for ref in refs:
        assert ref.startswith("./assets/profile/"), ref
        assert (ROOT / ref).exists(), ref
    assert "<script" not in markdown


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh-avatar", action="store_true", help="Download the selected public GitHub avatar before rendering.")
    parser.add_argument("--preview-without-avatar", action="store_true", help="Layout preview only; shows a labeled placeholder and does not create a publishable ZIP.")
    args = parser.parse_args()
    data = json.loads((SOURCE / "content.json").read_text(encoding="utf-8"))
    if args.preview_without_avatar:
        avatar = None
        (ROOT / "deno4908-profile.zip").unlink(missing_ok=True)
    else:
        try:
            avatar = load_avatar(ROOT, data["avatar"], refresh=args.refresh_avatar)
        except Exception as error:
            raise SystemExit(f"Could not load the selected GitHub avatar: {error}\nRun python -B profile/build_profile.py --refresh-avatar with network access. No CV portrait is used.") from error
    panels = identity_panels(data, avatar)
    panels.update(project_panels(data))
    panels.update(activity_panels(data))
    ASSETS.mkdir(parents=True, exist_ok=True)
    for filename, content in panels.items():
        (ASSETS / filename).write_text(content, encoding="utf-8")
    markdown = readme(data)
    validate(panels, markdown)
    (ROOT / "README.md").write_text(markdown, encoding="utf-8")
    preview_body = markdown.replace('./assets/profile/', '../assets/profile/')
    preview = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(data['name'])} — README preview</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#0d1117;color:#e6edf3;font:16px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif}}
article{{max-width:1012px;margin:32px auto;padding:32px 40px;border:1px solid #30363d;border-radius:8px;background:#0d1117}}
a{{color:#79c0ff;text-decoration:none}}a:hover{{text-decoration:underline}}img{{max-width:100%;height:auto;vertical-align:middle}}
h2{{font-size:24px;margin:28px 0 16px;padding-bottom:8px;border-bottom:1px solid #30363d}}p{{margin:0 0 16px}}sub{{font-size:12px;color:#9daec4}}
table{{border-collapse:collapse;width:100%;margin:16px 0 24px;table-layout:fixed}}td{{padding:16px;border:1px solid #30363d;overflow-wrap:anywhere}}td p:last-child{{margin-bottom:0}}
code{{font:13px Consolas,monospace;background:#182232;padding:3px 6px;border-radius:6px}}strong{{font-weight:600}}
@media(max-width:640px){{article{{margin:0;padding:20px 12px;border:0}}td{{padding:10px;font-size:13px}}}}
</style></head><body><article>{preview_body}</article></body></html>
'''
    (SOURCE / "preview.html").write_text(preview, encoding="utf-8")
    if avatar is not None:
        package_files = [ROOT / "README.md", *sorted(ASSETS.glob("*.svg")), avatar]
        package_files += sorted(SOURCE.glob("*.py"))
        package_files += [SOURCE / "content.json", SOURCE / "README.md", SOURCE / "preview.html"]
        package_files += [path for path in [ROOT / "Publish-Profile.ps1", ROOT / ".gitignore"] if path.exists()]
        with ZipFile(ROOT / "deno4908-profile.zip", "w", ZIP_DEFLATED) as package:
            for path in package_files:
                package.write(path, path.relative_to(ROOT).as_posix())
    print("Exported README.md, 8 self-contained SVG panels, and profile/preview.html.")
    print("Validated SVG structure, accessible labels, local image paths, and absence of remote image dependencies.")
    if avatar is not None:
        print("Packaged deno4908-profile.zip with the publishable files and editable source.")
    else:
        print("PREVIEW ONLY: avatar is pending; no publishable ZIP was created.")


if __name__ == "__main__":
    main()
