"""Export the GitHub profile README and self-contained animated SVG panels.

Run from the repository root: python profile/build_profile.py
Requires Python 3.12+ and Pillow 11.0.0.
"""

import argparse
from copy import deepcopy
import json
import re
import xml.etree.ElementTree as ET
from html import escape, unescape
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


def merge_github(manual, live):
    data = deepcopy(manual)
    if live:
        if live.get("snapshot", {}).get("source") != "GitHub":
            raise ValueError("The generated cache must contain verified GitHub data.")
        for key in ("snapshot", "projects", "stack", "calendar", "updated_at"):
            if key in live:
                data[key] = live[key]
        avatar_url = live.get("profile", {}).get("avatar_url")
        if avatar_url:
            data["avatar"]["url"] = avatar_url
    return data


def readme(data):
    name = escape(data["name"])
    username = escape(data["username"])
    github = escape(data["github"], quote=True)
    counts = data["snapshot"]
    is_live = counts.get("source") == "GitHub"
    count = lambda key: escape(str(counts[key])) if is_live else "—"
    updated = escape(data.get("updated_at", "").replace("T", " ").replace("Z", " UTC"))
    data_note = f"GitHub data · last change {updated} · checked about every 5 minutes" if is_live else "Waiting for the first automatic GitHub refresh"
    avatar_url = escape(data["avatar"]["url"], quote=True)
    hero = image("hero", f"{data['name']} animated Living Identity: loading sequence, GitHub avatar in ASCII and dimensional ASCII name") if data.get("_hero_ready", True) else f'<h1>{name}</h1>'
    focus = " · ".join(f'<code>{escape(item)}</code>' for item in data["focus"])
    stack = " · ".join(escape(item) for item in data["stack"])
    separator = '<p align="center"><sub>✦ ───────────────────────────── ✦</sub></p>'
    projects = []
    for project in data["projects"]:
        projects.append(f'''    <td width="25%" valign="top">
      <p><strong><a href="{escape(project['url'], quote=True)}">{escape(project['name'])}</a></strong></p>
      <p>{escape(project['description'])}</p>
      <p><sub>{escape(project['language'])} · ⭐ {project['stars'] if is_live else '—'}</sub></p>
    </td>''')
    project_table = "\n".join(projects)
    return f'''<div align="center">
  <p><sub>GITHUB PROFILE · {username.upper()} · BUILDING IN PUBLIC</sub></p>
  <p><a href="{github}"><img src="{avatar_url}" width="112" height="112" alt="GitHub avatar of @{username}"></a></p>
  {hero}
  <p><strong>{escape(data['role'])}</strong> · {escape(data['location'])}</p>
  <p>{escape(data['bio'])}</p>
  <p><a href="{github}">GitHub</a> · <a href="{github}?tab=repositories">Explore repositories</a></p>
  <p><sub>{data_note} · <a href="{github}/actions/workflows/update-profile.yml">Refresh status</a></sub></p>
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
      <p><code>GITHUB SIGNAL</code></p>
      <p><strong>{count('repos')}</strong> repos<br><strong>{count('stars')}</strong> stars<br><strong>{count('contributions')}</strong> contributions<br><strong>{count('followers')}</strong> followers</p>
      <p><sub>{data_note}</sub></p>
    </td>
  </tr>
</table>

{separator}

<h2>What moves the work</h2>

{image("highlights", "Focus cards: Jupyter Notebook, Python and TypeScript")}

<p align="center"><sub>Positioning is useful when the proof is close behind it.</sub></p>

{separator}

<h2>Tools in active orbit</h2>

{image("stack", "Technology stack: " + ', '.join(data['stack']))}

<p align="center"><sub>{stack} · chosen for the work</sub></p>

{separator}

<h2>A universe of work</h2>

{image("projects", "Project constellation: " + ', '.join(project['name'] for project in data['projects']))}

{image("timeline", "Selected projects in display order; no release dates implied")}

<table width="100%">
  <tr>
{project_table}
  </tr>
</table>

{separator}

<h2>Momentum, made visible</h2>

{image("stats", "GitHub repositories, stars, contributions and followers; automatically refreshed")}

{separator}

<h2>The trail behind the work</h2>

{image("heatmap", "GitHub contribution calendar from actual dated contributions")}

<p align="center"><sub>{count('current_streak')} day current streak · {count('active_days')} active days in the last year</sub></p>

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


def validate(panels, markdown, avatar_url, publish=False):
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
    assert len(refs) == 9, refs
    remote = [unescape(ref) for ref in refs if not ref.startswith("./assets/profile/")]
    assert remote == [avatar_url], remote
    local = [ref for ref in refs if ref.startswith("./assets/profile/")]
    assert len(local) == 8, local
    for ref in local:
        assert Path(ref).name in panels, ref
    assert "<script" not in markdown
    if publish:
        hero_content = panels["hero.svg"]
        assert "identity-avatar" in hero_content
        assert hero_content.count('class="identity-ascii-row"') == 36
        assert not any(marker in hero_content.lower() for marker in ("avatar pending", "avatar not loaded")), "A preview placeholder cannot be published."


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh-avatar", action="store_true", help="Download the selected public GitHub avatar before rendering.")
    parser.add_argument("--refresh-github", action="store_true", help="Refresh account, repositories and contribution data from GitHub.")
    parser.add_argument("--preview-without-avatar", action="store_true", help="Isolated layout preview only; never overwrites publishable README or assets.")
    args = parser.parse_args()
    manual = json.loads((SOURCE / "content.json").read_text(encoding="utf-8"))
    cache_path = SOURCE / "github-data.json"
    if args.refresh_github:
        from fetch_github import refresh
        live = refresh(ROOT, manual)
    else:
        live = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else None
    if not live and not args.preview_without_avatar:
        raise SystemExit("GitHub data is missing. Run the Update GitHub profile workflow or python -B profile/fetch_github.py first.")
    data = merge_github(manual, live)
    if args.preview_without_avatar:
        avatar = None
    else:
        try:
            avatar = load_avatar(ROOT, data["avatar"], refresh=args.refresh_avatar)
        except Exception as error:
            raise SystemExit(f"Could not load the selected GitHub avatar: {error}\nRun python -B profile/build_profile.py --refresh-avatar with network access. No CV portrait is used.") from error
    panels = identity_panels(data, avatar)
    panels.update(project_panels(data))
    panels.update(activity_panels(data))
    markdown = readme(data)
    validate(panels, markdown, data["avatar"]["url"], publish=avatar is not None)
    output_assets = SOURCE / ".preview-assets" if args.preview_without_avatar else ASSETS
    output_assets.mkdir(parents=True, exist_ok=True)
    for filename, content in panels.items():
        (output_assets / filename).write_text(content, encoding="utf-8")
    if not args.preview_without_avatar:
        (ROOT / "README.md").write_text(markdown, encoding="utf-8")
    preview_path = './.preview-assets/' if args.preview_without_avatar else '../assets/profile/'
    preview_body = markdown.replace('./assets/profile/', preview_path)
    preview = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(data['name'])} — README preview</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#0d1117;color:#e6edf3;font:16px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif}}
article{{max-width:1012px;margin:32px auto;padding:32px 40px;border:1px solid #30363d;border-radius:8px;background:#0d1117}}
a{{color:#58a6ff;text-decoration:none}}a:hover{{text-decoration:underline}}img{{max-width:100%;height:auto;vertical-align:middle}}
h2{{font-size:24px;margin:28px 0 16px;padding-bottom:8px;border-bottom:1px solid #30363d}}p{{margin:0 0 16px}}sub{{font-size:12px;color:#8b949e}}
table{{border-collapse:collapse;width:100%;margin:16px 0 24px;table-layout:fixed}}td{{padding:16px;border:1px solid #30363d;overflow-wrap:anywhere}}td p:last-child{{margin-bottom:0}}
code{{font:13px ui-monospace,SFMono-Regular,Consolas,monospace;background:#161b22;border:1px solid #262c36;padding:2px 6px;border-radius:6px}}strong{{font-weight:600}}
@media(max-width:640px){{article{{margin:0;padding:20px 12px;border:0}}td{{padding:10px;font-size:13px}}}}
</style></head><body><article>{preview_body}</article></body></html>
'''
    (SOURCE / "preview.html").write_text(preview, encoding="utf-8")
    if avatar is not None:
        package_files = [ROOT / "README.md", *sorted(ASSETS.glob("*.svg")), avatar]
        package_files += sorted(SOURCE.glob("*.py"))
        package_files += [SOURCE / "content.json", SOURCE / "github-data.json", SOURCE / "README.md", SOURCE / "preview.html"]
        package_files += sorted((ROOT / ".github" / "workflows").glob("*.yml"))
        package_files += [path for path in [ROOT / ".gitignore"] if path.exists()]
        with ZipFile(ROOT / "deno4908-profile.zip", "w", ZIP_DEFLATED) as package:
            for path in package_files:
                package.write(path, path.relative_to(ROOT).as_posix())
    print("Validated 8 self-contained SVG panels and the native GitHub avatar image.")
    if avatar is not None:
        print("Packaged deno4908-profile.zip with the publishable files and editable source.")
    else:
        print("PREVIEW ONLY: wrote profile/preview.html and isolated .preview-assets; publishable README, assets and ZIP were preserved.")


if __name__ == "__main__":
    main()
