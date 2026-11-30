# Profile source

The root `README.md` uses nine locally generated animated Orbital & Terminal SVGs and the actual GitHub avatar from GitHub's image host. The Living Identity hero reconstructs that avatar as a colored ASCII portrait, alongside a two-tone ANSI Shadow ASCII rendering of `NGUYEN VAN VINH` and an ASCII-framed identity readout.

## Open Source (MIT License)

This profile generator is released under the [MIT License](../LICENSE) — anyone can fork or reuse it for their own GitHub profile with zero external widget services or watermarks:

1. Fork or clone this repository and rename it to `<your-username>/<your-username>`.
2. Edit `profile/content.json` with your `username`, `name`, `role`, `location`, `bio`, `focus`, and preferred `projects`.
3. Update the repository guard in `.github/workflows/update-profile.yml` (`github.repository == '<your-username>/<your-username>'`) and push to `main` — GitHub Actions will automatically fetch your live stats, contribution graph, and avatar, then rebuild every SVG panel.

## Build

Validated environment: Python 3.12.10 and Pillow 11.0.0. From the repository root:

```powershell
python -B profile/fetch_github.py
python -B profile/build_profile.py --refresh-avatar
Invoke-Item .\profile\preview.html
```

The fetcher reads public account and repository data and the dated contribution calendar, then saves `github-data.json`. In Actions it uses the built-in `GH_TOKEN`; outside Actions it can use `GH_TOKEN` or `GITHUB_TOKEN`, with the public contribution page as a fallback for the calendar. A failed refresh preserves the previous cache.

The avatar URL comes from the refreshed GitHub account, falling back only to the explicit GitHub URL in `content.json`. The downloaded image is saved as `assets/profile/github-avatar.png`. A failed download stops publication. The builder never falls back to a CV photo or pending-avatar placeholder. After the first refresh and download, `python -B profile/build_profile.py` rebuilds offline from the saved data and avatar.

The hero includes a looping loading sequence, ASCII portrait assembly, scan sweep, name reveal and ambient animation. With reduced motion enabled, the complete composition is shown immediately. SVGs contain no scripts or external image/font references; GitHub can display them through a normal `<img>` in the README.

Edit `content.json` for the chosen identity, focus and preferred repositories. Public repo count, total stars received, follower count, project descriptions/stars/languages, observed primary languages, contributions, active days and current streak refresh from GitHub. Preferred projects are retained when public; missing selections are filled from public repositories. Language ordering reflects repository primary-language counts, not lines of code. Contributions cover the fetched one-year window.

Layout and animation live in `svg_common.py` and `panels_*.py`. A successful export overwrites the root README, eight SVG panels, `preview.html` and `deno4908-profile.zip`. Check the preview after layout changes. The build checks SVG XML, accessible labels, local panel paths, the exact native avatar URL and the presence of a real ASCII avatar before publication.

## Publish

Push the source and `.github/workflows/update-profile.yml` to the public `deno4908/deno4908` repository. The **Update GitHub profile** workflow refreshes on source changes, on manual dispatch, and approximately every five minutes. Scheduled runs can be delayed by GitHub; this is periodic refresh, not a live browser connection. The workflow uses only its built-in token with `contents: write` and commits generated profile files through a normal push.

When the fetched data has not changed, its `updated_at` stays unchanged, meaning the last observed data change. The workflow status shows whether checks continue to run. The workflow skips commits when generated files are unchanged. If account/avatar values change, the next successful refresh updates the image and cards. Calendar dates and counts are actual GitHub contributions; project display order does not imply release dates.

`--preview-without-avatar` writes a labeled pending-avatar layout only to `preview.html` and the ignored `.preview-assets/` directory. It never overwrites the publishable README, assets or ZIP.
