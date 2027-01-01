"""Read public GitHub data.

The token may be able to see private repositories, so nothing here relies on
what the API chooses to return: every repository has to pass is_public(), and
languages and commits are requested only for repositories that passed.
"""

import json
import urllib.error
import urllib.request
from collections import Counter
from dataclasses import dataclass, field

from .text import clean

API = "https://api.github.com"
COMMIT_REPOS = 10  # look for commits in this many recently pushed repositories
MAX_COMMITS = 12


@dataclass(frozen=True)
class Commit:
    repo: str
    message: str
    date: str  # ISO 8601, UTC


@dataclass(frozen=True)
class Profile:
    languages: list = field(default_factory=list)  # [(name, bytes)], largest first
    commits: list = field(default_factory=list)  # newest first


class Client:
    def __init__(self, token=None):
        self.headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "pixel-room-readme",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if token:
            self.headers["Authorization"] = f"Bearer {token}"

    def get(self, path):
        """Return parsed JSON, or None if this one resource is unavailable."""
        request = urllib.request.Request(API + path, headers=self.headers)
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.load(response)
        except urllib.error.HTTPError as e:
            # 404 gone, 409 empty repository, 451 blocked. Anything else
            # (rate limit, bad token, outage) must fail the run instead of
            # silently publishing an emptier room.
            if e.code in (404, 409, 451):
                return None
            raise


def is_public(repo):
    """True only when GitHub states explicitly that the repository is public."""
    return repo.get("private") is False and repo.get("visibility") == "public"


def list_repos(client, username, hide=()):
    hidden = {h.strip().lower() for h in hide}
    found, page = [], 1
    while True:
        batch = client.get(f"/users/{username}/repos?type=owner&sort=pushed&per_page=100&page={page}")
        if batch is None:
            raise RuntimeError(f"GitHub user not found: {username}")
        for repo in batch:
            if not is_public(repo) or repo.get("fork"):
                continue
            if {repo["name"].lower(), repo["full_name"].lower()} & hidden:
                continue
            found.append(repo)
        if len(batch) < 100:
            return sorted(found, key=lambda r: (r.get("pushed_at") or "", r["full_name"]), reverse=True)
        page += 1


def fetch_profile(client, username, hide=(), hide_words=()):
    words = [w.casefold() for w in hide_words]
    repos = list_repos(client, username, hide)

    languages = Counter()
    for repo in repos:
        languages.update(client.get(f"/repos/{repo['full_name']}/languages") or {})

    commits = []
    for repo in repos[:COMMIT_REPOS]:
        path = f"/repos/{repo['full_name']}/commits?author={username}&per_page=30"
        for item in client.get(path) or []:
            if len(item.get("parents", [])) > 1:
                continue  # merge commits say little
            commit = item["commit"]
            title = clean(commit["message"]).casefold()
            if any(word in title for word in words):
                continue
            commits.append(Commit(repo["name"], commit["message"], commit["author"]["date"]))
    # Break ties by name: the same data must always give the same picture,
    # or the scheduled workflow would commit a new one on every run.
    commits.sort(key=lambda c: (c.date, c.repo), reverse=True)
    ranked = sorted(languages.items(), key=lambda item: (-item[1], item[0]))
    return Profile(ranked, commits[:MAX_COMMITS])
