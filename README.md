# pixel-room-readme

A small animated pixel room for your GitHub profile. It is night, the corgi is asleep, and the room fills itself from your public activity:

- the **screen** scrolls your recent public commits
- the **bookshelf** holds one book per programming language
- the **window** has weather
- the **corgi** sleeps, and now and then lifts its head (there is also a cat)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/preview-dark.png">
  <img alt="Preview of the pixel room" src="docs/preview-light.png" width="880">
</picture>

*(Still preview. The real one moves.)*

Free and open source. Python standard library only, plain SVG and CSS, no scripts, no server.

## Install

1. **Copy this repository** to your account as a public repository, and set `username` in `config.toml`.
2. **Run it once**: *Actions → Update room → Run workflow*. It then runs by itself every 15 minutes and keeps `room-dark.svg` and `room-light.svg` on the `output` branch.
3. **Paste [this snippet](examples/profile-README.md)** into your profile README (the repository named after you), and replace `syfyufei` with your username.

The screen is close to live, not instant. GitHub may start scheduled runs late or skip some when it is busy, and it caches images in READMEs, so a new commit can take a while to appear. A run that draws the same picture commits nothing; without new activity the picture changes about once a day, when the date picks new weather.

If you forked instead of copying, enable workflows in the Actions tab first. GitHub also pauses scheduled workflows in public repositories after 60 days without activity; the Actions tab has a button to turn them back on.

To try it locally:

```sh
GITHUB_TOKEN=$(gh auth token) python3 -m pixel_room   # writes dist/room-*.svg
```

Run the tests with `python3 -m unittest`. Both commands need Python 3.11 or newer.

## Settings

In `config.toml`:

| Setting | Default | Meaning |
| --- | --- | --- |
| `username` | `"syfyufei"` | GitHub login to draw |
| `title` | `""` | Text on the sign; empty means "*username*'s room" |
| `hide_repos` | `[]` | Public repositories to leave out, as `"name"` or `"owner/name"` |
| `max_languages` | `12` | Number of books, 1–12; the rest become a "+N" card |
| `theme` | `"both"` | `"both"`, `"dark"` or `"light"` |
| `pet` | `"corgi"` | Who sleeps on the window seat: `"corgi"` or `"cat"` |
| `city` | `""` | Empty: decorative weather. A city name: real weather, see below |

Optional environment variables, for things you do not want to list in a public file. The workflow reads them from repository secrets of the same name (*Settings → Secrets and variables → Actions*):

| Variable | Default | Meaning |
| --- | --- | --- |
| `ROOM_HIDE_REPOS` | empty | Comma-separated repositories to leave out, added to `hide_repos` |
| `ROOM_HIDE_WORDS` | empty | Comma-separated words; a commit whose title contains any of them is not shown (case does not matter) |

## Privacy

- **Public repositories only.** A repository is used only if GitHub marks it as public. Languages and commits of any other repository are never requested, even if your token could read them. Tests cover this.
- **Only your own repositories**, without forks. Commit messages are shown as you wrote them, first line only, with e-mail addresses removed. Use `hide_repos` for anything you would rather not show. That list is itself public, because `config.toml` is; the two secrets above keep it private, and their values are never logged.
- **The weather is made up by default.** It is picked from the date and a generic northern-hemisphere season, and does not correspond to any real place.
- **Setting `city` publishes your city.** Anyone can read `config.toml`, and its history, and the weather in the picture will match. Leave it empty unless you are fine with that. When set, the city name is sent to [Open-Meteo](https://open-meteo.com/) (no key needed; weather data by Open-Meteo.com, CC BY 4.0).

The animation stops for visitors who prefer reduced motion.

## 中文说明

放在 GitHub 个人主页上的像素小房间：屏幕滚动最近的公开提交，书架上每种语言一本书，窗外有天气，柯基在睡觉（`pet` 可以换成猫）。

1. 把本仓库复制到自己账号下（公开仓库），在 `config.toml` 里改 `username`。
2. 在 Actions 里手动运行一次 *Update room*，之后每 15 分钟自动更新一次。GitHub 的定时任务可能延迟，图片也有缓存，所以不是秒级实时。
3. 把 [这段代码](examples/profile-README.md) 贴进个人主页 README，并把 `syfyufei` 换成自己的用户名。

只读取公开仓库。天气默认是按日期和季节生成的装饰，不对应任何真实地点；填写 `city` 才会查询真实天气，同时也等于公开你所在的城市。不想展示的公开仓库写进 `hide_repos`；不想公开这份名单，就改用 Secrets 里的 `ROOM_HIDE_REPOS` 和 `ROOM_HIDE_WORDS`。

## License

[MIT](LICENSE). All artwork is original and drawn in code. Inspired by the many README widgets people have made for their profiles.
