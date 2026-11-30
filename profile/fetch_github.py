"""Refresh the profile's public GitHub data without changing manual content.

Run: python -B profile/fetch_github.py
GH_TOKEN or GITHUB_TOKEN is optional. Only GitHub API requests receive the token; the
public contribution-HTML fallback is always fetched anonymously.
"""

from collections import Counter
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import socket
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlparse
from urllib.request import Request, urlopen


API = "https://api.github.com"
MAX_RESPONSE_BYTES = 10 * 1024 * 1024
TIMEOUT_SECONDS = 25
ATTEMPTS = 3
CALENDAR_QUERY = """query ProfileCalendar($login: String!) {
  user(login: $login) {
    login
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}"""


class FetchError(RuntimeError):
    """A safe-to-print fetch failure; never contains request credentials."""

    def __init__(self, message, status=None):
        super().__init__(message)
        self.status = status


def _request(url, token=None, payload=None, accept="application/vnd.github+json"):
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in {"api.github.com", "github.com"}:
        raise FetchError("Unexpected GitHub data endpoint.")
    headers = {
        "User-Agent": "deno4908-profile-data-builder",
        "Accept": accept,
        "Accept-Language": "en-US,en;q=0.9",
    }
    if parsed.hostname == "api.github.com":
        headers["X-GitHub-Api-Version"] = "2022-11-28"
        if token:
            headers["Authorization"] = "Bearer " + token
    body = None
    if payload is not None:
        body = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    for attempt in range(ATTEMPTS):
        try:
            request = Request(url, data=body, headers=headers)
            with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
                final = urlparse(response.geturl())
                if final.scheme != "https" or final.hostname != parsed.hostname:
                    raise FetchError("Unexpected redirect while fetching GitHub data.")
                result = response.read(MAX_RESPONSE_BYTES + 1)
            if len(result) > MAX_RESPONSE_BYTES:
                raise FetchError("GitHub response exceeds the supported size.")
            return result.decode("utf-8")
        except HTTPError as error:
            status = error.code
            transient = status == 429 or status >= 500
            transient |= status == 403 and (
                error.headers.get("X-RateLimit-Remaining") == "0"
                or bool(error.headers.get("Retry-After")))
            error.close()
            if not transient or attempt == ATTEMPTS - 1:
                raise FetchError(f"GitHub returned HTTP {status}.", status) from None
        except (URLError, TimeoutError, socket.timeout, ConnectionError, OSError):
            if attempt == ATTEMPTS - 1:
                raise FetchError("GitHub could not be reached after three attempts.") from None
        except UnicodeDecodeError:
            raise FetchError("GitHub returned an unsupported text encoding.") from None
        time.sleep(min(2 ** attempt, 4))
    raise FetchError("GitHub request did not complete.")


def _json_request(url, token=None, payload=None):
    try:
        return json.loads(_request(url, token, payload))
    except json.JSONDecodeError:
        raise FetchError("GitHub returned invalid JSON.") from None


def _public_json(url, token):
    try:
        return _json_request(url, token)
    except FetchError as error:
        # An installation token can have narrower access than the public API.
        if token and error.status in {401, 403}:
            return _json_request(url)
        raise


def _integer(value, label):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise FetchError(f"GitHub supplied an invalid {label}.")
    return value


def _same_login(value, username):
    return isinstance(value, str) and value.casefold() == username.casefold()


def _calendar_days(items, today):
    result = []
    seen = set()
    for item in items:
        try:
            day = date.fromisoformat(item["date"])
        except (KeyError, TypeError, ValueError):
            raise FetchError("GitHub supplied an invalid contribution date.") from None
        if day.isoformat() != item["date"] or day in seen:
            raise FetchError("GitHub supplied duplicate or noncanonical contribution dates.")
        seen.add(day)
        count = _integer(item.get("count"), "daily contribution count")
        if day <= today:
            result.append({"date": day.isoformat(), "count": count})
        elif count:
            raise FetchError("GitHub supplied contributions on a future date.")
    result.sort(key=lambda item: item["date"])
    if not result:
        raise FetchError("GitHub supplied no contribution calendar.")
    dates = [date.fromisoformat(item["date"]) for item in result]
    if any(right - left != timedelta(days=1) for left, right in zip(dates, dates[1:])):
        raise FetchError("GitHub contribution calendar has missing days.")
    if dates[-1] < today - timedelta(days=1):
        raise FetchError("GitHub contribution calendar is out of date.")
    return result


def _graphql_calendar(username, token, today):
    response = _json_request(API + "/graphql", token, {
        "query": CALENDAR_QUERY,
        "variables": {"login": username},
    })
    if not isinstance(response, dict) or response.get("errors"):
        raise FetchError("GitHub GraphQL contribution calendar is unavailable.")
    try:
        user = response["data"]["user"]
        if not _same_login(user["login"], username):
            raise FetchError("GitHub GraphQL returned another user's calendar.")
        calendar = user["contributionsCollection"]["contributionCalendar"]
        raw = [{"date": item["date"], "count": item["contributionCount"]}
               for week in calendar["weeks"] for item in week["contributionDays"]]
        days = _calendar_days(raw, today)
        total = _integer(calendar["totalContributions"], "contribution total")
    except (KeyError, TypeError):
        raise FetchError("GitHub GraphQL returned an incomplete contribution calendar.") from None
    if sum(item["count"] for item in days) != total:
        raise FetchError("GitHub contribution calendar total does not match its daily counts.")
    return {"days": days, "total": total, "source": "GitHub GraphQL"}


def _contribution_count(label):
    if not isinstance(label, str):
        return None
    if re.search(r"\bno contributions?\b", label, re.IGNORECASE):
        return 0
    match = re.search(r"\b([\d,]+)\s+contributions?\b", label, re.IGNORECASE)
    return int(match.group(1).replace(",", "")) if match else None


class ContributionHTML(HTMLParser):
    """Read exact cell counts or linked tooltip text; never guess from color."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.cells = []
        self.tooltips = {}
        self.labels = {}
        self._tip = None
        self._tip_chunks = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if values.get("data-date"):
            raw = values.get("data-count")
            if raw is not None:
                if not re.fullmatch(r"\d[\d,]*", raw):
                    raise FetchError("GitHub supplied an invalid HTML contribution count.")
                count = int(raw.replace(",", ""))
            else:
                count = _contribution_count(values.get("aria-label"))
                if count is None:
                    count = _contribution_count(values.get("title"))
            self.cells.append({
                "date": values["data-date"], "count": count,
                "id": values.get("id"),
                "described_by": values.get("aria-describedby", "").split(),
            })
        if tag == "tool-tip":
            self._tip = values
            self._tip_chunks = []

    def handle_data(self, data):
        if self._tip is not None:
            self._tip_chunks.append(data)

    def handle_endtag(self, tag):
        if tag == "tool-tip" and self._tip is not None:
            label = " ".join(self._tip_chunks)
            if self._tip.get("for"):
                for target in self._tip["for"].split():
                    self.tooltips[target] = label
            if self._tip.get("id"):
                self.labels[self._tip["id"]] = label
            self._tip = None
            self._tip_chunks = []

    def days(self, today):
        results = []
        for cell in self.cells:
            try:
                cell_date = date.fromisoformat(cell["date"])
            except (TypeError, ValueError):
                raise FetchError("GitHub supplied an invalid HTML contribution date.") from None
            count = cell["count"]
            # Some calendar versions include empty cells later in this week.
            # They are outside the reporting window and need no inferred count.
            if count is None and cell_date > today:
                continue
            if count is None:
                count = _contribution_count(self.tooltips.get(cell["id"]))
            if count is None:
                for tooltip_id in cell["described_by"]:
                    count = _contribution_count(self.labels.get(tooltip_id))
                    if count is not None:
                        break
            if count is None:
                raise FetchError("GitHub HTML lacks exact daily contribution counts.")
            results.append({"date": cell["date"], "count": count})
        return _calendar_days(results, today)


def _html_calendar(username, today):
    html = _request(f"https://github.com/users/{quote(username, safe='')}/contributions",
                    accept="text/html")
    parser = ContributionHTML()
    parser.feed(html)
    parser.close()
    days = parser.days(today)
    return {"days": days, "total": sum(item["count"] for item in days),
            "source": "GitHub public contribution HTML"}


def _fetch_calendar(username, token, today):
    if token:
        try:
            return _graphql_calendar(username, token, today)
        except FetchError:
            pass
    try:
        return _html_calendar(username, today)
    except FetchError:
        raise FetchError("No exact GitHub contribution calendar could be fetched; existing data was kept.") from None


def _repositories(username, token):
    repositories = []
    seen = set()
    for page in range(1, 1001):
        query = urlencode({"per_page": 100, "page": page, "sort": "updated",
                           "direction": "desc", "type": "owner"})
        result = _public_json(f"{API}/users/{quote(username, safe='')}/repos?{query}", token)
        if not isinstance(result, list):
            raise FetchError("GitHub returned an invalid public repository list.")
        for repo in result:
            if not isinstance(repo, dict) or not _same_login(repo.get("owner", {}).get("login"), username):
                raise FetchError("GitHub returned another owner's repository.")
            if repo.get("private") or repo.get("visibility", "public") != "public":
                continue
            name = repo.get("name")
            if not isinstance(name, str) or not name:
                raise FetchError("GitHub supplied an invalid repository name.")
            if name.casefold() in seen:
                raise FetchError("GitHub repository pagination changed during this fetch; retry the refresh.")
            seen.add(name.casefold())
            _integer(repo.get("stargazers_count"), "repository star count")
            repositories.append(repo)
        if len(result) < 100:
            return repositories
    raise FetchError("GitHub repository pagination exceeds the supported limit.")


def _selected_projects(repositories, manual):
    by_name = {repo["name"].casefold(): repo for repo in repositories}
    selected = []
    for configured in manual:
        name = configured.get("name", "") if isinstance(configured, dict) else str(configured)
        match = by_name.get(name.rsplit("/", 1)[-1].casefold())
        if match is not None and match not in selected:
            selected.append(match)
        if len(selected) == 4:
            break
    for repo in sorted(repositories, key=lambda item: (-item["stargazers_count"], item["name"].casefold())):
        if len(selected) == 4:
            break
        if repo not in selected:
            selected.append(repo)
    return [{"name": repo["name"],
             "description": repo.get("description") or "Public repository.",
             "language": repo.get("language") or "Not specified",
             "stars": repo["stargazers_count"],
             "url": repo["html_url"]} for repo in selected]


def _current_streak(days, today):
    counts = {date.fromisoformat(item["date"]): item["count"] for item in days}
    cursor = today if counts.get(today, 0) > 0 else today - timedelta(days=1)
    streak = 0
    while counts.get(cursor, 0) > 0:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def _without_timestamps(value):
    if isinstance(value, dict):
        return {key: _without_timestamps(item) for key, item in value.items() if key != "updated_at"}
    if isinstance(value, list):
        return [_without_timestamps(item) for item in value]
    return value


def refresh(root: Path, data):
    """Fetch a complete public snapshot, then atomically replace the cache.

    Returns the parsed cache. An unchanged snapshot preserves its prior
    updated_at timestamp and file bytes. Failure never writes partial data.
    """
    root = Path(root).resolve()
    username = data.get("username", "")
    if not isinstance(username, str) or not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?", username):
        raise FetchError("Configure a valid public GitHub username.")
    token = (os.environ.get("GH_TOKEN", "").strip()
             or os.environ.get("GITHUB_TOKEN", "").strip() or None)
    now = datetime.now(timezone.utc)
    today = now.date()
    user = _public_json(f"{API}/users/{quote(username, safe='')}", token)
    if not isinstance(user, dict) or not _same_login(user.get("login"), username):
        raise FetchError("GitHub returned another user's profile.")
    public_count = _integer(user.get("public_repos"), "public repository count")
    followers = _integer(user.get("followers"), "follower count")
    repositories = _repositories(username, token)
    if len(repositories) != public_count:
        raise FetchError("GitHub's public repository count changed during this fetch; retry the refresh.")
    calendar = _fetch_calendar(username, token, today)
    calendar["from"] = calendar["days"][0]["date"]
    calendar["through"] = calendar["days"][-1]["date"]
    language_counts = Counter(repo["language"] for repo in repositories if repo.get("language"))
    stack = sorted(language_counts, key=lambda language: (-language_counts[language], language.casefold()))[:8]
    updated = now.isoformat(timespec="seconds").replace("+00:00", "Z")
    result = {
        "schema_version": 1,
        "username": user["login"],
        "updated_at": updated,
        "profile": {key: user.get(key) for key in ("name", "bio", "location", "avatar_url", "html_url")},
        "snapshot": {
            "source": "GitHub", "repos": len(repositories),
            "stars": sum(repo["stargazers_count"] for repo in repositories),
            "contributions": calendar["total"], "followers": followers,
            "current_streak": _current_streak(calendar["days"], today),
            "active_days": sum(item["count"] > 0 for item in calendar["days"]),
            "updated_at": updated,
        },
        "projects": _selected_projects(repositories, data.get("projects", [])),
        "stack": stack,
        "stack_counts": {language: language_counts[language] for language in stack},
        "stack_basis": "Primary language counts across public owned repositories, including forks.",
        "calendar": calendar,
        "sources": {
            "profile": f"{API}/users/{username}",
            "repositories": f"{API}/users/{username}/repos",
            "calendar": calendar["source"],
        },
    }
    target = root / "profile" / "github-data.json"
    try:
        previous = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        previous = None
    if isinstance(previous, dict) and _without_timestamps(previous) == _without_timestamps(result):
        if isinstance(previous.get("updated_at"), str) and isinstance(previous.get("snapshot", {}).get("updated_at"), str):
            return previous
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(target.name + ".tmp")
    try:
        temporary.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)
    return result


def main():
    root = Path(__file__).resolve().parent.parent
    try:
        data = json.loads((root / "profile" / "content.json").read_text(encoding="utf-8"))
        result = refresh(root, data)
    except (FetchError, OSError, json.JSONDecodeError) as error:
        raise SystemExit(f"GitHub data refresh failed: {error}") from None
    print(f"GitHub data ready: {result['snapshot']['repos']} public repositories; "
          f"{len(result['calendar']['days'])} exact calendar days; updated {result['updated_at']}.")


if __name__ == "__main__":
    main()
