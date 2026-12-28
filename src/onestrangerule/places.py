"""The places of the town. Every place has open floor around (0, 0, 0), and the camera stays on the +z side."""

import math
import random

from .blocks import I4, Bag, mv, rgb, rx, ry, rz
from .people import GLOW, GOLD, INK, RED, SHIRT, STEEL, WHITE, WOOD, thing

OUT = ("street", "square", "park", "forest")

IN = ("classroom", "home", "bedroom", "shop", "town hall", "basement")

PLACES = OUT + IN

GRASS = rgb("6fbf4b")

ROAD = rgb("5b606c")

WALK = rgb("cfc9be")

LEAF = [rgb(x) for x in ("4fa83d", "62b946", "3f9440", "7cc64f")]

WALLS = [rgb(x) for x in ("f2d6a2", "e9a58f", "a9cfe0", "f4efe2", "c7dba6", "d9b8dc", "f0c27a")]

ROOF = [rgb(x) for x in ("b8483c", "5b6b8c", "7c4f3a", "3f7d6e")]


def lamp(b, x, z, night, lamps):
    b.cyl(I4, x, 3.4, z, 0.12, 3.4, 0.12, INK)
    b.box(I4, x, 6.9, z, 0.42, 0.4, 0.42, GLOW, em=1.0 if night else 0.15, r=0.1)
    b.box(I4, x, 7.4, z, 0.55, 0.1, 0.55, INK)
    if night:
        lamps.append(((x, 6.4, z + 0.6), (2.6, 1.85, 0.95)))


def tree(b, r, x, z, k=1.0, dark=False):
    h = r.uniform(1.6, 2.4) * k
    b.box(I4, x, h, z, 0.42 * k, h, 0.42 * k, rgb("7a4f2f"))
    c = r.choice(LEAF)
    c = tuple((v * 0.62 for v in c)) if dark else c
    if r.random() < 0.4 or dark:
        for i in range(4 if dark else 3):
            b.box(I4, x, h * 2 + i * 1.45 * k, z, (2.1 - 0.55 * i) * k, 0.8 * k, (2.1 - 0.55 * i) * k, c, r=0.2 * k)
    else:
        b.box(I4, x, h * 2 + 1.0 * k, z, 1.9 * k, 1.45 * k, 1.9 * k, c, r=0.5 * k)
        b.box(I4, x + 0.8 * k, h * 2 + 2.5 * k, z - 0.2, 1.15 * k, 0.9 * k, 1.15 * k, c, r=0.4 * k)
        b.box(I4, x - 1.3 * k, h * 2 + 0.4 * k, z + 0.8 * k, 1.0 * k, 0.8 * k, 1.0 * k, c, r=0.35 * k)


def house(b, r, x, z, night, w=None, shop=False):
    w = w or r.uniform(3.6, 4.6)
    h = r.uniform(3.6, 6.4)
    d = 3.6
    c = r.choice(WALLS)
    ro = r.choice(ROOF)
    b.box(I4, x, h, z, w, h, d, c, em=-2 if r.random() < 0.35 else 0, r=0.08)
    if r.random() < 0.75:
        b.wedge(I4, x, 2 * h + 1.35, z, w + 0.55, 1.4, d + 0.7, ro)
    else:
        b.box(I4, x, 2 * h + 0.25, z, w + 0.3, 0.35, d + 0.3, ro)
    f = z + d
    dx = r.choice((-1, 1)) * w * 0.42
    b.box(I4, x + dx, 1.75, f, 0.98, 1.8, 0.1, WHITE)
    b.box(I4, x + dx, 1.65, f + 0.06, 0.8, 1.65, 0.1, r.choice(SHIRT))
    b.ball(I4, x + dx + 0.5, 1.6, f + 0.22, 0.1, GOLD)
    b.box(I4, x + dx, 0.12, f + 0.7, 1.2, 0.14, 0.7, STEEL)
    for y in [2.4] + ([6.6] if h > 4.6 else []):
        for q in (-dx,) if y < 3 else (-w * 0.48, w * 0.48):
            on = night and r.random() < 0.7
            b.box(I4, x + q, y, f, 1.1, 1.15, 0.1, WHITE)
            b.box(I4, x + q, y, f + 0.05, 0.92, 0.97, 0.09, GLOW if on else rgb("8ec7e6"), em=0.95 if on else 0.06)
            b.box(I4, x + q, y, f + 0.12, 0.05, 0.97, 0.04, WHITE)
            b.box(I4, x + q, y, f + 0.12, 0.92, 0.05, 0.04, WHITE)
            b.box(I4, x + q, y - 1.3, f + 0.3, 1.1, 0.18, 0.28, WOOD)
            for i in range(5):
                b.ball(I4, x + q - 0.8 + i * 0.4, y - 1.02, f + 0.35, 0.17, r.choice((RED, GOLD, rgb("ff7fb0"))))
    if r.random() < 0.5:
        b.box(I4, x + w * 0.5, 2 * h + 2.2, z - 0.8, 0.45, 1.2, 0.45, rgb("9c5a48"), em=-2)
    if shop:
        for i in range(7):
            b.box(
                I4,
                x - w + (i + 0.5) * w / 3.5,
                4.4,
                f + 0.75,
                w / 7.2,
                0.1,
                0.85,
                RED if i % 2 else WHITE,
                rot=rx(0.32),
            )


def hills(b, r):
    for i in range(9):
        b.box(
            I4,
            -95 + i * 24 + r.uniform(-5, 5),
            r.uniform(0, 4),
            -92 - r.uniform(0, 18),
            r.uniform(12, 20),
            r.uniform(8, 20),
            10,
            rgb("5aa24a") if i % 2 else rgb("4b8f56"),
            r=6,
        )


def clouds(b, r):
    for x, y in ((-62, 58), (-14, 72), (34, 55), (66, 76)):
        for j in range(3):
            b.box(
                I4,
                x + j * r.uniform(3, 4.5),
                y + r.uniform(-1, 1),
                -105,
                r.uniform(3.5, 6),
                r.uniform(1.6, 2.8),
                3,
                (1, 1, 1),
                r=1.5,
                em=0.55,
            )


def town(b, r, night, lamps, square=False):
    b.box(I4, 0, -1, 0, 170, 1, 170, GRASS, em=-1, r=0)
    xs = [-43, -32.5, -22, -11, 0, 11, 22, 32.5, 43]
    for i, x in enumerate(xs):
        if square and abs(x) < 12:
            continue
        house(b, r, x + r.uniform(-0.6, 0.6), -15.5, night, shop=i % 3 == 1)
    for x in (-37, -26, -15, -4, 8, 19, 30, 41):
        house(b, r, x, -31, night)
    for s in (-1, 1):
        for z in (-4, 8):
            house(b, r, s * 48, z, night)
    hills(b, r)
    if not night:
        clouds(b, r)


def build(name, when, seed, sign=False):
    """Returns the shapes and the lamps of one place."""
    b = Bag()
    r = random.Random(f"{name}{seed}")
    night = when == "night"
    L = []
    if name in ("street", "square"):
        town(b, r, night, L, name == "square")
        if name == "street":
            b.box(I4, 0, -0.93, -3.5, 90, 1.0, 7.4, WALK, em=-4, r=0)
            b.box(I4, 0, -0.97, 12.5, 90, 1, 8.4, ROAD, r=0)
            for i in range(21):
                b.box(I4, -60 + i * 6, 0.035, 12.5, 1.5, 0.02, 0.18, WHITE)
            b.box(I4, 0, -0.9, 24, 90, 1.0, 3.2, WALK, em=-4, r=0)
            b.box(I4, 0, 0.05, 3.95, 90, 0.13, 0.18, STEEL)
            for x in (-22, -10.5, 10.5, 22):
                lamp(b, x, -7.4, night, L)
            for x in (-27, -16.5, -5.8, 5.8, 16.5, 27):
                tree(b, r, x, -7.8, 0.85)
            for x in (-13, 13):
                b.box(I4, x, 0.95, -6.5, 1.5, 0.1, 0.55, WOOD)
                b.box(I4, x, 1.6, -7.0, 1.5, 0.42, 0.08, WOOD)
                for s in (-1, 1):
                    b.box(I4, x + s * 1.2, 0.45, -6.5, 0.1, 0.5, 0.45, INK)
            b.box(I4, -8.4, 1.2, -7.4, 0.45, 0.8, 0.4, rgb("2f6fd0"), r=0.2)
            b.box(I4, -8.4, 0.3, -7.4, 0.1, 0.4, 0.1, INK)
            b.cyl(I4, 8.2, 0.6, -7.2, 0.3, 0.6, 0.3, RED)
            b.ball(I4, 8.2, 1.3, -7.2, 0.3, RED)
        else:
            b.box(I4, 0, -0.93, 0, 24, 1.0, 14, rgb("d8c6a8"), em=-4, r=0)
            b.box(I4, 0, -0.96, 0, 90, 1, 4, WALK, em=-4, r=0)
            z = -19
            b.box(I4, 0, 5.5, z, 10.5, 5.5, 5, rgb("efe3c8"))
            b.box(I4, 0, 0.4, z + 6.2, 8, 0.4, 1.8, STEEL)
            for x in (-6.4, -3.2, 3.2, 6.4):
                b.cyl(I4, x, 4.6, z + 6.4, 0.55, 4.2, 0.55, WHITE)
            b.box(I4, 0, 9.1, z + 6, 8.2, 0.45, 1.6, WHITE)
            b.wedge(I4, 0, 10.9, z + 6, 8.4, 1.4, 1.7, ROOF[1])
            b.box(I4, 0, 2.8, z + 5.02, 1.6, 2.5, 0.1, rgb("6d3f22"))
            b.box(I4, 0, 14, z, 2.6, 4.2, 2.6, rgb("efe3c8"))
            b.wedge(I4, 0, 19.6, z, 3.2, 1.7, 3.2, ROOF[0])
            b.cyl(I4, 0, 15.4, z + 2.65, 1.6, 0.08, 1.6, WHITE, rot=rx(math.pi / 2), em=0.45)
            b.box(I4, 0, 16.0, z + 2.8, 0.1, 0.65, 0.04, INK)
            b.box(I4, 0.4, 15.4, z + 2.8, 0.5, 0.09, 0.04, INK)
            for x in (-8.6, -4.8, 4.8, 8.6):
                b.box(I4, x, 6.2, z + 5.02, 0.9, 1.3, 0.1, GLOW if night else rgb("8ec7e6"), em=0.9 if night else 0.05)
            b.cyl(I4, 0, 0.5, -8.6, 3.2, 0.5, 3.2, STEEL)
            b.cyl(I4, 0, 0.95, -8.6, 2.8, 0.08, 2.8, rgb("58b9ea"), em=0.12)
            b.cyl(I4, 0, 1.7, -8.6, 0.4, 1.4, 0.4, STEEL)
            b.cyl(I4, 0, 3.0, -8.6, 1.3, 0.18, 1.3, STEEL)
            b.cyl(I4, 0, 3.2, -8.6, 1.1, 0.05, 1.1, rgb("8fd8ff"), em=0.2)
            for x, z_ in ((-9, -7.6), (9, -7.6), (-18, -6), (18, -6)):
                lamp(b, x, z_, night, L)
            for x, z_ in ((-15, -9), (15, -9), (-20, -2), (20, -2)):
                tree(b, r, x, z_)
            for x, c in ((-12.5, RED), (12.5, rgb("2f7de1"))):
                b.box(I4, x, 1.1, -6.5, 2.2, 1.1, 1.0, WOOD)
                for s in (-1, 1):
                    b.box(I4, x + s * 2, 3, -6.5, 0.1, 3, 0.1, WOOD)
                for i in range(5):
                    b.box(I4, x - 2 + (i + 0.5) * 0.8, 5.7, -6.2, 0.4, 0.12, 1.6, c if i % 2 else WHITE, rot=rx(0.3))
                for i in range(7):
                    b.ball(I4, x - 1.6 + i * 0.55, 2.4, -6.2, 0.26, r.choice((RED, GOLD, rgb("62b946"))))
    elif name == "park":
        b.box(I4, 0, -1, 0, 170, 1, 170, GRASS, em=-1, r=0)
        b.box(I4, 0, -0.95, 0, 90, 1, 3.4, rgb("e0c99a"), r=0)
        b.cyl(I4, -13, 0.02, -13, 7.5, 0.05, 5, rgb("57b4e6"), em=0.08)
        b.cyl(I4, -13, 0, -13, 8.1, 0.05, 5.6, rgb("e0c99a"))
        for i in range(34):
            x, z = (r.uniform(-48, 48), r.uniform(-44, -7))
            if not (-22 < x < -4 and z > -20):
                tree(b, r, x, z, r.uniform(0.9, 1.35))
        for x in (-9, 8):
            b.box(I4, x, 0.95, -4.8, 1.7, 0.1, 0.55, WOOD)
            b.box(I4, x, 1.6, -5.3, 1.7, 0.42, 0.08, WOOD)
            for s in (-1, 1):
                b.box(I4, x + s * 1.4, 0.45, -4.8, 0.1, 0.5, 0.45, INK)
        for s in (-1, 1):
            for q in (0.3, -0.3):
                b.box(I4, 14 + s * 2.2, 2.6, -9, 0.13, 2.7, 0.13, RED, rot=rx(q))
        b.cyl(I4, 14, 5.1, -9, 0.1, 2.4, 0.1, RED, rot=rz(math.pi / 2))
        for x in (-1.4, -0.4, 0.4, 1.4):
            b.box(I4, 14 + x, 3.1, -9, 0.03, 2.0, 0.03, INK)
        for x in (-0.9, 0.9):
            b.box(I4, 14 + x, 1.1, -9, 0.6, 0.07, 0.3, WOOD)
        for x in (-18, -5.2, 5.4, 18):
            lamp(b, x, -7.2, night, L)
        for _ in range(60):
            b.ball(
                I4,
                r.uniform(-26, 26),
                0.16,
                r.choice((r.uniform(-9, -5), r.uniform(4.5, 9))),
                0.17,
                r.choice((RED, GOLD, WHITE, rgb("ff7fb0"))),
            )
        hills(b, r)
        if not night:
            clouds(b, r)
    elif name == "forest":
        b.box(I4, 0, -1, 0, 170, 1, 170, rgb("4c8a42"), em=-1, r=0)
        b.box(I4, 0, -0.96, 0, 5, 1, 60, rgb("8f7350"), r=0)
        for i in range(120):
            x, z = (r.uniform(-55, 55), r.uniform(-60, -4))
            if abs(x) > 5.5 + max(0, -z) * 0.02 or z < -34:
                tree(b, r, x, z, r.uniform(1.1, 2.0), True)
        for s in (-1, 1):
            for z in (-3, -1):
                tree(b, r, s * r.uniform(10.5, 16), z, 1.2, True)
        for _ in range(16):
            b.box(
                I4,
                r.choice((-1, 1)) * r.uniform(4.6, 14),
                0.2,
                r.uniform(-14, 3),
                *3 * (r.uniform(0.25, 0.7),),
                STEEL,
                r=0.2,
            )
        for x, z in ((-3.8, -6), (4.2, -9)):
            b.cyl(I4, x, 0.4, z, 0.18, 0.4, 0.18, WHITE)
            b.box(I4, x, 0.95, z, 0.55, 0.28, 0.55, RED, r=0.27)
        if night:
            L.append(((0, 9, -6), (1.1, 1.5, 2.4)))
    else:
        room(b, r, name, night, L)
    if sign and name in OUT:
        x, z = (-5.4, -3.2) if name != "forest" else (-4.6, -2.4)
        for s in (-1, 1):
            b.box(I4, x + s * 2.0, 2.6, z, 0.16, 2.6, 0.16, WOOD)
        b.box(I4, x, 4.4, z, 2.7, 1.45, 0.16, rgb("2b5d46"), r=0.08)
        b.box(I4, x, 4.4, z - 0.02, 2.85, 1.6, 0.14, WHITE, r=0.08)
        b.face(mv(x, 4.4, z + 0.18), 0, 0, 0, 2.5, 1.25, (-1, 0, 1, 1))
    return (b, L)


def room(b, r, name, night, L):
    wall, floor, kind = {
        "classroom": ("f3e3b5", "c79a63", -3),
        "home": ("e7b98f", "a87347", -3),
        "bedroom": ("9db8dd", "b98a5c", -3),
        "shop": ("d8ead2", "e6e2d6", -4),
        "town hall": ("b98d72", "d9d2c4", -4),
        "basement": ("6d6a78", "5d5a66", -2),
    }[name]
    wall, floor = (rgb(wall), rgb(floor))
    X, Z = (13, -11)
    b.box(I4, 0, -1, 6, X + 1, 1, 20, floor, em=kind, r=0)
    b.box(I4, 0, 8, Z - 0.5, X + 1, 9, 0.5, wall, em=-2 if name == "basement" else 0, r=0)
    for s in (-1, 1):
        b.box(I4, s * (X + 0.5), 8, 4, 0.5, 9, 18, wall, em=-2 if name == "basement" else 0, r=0)
    b.box(I4, 0, 0.35, Z + 0.06, X, 0.35, 0.08, WHITE if name != "basement" else INK)

    def window(x, y=5.6, w=1.9, h=2.0):
        b.box(I4, x, y, Z + 0.06, w + 0.22, h + 0.22, 0.1, WHITE)
        b.box(I4, x, y, Z + 0.12, w, h, 0.08, rgb("1a2450") if night else rgb("bfe6ff"), em=0.55 if not night else 0.3)
        b.box(I4, x, y, Z + 0.22, 0.07, h, 0.04, WHITE)
        b.box(I4, x, y, Z + 0.22, w, 0.07, 0.04, WHITE)

    def picture(x, y, c):
        b.box(I4, x, y, Z + 0.08, 1.1, 0.85, 0.08, WOOD)
        b.box(I4, x, y, Z + 0.14, 0.92, 0.67, 0.06, c)
        b.box(I4, x - 0.2, y - 0.3, Z + 0.2, 0.4, 0.3, 0.02, LEAF[0])

    L.append(((0, 10.5, 3), (1.5, 1.35, 1.1) if name != "basement" else (1.9, 1.35, 0.7)))
    if name == "classroom":
        b.box(I4, 0, 5.7, Z + 0.1, 6.2, 2.3, 0.12, WOOD)
        b.box(I4, 0, 5.7, Z + 0.16, 5.95, 2.05, 0.12, rgb("2d6a4f"))
        for i in range(4):
            b.box(I4, -3.4 + r.uniform(-0.4, 0.4) + i * 0.2, 6.8 - i * 0.75, Z + 0.3, 2.0 - 0.3 * i, 0.06, 0.01, WHITE)
        b.box(I4, 3.2, 5.8, Z + 0.3, 1.0, 0.06, 0.01, WHITE, rot=rz(0.8))
        b.box(I4, 3.2, 5.8, Z + 0.3, 1.0, 0.06, 0.01, WHITE, rot=rz(-0.8))
        window(-10)
        window(10)
        for x in (-9.2, -5.2, 5.2, 9.2):
            for z in (-6, -1.6, 2.8):
                b.box(I4, x, 1.75, z + 1.0, 1.25, 0.1, 0.72, rgb("d9a868"))
                for s in (-1, 1):
                    b.box(I4, x + s * 1.05, 0.85, z + 1.0, 0.07, 0.85, 0.5, STEEL)
                b.box(I4, x, 0.85, z - 0.35, 0.62, 0.08, 0.55, rgb("3f78c9"))
                b.box(I4, x, 1.75, z - 0.92, 0.62, 0.75, 0.07, rgb("3f78c9"))
                for s in (-1, 1):
                    b.box(I4, x + s * 0.5, 0.4, z - 0.35, 0.05, 0.42, 0.4, STEEL)
    elif name == "home":
        window(-7.5)
        for s in (-1, 1):
            b.box(I4, -7.5 + s * 2.6, 5.6, Z + 0.4, 0.5, 2.6, 0.14, RED, r=0.1)
        picture(1.2, 7.2, rgb("f2b632"))
        picture(4.0, 6.6, rgb("8ec7e6"))
        b.box(I4, 3, 0.9, -8.6, 3.4, 0.9, 1.3, rgb("3f8f8a"), r=0.25)
        b.box(I4, 3, 2.2, -9.6, 3.4, 1.3, 0.45, rgb("3f8f8a"), r=0.25)
        for s in (-1, 1):
            b.box(I4, 3 + s * 3.4, 1.5, -8.6, 0.45, 1.0, 1.3, rgb("37807b"), r=0.2)
        for s in (-1, 1):
            b.box(I4, 3 + s * 1.8, 2.0, -8.8, 0.6, 0.55, 0.25, GOLD, r=0.2, rot=rz(0.2 * s))
        b.box(I4, 0, 0.06, -1.5, 6.5, 0.05, 4.5, rgb("b8564b"))
        b.box(I4, 0, 0.09, -1.5, 5.6, 0.05, 3.7, rgb("e9c9a0"))
        thing(b, mv(-10.5, 0, -3) @ ry(1.2), "television", 0)
        b.box(I4, 10.2, 2.6, -8.8, 1.3, 2.6, 1.0, WOOD)
        for i in range(6):
            for y in (1.3, 2.9, 4.4):
                b.box(I4, 9.3 + i * 0.36, y, -8.0, 0.15, 0.55, 0.3, r.choice(SHIRT))
        b.cyl(I4, -3.2, 2.6, -9.4, 0.08, 2.6, 0.08, INK)
        b.cyl(I4, -3.2, 5.4, -9.4, 0.8, 0.6, 0.8, GLOW, em=0.7)
        L.append(((-3.2, 5, -8), (1.4, 1.0, 0.55)))
        b.box(I4, 11, 1.0, 1, 0.6, 0.9, 0.6, rgb("b8683c"))
        for i in range(6):
            b.box(
                I4,
                11 + 0.6 * math.cos(i),
                2.8,
                1 + 0.6 * math.sin(i),
                0.16,
                1.1,
                0.3,
                LEAF[i % 4],
                rot=rz(-0.4 * math.cos(i)),
            )
    elif name == "bedroom":
        window(4.4)
        for s in (-1, 1):
            b.box(I4, 4.4 + s * 2.6, 5.6, Z + 0.4, 0.5, 2.6, 0.14, rgb("3c4f8c"), r=0.1)
        thing(b, mv(-5.4, 0, -6.8), "bed", 0)
        b.box(I4, -2.8, 0.9, -9.2, 0.8, 0.9, 0.7, WOOD)
        b.cyl(I4, -2.8, 2.4, -9.2, 0.5, 0.45, 0.5, GLOW, em=0.8)
        L.append(((-2.8, 3, -7.6), (1.5, 1.05, 0.6)))
        picture(-8.6, 6.4, rgb("8d55d6"))
        picture(-0.6, 6.8, rgb("e56aa6"))
        b.box(I4, 9.8, 3.2, -8.8, 1.9, 3.2, 1.2, WHITE)
        b.box(I4, 9.8, 3.2, -7.58, 0.04, 2.9, 0.03, INK)
        b.box(I4, 0, 0.06, 0, 4.6, 0.05, 3.4, rgb("5a7fc0"))
        b.box(I4, 10.8, 1.9, -1.5, 1.0, 0.1, 1.8, WOOD)
        for z in (-3.2, 0.2):
            b.box(I4, 10.8, 0.95, z, 0.9, 0.95, 0.1, WOOD)
        for i in range(3):
            b.ball(I4, -10.8 + i * 0.2, 0.5, -1 + i * 1.1, 0.45, r.choice(SHIRT))
    elif name == "shop":
        for x in (-8.6, 0, 8.6):
            b.box(I4, x, 3.4, -9.9, 3.5, 3.4, 0.2, WOOD)
            for y in (0.5, 2.2, 3.9, 5.6):
                b.box(I4, x, y, -9.2, 3.5, 0.1, 0.8, WHITE)
                for i in range(12):
                    if r.random() < 0.75:
                        b.box(
                            I4, x - 3.1 + i * 0.56, y + 0.55, -9.0, 0.21, r.uniform(0.28, 0.48), 0.24, r.choice(SHIRT)
                        )
                    else:
                        b.cyl(I4, x - 3.1 + i * 0.56, y + 0.5, -9.0, 0.22, 0.4, 0.22, r.choice(SHIRT))
        b.box(I4, 8.6, 1.4, -1.8, 1.1, 1.4, 2.8, rgb("3f8f8a"))
        b.box(I4, 8.6, 2.85, -1.8, 1.25, 0.1, 3.0, WHITE)
        b.box(I4, 8.6, 3.4, -1.2, 0.6, 0.45, 0.6, INK)
        for i in range(3):
            b.box(
                I4, -9.6, 1.0 + i * 0.5, -2, 1.3 - 0.2 * i, 0.45, 1.6 - 0.3 * i, r.choice((RED, GOLD, LEAF[0])), r=0.2
            )
        b.box(I4, 0, 8.6, Z + 0.3, 5.5, 0.75, 0.15, RED, r=0.1)
        for i in range(7):
            b.box(I4, -3.6 + i * 1.2, 8.6, Z + 0.5, 0.38, 0.38, 0.05, WHITE)
    elif name == "town hall":
        for x in (-10, -5.6, 5.6, 10):
            b.cyl(I4, x, 7, -8.4, 0.75, 7, 0.75, WHITE)
        b.box(I4, 0, 0.35, -7.4, 5, 0.35, 2.8, STEEL)
        thing(b, mv(0, 0.7, -7.6), "throne", 0)
        b.box(I4, 0, 0.05, 2, 2.2, 0.05, 9, RED)
        for s in (-1, 1):
            b.box(I4, s * 3.4, 8.5, Z + 0.2, 1.2, 3.6, 0.08, RED)
        for s in (-1, 1):
            b.cyl(I4, s * 3.4, 9, Z + 0.32, 0.65, 0.05, 0.65, GOLD, rot=rx(math.pi / 2), em=0.2)
        window(-8, 7)
        window(8, 7)
    else:
        for x, y, z, q in (
            (-9, 0, -8, 0.2),
            (-6.4, 0, -8.6, -0.3),
            (-8, 1.85, -8.3, 0.5),
            (9.4, 0, -7.6, 0.1),
            (9.4, 0, -4.6, 0.7),
            (-10.6, 0, -3, 0.3),
        ):
            thing(b, mv(x, y, z) @ ry(q), "box")
        for i in range(6):
            b.box(I4, 7.4 + i * 0.9, 0.35 + i * 0.75, Z + 1.6, 0.45, 0.35 + i * 0.05, 1.4, WOOD)
        for x in (0,):
            b.cyl(I4, x, 12, Z + 1, 0.22, 14, 0.22, rgb("8a5a44"), rot=rz(math.pi / 2))
        b.cyl(I4, 0, 11.6, 1, 0.03, 1.6, 0.03, INK)
        b.ball(I4, 0, 9.8, 1, 0.34, GLOW, em=1.0)
        b.box(I4, 0, 3.4, -10.2, 3.2, 0.1, 0.6, WOOD)
        for i in range(8):
            b.cyl(I4, -2.6 + i * 0.75, 3.95, -10.2, 0.24, 0.45, 0.24, r.choice(SHIRT))
