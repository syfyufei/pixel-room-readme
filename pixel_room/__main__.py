import argparse
import datetime
import os
from pathlib import Path

from . import config, github, scene, weather


def main():
    parser = argparse.ArgumentParser(prog="pixel_room", description=__doc__)
    parser.add_argument("--config", default="config.toml")
    parser.add_argument("--out", default="dist", help="output folder (default: dist)")
    args = parser.parse_args()

    settings = config.with_env(config.load(args.config), os.environ)
    client = github.Client(os.environ.get("GITHUB_TOKEN"))
    profile = github.fetch_profile(client, settings.username, settings.hide_repos, settings.hide_words)
    today = datetime.datetime.now(datetime.timezone.utc).date()
    sky = weather.choose(today, settings.city)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for theme in settings.themes:
        svg = scene.render(profile, settings, theme, sky, seed=today.isoformat())
        (out / f"room-{theme}.svg").write_text(svg, encoding="utf-8")
    print(f"{len(profile.languages)} languages, {len(profile.commits)} commits, weather: {sky}")


if __name__ == "__main__":
    main()
