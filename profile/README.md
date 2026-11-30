# Profile source

The root `README.md` uses eight locally generated animated Aurora SVGs. The Living Identity hero reconstructs the selected GitHub avatar as an ASCII portrait, alongside a dimensional ASCII rendering of `NGUYEN VAN VINH`.

## Build

Validated environment: Python 3.12.10 and Pillow 11.0.0. From the repository root:

```powershell
python -B profile/build_profile.py --refresh-avatar
Invoke-Item .\profile\preview.html
```

The avatar source is the `avatars.githubusercontent.com` URL in `content.json`; the downloaded image is saved as `assets/profile/github-avatar.png`. A failed download stops the build. The builder never falls back to a CV photo. After the initial download, `python -B profile/build_profile.py` rebuilds offline from that avatar.

The hero includes a looping loading sequence, ASCII portrait assembly, scan sweep, name reveal and ambient animation. With reduced motion enabled, the complete composition is shown immediately. SVGs contain no scripts or external image/font references; GitHub can display them through a normal `<img>` in the README.

Edit `content.json` for the profile content. Layout and animation live in `svg_common.py` and `panels_*.py`. Export overwrites the root README, eight SVG panels, `preview.html` and `deno4908-profile.zip`. Check the preview after layout changes. The build checks SVG XML, accessible labels and local image paths.

## Publish

In the connected `deno4908/deno4908` checkout on branch `main`, run:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\Publish-Profile.ps1
```

This fetches the remote, allows only a fast-forward update, downloads the GitHub avatar, builds the profile, commits the profile files and pushes to `main`. It stops on failures and never force-pushes. Use `-SkipPush` to build and commit without pushing. Git and Python must already be available; Git authentication uses the existing user setup.

GitHub supplies the repository toolbar. Statistics are the supplied snapshot, refreshed by editing JSON. The activity field is illustrative because daily contribution data was not supplied; project order does not imply release dates.

`--preview-without-avatar` is only for checking layout when a download is unavailable. It displays an explicit pending-avatar placeholder and does not create a publishable ZIP.
