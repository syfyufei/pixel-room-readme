"""Hand-typed pixel art and a tiny font. One character is one pixel."""

# o outline  O fur  d stripe  c cream  p pink  . transparent
CAT_BODY = """
........oooooooo........
.....oooOdOOdOOdooo.....
...ooOOdOdOOdOOdOOdoo...
..oOOOOdOdOOdOOdOOdOOo..
.oOOOOOdOdOOdOOdOOdOOOo.
.oOOOOOOOdOOdOOdOOOOOOo.
oOOOOOOOOOOOdOOOOOOOOOOo
oOOOOOOOOOOOOOOOOOOOOOOo
oOOOOOOOOOOOOOOOOOOOdddo
oOOOOOOOOOOOOOOOOOOOOOOo
oOOOOOOOOOOOOOOOOOOOdddo
oOOOOOOOOOOOOOOOOOOOOOOo
.oOOOOOOOOOOOOOOOOOOOOo.
.oooooooooooooooooooooo.
"""

CAT_HEAD = """
.oo..........oo.
.oOo........oOo.
.oOpo......opOo.
.oOppoooooooppOo
.oOOOOOdOdOOOOOo
oOOOOOOdOdOOOOOo
oOOOOOOOOOOOOOOo
oOoOOoOOOOoOOoOo
oOOooOOOOOOooOOo
oOpOOccppccOOpOo
.oOOccccccccOOo.
..oOOccccccOOo..
...oooooooooo...
"""

CAT_TAIL = """
..oooooooooooo....
.oOOddOOddOOddooo.
occOddOOddOOddOOOo
occOddOOddOOddOOOo
.ooooooooooooooooo
"""

CAT_PAW = """
.oooo.
occcco
occcco
oooooo
"""

# o outline  O red-brown  d dark red-brown  w white  s white in shade  p inner ear  n nose
CORGI_BODY = """
..........oooooooooooooo..........
.....oooooOOOOOOOOOOOOOOooo.......
..oooOOOOOOOOOOOOOOOOOOOOOOoo.....
.oOOOOOOOOOOOOOOOOOOOOOOOOOOOoo...
.oOOOOOOOOOOOOOOOOOOOOOOOOOOOOOo..
owwOOOOOOOOOOOOOOOOOOdddddOOOOOOo.
owwwOOOOOOOOOOOOOOOddOOOOOOOOOOOOo
owwwOOOOOOOOOOOOOOdOOOOOOOOOOOOOOo
owwwwOOOOOOOOOOOOOdOOOOOOOOOOOOOwo
owwwwwOOOOOOOOOOOdOOOOOOOOOOOOOwwo
owwwwwwwOOOOOOOwwdOOOOOOOOOOOOwwwo
owwwwwwwwwwwwwwwwoooooooOOOOOOwwo.
owwwwwwwsssssssoowwwwwwwooOOOwwoo.
.ooooooooooooooowwwwwwwwwwoooooo..
................oooooooooooo......
"""

CORGI_HEAD = """
....oo............
...oOOo...........
...oOpOo..........
..oOppOo..........
..oOppOOo.........
..oOppOOooooooo...
..oOpOOOOwwwOOOo..
..oOOOOOOwwwOOOOo.
..oOOOOOOwwwOOOOOo
.oOOOOOOwwwwwOOOOOOo
.oOOOOOOwwwwwOOOOOOo
.oOOOOOOwwwwwOOOOOOo
.oOOOOOwwwwwwwOOOOOo
.oOOOOwwnnnnnwwOOOOo
.owOOwwwnnnnnwwwOOwo
..owwwwwwnnnwwwwwwo
..oowwwwwwowwwwwwoo
....oowwooooowwoo
......ooooooooo
"""

CORGI_EAR = """
......oooo
...oooOOOOo
..oOOOppOOo
.oOOpppOOo.
oOOpppOOo..
OOOppOOo...
OOOOOoo....
"""

# closed, then open
CORGI_EYES = ("""
e..e.....e..e
.ee.......ee.
""", """
.ee.......ee.
.ee.......ee.
""")

# y cloth  Y fold  k edging
CORGI_SCARF = """
.kyyyyyyyyyyyyyyyyk......
.kyyyyyyyyyyyyyyyyk......
kyyyyyyyyyyyyyyyyyykkkk..
kyyyyyyyyyyyyyyyyykyyyyk.
kyyYyyyyyyyyyyyyYykyyYyyk
.kyyYYYyyyyyyYYYykyyyYyyk
.kyyyyyYYYYYYyyyykyyYyyyk
..kkyyyyyyyyyyyykkyyYyyyk
....kkkkkkkkkkkk.kyyyyyyk
..................kkkkkk.
"""

CORGI_CHEST = """
.wwwwwwwwwwwww.
owwwwwwwwwwwwwo
owwwwwswswwwwwo
owwwwwwswwwwwwo
.ooooooooooooo.
"""

CORGI_PAW = """
.ooooo.
owwwwwo
owwwwwo
ooooooo
"""

ZED = """
zzzzz
...z.
..z..
.z...
zzzzz
"""

# g leaf  G dark leaf  r pot  R dark pot
PLANT = """
...g....g...
..gg.G..gg..
g..gGG.gg..g
gg..Gg.g..gg
.gg.Gg.g.gg.
..ggGgGggg..
....GgGg....
..rrrrrrrr..
..rrrrrrRR..
...rrrrRR...
...rrrrRR...
"""

CACTUS = """
....gg....
....gG....
.g..gG..g.
.gg.gG.gg.
..gggGgg..
....gG....
..rrrrrr..
..rrrrRR..
...rrRR...
"""

# b sea  l land  s stand
GLOBE = """
...bbbb...
..bllbbb..
.bllllbbb.
.bblllblb.
.bbblbbll.
..bbbbbl..
...bbbb...
....ss....
..ssssss..
"""

_FONT = """
A .#. #.# ### #.# #.#
B ##. #.# ##. #.# ##.
C .## #.. #.. #.. .##
D ##. #.# #.# #.# ##.
E ### #.. ##. #.. ###
F ### #.. ##. #.. #..
G .## #.. #.# #.# .##
H #.# #.# ### #.# #.#
I ### .#. .#. .#. ###
J ..# ..# ..# #.# .#.
K #.# #.# ##. #.# #.#
L #.. #.. #.. #.. ###
M #...# ##.## #.#.# #...# #...#
N #..# ##.# #.## #..# #..#
O .#. #.# #.# #.# .#.
P ##. #.# ##. #.. #..
Q .#. #.# #.# .#. ..#
R ##. #.# ##. #.# #.#
S .## #.. .#. ..# ##.
T ### .#. .#. .#. .#.
U #.# #.# #.# #.# ###
V #.# #.# #.# #.# .#.
W #...# #...# #.#.# ##.## #...#
X #.# #.# .#. #.# #.#
Y #.# #.# .#. .#. .#.
Z ### ..# .#. #.. ###
0 ### #.# #.# #.# ###
1 .#. ##. .#. .#. ###
2 ##. ..# .#. #.. ###
3 ##. ..# .#. ..# ##.
4 #.# #.# ### ..# ..#
5 ### #.. ##. ..# ##.
6 .## #.. ### #.# ###
7 ### ..# .#. .#. .#.
8 ### #.# ### #.# ###
9 ### #.# ### ..# ##.
+ ... .#. ### .#. ...
# .#.#. ##### .#.#. ##### .#.#.
- ... ... ### ... ...
. . . . . #
' # # . . .
* ... #.# .#. #.# ...
/ ..# ..# .#. #.. #..
"""

FONT = {}
for _line in _FONT.strip().splitlines():
    _char, *_rows = _line.split(" ")
    FONT[_char] = _rows
FONT[" "] = [".."] * 5


def grid(art):
    """Turn a drawing into {(column, row): character}."""
    rows = art.strip("\n").splitlines()
    return {(x, y): c for y, row in enumerate(rows) for x, c in enumerate(row) if c != "."}


def text_grid(value, max_length):
    """Lay out text in the tiny font; stop before exceeding max_length columns."""
    pixels, x = set(), 0
    for char in value.upper():
        glyph = FONT.get(char)
        if glyph is None:
            continue
        if x + len(glyph[0]) > max_length:
            break
        pixels |= {(x + i, y) for y, row in enumerate(glyph) for i, c in enumerate(row) if c == "#"}
        x += len(glyph[0]) + 1
    return pixels, max(x - 1, 0)
