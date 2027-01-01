"""Load and validate config.toml."""

import re
import tomllib
from dataclasses import dataclass, field, replace

MAX_BOOKS = 12
PETS = ("corgi", "cat")
THEMES = {"both": ("dark", "light"), "dark": ("dark",), "light": ("light",)}


class ConfigError(ValueError):
    pass


@dataclass(frozen=True)
class Config:
    username: str
    title: str = ""
    hide_repos: tuple = field(default=(), repr=False)
    max_languages: int = MAX_BOOKS
    theme: str = "both"
    pet: str = "corgi"
    city: str = ""
    hide_words: tuple = field(default=(), repr=False)  # environment only, see with_env()

    @property
    def themes(self):
        return THEMES[self.theme]

    @property
    def sign(self):
        return self.title.strip() or f"{self.username}'s room"


def parse(data):
    unknown = set(data) - (set(Config.__dataclass_fields__) - {"hide_words"})
    if unknown:
        raise ConfigError(f"unknown setting: {', '.join(sorted(unknown))}")
    username = data.get("username", "")
    # Also keeps the value safe to place in an API path.
    if not isinstance(username, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,38}", username):
        raise ConfigError("username must be a GitHub login")
    for key in ("title", "city"):
        if not isinstance(data.get(key, ""), str):
            raise ConfigError(f"{key} must be text")
    hide = data.get("hide_repos", [])
    if not isinstance(hide, list) or not all(isinstance(h, str) for h in hide):
        raise ConfigError("hide_repos must be a list of names")
    limit = data.get("max_languages", MAX_BOOKS)
    if type(limit) is not int or not 1 <= limit <= MAX_BOOKS:
        raise ConfigError(f"max_languages must be a number from 1 to {MAX_BOOKS}")
    if data.get("theme", "both") not in THEMES:
        raise ConfigError('theme must be "both", "dark" or "light"')
    if data.get("pet", "corgi") not in PETS:
        raise ConfigError('pet must be "corgi" or "cat"')
    return Config(**{**data, "hide_repos": tuple(hide)})


def with_env(settings, env):
    """Add the private hide lists. Never print these values: logs are public."""
    def names(key):
        return tuple(v.strip() for v in env.get(key, "").split(",") if v.strip())

    return replace(settings, hide_repos=settings.hide_repos + names("ROOM_HIDE_REPOS"),
                   hide_words=names("ROOM_HIDE_WORDS"))


def load(path):
    with open(path, "rb") as f:
        return parse(tomllib.load(f))
