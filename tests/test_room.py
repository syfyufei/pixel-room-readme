import contextlib
import datetime
import io
import re
import tempfile
import traceback
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

from pixel_room import __main__ as cli
from pixel_room import config, github, scene, sprites, text, weather
from pixel_room.github import Commit, Profile

SVG = "{http://www.w3.org/2000/svg}"
LONG = [Commit("仓库" * 80, "修复中文提交信息" * 80, "2026-01-02T00:00:00Z"),
        Commit("W" * 300, "W" * 3000, "2026-01-01T00:00:00Z")]


def draw(profile=Profile(), theme="dark", kind="clear", **settings):
    return scene.render(profile, config.Config("octocat", **settings), theme, kind, "seed")


def texts(svg):
    return ["".join(t.itertext()) for t in ET.fromstring(svg).iter(SVG + "text")]


def repo(name, **changes):
    return {"name": name, "full_name": f"octocat/{name}", "private": False, "visibility": "public",
            "fork": False, "pushed_at": "2026-01-01T00:00:00Z", **changes}


class FakeClient:
    """A token that can see everything, including private repositories."""

    def __init__(self, repos, commits=None):
        self.repos, self.commits, self.paths = repos, commits or {}, []

    def get(self, path):
        self.paths.append(path)
        if path.startswith("/users/"):
            return self.repos
        name = path.split("/")[3].split("?")[0]
        if path.endswith("/languages"):
            return {f"Lang-{name}": 10}
        messages = self.commits.get(name, [f"commit in {name}"])
        return [{"commit": {"message": m, "author": {"date": "2026-01-01T00:00:00Z"}}, "parents": [1]}
                for m in messages]


class PrivacyTest(unittest.TestCase):
    def test_private_repositories_never_reach_the_svg(self):
        no_flag = repo("secret-noflag")
        del no_flag["private"]
        client = FakeClient([
            repo("open-one"),
            repo("secret-private", private=True, visibility="private"),
            repo("secret-internal", visibility="internal"),
            repo("secret-mismatch", private=True),
            no_flag,
        ])
        profile = github.fetch_profile(client, "octocat")
        self.assertEqual([c.repo for c in profile.commits], ["open-one"])
        self.assertEqual(profile.languages, [("Lang-open-one", 10)])
        # Not even requested.
        self.assertNotIn("secret", " ".join(client.paths))
        # Book titles are drawn as pixels, so compare against a run without the private repositories.
        clean = github.fetch_profile(FakeClient([repo("open-one")]), "octocat")
        for theme in scene.PALETTES:
            svg = draw(profile, theme)
            self.assertIn("open-one", svg)
            self.assertNotIn("secret", svg.lower())
            self.assertEqual(svg, draw(clean, theme))

    def test_hidden_and_forked_repositories_are_skipped(self):
        client = FakeClient([repo("keep"), repo("Hide-Me"), repo("also"), repo("forked", fork=True)])
        profile = github.fetch_profile(client, "octocat", ["hide-me", "octocat/ALSO"])
        self.assertEqual([c.repo for c in profile.commits], ["keep"])
        self.assertEqual(len(profile.languages), 1)

    def test_email_addresses_are_removed(self):
        svg = draw(Profile([], [Commit("r", "ping jane.doe+x@mail.example.com now", "2026-01-01")]))
        self.assertIn("ping [email] now", texts(svg))
        self.assertNotIn("jane", svg)

    def test_city_is_off_by_default_and_never_drawn(self):
        def no_network(*_):
            raise AssertionError("network used")
        self.assertEqual(config.parse({"username": "a"}).city, "")
        weather.choose(datetime.date(2026, 1, 1), "", no_network)
        self.assertNotIn("Atlantis", draw(city="Atlantis"))


class HideByEnvironmentTest(unittest.TestCase):
    ENV = {"ROOM_HIDE_REPOS": " Quiet-Repo , octocat/other-quiet,", "ROOM_HIDE_WORDS": "HushWord, 密语"}

    def client(self):
        return FakeClient([repo("shown"), repo("quiet-repo"), repo("other-quiet"), repo("from-config")],
                          {"shown": ["fine", "about hushword here", "关于密语", "title\n\nhushword in the body"]})

    def run_cli(self, env, client):
        """Run the program; return (all SVG text, everything it logged)."""
        log = io.StringIO()
        with tempfile.TemporaryDirectory() as folder:
            settings = Path(folder, "config.toml")
            settings.write_text('username = "octocat"\nhide_repos = ["from-config"]\n', encoding="utf-8")
            with (mock.patch.dict(cli.os.environ, env, clear=True),
                  mock.patch.object(cli.github, "Client", return_value=client),
                  mock.patch("sys.argv", ["pixel_room", "--config", str(settings), "--out", folder]),
                  contextlib.redirect_stdout(log), contextlib.redirect_stderr(log)):
                try:
                    cli.main()
                except Exception:
                    traceback.print_exc()
            svg = "".join(p.read_text(encoding="utf-8") for p in sorted(Path(folder).glob("*.svg")))
        return svg, log.getvalue()

    def assertNothingLeaks(self, value):
        for name in ("quiet", "from-config", "hushword", "密语"):
            self.assertNotIn(name, value.lower())

    def test_both_variables_hide_and_nothing_leaks(self):
        client = self.client()
        svg, log = self.run_cli(self.ENV, client)
        self.assertIn("fine", svg)
        self.assertIn(">title<", svg)  # only titles are matched
        self.assertIn("1 languages, 2 commits", log)
        self.assertNothingLeaks(svg + log + " ".join(client.paths))

    def test_errors_do_not_leak(self):
        client = self.client()
        listing = client.get("/users/octocat")
        error = github.urllib.error.HTTPError("u", 403, "rate limit", {}, None)
        client.get = mock.Mock(side_effect=[listing, error])
        svg, log = self.run_cli(self.ENV, client)
        self.assertEqual(svg, "")
        self.assertIn("rate limit", log)
        self.assertNothingLeaks(log)
        self.assertNothingLeaks(repr(config.with_env(config.Config("octocat"), self.ENV)))

    def test_unset_or_empty_changes_nothing(self):
        plain = config.Config("octocat", hide_repos=("x",))
        self.assertEqual(config.with_env(plain, {}), plain)
        self.assertEqual(config.with_env(plain, {"ROOM_HIDE_REPOS": "", "ROOM_HIDE_WORDS": " , "}), plain)
        svg, log = self.run_cli({}, self.client())
        self.assertIn("quiet-repo", svg)
        self.assertIn("hushword", svg)
        self.assertIn("3 languages, 6 commits", log)

    def test_words_are_not_accepted_in_the_public_file(self):
        with self.assertRaises(config.ConfigError):
            config.parse({"username": "a", "hide_words": ["x"]})


class StableOutputTest(unittest.TestCase):
    def test_same_data_gives_identical_files(self):
        """Otherwise the 15-minute schedule would commit on every run."""
        repos = [repo(name) for name in ("one", "two", "three")]
        run = HideByEnvironmentTest().run_cli
        pictures = []
        early, late = (datetime.datetime(2026, 1, 1, hour) for hour in (1, 23))
        for now, listing in ((early, repos), (late, repos[::-1])):  # same day, other API order
            with mock.patch.object(cli.datetime, "datetime") as clock:
                clock.now.return_value = now
                pictures.append(run({}, FakeClient(listing))[0])
        self.assertIn("commit in two", pictures[0])
        self.assertEqual(*pictures)


class GitHubTest(unittest.TestCase):
    def test_empty_repository_is_skipped_but_rate_limit_fails(self):
        error = lambda code: github.urllib.error.HTTPError("u", code, "m", {}, None)
        with mock.patch.object(github.urllib.request, "urlopen", side_effect=error(409)):
            self.assertIsNone(github.Client().get("/x"))
        with mock.patch.object(github.urllib.request, "urlopen", side_effect=error(403)):
            with self.assertRaises(github.urllib.error.HTTPError):
                github.Client().get("/x")

    def test_commit_count_is_limited(self):
        client = FakeClient([repo("a")], {"a": [str(i) for i in range(30)]})
        self.assertEqual(len(github.fetch_profile(client, "octocat").commits), github.MAX_COMMITS)


class TextTest(unittest.TestCase):
    def test_markup_is_escaped(self):
        nasty = "</text><script>alert('1')</script>&\""
        svg = draw(Profile([(nasty, 1)], [Commit(nasty, nasty, nasty)]), title=nasty)
        self.assertNotIn("<script", svg)
        self.assertTrue(any("<script>" in t for t in texts(svg)))

    def test_control_characters_and_newlines(self):
        self.assertEqual(text.clean("\n\x00a\x1b\tb\u202e\ud800c\ufffe\nsecond line"), "a bc")
        self.assertEqual(text.clean("a" + "\u0301" * 500), "a\u0301\u0301")

    def test_fit_counts_wide_characters_twice(self):
        self.assertEqual(text.fit("abc", 3), "abc")
        self.assertEqual(text.fit("abcd", 3), "ab…")
        self.assertEqual(text.fit("中文提交", 5), "中文…")


class SceneTest(unittest.TestCase):
    def profiles(self):
        yield Profile()
        yield Profile([("Python", 1)], [Commit("one", "", "2026-01-01")])
        yield Profile([(f"Language {i}", 1) for i in range(200)], LONG * 6)
        yield Profile([("中文", 1), ("", 1)], LONG)

    def test_every_variant_is_safe_self_contained_xml(self):
        for profile in self.profiles():
            for theme in scene.PALETTES:
                for kind in weather.KINDS:
                    with self.subTest(theme=theme, kind=kind):
                        svg = draw(profile, theme, kind, title="标题" * 100)
                        root = ET.fromstring(svg)
                        self.assertEqual(root.tag, SVG + "svg")
                        tags = {e.tag.removeprefix(SVG) for e in root.iter()}
                        self.assertFalse(tags & {"script", "image", "a", "use", "foreignObject", "link"})
                        for e in root.iter():
                            for name in e.attrib:
                                self.assertNotRegex(name, r"^on|href|src")
                        rest = svg.replace('xmlns="http://www.w3.org/2000/svg"', "")
                        self.assertNotRegex(rest, r"https?:|//|@import|@font-face|data:")
                        self.assertTrue(all(u.startswith("url(#") for u in re.findall(r"url\([^)]*", rest)))

    def test_pet_can_be_chosen(self):
        self.assertEqual(config.parse({"username": "a"}).pet, "corgi")
        self.assertEqual(set(config.PETS), set(scene.PETS))
        for theme in scene.PALETTES:
            corgi, cat = (draw(theme=theme, pet=pet) for pet in ("corgi", "cat"))
            self.assertEqual(corgi, draw(theme=theme))
            self.assertEqual(corgi, draw(theme=theme, pet="corgi"))
            self.assertIn("a sleeping corgi.", corgi)
            self.assertIn("a sleeping cat.", cat)
            self.assertIn(scene.CORGI["y"], corgi)  # the scarf
            self.assertNotIn(scene.CORGI["y"], cat)
            ET.fromstring(cat)

    def test_sprites_use_only_known_colours(self):
        for prefix, colours in (("CORGI_", scene.CORGI), ("CAT_", scene.CAT)):
            for name, art in vars(sprites).items():
                if name.startswith(prefix):
                    for drawing in (art if isinstance(art, tuple) else (art,)):
                        self.assertLessEqual(set(sprites.grid(drawing).values()), set(colours), name)

    def test_long_text_fits_the_screen_and_sign(self):
        svg = draw(Profile([], LONG), title="W" * 500)
        for value in texts(svg):
            self.assertLessEqual(text.width(value), scene.COLUMNS)

    def test_books_stay_inside_the_shelf(self):
        for count in range(0, 40):
            names = [(f"Language {i}", 1) for i in range(count)]
            for limit in (1, 6, 7, 12):
                root = ET.fromstring(f"<g>{scene.bookshelf(scene.DARK, names, limit)}</g>")
                for r in root.iter("rect"):
                    right = int(r.get("x")) + int(r.get("width"))
                    self.assertLessEqual(right, scene.BX + scene.BW + 12)

    def test_screen_scrolls_only_when_needed(self):
        one = scene.screen(scene.DARK, LONG[:1])
        self.assertNotIn('class="move"', one)
        self.assertIn('class="move"', scene.screen(scene.DARK, LONG * 3))

    def test_reduced_motion_and_repeatable_output(self):
        self.assertIn("prefers-reduced-motion", draw())
        self.assertEqual(draw(), draw())


class WeatherTest(unittest.TestCase):
    def test_decorative_weather_follows_the_season(self):
        for n in range(366):
            day = datetime.date(2026, 1, 1) + datetime.timedelta(n)
            self.assertIn(weather.decorative(day), weather.SEASONS[weather.season(day)])
        self.assertEqual(weather.season(datetime.date(2026, 12, 1)), "winter")

    def test_city_lookup_and_fallback(self):
        day = datetime.date(2026, 7, 1)
        answers = iter([{"results": [{"latitude": 1, "longitude": 2}]}, {"current": {"weather_code": 73}}])
        self.assertEqual(weather.choose(day, "Somewhere", lambda *_: next(answers)), "snow")
        with mock.patch("sys.stderr"):
            self.assertEqual(weather.choose(day, "Nowhere", lambda *_: {}), weather.decorative(day))


class ConfigTest(unittest.TestCase):
    def test_bad_settings_are_rejected(self):
        for bad in ({}, {"username": "../x"}, {"username": "a", "theme": "blue"}, {"username": "a", "pet": "fox"}, {"username": "a", "typo": 1},
                    {"username": "a", "max_languages": 0}, {"username": "a", "hide_repos": "x"}):
            with self.subTest(bad), self.assertRaises(config.ConfigError):
                config.parse(bad)


if __name__ == "__main__":
    unittest.main()
