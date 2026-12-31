"""대문 그림, 로고, 시리즈 아이콘을 픽셀 단위로 그려 assets/ 에 저장한다.

python3 tools/draw_pixel_art.py  (로고 PNG·ICO 까지 만들려면 Pillow 가 필요하다)
"""
import math
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets'

COLORS = {
    'K': '#26304f', 'k': '#3d4a70', 'W': '#ffffff', 'w': '#dfe9f2', 's': '#b9c9da',
    'O': '#f0954e', 'o': '#ffb871', 'D': '#c9662f', 'P': '#ff9fa8', 'C': '#fff3df', 'c': '#ecd3b0',
    'B': '#b9774a', 'b': '#dc9d66', 'n': '#8a5232', 'N': '#643a28',
    'G': '#3f9a5b', 'g': '#69c071', 'l': '#a5de83', 'd': '#26744b', 'e': '#1b5b41',
    'R': '#e2574f', 'r': '#ff8b7b', 'Y': '#ffd25a', 'y': '#fff0a3', 'A': '#d99a2b',
    'S': '#4aa3df', 't': '#8fd0f5', 'T': '#2a6fb0', 'V': '#8d6fd1', 'v': '#bca6f2', 'M': '#7fd6a8',
    'X': '#161b2e', 'J': '#2e3550', 'H': '#2f2b38', 'h': '#6a6175', 'F': '#f6ede4', 'f': '#d9cbc2', 'q': '#35d6f2', 'Q': '#d8fbff', 'p': '#c96a92',
}


class Canvas:
    def __init__(self, width, height):
        self.width, self.height, self.pixels = width, height, {}

    def put(self, x, y, color):
        x, y = int(x), int(y)
        if 0 <= x < self.width and 0 <= y < self.height:
            if color:
                self.pixels[x, y] = COLORS.get(color, color)
            else:
                self.pixels.pop((x, y), None)

    def rect(self, x, y, w, h, color):
        for yy in range(int(y), int(y + h)):
            for xx in range(int(x), int(x + w)):
                self.put(xx, yy, color)

    def box(self, x, y, w, h, fill, line='K'):
        self.rect(x, y, w, h, line)
        self.rect(x + 1, y + 1, w - 2, h - 2, fill)

    def sprite(self, x, y, art, mirror=False):
        for dy, row in enumerate(art.strip('\n').split('\n')):
            row = row + row[::-1] if mirror else row
            for dx, ch in enumerate(row):
                if ch not in '. ':
                    self.put(x + dx, y + dy, ch)

    def paths(self, css=''):
        """같은 색이 이어지는 칸을 사각형으로 묶는다."""
        runs = {}
        for (x, y), color in self.pixels.items():
            runs.setdefault(color, {}).setdefault(y, []).append(x)
        out = []
        for color, rows in sorted(runs.items()):
            open_runs, data = {}, []
            for y in range(self.height + 1):
                spans, xs = set(), sorted(rows.get(y, []))
                start = prev = None
                for x in xs + [None]:
                    if start is None:
                        start = x
                    elif x is None or x != prev + 1:
                        spans.add((start, prev + 1 - start))
                        start = x
                    prev = x
                for span in list(open_runs):
                    if span not in spans:
                        top = open_runs.pop(span)
                        data.append(f'M{span[0]} {top}h{span[1]}v{y - top}h-{span[1]}z')
                for span in spans:
                    open_runs.setdefault(span, y)
            out.append(f'<path{css} fill="{color}" d="{"".join(sorted(data))}"/>')
        return '\n'.join(out)


def svg(width, height, body, style=''):
    style = f'<style>{style}</style>\n' if style else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
            f'shape-rendering="crispEdges">\n{style}{body}\n</svg>\n')


# ---------------------------------------------------------------- 선글라스 쓴 시바견

DOG_FACE = """
.KK.......
.KOK......
.KOOK.....
.KOPOKKKKK
.KOPPOoooo
.KOOOOoOOO
KOOOOOOOOO
KXXXXXXXXO
KXXXXXXXXX
KOXXXXXXXO
KOOXXXXXOC
KOOOOOCCCX
KOOCCCCCXX
.KCCCCCCCX
.KcCCCCXXC
..KcCCCCCC
...KKKKKKK
"""
# 점퍼와 줄무늬 티셔츠를 입고 앉은 몸통. 위에 DOG_FACE 를 올린다.
DOG_BODY = """
..XJJXCCCC
.XJJJJXCCC
.XJkJJJXWW
XJJkJJJsKK
XJJJJJJsWW
XJkJJJJsKK
XJkJXJJsWW
XJJJXJJsKK
XJJJXJJsWW
XJJJXJJXKK
XXXXKOOOKX
.XJKCCCCKX
.XXKKKKKKX
"""
TAIL = """
.KKKK.
KOOOOK
KOCCOK
KKKCOK
.KOOOK
KOOOK.
OOOK..
OKK...
"""


def dog_face(c, x, y):
    c.sprite(x, y, DOG_FACE, True)
    for lens in (x + 3, x + 12):          # 렌즈에 비친 빛은 양쪽이 같은 방향이다
        c.rect(lens - 1, y + 8, 6, 2, 'X')
        c.put(lens, y + 8, 't'); c.put(lens + 1, y + 8, 't'); c.put(lens, y + 9, 'S')


# ---------------------------------------------------------------- 16×16 아이콘

ICONS = {
    'mysql': """
................
.....KK.........
.....KSKKKKK....
....KKSSSSSSKK..
...KSSSSSSSSSSK.
..KSSSSSSSSSKSK.
..KSSSSSSttttSSK
.KSSSSSttKKKKttK
.KSSSttKSSK.KKK.
.KSSStK.KSK.....
.KSStK...K......
.KSSK...........
KKSSKK..........
KSSSSSK.........
KSKKKSK.........
KK...KK.........
""",
    'jvm': """
........RR......
.......RR.......
......RR..RR....
.....RR..RR.....
.....RR.RR......
......RR.RR.....
.......RR.RR....
........RR.R....
..TTTTTTTTTTTT..
..TSSSSSSSST..T.
...TTTTTTTT...T.
...TSSSSSSTTTT..
....TTTTTTT.....
.TT.........TT..
..TTTTTTTTTTT...
.....TTTTTT.....
""",
    'aws': """
................
................
KKK..K...K..KKK.
...K.K...K.K....
.KKK.K.K.K..KK..
K..K.K.K.K....K.
.KKK..K.K..KKK..
................
................
............OOOO
OO............OO
.OO..........O.O
..OOO......OOO..
....OOOOOOOO....
......OOOO......
................
""",
    'redis': """
......KKKK......
....KKrrrrKK....
..KKrrWWrrrrKK..
.KrrWWWWWrrWrrK.
.KRrrrWrrWWWrRK.
.KRRRrrrrrrRRRK.
.KrRRRRrrRRRRrK.
.KKrRRRRRRRRrKK.
.KRKKrRRRRrKKRK.
.KrRRKKrrKKRRrK.
.KKrRRRKKRRRrKK.
.KRKKrRRRRrKKRK.
.KrRRKKrrKKRRrK.
.KKRRRRKKRRRRKK.
...KKRRRRRRKK...
.....KKKKKK.....
""",
    'kafka': """
...KKKK.........
..KWWWWK........
..KWWWWK..KKKK..
...KKKK..KWWWWK.
....KK...KWWWWK.
..KKKKKKKKKKKK..
.KKWWWWKK.......
.KWWWWWWK.......
.KWWWWWWK.......
.KKWWWWKK.......
..KKKKKKKKKKKK..
....KK...KWWWWK.
...KKKK..KWWWWK.
..KWWWWK..KKKK..
..KWWWWK........
...KKKK.........
""",
    'system-design': """
................
.KKKK......KKKK.
KCCCcKKKKKKcCCcK
KCCCcCCCCCCcCCcK
KCSScCCCCCCcCRcK
KCSScCCCGGCcRCcK
KCCCcCCGGGGcCRcK
KCCncCCCGGCcCCcK
KCCCcnCCCCCcnCcK
KCCCcCnCCCncCCcK
KCGCcCCnCnCcCCcK
KGGGcCCCnCCcSScK
KCGCcCCCCCCcSScK
KCCCcKKKKKKcCCcK
.KKKK......KKKK.
................
""",
    'sre': """
................
.KKKKKKKKKKKKKK.
KtttttttSSSSSSSK
KtSSSSSSTTTTTTSK
KtSSSSSSTTTTTTSK
KtSSSSSSTTTTTTSK
KtSWWSSSTTTWWTSK
KtSSWWSSTTWWTTSK
KtSSSWWSTWWTTTSK
.KtSSSWWWWTTTSK.
.KtSSSSWWTTTTSK.
..KtSSSSTTTTSK..
...KtSSSTTTSK...
....KtSSTTSK....
.....KKtSKK.....
.......KK.......
""",
    'douglas': """
................
....KKKKKKKK....
...KkwWWWWwkK...
..KkkwWqqWwkkK..
..KwkkkqQkkkwK..
.KKWWwkkkkwWWKK.
KrKWWWWWWWWWWKrK
KrKWXXXXXXXXWKrK
KpKXqQXXXXqQXKSK
KpKXqqXXXXqqXKSK
KpKwXXXXXXXXwKSK
.KKWwwXXXXwwWKK.
..KkWWWWWWWWkK..
...KkwwwwwwkK...
....KKKKKKKK....
................
""",
    'project': """
........XXXXXXXX........
.....XXXHHHHHHHHXXX.....
...XXHHHHHHHHHHHHHHXX...
..XHHHhhhHHHHHHHHHHHHX..
.XHHhhhhHHHhhHHHHHHHHHX.
.XHHhhHHHHhhHHHHHhHHHHX.
XHHHHHHHHHHHHHHHHhhHHHHX
XHHHHHHHHHHHHHHHHHHHHHHX
XHHHHHHHXHHHHHXHHHHXHHHX
XHHHXHHXFXHHHXFXHHXFXHHX
.XHXFXXFFFXXXFFFXXFFFXHX
.XXFFFFFFFFFFFFFFXXXFFX.
XXFFFFFFFFFFFFFXXFFFFFXX
XqFXXXXXXXXFFXXXXXXXXFqX
XqFXXXqqXXXFFXXXqqXXXFqX
XqFXXqXXqXXFFXXqXXqXXFqX
XqFXqXXXXqXFFXqXXXXqXFqX
XFFXXXXXXXXFFXXXXXXXXFFX
.XFFFFFFFXXXXXXFFFFFFFX.
.XFFFFFFFXqqqqXFFFFFFFX.
..XfFFFFFFXXXXFFFFFFfX..
...XXffffffffffffffXX...
...KkkkWWWKRWKWWWkkkK...
..KkkkkkWWKWRKWWkkkkkK..
""",
    'suite': """
..............XXXXXXXXX.
..............XooooooDX.
..............XoOOOOODX.
..............XoOoooODX.
..............XoOoDDODX.
.XXXXXXXXXXXXXXoOoDDODX.
XsssssssssssssXoOOOOODX.
XsttttttTXKKKKXDDDDDDDX.
XstSSSSSTXKKKKXXXXXXXXX.
XstStttSTXKKKKKKKsX.....
XstStTTSTXKKKKKKKsX.....
XstStTTSTXKKKKKKKsX.....
XstSSSSSTXKKKKKKKsX.....
XsTTTTTTTXKKKKKKKsX.....
XsXXXXXXXXXXXXXXXsX.....
XsllllllGXvvvvvvksX.....
XslgggggGXvVVVVVksX.....
XslglllgGXvVvvvVksX.....
XslglGGgGXvVvkkVksX.....
XslglGGgGXvVvkkVksX.....
XslgggggGXvVVVVVksX.....
XsGGGGGGGXkkkkkkksX.....
XsssssssssssssssssX.....
.XXXXXXXXXXXXXXXXX......
""",
    'inbound': """
................
................
KKKKKKKKKK......
KYYYYYYYAK......
KYYYYYYYAKKKKK..
KYYYYYYYAKbbBKK.
KYYYYYYYAKbbBBnK
KYYYYYYYAKBBBBnK
KYYYYYYYAKBBBBnK
KAAAAAAAAKBBBBnK
KKKKKKKKKKKKKKKK
KnKKKnnnnnKKKnnK
KKKyKKKKKKKyKKKK
..KKK.....KKK...
................
................
""",
    'inventory': """
................
KKKKKKKKKKKKKKKK
KnKKKKK..KKKKKnK
KnKYyAK..KbBnKnK
KnKYAAK..KBBnKnK
KKKKKKKKKKKKKKKK
KnnnnnnnnnnnnnnK
KnKKKKKKKKK...nK
KnKbBnKYyAK..KnK
KnKBBnKYAAK...nK
KKKKKKKKKKKKKKKK
KnnnnnnnnnnnnnnK
KnK..........KnK
KKK..........KKK
................
................
""",
    'purchase': """
..KKKKKKKK......
.KWWKyyKWWK.....
.KWWKKKKWWK.....
.KWWWWWWWWK.....
.KWggWsssWK.....
.KWggWsssWK.....
.KWWWWWWWWK.....
.KWggWsssWKKKKK.
.KWggWsKKKKbYBK.
.KWWWWWKbbbbYBBK
.KWOOWsKBBBBYBBK
.KWOOWsKBBBBBBBK
.KWWWWWKBBBBBBBK
.KKKKKKKBBBBBBBK
.......KKKKKKKKK
................
""",
}

# ---------------------------------------------------------------- 글자 로고(7×7)

LETTERS = {
    'T': '#######\n#######\n..###..\n..###..\n..###..\n..###..\n..###..',
    'H': '##...##\n##...##\n##...##\n#######\n##...##\n##...##\n##...##',
    'I': '####\n####\n.##.\n.##.\n.##.\n####\n####',
    'S': '.#####.\n##...##\n##.....\n.#####.\n.....##\n##...##\n.#####.',
    'N': '##...##\n###..##\n####.##\n#######\n##.####\n##..###\n##...##',
    'E': '#######\n##.....\n##.....\n######.\n##.....\n##.....\n#######',
    'W': '##...##\n##...##\n##...##\n##.#.##\n#######\n###.###\n##...##',
}


def word_cells(word, gap):
    cells, x = set(), 0
    for ch in word:
        rows = LETTERS[ch].split('\n')
        cells |= {(x + dx, dy) for dy, row in enumerate(rows) for dx, on in enumerate(row) if on == '#'}
        x += len(rows[0]) + gap
    return cells, x - gap


def draw_wordmark():
    """대문 제목. 흰 글자에 남색 테두리와 파란 아랫면을 두른다."""
    cells, width = word_cells('THISISNEW', 3)
    c = Canvas(width + 2, 10)
    around = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
    for x, y in cells:
        for dx, dy in around:
            c.put(x + 1 + dx, y + 1 + dy, 'K'); c.put(x + 1 + dx, y + 2 + dy, 'K')
    for x, y in cells:
        c.put(x + 1, y + 2, 'S')
    for x, y in cells:
        c.put(x + 1, y + 1, 'W')
    (ASSETS / 'wordmark.svg').write_text(svg(c.width, c.height, c.paths()), encoding='utf-8')


RUN_HEAD = """
....KK....KK....
...KOOK..KOOK...
...KOPOKKOPOK...
...KOOOOOOOOK...
..KOOOOOOOOOOK..
..KOOOOOOOOOOK..
.KXXXXXXXXXXXXK.
.KOOOXttXXXttXK.
.KOOOXtSXXXtSXKK
.KOOOOXXXCXXXCXX
.KOOOOCCCCCCCCXX
.KcOOCCCCCCCCCCK
..KcCCCCCXXXXXK.
...KccCCCCCCCK..
....KKKKKKKKK...
"""
RUN_BODY = """
..KKKKKKKKKKKKK...
.KOOOXJJJJJJJJXK..
KOOOOXJkkJJJJJJXK.
KOOOOXJJJJJJJJJXCK
KOOOOXJJJJJJJJWXCK
KcOOOXJJJJJJJKKXCK
.KcccXJJJJJJWWWXK.
..KKKKXXXXXXXXXK..
"""
RUN_TAILS = ["""
..KKK..
.KOOOK.
KOOKCOK
KOK.KKK
KOOK...
.KOOK..
..KOOK.
""", """
.KKK...
KOOOK..
KOCKOK.
KOK.K..
KOOK...
.KOOKK.
..KOOOK
"""]
# 발끝까지의 가로 이동 (뒷발 둘, 앞발 둘)과 몸이 뜨는 높이
RUN_LEGS = [((-4, -2), (4, 6), 1), ((0, 2), (1, 3), 0), ((3, 5), (-3, -1), 1), ((0, -2), (2, 0), 0)]


def draw_hero_dog():
    """대문 시바견. 34x30 칸마다 앉기 둘, 달리기 넷이 옆으로 늘어선다."""
    c = Canvas(34 * 6, 30)
    for i in range(2):
        x = 34 * i + 7
        c.sprite(x + 20 - i, 18 - i * 2, TAIL); c.sprite(x, 17, DOG_BODY, True); dog_face(c, x, 1)
    for i, (hind, fore, up) in enumerate(RUN_LEGS):
        x, y = 34 * (i + 2), 3 - up
        for hip, steps in ((6, hind), (18, fore)):
            for far, step in enumerate(steps):
                for t in range(7):
                    lx = x + hip + far * 3 + round(step * t / 6)
                    c.rect(lx, y + 19 + t, 4, 1, 'K')
                    c.rect(lx + 1, y + 19 + t, 2, 1, 'C' if t > 3 else 'J' if hip == 18 else 'O')
                lx = x + hip + far * 3 + step
                c.rect(lx, y + 26, 5, 1, 'K')
        c.sprite(x + 1, y + 6 + i % 2, RUN_TAILS[i % 2])
        c.sprite(x + 4, y + 12, RUN_BODY)
        c.sprite(x + 17, y + (i % 2), RUN_HEAD)
    (ASSETS / 'hero-dog.svg').write_text(svg(34 * 6, 30, c.paths()), encoding='utf-8')


def draw_dog():
    c = Canvas(26, 30)
    c.sprite(20, 18, TAIL); c.sprite(0, 17, DOG_BODY, True); dog_face(c, 0, 1)
    (ASSETS / 'dog.svg').write_text(svg(26, 30, c.paths()), encoding='utf-8')


# ---------------------------------------------------------------- 풍경(가로로 이어 붙는다)

LAND_W, LAND_H, GROUND = 480, 96, 18


def draw_land():
    c, rnd = Canvas(LAND_W, LAND_H), random.Random(7)
    base = LAND_H - GROUND
    wave = lambda x, *terms: sum(a * math.sin(2 * math.pi * k * x / LAND_W + p) for a, k, p in terms)

    peaks = [(28, 54), (74, 40), (128, 62), (176, 44), (232, 57), (290, 38), (338, 60), (392, 46), (446, 58)]
    for x in range(LAND_W):
        best = max(((h - abs((x - px + LAND_W / 2) % LAND_W - LAND_W / 2) * .92, px, h) for px, h in peaks))
        top, px, h = best
        side = (x - px + LAND_W / 2) % LAND_W - LAND_W / 2
        for y in range(int(top)):
            yy = base - y
            jag = [0, 2, 1, 3, 1, 2, 0, 2][x % 8]
            snow = y > h - 13 + jag
            lit = side > (h - y) * .12 - 2 + [0, 1, 2, 1][y % 4]
            c.put(x, yy, ('#ffffff' if lit else '#cfe6f3') if snow else ('#a9d3e6' if lit else '#8fc0da'))

    for x in range(LAND_W):
        for y in range(int(25 + wave(x, (6, 2, .4), (4, 5, 2), (1.5, 11, 1)))):
            top = 25 + wave(x, (6, 2, .4), (4, 5, 2), (1.5, 11, 1))
            c.put(x, base - y, '#b2e3a4' if y > top - 3 else '#97d596')

    def pine(x, foot, size):
        for i in range(size):
            half = (i % 5) // 1.4 + i / 4.6
            for dx in range(-int(half), int(half) + 1):
                c.put((x + dx) % LAND_W, foot - size + i, '#6fbf83' if dx > half * .2 else '#4d9f70')
        c.rect(x, foot, 1, 2, '#7a6a5a')

    hill = lambda x: 13 + wave(x, (5, 3, 1.7), (2.5, 7, .3))
    for _ in range(58):
        x = rnd.randrange(LAND_W)
        pine(x, base - int(hill(x)) + 1, rnd.choice([9, 11, 13, 16]))
    for x in range(LAND_W):
        top = hill(x)
        for y in range(int(top)):
            dots = (x * 7 + y * 13) % 29 == 0
            c.put(x, base - y, '#94d985' if y > top - 2 or dots else '#79c97c')

    # 잔디와 흙 단면
    c.rect(0, base, LAND_W, GROUND, '#a97450')
    for x in range(LAND_W):
        blade = [0, 1, 0, 2, 0, 1, 3, 0, 1, 0, 2, 1][(x * 5) % 12]
        c.rect(x, base - blade // 2, 1, blade // 2 + 5, '#4fae62')
        c.put(x, base - blade // 2, '#8edb7c')
        c.put(x, base + 1, '#8edb7c' if x % 3 else '#4fae62')
        drip = [6, 8, 7, 5, 6, 9, 7, 6][(x // 3 * 3) % 8]
        c.rect(x, base + 4, 1, drip - 4, '#348a50')
        c.put(x, base + drip, '#7f5238')
    for _ in range(170):
        x, y = rnd.randrange(LAND_W), rnd.randrange(base + 11, LAND_H)
        w = rnd.choice([1, 2, 2, 3])
        c.rect(x, y, w, 1, rnd.choice(['#8c5c3f', '#8c5c3f', '#c3916a']))
    for _ in range(16):
        x, y = rnd.randrange(4, LAND_W - 8), rnd.randrange(base + 11, LAND_H - 4)
        c.rect(x, y, 5, 3, '#7f8aa3'); c.rect(x + 1, y - 1, 3, 1, '#a9b4c8'); c.rect(x + 1, y, 2, 1, '#a9b4c8')
    (ASSETS / 'hero-land.svg').write_text(svg(LAND_W, LAND_H, c.paths()), encoding='utf-8')


# ---------------------------------------------------------------- 앞쪽 장면

SCENE_W, SCENE_H = 188, 132


def cloud(c, x, y, puffs):
    cells = set()
    for px, py, r in puffs:
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dx * dx + dy * dy <= r * r + 1 and py + dy <= 0:
                    cells.add((px + dx, py + dy))
    for dx, dy in cells:
        c.put(x + dx, y + dy, '#ffffff' if dy < -2 and (dx, dy + 3) in cells else '#d9eef8')


def tree(c, x, foot):
    trunk_top = foot - 44
    for y in range(trunk_top, foot + 1):
        spread = max(0, y - foot + 5)
        for dx in range(-4 - spread, 5 + spread):
            edge = dx in (-4 - spread, 4 + spread)
            c.put(x + dx, y, 'N' if edge else 'n' if dx < -1 else 'b' if dx > 2 else 'B')
    for y in range(trunk_top + 12, foot - 4, 6):
        c.rect(x - 2, y, 3, 1, 'n')
    c.rect(x + 4, foot - 33, 7, 3, 'N'); c.rect(x + 4, foot - 33, 6, 2, 'B')
    clumps = [(0, -62, 15), (-14, -52, 12), (14, -53, 12), (-17, -40, 9), (17, -40, 10), (0, -43, 13), (-6, -72, 9), (8, -71, 8)]
    leaf = {}
    for cx, cy, r in clumps:
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                wobble = 1.6 * math.sin(math.atan2(dy, dx) * 9 + cx)
                if math.hypot(dx, dy) <= r + wobble:
                    light = (dx * .55 - dy * .83) / r + .13 * (((dx + dy) % 2) * 2 - 1)
                    leaf[cx + dx, cy + dy] = 'l' if light > .72 else 'g' if light > .2 else 'G' if light > -.38 else 'd'
    for (dx, dy), color in leaf.items():
        near = [(dx + 1, dy), (dx - 1, dy), (dx, dy + 1), (dx, dy - 1)]
        c.put(x + dx, foot + dy, 'e' if any(p not in leaf for p in near) else color)
    for dx, dy in [(-15, -48), (7, -60), (15, -44), (-5, -38), (-3, -72), (19, -55)]:
        c.rect(x + dx, foot + dy, 4, 4, 'K'); c.rect(x + dx, foot + dy, 3, 3, 'R'); c.put(x + dx + 2, foot + dy, 'r')
        c.put(x + dx + 1, foot + dy - 1, 'N')


def crate(c, x, y, size=20):
    c.box(x, y, size, size, 'B')
    c.rect(x + 1, y + 1, size - 2, 1, 'b')
    for i in range(3):
        yy = y + 3 + i * 5
        c.rect(x + 3, yy, size - 6, 4, 'b'); c.rect(x + 3, yy + 4, size - 6, 1, 'n')
    for i in range(size - 6):
        c.rect(x + 3 + i, y + size - 5 - int(i * .92), 1, 3, 'B'); c.put(x + 3 + i, y + size - 2 - int(i * .92), 'n')
    c.rect(x + 1, y + 1, 3, size - 2, 'B'); c.rect(x + size - 4, y + 1, 3, size - 2, 'B')
    c.rect(x + 1, y + 1, 1, size - 2, 'b'); c.rect(x + 3, y + 3, 1, size - 6, 'n'); c.rect(x + size - 2, y + 2, 1, size - 3, 'n')
    for px in (x + 2, x + size - 3):
        for py in (y + 2, y + size - 3):
            c.put(px, py, 'Y')


def draw_scene():
    c, base = Canvas(SCENE_W, SCENE_H), SCENE_H - GROUND + 1
    layers = []

    # 해와 구름
    sx, sy = 158, 22
    for dy in range(-10, 11):
        for dx in range(-10, 11):
            d = math.hypot(dx, dy)
            if d <= 10.3:
                c.put(sx + dx, sy + dy, '#ffc94a' if d > 8.4 else '#ffe58a' if dx + dy < -4 and d < 7 else '#ffd866')
    for a in range(8):
        r0 = 13
        for r in (r0, r0 + 1, r0 + 2):
            c.rect(round(sx + math.cos(a * math.pi / 4) * r), round(sy + math.sin(a * math.pi / 4) * r), 1, 1, '#ffd866')
    cloud(c, 84, 26, [(0, -3, 5), (8, -7, 8), (18, -4, 6), (26, -2, 4), (-7, -1, 3)])
    cloud(c, 162, 40, [(0, -2, 4), (7, -5, 6), (15, -2, 4)])

    tree(c, 28, base)

    # 책상
    dx = 56
    c.box(dx, base - 25, 58, 4, 'b'); c.rect(dx + 1, base - 22, 56, 1, 'B')
    for lx in (dx + 3, dx + 51):
        c.box(lx, base - 22, 4, 23, 'B')
    c.box(dx + 32, base - 22, 20, 14, 'B'); c.rect(dx + 33, base - 21, 18, 1, 'b')
    c.rect(dx + 33, base - 15, 18, 1, 'K'); c.rect(dx + 40, base - 18, 4, 1, 'Y'); c.rect(dx + 40, base - 12, 4, 1, 'Y')
    # 모니터
    mx, my = dx + 7, base - 60
    c.box(mx, my, 38, 29, 'w'); c.rect(mx + 1, my + 1, 36, 1, 'W'); c.rect(mx + 36, my + 2, 1, 26, 's'); c.rect(mx + 1, my + 27, 36, 1, 's')
    c.box(mx + 3, my + 3, 32, 21, '#1b2440')
    c.rect(mx + 4, my + 4, 30, 3, '#33406b')
    for i, color in enumerate('RYM'):
        c.put(mx + 6 + i * 2, my + 5, color)
    code = [(0, [('V', 5), ('W', 7), ('Y', 3)]), (2, [('S', 4), ('M', 8)]), (4, [('P', 6), ('W', 4), ('O', 4)]),
            (4, [('M', 5), ('S', 6)]), (2, [('W', 3)]), (0, [('V', 4), ('Y', 6)])]
    for row, (indent, words) in enumerate(code):
        x = mx + 6 + indent
        for color, width in words:
            c.rect(x, my + 9 + row * 2, width, 1, color); x += width + 1
    c.put(mx + 33, my + 26, 'G'); c.rect(mx + 6, my + 25, 5, 1, 's')
    c.box(mx + 14, my + 28, 10, 5, 's'); c.box(mx + 9, my + 32, 20, 3, 'w')
    # 키보드, 머그잔
    c.box(dx + 34, base - 28, 14, 3, 'w'); c.rect(dx + 36, base - 27, 10, 1, 's')
    c.box(dx + 49, base - 32, 6, 7, 'R'); c.rect(dx + 50, base - 31, 1, 5, 'r'); c.box(dx + 54, base - 31, 3, 4, 'R'); c.put(dx + 55, base - 30, None); c.put(dx + 55, base - 29, None)

    # 서버
    rx, ry = 119, base - 55
    c.box(rx, ry, 24, 56, 'k'); c.rect(rx + 1, ry + 1, 22, 1, '#6a7aa8'); c.rect(rx + 1, ry + 1, 1, 54, '#55648f')
    for i in range(6):
        y = ry + 4 + i * 8
        c.box(rx + 3, y, 18, 7, '#dfe9f2' if i in (1, 4) else '#8ea0c4')
        c.rect(rx + 4, y + 1, 16, 1, '#ffffff' if i in (1, 4) else '#b2c1de')
        for j in range(3):
            c.rect(rx + 12 + j * 3, y + 3, 1, 3, 'K')
        c.put(rx + 5, y + 4, 'M'); c.put(rx + 7, y + 4, 'Y' if i % 2 else 'M')
    c.rect(rx + 2, base + 1 - 1, 4, 1, 'K'); c.rect(rx + 18, base, 4, 1, 'K')

    # 상자. 위에 앉은 시바견은 뛰어다니므로 draw_hero_dog 가 따로 그린다
    crate(c, 146, base - 19); crate(c, 167, base - 19); crate(c, 156, base - 38)

    # 풀꽃과 버섯
    for fx, color in [(3, 'R'), (50, 'Y'), (113, 'P'), (144, 'W')]:
        c.rect(fx, base - 5, 1, 6, 'G'); c.put(fx + 1, base - 2, 'g')
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            c.put(fx + ox, base - 6 + oy, color)
        c.put(fx, base - 6, 'A' if color == 'Y' else 'Y')
    c.sprite(40, base - 5, '..KKK..\n.KRWRK.\nKRRRWRK\nKKKKKKK\n..KCK..\n..KKK..')
    c.rect(46, base, 60, 1, None)

    # 움직이는 부분
    def layer(name, draw):
        extra = Canvas(SCENE_W, SCENE_H)
        draw(extra)
        layers.append(extra.paths(f' class="{name}"'))
    layer('blink', lambda e: e.rect(mx + 10 + 8, my + 19, 2, 1, 'W'))
    layer('led', lambda e: [e.put(rx + 5, ry + 8 + i * 8, '#2b7a58') for i in (0, 2, 5)])
    layer('led b', lambda e: [e.put(rx + 7, ry + 8 + i * 8, '#8a6a2a' if i % 2 else '#2b7a58') for i in (1, 3, 4)])
    layer('tail-a', lambda e: [e.put(dx + 51 + ox, base - 34 - oy, 'W') for ox, oy in ((0, 0), (1, 1), (0, 2), (1, 3))])
    layer('tail-b', lambda e: [e.put(dx + 51 + ox, base - 34 - oy, 'W') for ox, oy in ((1, 0), (0, 1), (1, 2), (0, 3))])
    style = ('.blink{animation:f 1.2s steps(1) infinite}.led{animation:f 1.7s steps(1) infinite}.led.b{animation-duration:2.3s}'
             '.tail-a{animation:f 1.8s steps(1) infinite}.tail-b{opacity:0;animation:f 1.8s steps(1) -.9s infinite}'
             '@keyframes f{0%,49%{opacity:1}50%,to{opacity:0}}'
             '@media(prefers-reduced-motion:reduce){*{animation:none!important}}')
    (ASSETS / 'hero-scene.svg').write_text(svg(SCENE_W, SCENE_H, c.paths() + '\n' + '\n'.join(layers), style), encoding='utf-8')


# ---------------------------------------------------------------- 로고와 아이콘

def face_canvas(size, x, y):
    c = Canvas(size, size)
    dog_face(c, x, y)
    return c


def symbol(name, canvas):
    body = canvas.paths().replace('\n', '')
    return f'<symbol id="{name}" viewBox="0 0 {canvas.width} {canvas.height}"><g shape-rendering="crispEdges">{body}</g></symbol>'


def draw_icons():
    sheet = (ASSETS / 'icons.svg').read_text(encoding='utf-8')
    head = sheet[:sheet.index('<!-- 아래는')]
    made = [symbol('mark', face_canvas(20, 0, 1))]
    cells, width = word_cells('THISISNEW', 1)
    path = ''.join(f'M{x} {y}h1v1h-1z' for x, y in sorted(cells))
    made.append(f'<symbol id="wordmark" viewBox="0 0 {width} 7"><path shape-rendering="crispEdges" d="{path}"/></symbol>')
    for name, art in ICONS.items():
        rows = art.strip('\n').split('\n')
        size = len(rows)  # 대부분 16칸이고, 얼굴이나 조립 틀처럼 세밀한 그림은 24칸이다
        assert size in (16, 24) and all(len(r) == size for r in rows), (name, [len(r) for r in rows])
        c = Canvas(size, size); c.sprite(0, 0, art); made.append(symbol(name, c))
    (ASSETS / 'icons.svg').write_text(head + '<!-- 아래는 tools/draw_pixel_art.py 가 그린 픽셀 아이콘 -->\n' + '\n'.join(made) + '\n</svg>\n', encoding='utf-8')

    icon = Canvas(24, 24)
    icon.rect(0, 0, 24, 24, '#a8def5'); icon.rect(0, 20, 24, 4, '#4fae62'); icon.rect(0, 20, 24, 1, '#8edb7c')
    for x, y in ((0, 0), (23, 0), (0, 23), (23, 23)):
        icon.put(x, y, None)
    dog_face(icon, 2, 5)
    (ASSETS / 'favicon.svg').write_text(svg(24, 24, icon.paths()), encoding='utf-8')
    return icon


def raster(icon):
    from PIL import Image
    def image(canvas, bg=(0, 0, 0, 0)):
        im = Image.new('RGBA', (canvas.width, canvas.height), bg)
        for xy, color in canvas.pixels.items():
            im.putpixel(xy, tuple(int(color[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
        return im
    small = image(icon)
    small.resize((48, 48), Image.NEAREST).save(ASSETS / 'favicon.ico', sizes=[(48, 48), (32, 32), (16, 16)])
    apple = Image.new('RGBA', (30, 30), '#a8def5')
    apple.paste('#4fae62', (0, 24, 30, 30)); apple.paste('#8edb7c', (0, 24, 30, 25))
    face = image(face_canvas(20, 0, 0)); apple.alpha_composite(face, (5, 9))
    apple.resize((180, 180), Image.NEAREST).convert('RGB').save(ASSETS / 'apple-touch-icon.png', optimize=True)


if __name__ == '__main__':
    draw_land()
    draw_scene()
    draw_wordmark()
    draw_dog()
    draw_hero_dog()
    raster(draw_icons())
