"""Draw the room. All coordinates are SVG units; most sit on a 4-unit grid."""

import colorsys
import random
import zlib

from . import sprites
from .text import escape, fit, width

W, H = 880, 420
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono','Noto Sans CJK SC',monospace"

DARK = {
    "wall": "#2b2945", "wall_dot": "#35335a", "wall_low": "#242239", "trim": "#4a4468",
    "floor": "#4b3340", "floor_line": "#3b2833", "rug": "#6b4a78", "rug_line": "#8a6395",
    "wood": "#8a5a44", "wood_light": "#a87257", "wood_dark": "#61402f", "shelf_back": "#3d2a2a",
    "metal": "#1b1b2b", "metal_light": "#3a3a55",
    "screen": "#10131f", "screen_bar": "#1c2136", "screen_line": "#232a42",
    "text": "#dfe5f5", "muted": "#8d97b8", "accent": "#7fd8be",
    "sign": "#a87257", "sign_text": "#fff3dc",
    "sky": ("#0d1230", "#141b42", "#1d2755", "#2a3468"), "skyline": "#0a0d22", "hill": "#121738",
    "star": "#fff6cf", "moon": "#ffeeb5", "moon_dark": "#e6cf8c", "cloud": "#434e80",
    "curtain": "#9c4f6a", "curtain_dark": "#7b3c55",
    "glow": "#ffd27a", "glow_opacity": 0.13, "shade": "#f2b65a", "shade_dark": "#d2913f",
    "mug": "#e0787a", "cushion": "#4f7a8c", "cushion_light": "#6697a8", "shadow": "#17152a",
}

LIGHT = {
    "wall": "#f3e3c9", "wall_dot": "#ead4b2", "wall_low": "#e3c8a4", "trim": "#fbf3e4",
    "floor": "#c9986b", "floor_line": "#b5845a", "rug": "#d98880", "rug_line": "#f0b5a6",
    "wood": "#b07a50", "wood_light": "#c8946a", "wood_dark": "#8a5a3a", "shelf_back": "#80583d",
    "metal": "#565a70", "metal_light": "#7d829c",
    "screen": "#fffdf6", "screen_bar": "#e6e2d6", "screen_line": "#ece7da",
    "text": "#33364a", "muted": "#73768a", "accent": "#1f7a68",
    "sign": "#9a6743", "sign_text": "#fff8e8",
    "sky": ("#39427f", "#5a5b9e", "#8f78b0", "#dc9fae"), "skyline": "#2f2f5c", "hill": "#4d4a82",
    "star": "#fff8dc", "moon": "#fff3c4", "moon_dark": "#eed999", "cloud": "#a796c4",
    "curtain": "#6f9f92", "curtain_dark": "#578577",
    "glow": "#fff2b8", "glow_opacity": 0.3, "shade": "#e8884f", "shade_dark": "#cb6d39",
    "mug": "#d9646a", "cushion": "#6a86b8", "cushion_light": "#8aa5d1", "shadow": "#a87f58",
}
PALETTES = {"dark": DARK, "light": LIGHT}

CORGI = {"o": "#43261d", "O": "#c96f38", "d": "#a2532a", "w": "#fff5e6", "s": "#e3cfba", "p": "#f0b49c",
         "n": "#211a20", "e": "#43261d", "y": "#e6ee9c", "Y": "#c6d274", "k": "#4c7a3d"}
CAT = {"o": "#4a2a22", "O": "#f0a04b", "d": "#cf7430", "c": "#fff0d8", "p": "#f2909a"}
GREEN = {"g": "#5fae6b", "G": "#3f8352", "r": "#d9805a", "R": "#b5623f"}
GLOBE = {"b": "#5aa3d0", "l": "#7cc27a", "s": "#c9a25c"}

BOOK_COLOURS = {
    "Python": "#3f78b5", "JavaScript": "#ecc94b", "TypeScript": "#2f6fc4", "HTML": "#dd5b36",
    "CSS": "#7350b0", "SCSS": "#c75d90", "R": "#4b8fd6", "TeX": "#4d7a3a", "Shell": "#74b856",
    "Scheme": "#7a4a9c", "Java": "#b5702c", "Go": "#35a9c9", "Rust": "#b9674a", "C": "#6b7280",
    "C++": "#d9588a", "C#": "#3c8f3c", "Ruby": "#a8323e", "PHP": "#6a72a8", "Swift": "#ee6a45",
    "Kotlin": "#9a68e8", "Jupyter Notebook": "#e08a3c", "Lua": "#2b3a8c", "Julia": "#9a5fb0",
    "Dockerfile": "#44606c", "Makefile": "#5d8a3c", "Vue": "#48b083", "Dart": "#2aa5b8",
}
BOOK_NAMES = {"Jupyter Notebook": "Jupyter", "Visual Basic .NET": "VB.NET"}

CSS = """
text{font-family:%s;white-space:pre}
@keyframes up{to{transform:translateY(var(--d))}}
@keyframes across{from{transform:translateX(-120px)}to{transform:translateX(260px)}}
@keyframes sway{50%%{transform:translateX(10px)}}
@keyframes drift{50%%{transform:translateX(24px)}}
@keyframes twinkle{50%%{opacity:.4}}
@keyframes lamp{0%%,100%%{opacity:1}40%%{opacity:.86}55%%{opacity:.97}70%%{opacity:.82}}
@keyframes breathe{50%%{transform:scaleY(1.06)}}
@keyframes nod{50%%{transform:translateY(-2px)}}
@keyframes flick{0%%,80%%,100%%{transform:none}88%%{transform:translateY(-4px)}}
@keyframes peek{0%%,78%%,96%%,100%%{transform:none}81%%,93%%{transform:translateY(-8px)}}
@keyframes shut{0%%,79%%,95%%,100%%{opacity:1}80%%,94%%{opacity:0}}
@keyframes open{0%%,79%%,95%%,100%%{opacity:0}80%%,94%%{opacity:1}}
@keyframes ear{0%%,30%%,36%%,84%%,90%%,100%%{transform:none}32%%,34%%,86%%,88%%{transform:rotate(-12deg)}33%%,87%%{transform:rotate(4deg)}}
@keyframes zed{0%%{opacity:0;transform:translate(-2px,6px)}25%%,75%%{opacity:1}100%%{opacity:0;transform:translate(4px,-6px)}}
@keyframes steam{50%%{opacity:.15;transform:translateY(-4px)}}
@keyframes blink{50%%{opacity:0}}
.move{animation:up linear infinite}
.cloud{animation:across linear infinite}
.sway{animation:sway 5s ease-in-out infinite}
.drift{animation:drift 14s ease-in-out infinite}
.tw{animation:twinkle 4s ease-in-out infinite}
.lamp{animation:lamp 6s ease-in-out infinite}
.breathe{animation:breathe 4s ease-in-out infinite;transform-box:fill-box;transform-origin:50%% 100%%}
.nod{animation:nod 4s ease-in-out infinite}
.flick{animation:flick 7s ease-in-out infinite}
.peek{animation:peek 15s ease-in-out infinite}
.shut{animation:shut 15s linear infinite}
.open{animation:open 15s linear infinite;opacity:0}
.ear{animation:ear 15s linear infinite;transform-box:fill-box;transform-origin:0 100%%}
.zed{animation:zed 5s ease-out infinite;opacity:.8}
.steam{animation:steam 3s ease-in-out infinite}
.blink{animation:blink 1.2s steps(1) infinite}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
""" % MONO


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{" " + extra if extra else ""}/>'


def path(cells, x, y, size, fill):
    """One path for many same-coloured pixels, merging horizontal runs."""
    runs, cells = [], set(cells)
    for cx, cy in sorted(cells, key=lambda c: (c[1], c[0])):
        if (cx - 1, cy) in cells:
            continue
        n = 1
        while (cx + n, cy) in cells:
            n += 1
        runs.append(f"M{x + cx * size} {y + cy * size}h{n * size}v{size}h-{n * size}z")
    return f'<path fill="{fill}" d="{"".join(runs)}"/>' if runs else ""


def sprite(art, x, y, size, colours):
    cells = sprites.grid(art)
    return "".join(path([p for p, c in cells.items() if c == key], x, y, size, colour)
                   for key, colour in colours.items())


def group(content, cls="", style="", extra=""):
    attrs = "".join(f' {k}="{v}"' for k, v in (("class", cls), ("style", style)) if v)
    return f"<g{attrs}{' ' + extra if extra else ''}>{content}</g>"


def label(x, y, value, size, fill, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}"{" " + extra if extra else ""}>{escape(value)}</text>'


# --- room shell -------------------------------------------------------------

def room(c):
    out = [rect(0, 0, W, 340, c["wall"])]
    out.append(path([(x, y) for y in range(10, 66, 8) for x in range(4 + y % 16 // 2, 220, 8)], 0, 0, 4, c["wall_dot"]))
    out.append(rect(0, 276, W, 56, c["wall_low"]))
    out.append(rect(0, 272, W, 4, c["trim"]))
    out.append(rect(0, 332, W, 8, c["trim"]))
    out.append(rect(0, 340, W, 80, c["floor"]))
    for i, y in enumerate((356, 376, 396)):
        out.append(rect(0, y, W, 2, c["floor_line"]))
        for x in range(60 + i * 50, W, 170):
            out.append(rect(x, y, 2, 20, c["floor_line"]))
    for i, (x, w) in enumerate(((292, 376), (284, 392), (292, 376))):
        out.append(rect(x, 388 + i * 8, w, 8, c["rug"]))
    out.append(rect(300, 394, 360, 2, c["rug_line"]))
    out.append(rect(300, 404, 360, 2, c["rug_line"]))
    return "".join(out)


def fairy_lights(c, rng):
    out, wire = [], []
    for x in range(0, W, 4):
        t = (x % 176) / 176
        wire.append((x // 4, 1 + round(4 * 4 * t * (1 - t))))
    out.append(path(wire, 0, 0, 4, c["metal_light"]))
    colours = ("#ffd166", "#ef8fa3", "#7cc6e8", "#9fdc9a")
    for i, (x, y) in enumerate(wire[5::11]):
        bulb = rect(x * 4, y * 4 + 4, 4, 8, colours[i % 4])
        out.append(group(bulb, "tw", f"animation-delay:-{rng.random() * 4:.1f}s"))
    return "".join(out)


# --- window -----------------------------------------------------------------

GX, GY, GW, GH = 44, 64, 200, 144


def falling(rng, count, shape, seconds, sway=False):
    """A tile of things drawn twice, moved down by one tile height: no seam."""
    bits = "".join(shape(GX + rng.randrange(0, GW // 4) * 4, GY + rng.randrange(0, GH // 4) * 4)
                   for _ in range(count))
    tile = bits + group(bits, extra=f'transform="translate(0 -{GH})"')
    moving = group(tile, "move", f"--d:{GH}px;animation-duration:{seconds}s")
    return group(moving, "sway", f"animation-duration:{seconds * .7:.1f}s") if sway else moving


def cloud(c, x, y, seconds, delay):
    shape = [(i, 2) for i in range(1, 15)] + [(i, 3) for i in range(16)]
    shape += [(i, 1) for i in range(3, 12)] + [(i, 0) for i in range(5, 9)]
    return group(path(shape, x, y, 4, c["cloud"]), "cloud", f"animation-duration:{seconds}s;animation-delay:-{delay}s")


def outside(c, kind, rng):
    out = [rect(GX, GY + i * 36, GW, 36, colour) for i, colour in enumerate(c["sky"])]
    # Dithered edges between the sky bands.
    for i, colour in enumerate(c["sky"][1:], 1):
        dither = [(x, 2) for x in range(0, 50, 2)] + [(x, 1) for x in range(1, 50, 4)] + [(x, 0) for x in range(3, 50, 8)]
        out.append(path(dither, GX, GY + i * 36 - 12, 4, colour))

    veiled = kind in ("rain", "snow", "fog")
    for _ in range(6 if veiled else 24):
        x, y = GX + rng.randrange(50) * 4, GY + rng.randrange(22) * 4
        star = rect(x, y, 2, 2, c["star"])
        out.append(group(star, "tw", f"animation-delay:-{rng.random() * 4:.1f}s") if rng.random() < .6 else star)
    if not veiled:
        disc = [(x, y) for x in range(8) for y in range(8) if (x - 3.5) ** 2 + (y - 3.5) ** 2 < 17]
        out.append(path(disc, 184, 76, 4, c["moon"]))
        out.append(path([(2, 2), (3, 2), (2, 3), (5, 4), (4, 6), (5, 6)], 184, 76, 4, c["moon_dark"]))
    if kind != "clear":
        for i in range(3 if kind in ("cloudy", "rain", "snow") else 1):
            out.append(cloud(c, GX, GY + 8 + i * 20, 60 + i * 17, 15 + i * 23))

    # An invented skyline: hills, then blocks with a few lit windows.
    out.append(path([(x, y) for x in range(50) for y in range(36)
                     if y > 27 + 3 * ((x % 26) / 13 - 1) ** 2 * 1.6], GX, GY, 4, c["hill"]))
    town = random.Random(7)
    x = 0
    while x < 50:
        w, h = town.randint(4, 7), town.randint(3, 8)
        out.append(rect(GX + x * 4, GY + GH - h * 4, min(w, 50 - x) * 4, h * 4, c["skyline"]))
        for wx in range(x + 1, min(x + w - 1, 49), 2):
            for wy in range(1, h - 1, 2):
                if town.random() < .5:
                    lit = rect(GX + wx * 4, GY + GH - (h - wy) * 4, 4, 4, c["glow"], 'opacity=".8"')
                    out.append(group(lit, "tw", f"animation-duration:{town.randint(7, 15)}s") if town.random() < .3 else lit)
        x += w + town.randint(0, 1)

    if kind == "rain":
        out.append(falling(rng, 34, lambda x, y: rect(x, y, 2, 12, "#a9c8ee", 'opacity=".55"'), 1.1))
        out.append(falling(rng, 22, lambda x, y: rect(x, y, 2, 8, "#cfe2f8", 'opacity=".7"'), .8))
    elif kind == "snow":
        out.append(falling(rng, 34, lambda x, y: rect(x, y, 2, 2, "#e8eefc", 'opacity=".75"'), 13, True))
        out.append(falling(rng, 20, lambda x, y: rect(x, y, 4, 4, "#ffffff"), 8, True))
    elif kind in ("petals", "leaves"):
        colours = ("#f7b6c8", "#fbd7e0") if kind == "petals" else ("#e08a3c", "#c9562f", "#e6b74a")
        leaf = lambda x, y: path([(0, 0), (1, 0), (1, 1)], x, y, 4, rng.choice(colours))
        out.append(falling(rng, 9, leaf, 11, True))
        out.append(falling(rng, 7, leaf, 7, True))
    elif kind == "fog":
        for i in range(5):
            band = rect(GX - 40, GY + 50 + i * 20, GW + 80, 12, c["cloud"], f'opacity="{.35 + i * .07:.2f}"')
            out.append(group(band, "drift", f"animation-delay:-{i * 3}s"))
    return "".join(out)


def window(c, kind, rng):
    out = [rect(GX - 8, GY - 8, GW + 16, GH + 16, c["wood"])]
    out.append(group(outside(c, kind, rng), extra='clip-path="url(#glass)"'))
    out.append(rect(GX + GW // 2 - 2, GY, 4, GH, c["wood"]))
    out.append(rect(GX, GY + 60, GW, 4, c["wood"]))
    out.append(rect(GX - 20, GY + GH + 8, GW + 40, 4, c["wood_light"]))
    out.append(rect(GX - 20, GY + GH + 12, GW + 40, 4, c["wood_dark"]))
    # Curtains, tied back.
    left = [(x, y) for y in range(38) for x in range(11)
            if x < (10 - y * y // 90 if y < 24 else 4 + (y - 24) // 4)]
    folds = [(x, y) for x, y in left if x % 3 == 1]
    for flip in (False, True):
        place = (lambda p: (71 - p[0], p[1])) if flip else (lambda p: p)
        out.append(path(map(place, left), 0, 52, 4, c["curtain"]))
        out.append(path(map(place, folds), 0, 52, 4, c["curtain_dark"]))
        out.append(path([place((x, 23)) for x in range(5)], 0, 52, 4, c["glow"]))
    out.append(rect(0, 48, 292, 4, c["wood_dark"]))
    out.append(rect(288, 44, 8, 12, c["wood_light"]))
    return "".join(out)


# --- window seat and pets ----------------------------------------------------

def window_seat(c):
    out = [rect(28, 348, 232, 36, c["wood"]), rect(28, 348, 232, 4, c["wood_dark"])]
    for x in (28, 144):
        out.append(rect(x + 8, 358, 100, 20, c["wood_dark"]))
        out.append(rect(x + 10, 360, 96, 16, c["wood_light"]))
        out.append(rect(x + 52, 366, 12, 4, c["wood_dark"]))
    out.append(rect(24, 332, 240, 16, c["cushion"]))
    out.append(rect(24, 332, 240, 4, c["cushion_light"]))
    # Pillow
    out.append(path([(x, y) for x in range(12) for y in range(11) if (x, y) not in
                     {(0, 0), (11, 0), (0, 10), (11, 10)}], 212, 288, 4, c["curtain"]))
    out.append(path([(x, y) for x in range(2, 10) for y in range(2, 9) if (x + y) % 4 == 0], 212, 288, 4, c["curtain_dark"]))
    return "".join(out)


def cat(c):
    """A pet is drawn on its own, lying on the cushion (top edge at y=332)."""
    out = [group(sprite(sprites.CAT_BODY, 92, 276, 4, CAT), "breathe")]
    out.append(group(sprite(sprites.CAT_TAIL, 116, 314, 4, CAT), "flick"))
    out.append(group(sprite(sprites.CAT_HEAD, 48, 276, 4, CAT), "nod"))
    out.append(sprite(sprites.CAT_PAW, 60, 318, 4, CAT))
    out.append(sprite(sprites.CAT_PAW, 84, 318, 4, CAT))
    return "".join(out) + snore(c, 118)


def corgi(c):
    """Asleep on its belly; now and then it lifts its head for a moment."""
    shut, peek = (sprite(art, 52, 272, 4, CORGI) for art in sprites.CORGI_EYES)
    head = "".join((
        group(sprite(sprites.CORGI_EAR, 96, 236, 4, CORGI), "ear"),
        sprite(sprites.CORGI_HEAD, 36, 228, 4, CORGI),
        group(shut, "shut"), group(peek, "open"),
    ))
    return "".join((
        group(sprite(sprites.CORGI_BODY, 76, 272, 4, CORGI), "breathe"),
        sprite(sprites.CORGI_CHEST, 48, 312, 4, CORGI), sprite(sprites.CORGI_SCARF, 40, 284, 4, CORGI),
        sprite(sprites.CORGI_PAW, 44, 320, 4, CORGI), sprite(sprites.CORGI_PAW, 84, 320, 4, CORGI),
        group(head, "peek"),
    )) + snore(c, 146)


PETS = {"cat": cat, "corgi": corgi}


def snore(c, x):
    return "".join(group(sprite(sprites.ZED, x + dx, y, size, {"z": c["muted"]}),
                         "zed", f"animation-delay:-{5 - i * .7:.1f}s")
                   for i, (dx, y, size) in enumerate(((0, 262, 2), (14, 248, 3), (32, 234, 3))))


# --- desk -------------------------------------------------------------------

SX, SY, SW, SH = 304, 88, 316, 172  # screen
BAR, ROW = 24, 37
COLUMNS = 40  # 12px monospace is at most ~7.4 units per cell


def screen(c, commits):
    out = [rect(SX, SY, SW, SH, c["screen"])]
    top = SY + BAR
    if commits:
        rows = []
        for i, commit in enumerate(commits):
            y = top + i * ROW
            date = fit(commit.date[5:10], 5)
            rows.append(rect(SX + 8, y + 8, 4, 22, c["accent"]))
            rows.append(label(SX + 20, y + 16, fit(commit.repo, 32), 11, c["accent"], 'font-weight="bold"'))
            rows.append(label(SX + SW - 10, y + 16, date, 11, c["muted"], 'text-anchor="end"'))
            rows.append(label(SX + 20, y + 31, fit(commit.message, COLUMNS - 2) or "(no message)", 12, c["text"]))
            rows.append(rect(SX + 8, y + ROW - 1, SW - 16, 1, c["screen_line"]))
        content, length = "".join(rows), len(commits) * ROW
        if length > SH - BAR:
            loop = content + group(content, extra=f'transform="translate(0 {length})" aria-hidden="true"')
            content = group(loop, "move", f"--d:-{length}px;animation-duration:{len(commits) * 3.5:g}s")
        else:
            content += group(rect(SX + 20, top + length + 10, 8, 14, c["accent"]), "blink")
    else:
        content = label(SX + 20, top + 30, "$ git log --public", 12, c["muted"])
        content += label(SX + 20, top + 52, "no public commits yet", 12, c["text"])
        content += group(rect(SX + 20, top + 66, 8, 14, c["accent"]), "blink")
    out.append(group(content, extra='clip-path="url(#screen)"'))
    out.append(rect(SX, SY, SW, BAR, c["screen_bar"]))
    for i, colour in enumerate(("#e8736c", "#e8bd5a", "#74bf78")):
        out.append(rect(SX + 10 + i * 14, SY + 8, 8, 8, colour))
    out.append(label(SX + SW // 2, SY + 16, "recent public commits", 11, c["muted"], 'text-anchor="middle"'))
    return "".join(out)


def sign(c, title):
    title = fit(title, 32)
    w = (width(title) * 9 + 36 + 7) // 8 * 8
    x = 462 - w // 2
    return "".join((
        rect(x + 16, 20, 4, 16, c["wood_dark"]), rect(x + w - 20, 20, 4, 16, c["wood_dark"]),
        rect(x, 36, w, 32, c["wood_dark"]), rect(x + 4, 36, w - 8, 28, c["sign"]),
        label(462, 55, title, 14, c["sign_text"], 'font-weight="bold" text-anchor="middle"'),
    ))


def desk(c, profile, title):
    out = [sign(c, title)]
    # Monitor
    out.append(rect(SX - 8, SY - 8, SW + 16, SH + 24, c["metal"]))
    out.append(rect(SX - 8, SY - 8, SW + 16, 2, c["metal_light"]))
    out.append(screen(c, profile.commits))
    out.append(group(rect(SX + SW - 12, SY + SH + 6, 4, 4, c["accent"]), "tw"))
    out.append(rect(440, 276, 44, 20, c["metal_light"]))
    out.append(rect(412, 292, 100, 8, c["metal"]))
    # Mug with steam
    for i, x in enumerate((322, 330)):
        out.append(group(rect(x, 260 + i * 4, 2, 8, "#ffffff", 'opacity=".5"'), "steam", f"animation-delay:-{i * 1.3}s"))
    out.append(rect(316, 276, 20, 24, c["mug"]) + rect(336, 282, 6, 4, c["mug"])
               + rect(340, 282, 4, 12, c["mug"]) + rect(336, 292, 6, 4, c["mug"])
               + rect(316, 284, 20, 4, "#fff6e0"))
    # Lamp
    out.append(rect(664, 204, 4, 92, c["metal_light"]) + rect(648, 292, 36, 8, c["metal"]))
    shade = [(x, y) for y in range(8) for x in range(12) if 3 - y // 2 <= x < 9 + y // 2]
    out.append(path(shade, 642, 176, 4, c["shade"]))
    out.append(path([p for p in shade if p[0] >= 8], 642, 176, 4, c["shade_dark"]))
    out.append(rect(658, 208, 16, 4, "#fff6d5"))
    # Desk
    out.append(rect(284, 300, 408, 8, c["wood_light"]) + rect(284, 308, 408, 8, c["wood_dark"]))
    out.append(rect(292, 316, 12, 76, c["wood"]))
    out.append(rect(588, 316, 96, 76, c["wood"]))
    for y in (322, 346, 370):
        out.append(rect(594, y, 84, 18, c["wood_light"]) + rect(630, y + 7, 12, 4, c["wood_dark"]))
    # Computer case
    out.append(rect(324, 324, 44, 68, c["metal"]) + rect(330, 332, 32, 4, c["metal_light"])
               + rect(330, 340, 32, 4, c["metal_light"]))
    out.append(group(rect(332, 376, 4, 4, c["accent"]), "blink") + rect(342, 376, 4, 4, c["shade"]))
    # Stool
    out.append(rect(440, 348, 88, 12, c["cushion"]) + rect(440, 348, 88, 4, c["cushion_light"]))
    out.append(rect(448, 360, 72, 4, c["wood_dark"]) + rect(452, 364, 8, 36, c["wood_dark"])
               + rect(508, 364, 8, 36, c["wood_dark"]))
    return "".join(out)


def lamp_glow(c):
    halo = lambda r: [(x, y) for x in range(-r, r + 1) for y in range(-r, r + 1) if x * x + y * y <= r * r + r]
    return group("".join(path(halo(r), 664, 212, 4, c["glow"]) for r in (34, 25, 16)),
                 "lamp", extra=f'fill-opacity="{c["glow_opacity"] * .6:.3f}"')


def lamp_cone(c):
    cone = [(x, y) for y in range(22) for x in range(-5 - y // 5, 6 + y // 5)]
    return group(path(cone, 664, 212, 4, c["glow"]), "lamp", extra=f'fill-opacity="{c["glow_opacity"] * 1.5:.3f}"')


# --- bookshelf --------------------------------------------------------------

BX, BW = 720, 136


def book_colour(name):
    if name in BOOK_COLOURS:
        return BOOK_COLOURS[name]
    seed = zlib.crc32(name.encode("utf-8", "replace"))
    rgb = colorsys.hls_to_rgb(seed % 360 / 360, .45, .45)
    return "#" + "".join(f"{round(v * 255):02x}" for v in rgb)


def tone(colour, factor):
    return "#" + "".join(f"{min(255, round(int(colour[i:i + 2], 16) * factor)):02x}" for i in (1, 3, 5))


def spine_text(value, x, y, length, colour):
    """Pixel text turned a quarter clockwise, centred in `length` units."""
    cells, used = sprites.text_grid(value, length // 2)
    return path([(4 - cy, cx) for cx, cy in cells], x, y + (length - used * 2) // 4 * 2, 2, colour)


def book(name, x, floor, w):
    colour = book_colour(name)
    r, g, b = (int(colour[i:i + 2], 16) for i in (1, 3, 5))
    ink = "#2a2233" if .3 * r + .59 * g + .11 * b > 150 else "#fff6e0"
    title = BOOK_NAMES.get(name, name)
    h = max(72, min(100, sprites.text_grid(title, 999)[1] * 2 + 24 + zlib.crc32(name.encode("utf-8", "replace")) % 4 * 4))
    h = h // 4 * 4
    y = floor - h
    return "".join((
        rect(x, y, w, h, colour), rect(x, y, 2, h, tone(colour, 1.25)), rect(x + w - 2, y, 2, h, tone(colour, .7)),
        rect(x, y + 4, w, 2, ink, 'opacity=".55"'), rect(x, floor - 6, w, 2, ink, 'opacity=".55"'),
        spine_text(title, x + (w - 10) // 2, y + 6, h - 12, ink),
    ))


def bookshelf(c, languages, limit):
    out = [rect(BX - 8, 76, BW + 16, 316, c["wood"]), rect(BX - 12, 72, BW + 24, 8, c["wood_light"])]
    floors = (188, 304)
    for top, h in ((84, 104), (200, 104), (316, 64)):
        out.append(rect(BX, top, BW, h, c["shelf_back"]))
        out.append(rect(BX, top, BW, 4, c["shadow"], 'opacity=".4"'))
    for y in floors:
        out.append(rect(BX - 8, y, BW + 16, 4, c["wood_light"]))

    names = [name for name, _ in languages]
    shown, extra = names[:limit], len(names[limit:])
    for shelf, floor in enumerate(floors):
        x = BX + 2
        for i, name in enumerate(shown[shelf * 6:shelf * 6 + 6]):
            w = (24, 24, 22, 20, 20, 20)[i] if shelf == 0 else 18
            out.append(book(name, x, floor, w))
            x += w
        if shelf == 1 and extra:
            cells, used = sprites.text_grid(f"+{min(extra, 99)}", 12)
            out.append(rect(BX + BW - 26, floor - 20, 24, 20, c["sign_text"]))
            out.append(path(cells, BX + BW - 14 - used, floor - 15, 2, "#4a2a22"))
        elif BX + BW - x >= 44:
            art, colours = ((sprites.GLOBE, GLOBE), (sprites.CACTUS, GREEN))[shelf]
            out.append(sprite(art, BX + BW - 42, floor - 36, 4, colours))
    # Bottom: two boxes. On top: a plant.
    for x, colour in ((BX + 6, c["cushion"]), (BX + 72, c["curtain"])):
        out.append(rect(x, 336, 58, 44, colour) + rect(x - 2, 332, 62, 8, tone(colour, 1.2))
                   + rect(x + 19, 350, 20, 12, c["sign_text"]) + rect(x + 23, 355, 12, 2, c["wood_dark"]))
    out.append(sprite(sprites.PLANT, BX + 84, 28, 4, GREEN))
    return "".join(out)


# --- everything -------------------------------------------------------------

def render(profile, settings, theme, kind, seed=""):
    c = PALETTES[theme]
    rng = random.Random(f"{seed}/{kind}")
    title = fit(settings.sign, 32)
    body = "".join((
        room(c), lamp_glow(c), window(c, kind, rng), bookshelf(c, profile.languages, settings.max_languages),
        window_seat(c), PETS[settings.pet](c), desk(c, profile, title), lamp_cone(c), fairy_lights(c, rng),
    ))
    clips = (f'<clipPath id="room"><rect width="{W}" height="{H}" rx="12"/></clipPath>'
             f'<clipPath id="glass"><rect x="{GX}" y="{GY}" width="{GW}" height="{GH}"/></clipPath>'
             f'<clipPath id="screen"><rect x="{SX}" y="{SY + BAR}" width="{SW}" height="{SH - BAR}"/></clipPath>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'role="img" aria-labelledby="t d"><title id="t">{escape(title)}</title>'
            '<desc id="d">A pixel-art room at night: weather outside the window, recent public commits on the '
            f'screen, one book per programming language, and a sleeping {settings.pet}.</desc>'
            f"<style>{CSS}</style><defs>{clips}</defs>"
            f'<g clip-path="url(#room)" shape-rendering="crispEdges">{body}</g></svg>\n')
