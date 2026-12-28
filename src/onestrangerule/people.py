"""The blocky people of the town: looks, movements, and the things they carry or stand next to.

How a person is drawn: folk() makes the looks, pose() returns joint angles for a moment in time, draw() adds the boxes.
In thing(), B, C and O add a box, a cylinder and a ball in the space of the thing, whose origin is a hand or the ground."""

import math
import random

from .blocks import TAU, cell, mv, rgb, rx, ry, rz, sc, sm

SKIN = [rgb(x) for x in ("ffd9b8", "f3bf94", "d99a6c", "a96b43", "7a4a2e")]

HAIR = [rgb(x) for x in ("2b1d17", "5a3620", "8f5a2b", "d9a441", "b8442a", "1b1b26")]

GREY = rgb("d5d5dc")

SHIRT = [
    rgb(x) for x in ("e4483f", "2f7de1", "31a660", "f2b632", "8d55d6", "f07f2e", "22a9b5", "e56aa6", "f2f2ee", "3c4663")
]

PANTS = [rgb(x) for x in ("2d3b5e", "4a4f5c", "6b4a34", "28303f", "55687f", "7d6a55")]

INK = rgb("23202c")

WHITE = rgb("f7f6f1")

GOLD = rgb("f6c435")

RED = rgb("dc3b36")

WOOD = rgb("9a6237")

STEEL = rgb("aab4c2")

GLOW = rgb("ffe08a")

KINDS = (
    "boy",
    "girl",
    "man",
    "woman",
    "old man",
    "old woman",
    "officer",
    "teacher",
    "mayor",
    "doctor",
    "shopkeeper",
    "stranger",
)

WEARS = (
    "nothing",
    "mask",
    "party hat",
    "crown",
    "sunglasses",
    "headphones",
    "paper bag",
    "blindfold",
    "umbrella",
    "balloon",
    "lantern",
    "phone",
    "book",
    "backpack",
    "flower",
    "bell",
    "clock",
    "sign",
    "pillow",
    "candle",
)

ACTIONS = (
    "stand",
    "walk",
    "run",
    "sneak",
    "talk",
    "whisper",
    "point",
    "wave",
    "cheer",
    "dance",
    "jump",
    "hold",
    "look_around",
    "freeze",
    "stare",
    "shiver",
    "hide",
    "sit",
    "sleep",
    "fall",
    "panic",
    "cry",
    "laugh",
    "think",
    "bow",
    "knock",
    "float",
)

MOODS = ("calm", "happy", "sad", "scared", "angry", "shocked", "sly")


def folk(kind, seed, shirt=None, skin=None, hair=None):
    r = random.Random(f"{kind}{seed}")
    kid = kind in ("boy", "girl")
    fem = kind in ("girl", "woman", "old woman") or (
        kind in ("teacher", "doctor", "shopkeeper", "mayor", "officer") and r.random() < 0.5
    )
    old = kind.startswith("old")
    L = dict(
        kind=kind,
        k=0.8 if kid else 0.97 if old else 1.06,
        skin=skin or r.choice(SKIN),
        hair=GREY if old else hair or r.choice(HAIR),
        shirt=shirt or r.choice(SHIRT),
        pants=r.choice(PANTS),
        shoes=r.choice((INK, WHITE, RED, WOOD)),
        cut=r.choice(("long", "tail", "bun", "bob") if fem else ("short", "messy", "flat", "side")),
        hat=None,
        extra=None,
        skirt=fem and r.random() < 0.4 and (not old),
        seed=r.random() * 9,
        stripe=r.random() < 0.3,
        wear="nothing",
    )
    if L["skin"] in SKIN[3:] and L["hair"] not in (HAIR[0], HAIR[1], HAIR[5], GREY):
        L["hair"] = r.choice((HAIR[0], HAIR[5]))
    if old:
        L["extra"] = "glasses"
        L["cut"] = "bun" if fem else "bald"
    if kind == "officer":
        L.update(shirt=rgb("2b4a8c"), pants=rgb("1e2c4f"), hat="police", extra="badge", stripe=False)
    if kind == "teacher":
        L.update(extra="glasses", shirt=rgb("7a5aa6"))
    if kind == "mayor":
        L.update(shirt=rgb("24242e"), pants=rgb("24242e"), hat="top", extra="sash", stripe=False, k=1.12)
    if kind == "doctor":
        L.update(shirt=WHITE, extra="cross", stripe=False)
    if kind == "shopkeeper":
        L.update(extra="apron")
    if kind == "stranger":
        L.update(shirt=rgb("26262f"), pants=rgb("1c1c24"), hat="hood", stripe=False, skin=rgb("c9c4c8"))
    return L


def pose(a, t, mood="calm", s=0.0, D=2.0):
    b = math.sin(t * 2.6 + s)
    p = dict(
        la=0.05 + 0.03 * b,
        ra=0.05 - 0.03 * b,
        lo=0.07,
        ro=0.07,
        ll=0.0,
        rl=0.0,
        lean=0.0,
        hy=0.1 * math.sin(t * 0.8 + s),
        hp=0.0,
        y=0.0,
        roll=0.0,
        pitch=0.0,
        x=0.0,
        squash=1 + 0.008 * b,
    )
    S, C = (math.sin, math.cos)
    on = sm(t, 0, 0.28)
    if a in ("walk", "run", "sneak"):
        f, am, ar = {"walk": (8.4, 0.62, 0.55), "run": (14.5, 1.05, 1.25), "sneak": (5.2, 0.42, 0.15)}[a]
        w = S(t * f + s)
        p.update(
            ll=am * w,
            rl=-am * w,
            la=-ar * w,
            ra=ar * w,
            y=abs(C(t * f + s)) * (0.1 if a != "run" else 0.26),
            lean={"walk": 0.04, "run": 0.24, "sneak": 0.3}[a],
            hy=0 if a != "sneak" else 0.5 * S(t * 2),
        )
        if a == "sneak":
            p.update(la=1.0 + 0.15 * w, ra=1.0 - 0.15 * w)
    elif a == "talk":
        p.update(
            ra=0.75 + 0.45 * S(t * 5.1 + s),
            ro=0.25 + 0.12 * S(t * 3.7),
            la=0.35 + 0.3 * S(t * 4.3 + 1 + s),
            hp=0.05 * S(t * 6),
            hy=0.12 * S(t * 1.9 + s),
        )
    elif a == "whisper":
        p.update(ra=2.0 * on, ro=-0.35 * on, lean=0.16 * on, hy=0.18)
    elif a == "point":
        p.update(ra=1.62 * on + 0.04 * S(t * 7), ro=0.05, la=0.1, lean=0.05)
    elif a == "wave":
        p.update(ra=2.75 * on, ro=0.35 * on + 0.32 * S(t * 9))
    elif a == "cheer":
        j = abs(S(t * 7 + s))
        p.update(
            la=2.9, ra=2.9, lo=0.3 + 0.15 * S(t * 14), ro=0.3 - 0.15 * S(t * 14), y=0.85 * j, ll=0.15 * j, rl=-0.15 * j
        )
    elif a == "jump":
        j = abs(S(t * 5.6 + s))
        p.update(la=1.5 * j, ra=1.5 * j, lo=0.6 * j + 0.1, ro=0.6 * j + 0.1, y=1.3 * j)
    elif a == "dance":
        w = S(t * 7 + s)
        p.update(
            la=1.5 + 1.1 * w,
            ra=1.5 - 1.1 * w,
            lo=0.35,
            ro=0.35,
            ll=0.32 * w,
            rl=-0.32 * w,
            y=0.24 * abs(w),
            roll=0.11 * w,
            hy=0.3 * w,
        )
    elif a == "hold":
        p.update(ra=1.35 * on, la=1.35 * on, lo=-0.12, ro=-0.12, hp=0.12 * on)
    elif a == "look_around":
        p.update(hy=0.85 * S(t * 2.4 + s), la=0.12, ra=0.12, x=0.02 * S(t * 3))
    elif a == "freeze":
        p.update(la=0.35 * on, ra=0.35 * on, lo=0.35 * on, ro=0.35 * on, lean=-0.1 * on, x=0.018 * S(t * 55), hy=0)
    elif a == "stare":
        p.update(hy=0, la=0, ra=0, lo=0.03, ro=0.03, squash=1)
    elif a == "shiver":
        p.update(la=1.15, ra=1.15, lo=-0.42, ro=-0.42, x=0.035 * S(t * 48), lean=0.12, hp=0.1)
    elif a == "hide":
        p.update(
            la=2.2 * on,
            ra=2.2 * on,
            lo=-0.35,
            ro=-0.35,
            y=-0.85 * on,
            lean=0.38 * on,
            ll=0.95 * on,
            rl=0.95 * on,
            x=0.02 * S(t * 40),
            hp=0.18,
        )
    elif a == "sit":
        p.update(ll=1.5, rl=1.5, y=-1.05, la=0.6, ra=0.6, hp=0.06 * b)
    elif a == "sleep":
        p.update(pitch=-1.5708, y=0.48, la=0.05, ra=0.05, squash=1 + 0.03 * S(t * 1.8), hy=0.12)
    elif a == "fall":
        k = min(1, t / 0.42)
        p.update(
            pitch=1.45 * k * k,
            la=2.5,
            ra=2.5,
            lo=0.5,
            ro=0.5,
            y=0.42 * k,
            ll=0.35 * S(t * 16) * max(0, 1 - t),
            rl=-0.35 * S(t * 16) * max(0, 1 - t),
        )
    elif a == "panic":
        w = S(t * 15 + s)
        p.update(
            la=2.8 + 0.3 * w,
            ra=2.8 - 0.3 * w,
            lo=0.35,
            ro=0.35,
            ll=0.75 * w,
            rl=-0.75 * w,
            y=0.18 * abs(w),
            x=0.8 * S(t * 4 + s),
            hy=0.6 * S(t * 6),
        )
    elif a == "cry":
        p.update(la=2.05, ra=2.05, lo=-0.4, ro=-0.4, hp=0.34, lean=0.14, y=0.03 * abs(S(t * 9)), x=0.015 * S(t * 18))
    elif a == "laugh":
        p.update(
            la=0.95,
            ra=0.95,
            lo=-0.25,
            ro=-0.25,
            hp=-0.26 + 0.12 * S(t * 13),
            lean=-0.1 + 0.06 * S(t * 13),
            y=0.05 * abs(S(t * 13)),
        )
    elif a == "think":
        p.update(ra=2.05 * on, ro=-0.34 * on, la=0.85 * on, lo=-0.4 * on, hy=0.22, hp=-0.08 + 0.05 * b)
    elif a == "bow":
        p.update(lean=0.75 * sm(S(t * 2.4 + s), -0.4, 0.7), la=0.2, ra=0.2)
    elif a == "knock":
        p.update(ra=1.6 + 0.35 * max(0, S(t * 14)), lean=0.08)
    elif a == "float":
        p.update(
            y=1.1 * sm(t, 0, 1.6) + 1.2 + 0.35 * S(t * 1.7 + s),
            la=0.5,
            ra=0.5,
            lo=0.8 + 0.2 * S(t * 2),
            ro=0.8 - 0.2 * S(t * 2),
            ll=0.18 * S(t * 2),
            rl=-0.18 * S(t * 2),
            roll=0.12 * S(t * 1.2 + s),
        )
    elif mood == "scared":
        p.update(x=0.012 * S(t * 40), la=0.3, ra=0.3)
    return p


EYE = dict(
    calm="calm", happy="happy", sad="sad", scared="scared", angry="angry", shocked="shocked", sly="sly", asleep="shut"
)

LIP = dict(calm="flat", happy="smile", sad="frown", scared="wavy", angry="frown", shocked="open", sly="smile")


def draw(b, M, L, a, t, mood="calm", mouth=0.0, D=2.0, held=None, gaze=None, creepy=False, wear=None):
    """Draws one person standing at M, looking along +z. gaze: turn of the head in radians."""
    p = pose(a, t, mood, L["seed"], D)
    k = L["k"]
    X = M @ mv(p["x"], p["y"] * k, 0) @ sc(k)
    if p["pitch"]:
        X = X @ mv(0, 0, 1.9 if p["pitch"] < 0 else 0) @ rx(p["pitch"])
    if p["roll"]:
        X = X @ rz(p["roll"])
    if gaze is not None:
        p["hy"] = max(-1.1, min(1.1, gaze))
    skin, sh = (L["skin"], L["shirt"])
    wear = L["wear"] if wear is None else wear
    for s, q in ((-1, p["ll"]), (1, p["rl"])):
        J = X @ mv(0.44 * s, 1.9, 0) @ rx(-q)
        b.box(J, 0, -0.86, 0, 0.4, 0.86, 0.42, skin if L["skirt"] else L["pants"], r=0.07)
        b.box(J, 0, -1.74, 0.09, 0.42, 0.17, 0.52, L["shoes"], r=0.07)
    if L["skirt"]:
        b.box(X, 0, 1.75, 0, 0.98, 0.42, 0.6, L["pants"], r=0.12)
    B = X @ mv(0, 1.88, 0) @ rx(p["lean"])
    q = p["squash"]
    b.box(B, 0, 0.96 * q, 0, 0.88, 0.98 * q, 0.48, sh, r=0.1)
    if L["stripe"]:
        b.box(B, 0, 1.0, 0, 0.89, 0.17, 0.49, WHITE, r=0.08)
    e = L["extra"]
    if e == "badge":
        b.box(B, 0.42, 1.35, 0.49, 0.13, 0.16, 0.04, GOLD, em=0.15)
        b.box(B, 0, 0.14, 0, 0.9, 0.12, 0.5, INK)
    if e == "sash":
        b.box(B, 0, 1.0, 0.02, 0.2, 1.16, 0.5, RED, rot=rz(0.62))
        b.box(B, 0, 1.6, 0.49, 0.2, 0.26, 0.03, WHITE)
    if e == "cross":
        b.box(B, 0.42, 1.3, 0.48, 0.16, 0.05, 0.03, RED)
        b.box(B, 0.42, 1.3, 0.48, 0.05, 0.16, 0.03, RED)
    if e == "apron":
        b.box(B, 0, 0.62, 0.05, 0.7, 0.8, 0.48, rgb("f3ead2"))
    hands = []
    for s, f, o in ((-1, p["la"], p["lo"]), (1, p["ra"], p["ro"])):
        J = B @ mv(1.2 * s, 1.72, 0) @ rz(o * s) @ rx(-f)
        b.box(J, 0, -0.34, 0, 0.35, 0.52, 0.39, sh, r=0.09)
        b.box(J, 0, -1.12, 0, 0.31, 0.62, 0.35, skin, r=0.1)
        hands.append(J @ mv(0, -1.72, 0.05) @ rx(f))
    Hd = B @ mv(0, 1.94 * q, 0) @ ry(p["hy"]) @ rx(p["hp"])
    hair(b, Hd, L, wear)
    b.box(Hd, 0, 0.76, 0, 0.84, 0.76, 0.78, skin, r=0.24)
    m = mood
    eyes = EYE.get(m, "calm")
    lip = LIP.get(m, "flat")
    if (t * 0.9 + L["seed"]) % 3.1 < 0.11 or a == "sleep":
        eyes = "shut"
    if a in ("cry",):
        eyes = "shut"
        lip = "frown"
    if a == "laugh":
        eyes = "happy"
        lip = "open"
    if creepy:
        eyes = "shocked"
        lip = "creepy"
    if mouth > 0.12:
        lip = "open" if mouth > 0.5 else "small"
    if wear != "paper bag":
        if wear != "blindfold":
            b.face(Hd, 0, 0.8, 0.795, 0.62, 0.62, cell(0, eyes))
        if wear != "mask":
            b.face(Hd, 0, 0.42, 0.798, 0.44, 0.44, cell(1, lip))
    if a == "cry":
        for x in (-1, 1):
            b.ball(Hd, x * 0.4, 0.62 - (t * 1.3 + x * 0.3) % 1 * 0.7, 0.86, 0.09, rgb("7cc8ff"), em=0.3)
    if e == "glasses":
        b.box(Hd, 0, 0.84, 0.84, 0.1, 0.035, 0.04, INK, r=0.02)
        for x in (-1, 1):
            for d in (-0.25, 0.25):
                b.box(Hd, x * 0.36 + d, 0.8, 0.84, 0.035, 0.2, 0.04, INK, r=0.02)
        for x in (-1, 1):
            for d in (-0.2, 0.2):
                b.box(Hd, x * 0.36, 0.8 + d, 0.84, 0.27, 0.035, 0.04, INK, r=0.02)
    dress(b, Hd, B, hands, wear, t, L)
    if held:
        w = held if isinstance(held, str) else held[0]
        if a == "hold":
            thing(b, B @ mv(0, 1.02, 1.75), w, t)
        else:
            thing(b, hands[1] @ mv(0, -0.05, 0.3), w, t)
    return Hd


def hair(b, M, L, wear):
    c, k, h = (L["hair"], L["cut"], L["hat"])
    if h == "hood":
        b.box(M, 0, 0.82, -0.1, 1.0, 0.98, 0.86, L["shirt"], r=0.25)
        b.box(M, 0, 1.62, 0.52, 0.95, 0.16, 0.42, L["shirt"], r=0.12)
        return
    if h == "top":
        b.box(M, 0, 1.56, 0, 1.15, 0.09, 1.1, INK)
        b.cyl(M, 0, 2.2, 0, 0.72, 0.62, 0.72, INK)
        b.cyl(M, 0, 1.78, 0, 0.74, 0.12, 0.74, RED)
    if h == "police":
        b.box(M, 0, 1.66, -0.02, 0.92, 0.24, 0.88, rgb("1e2c4f"), r=0.12)
        b.box(M, 0, 1.48, 0.92, 0.7, 0.05, 0.3, INK)
        b.box(M, 0, 1.7, 0.87, 0.15, 0.15, 0.04, GOLD, em=0.2)
    if wear == "paper bag":
        return
    if k == "bald":
        for x in (-1, 1):
            b.box(M, x * 0.82, 0.72, -0.12, 0.1, 0.3, 0.52, c, r=0.06)
        b.box(M, 0, 0.72, -0.78, 0.7, 0.32, 0.08, c, r=0.06)
        return
    if not h:
        b.box(M, 0, 1.46, -0.04, 0.92, 0.22, 0.88, c, r=0.14)
    b.box(M, 0, 0.98, -0.7, 0.9, 0.62, 0.22, c, r=0.12)
    for x in (-1, 1):
        b.box(M, x * 0.84, 1.1, -0.22, 0.1, 0.38, 0.56, c, r=0.07)
    if h:
        if k in ("long", "bob"):
            b.box(M, 0, 0.45, -0.74, 0.92, 0.85, 0.2, c, r=0.1)
        return
    if k == "short":
        b.box(M, 0, 1.36, 0.74, 0.84, 0.14, 0.14, c, r=0.07)
    elif k == "side":
        b.box(M, -0.22, 1.34, 0.74, 0.62, 0.19, 0.16, c, r=0.08)
        b.box(M, 0.35, 1.7, 0.15, 0.5, 0.14, 0.6, c, r=0.1)
    elif k == "messy":
        for x in (-0.6, -0.05, 0.55):
            for z in (-0.45, 0.15, 0.62):
                b.box(M, x, 1.66 + 0.06 * abs(x), z, 0.24, 0.22, 0.24, c, r=0.06, rot=rz(0.5 * x) @ rx(0.3))
    elif k == "flat":
        b.box(M, 0, 1.72, 0, 0.84, 0.2, 0.78, c, r=0.06)
    elif k == "long":
        b.box(M, 0, 0.3, -0.76, 0.94, 1.15, 0.22, c, r=0.12)
        for x in (-1, 1):
            b.box(M, x * 0.88, 0.45, 0.02, 0.13, 0.85, 0.42, c, r=0.08)
        b.box(M, 0.15, 1.38, 0.74, 0.74, 0.15, 0.14, c, r=0.07)
    elif k == "bob":
        b.box(M, 0, 0.55, -0.74, 0.98, 0.75, 0.22, c, r=0.12)
        for x in (-1, 1):
            b.box(M, x * 0.9, 0.62, 0.05, 0.14, 0.62, 0.6, c, r=0.09)
        b.box(M, 0, 1.36, 0.74, 0.86, 0.16, 0.14, c, r=0.07)
    elif k == "tail":
        b.box(M, 0, 1.38, 0.74, 0.84, 0.14, 0.14, c, r=0.07)
        b.box(M, 0, 1.25, -1.06, 0.22, 0.22, 0.22, RED, r=0.1)
        b.box(M, 0, 0.55, -1.22, 0.27, 0.72, 0.24, c, r=0.14, rot=rx(0.18))
    else:
        b.box(M, 0, 1.38, 0.74, 0.84, 0.14, 0.14, c, r=0.07)
        b.ball(M, 0, 1.92, -0.32, 0.44, c)


def dress(b, Hd, B, hands, w, t, L):
    """The strange thing everybody in town wears or carries."""
    if w == "mask":
        b.box(Hd, 0, 0.4, 0.66, 0.7, 0.33, 0.22, WHITE, r=0.12)
        for x in (-1, 1):
            b.box(Hd, x * 0.86, 0.45, 0.1, 0.03, 0.05, 0.75, WHITE)
    elif w == "party hat":
        for i in range(4):
            b.cyl(Hd, 0, 1.7 + i * 0.24, 0, 0.52 - 0.12 * i, 0.13, 0.52 - 0.12 * i, (RED, GOLD, rgb("2f7de1"), RED)[i])
        b.ball(Hd, 0, 2.66, 0, 0.16, WHITE)
    elif w == "crown":
        b.cyl(Hd, 0, 1.72, 0, 0.7, 0.16, 0.7, GOLD, em=0.12)
        for i in range(6):
            b.box(Hd, 0.62 * math.cos(i * TAU / 6), 1.98, 0.62 * math.sin(i * TAU / 6), 0.13, 0.24, 0.13, GOLD, em=0.12)
    elif w == "sunglasses":
        for x in (-1, 1):
            b.box(Hd, x * 0.36, 0.84, 0.84, 0.31, 0.2, 0.05, INK, r=0.05)
        b.box(Hd, 0, 0.9, 0.84, 0.2, 0.05, 0.05, INK)
        for x in (-1, 1):
            b.box(Hd, x * 0.86, 0.88, 0.35, 0.03, 0.05, 0.5, INK)
    elif w == "headphones":
        for x in (-1, 1):
            b.cyl(Hd, x * 0.94, 0.78, 0, 0.34, 0.14, 0.34, RED, rot=rz(math.pi / 2))
        b.box(Hd, 0, 1.78, 0, 0.95, 0.09, 0.16, INK, r=0.05)
        for x in (-1, 1):
            b.box(Hd, x * 0.95, 1.35, 0, 0.08, 0.45, 0.14, INK)
    elif w == "paper bag":
        b.box(Hd, 0, 0.92, 0, 1.0, 1.0, 0.95, rgb("c99b62"), r=0.05)
        for x in (-1, 1):
            b.box(Hd, x * 0.36, 0.86, 0.95, 0.17, 0.22, 0.02, INK, r=0.02)
        b.box(Hd, 0, 1.92, 0, 0.98, 0.04, 0.93, rgb("b5874f"))
    elif w == "blindfold":
        b.box(Hd, 0, 0.84, 0, 0.88, 0.24, 0.83, rgb("b02a37"), r=0.05)
        b.box(Hd, 0.3, 0.6, -0.9, 0.12, 0.42, 0.06, rgb("b02a37"), rot=rz(0.25))
    elif w == "flower":
        b.cyl(Hd, 0.62, 1.55, 0.55, 0.1, 0.05, 0.1, GOLD, rot=rx(1.2))
        for i in range(5):
            b.ball(
                Hd, 0.62 + 0.2 * math.cos(i * TAU / 5), 1.55 + 0.2 * math.sin(i * TAU / 5), 0.55, 0.13, rgb("ff7fb0")
            )
    elif w == "backpack":
        b.box(B, 0, 1.0, -0.85, 0.74, 0.82, 0.38, RED, r=0.14)
        b.box(B, 0, 0.75, -1.25, 0.5, 0.34, 0.1, rgb("a92b28"), r=0.06)
    elif w == "umbrella":
        thing(b, hands[1], "umbrella", t)
    elif w != "nothing":
        thing(b, hands[1] @ mv(0, -0.05, 0.22), w, t + L["seed"])


HAND = (
    "phone",
    "sign",
    "clock",
    "lantern",
    "book",
    "money",
    "coin",
    "cake",
    "balloon",
    "umbrella",
    "bag",
    "ball",
    "key",
    "letter",
    "mask",
    "candle",
    "flashlight",
    "crown",
    "trophy",
    "flower",
    "bread",
    "pizza",
    "apple",
    "ice cream",
    "camera",
    "bell",
    "mirror",
    "gift",
    "pillow",
    "photo",
    "broom",
    "microphone",
    "fish",
    "potion",
    "egg",
)

FLOOR = (
    "door",
    "bed",
    "table",
    "chair",
    "television",
    "car",
    "bus",
    "bicycle",
    "dog",
    "cat",
    "bird",
    "statue",
    "box",
    "cage",
    "ladder",
    "grave",
    "well",
    "clock tower",
    "throne",
    "telescope",
    "robot",
    "fire",
    "hole",
    "safe",
    "piano",
    "cake tower",
)


def thing(b, M, n, t=0.0):
    B = lambda *a, **k: b.box(M, *a, **k)
    C = lambda *a, **k: b.cyl(M, *a, **k)
    O = lambda *a, **k: b.ball(M, *a, **k)
    up = rx(math.pi / 2)
    if n == "phone":
        B(0, 0.2, 0, 0.24, 0.46, 0.05, INK)
        B(0, 0.2, 0.05, 0.2, 0.4, 0.02, rgb("8fd3ff"), em=0.8)
    elif n == "sign":
        B(0, 0.3, 0, 0.06, 1.3, 0.06, WOOD)
        B(0, 1.6, 0, 0.95, 0.55, 0.07, WHITE)
        for i in range(3):
            B(0, 1.8 - i * 0.26, 0.08, 0.6 - 0.1 * i, 0.05, 0.02, RED if not i else INK)
    elif n == "clock":
        C(0, 0.2, 0, 0.55, 0.1, 0.55, RED, rot=up)
        C(0, 0.2, 0.07, 0.46, 0.06, 0.46, WHITE, rot=up)
        B(0, 0.34, 0.15, 0.03, 0.17, 0.02, INK)
        B(0.1, 0.2, 0.15, 0.13, 0.03, 0.02, INK)
        for x in (-1, 1):
            O(x * 0.36, 0.78, 0, 0.16, GOLD)
    elif n in ("lantern", "flashlight"):
        if n == "lantern":
            B(0, -0.25, 0, 0.26, 0.34, 0.26, GLOW, em=1.0)
            for y in (-0.62, 0.12):
                B(0, y, 0, 0.33, 0.06, 0.33, INK)
            for x in (-1, 1):
                for z in (-1, 1):
                    B(x * 0.27, -0.25, z * 0.27, 0.04, 0.36, 0.04, INK)
            b.lamps.append((tuple((M @ mv(0, -0.2, 0.4))[:3, 3]), (1.5, 1.05, 0.5)))
        else:
            C(0, 0, 0.1, 0.15, 0.42, 0.15, INK, rot=up)
            C(0, 0, 0.55, 0.24, 0.1, 0.24, GLOW, rot=up, em=1.0)
            b.lamps.append((tuple((M @ mv(0, 0, 2.5))[:3, 3]), (1.6, 1.5, 1.2)))
    elif n == "book":
        B(0, 0.1, 0, 0.46, 0.6, 0.13, rgb("a3342f"))
        B(0.05, 0.1, 0, 0.44, 0.55, 0.1, WHITE)
        B(0, 0.25, 0.14, 0.26, 0.06, 0.01, GOLD)
    elif n == "letter":
        B(0, 0.1, 0, 0.58, 0.4, 0.04, WHITE)
        B(0, 0.18, 0.04, 0.1, 0.1, 0.03, RED)
    elif n == "photo":
        B(0, 0.1, 0, 0.5, 0.58, 0.04, WHITE)
        B(0, 0.18, 0.04, 0.4, 0.38, 0.02, rgb("6fb3dd"))
        O(0, 0.12, 0.06, 0.13, rgb("f3bf94"))
        B(0, -0.08, 0.06, 0.2, 0.12, 0.02, RED)
    elif n == "money":
        for i in range(4):
            B(0, -0.1 + i * 0.1, 0, 0.55, 0.045, 0.28, rgb("5fae63"))
        B(0, 0.1, 0, 0.13, 0.24, 0.29, WHITE)
    elif n == "coin":
        C(0, 0.1, 0, 0.4, 0.07, 0.4, GOLD, rot=ry(t * 2.5) @ up, em=0.15)
    elif n == "cake":
        C(0, 0, 0, 0.72, 0.28, 0.72, rgb("f7d9e3"))
        C(0, 0.3, 0, 0.74, 0.08, 0.74, WHITE)
        for i in range(5):
            B(0.42 * math.cos(i * TAU / 5), 0.6, 0.42 * math.sin(i * TAU / 5), 0.05, 0.2, 0.05, RED)
        for i in range(5):
            O(0.42 * math.cos(i * TAU / 5), 0.88, 0.42 * math.sin(i * TAU / 5), 0.08, GLOW, em=1.0)
    elif n == "balloon":
        s = 0.18 * math.sin(t * 1.7) + 0.75
        B(0.36, 1.75, 0, 0.022, 1.95, 0.022, WHITE, rot=rz(-0.19))
        b.box(M, s, 4.35, -0.2, 0.68, 0.8, 0.68, RED, r=0.66)
    elif n == "umbrella":
        B(0, 1.8, 0, 0.05, 2.1, 0.05, INK)
        for i in range(5):
            C(0, 3.4 + i * 0.2, 0, 1.95 - 0.42 * i, 0.11, 1.95 - 0.42 * i, RED if i % 2 == 0 else WHITE)
    elif n == "bag":
        B(0, -0.35, 0, 0.55, 0.48, 0.28, WOOD, r=0.1)
        B(0, 0.22, 0, 0.22, 0.05, 0.06, INK)
    elif n == "ball":
        O(0, 0, 0, 0.46, rgb("f07f2e"))
        B(0, 0, 0, 0.47, 0.03, 0.47, INK)
    elif n == "key":
        C(0, 0.45, 0, 0.26, 0.07, 0.26, GOLD, rot=up, em=0.2)
        B(0, -0.05, 0, 0.06, 0.4, 0.06, GOLD, em=0.2)
        for i in range(2):
            B(0.14, -0.2 - i * 0.17, 0, 0.12, 0.05, 0.06, GOLD, em=0.2)
    elif n == "mask":
        B(0, 0.1, 0, 0.6, 0.7, 0.1, WHITE, r=0.1)
        for x in (-1, 1):
            B(x * 0.24, 0.25, 0.1, 0.12, 0.07, 0.03, INK)
        B(0, -0.18, 0.1, 0.26, 0.05, 0.03, RED)
    elif n == "candle":
        C(0, 0, 0, 0.13, 0.42, 0.13, WHITE)
        O(0, 0.56, 0, 0.12 + 0.02 * math.sin(t * 17), rgb("ffb43c"), em=1.0)
        b.lamps.append((tuple((M @ mv(0, 0.7, 0.4))[:3, 3]), (1.4, 0.85, 0.35)))
    elif n == "crown":
        C(0, 0, 0, 0.55, 0.14, 0.55, GOLD, em=0.2)
        for i in range(6):
            B(0.48 * math.cos(i * TAU / 6), 0.25, 0.48 * math.sin(i * TAU / 6), 0.11, 0.2, 0.11, GOLD, em=0.2)
    elif n == "trophy":
        C(0, -0.3, 0, 0.34, 0.12, 0.34, INK)
        C(0, 0, 0, 0.09, 0.25, 0.09, GOLD)
        C(0, 0.45, 0, 0.4, 0.3, 0.4, GOLD, em=0.15)
        for x in (-1, 1):
            B(x * 0.5, 0.5, 0, 0.09, 0.2, 0.06, GOLD)
    elif n == "flower":
        B(0, 0, 0, 0.04, 0.5, 0.04, rgb("3b9a4a"))
        O(0, 0.6, 0, 0.14, GOLD)
        for i in range(5):
            O(0.22 * math.cos(i * TAU / 5), 0.6 + 0.22 * math.sin(i * TAU / 5), 0, 0.15, rgb("ff7fb0"))
    elif n == "bread":
        B(0, 0, 0, 0.72, 0.28, 0.32, rgb("d99a4e"), r=0.24)
        for i in range(3):
            B(-0.36 + i * 0.36, 0.24, 0, 0.05, 0.05, 0.25, rgb("f2cf95"))
    elif n == "pizza":
        C(0, 0, 0, 0.75, 0.07, 0.75, rgb("e0a04c"))
        C(0, 0.05, 0, 0.64, 0.07, 0.64, rgb("f5cf52"))
        for i in range(5):
            C(0.36 * math.cos(i * TAU / 5), 0.11, 0.36 * math.sin(i * TAU / 5), 0.13, 0.04, 0.13, RED)
    elif n == "apple":
        O(0, 0, 0, 0.36, RED)
        B(0, 0.42, 0, 0.03, 0.12, 0.03, WOOD)
        B(0.12, 0.46, 0, 0.12, 0.03, 0.07, rgb("3b9a4a"))
    elif n == "egg":
        b.box(M, 0, 0.1, 0, 0.34, 0.44, 0.34, rgb("fff3dc"), r=0.34)
    elif n == "ice cream":
        for i in range(4):
            C(0, -0.35 + i * 0.14, 0, 0.08 + 0.055 * i, 0.08, 0.08 + 0.055 * i, rgb("d9a05b"))
        O(0, 0.32, 0, 0.34, rgb("ff9fc0"))
        O(0, 0.7, 0, 0.26, WHITE)
    elif n == "camera":
        B(0, 0, 0, 0.5, 0.34, 0.22, INK)
        C(0, 0, 0.25, 0.22, 0.14, 0.22, STEEL, rot=up)
        B(0.3, 0.4, 0, 0.13, 0.08, 0.12, WHITE, em=0.3)
    elif n == "bell":
        s = 0.35 * math.sin(t * 9)
        C(s * 0.2, 0, 0, 0.4, 0.1, 0.4, GOLD)
        C(s * 0.2, 0.25, 0, 0.28, 0.24, 0.28, GOLD, em=0.1)
        O(s * 0.35, -0.14, 0, 0.12, WOOD)
        B(0, 0.6, 0, 0.08, 0.16, 0.08, WOOD)
    elif n == "mirror":
        B(0, 0.15, 0, 0.52, 0.72, 0.07, GOLD)
        B(0, 0.15, 0.07, 0.42, 0.62, 0.02, rgb("cfeaf7"), em=0.35)
    elif n == "gift":
        B(0, 0, 0, 0.52, 0.46, 0.52, rgb("8d55d6"))
        B(0, 0, 0, 0.12, 0.48, 0.54, GOLD)
        B(0, 0, 0, 0.54, 0.48, 0.12, GOLD)
        for x in (-1, 1):
            O(x * 0.16, 0.55, 0, 0.15, GOLD)
    elif n == "pillow":
        B(0, 0, 0, 0.72, 0.46, 0.24, WHITE, r=0.22)
    elif n == "broom":
        B(0, 0.3, 0, 0.05, 1.5, 0.05, WOOD)
        B(0, -1.3, 0, 0.42, 0.32, 0.16, GOLD)
    elif n == "microphone":
        C(0, -0.1, 0, 0.1, 0.36, 0.1, INK)
        O(0, 0.36, 0, 0.22, STEEL)
    elif n == "fish":
        B(0, 0, 0, 0.62, 0.28, 0.14, rgb("4fa7d8"), r=0.14)
        B(-0.72, 0, 0, 0.16, 0.26, 0.06, rgb("3583b3"))
        O(0.4, 0.08, 0.13, 0.06, INK)
    elif n == "potion":
        O(0, 0, 0, 0.4, rgb("6fe07a"), em=0.45)
        C(0, 0.45, 0, 0.14, 0.18, 0.14, WHITE)
        C(0, 0.68, 0, 0.16, 0.07, 0.16, WOOD)
    elif n == "door":
        B(0, 3.0, 0, 1.7, 3.05, 0.16, rgb("6d3f22"))
        B(0, 2.9, 0.08, 1.45, 2.8, 0.14, RED)
        for x in (-1, 1):
            for y in (1.6, 4.2):
                B(x * 0.62, y, 0.24, 0.45, 0.95, 0.03, rgb("b32f2b"))
        O(1.1, 2.8, 0.34, 0.17, GOLD, em=0.2)
    elif n == "bed":
        B(0, 0.7, 0, 1.6, 0.35, 3.0, WOOD)
        B(0, 1.15, 0, 1.5, 0.25, 2.9, WHITE, r=0.15)
        B(0, 1.32, 0.6, 1.58, 0.22, 2.3, rgb("3f78c9"), r=0.14)
        B(0, 1.5, -2.2, 1.1, 0.22, 0.5, WHITE, r=0.2)
        B(0, 1.7, -3.0, 1.7, 1.6, 0.15, WOOD)
    elif n == "table":
        B(0, 2.1, 0, 1.9, 0.13, 1.2, WOOD)
        for x in (-1, 1):
            for z in (-1, 1):
                B(x * 1.6, 1.0, z * 0.9, 0.12, 1.0, 0.12, WOOD)
    elif n == "chair":
        B(0, 1.0, 0, 0.8, 0.12, 0.8, WOOD)
        B(0, 2.0, -0.7, 0.8, 1.0, 0.1, WOOD)
        for x in (-1, 1):
            for z in (-1, 1):
                B(x * 0.65, 0.45, z * 0.65, 0.09, 0.5, 0.09, WOOD)
    elif n == "television":
        B(0, 0.5, 0, 1.4, 0.5, 0.7, WOOD)
        B(0, 2.0, 0, 1.7, 1.05, 0.35, INK)
        f = 0.75 + 0.25 * math.sin(t * 23) * math.sin(t * 7)
        B(0, 2.0, 0.36, 1.5, 0.87, 0.02, rgb("9adcff"), em=f)
    elif n in ("car", "bus"):
        c = rgb("e4483f") if n == "car" else GOLD
        l = 3.4 if n == "car" else 5.2
        h = 0.75 if n == "car" else 1.9
        B(0, 0.75 + h, 0, l, h, 1.6, c, r=0.25)
        if n == "car":
            B(-0.2, 2.75, 0, 1.9, 0.7, 1.4, c, r=0.25)
            B(-0.2, 2.75, 0, 1.75, 0.5, 1.43, rgb("bfe4f5"))
        else:
            B(0, 3.3, 0, l * 0.93, 0.65, 1.63, rgb("bfe4f5"))
        for x in (-1, 1):
            for z in (-1, 1):
                C(x * l * 0.62, 0.75, z * 1.5, 0.75, 0.2, 0.75, INK, rot=up)
        for x in (-1, 1):
            for z in (-1, 1):
                C(x * l * 0.62, 0.75, z * 1.62, 0.35, 0.2, 0.35, STEEL, rot=up)
        for z in (-1, 1):
            B(l, 0.95 + h * 0.6, z * 1.1, 0.06, 0.2, 0.3, GLOW, em=0.9)
    elif n == "bicycle":
        for x in (-1, 1):
            C(x * 1.1, 0.85, 0, 0.85, 0.07, 0.85, INK, rot=up)
        for x in (-1, 1):
            C(x * 1.1, 0.85, 0, 0.68, 0.08, 0.68, STEEL, rot=up)
        B(0, 1.6, 0, 1.0, 0.08, 0.08, RED)
        B(-0.5, 1.3, 0, 0.08, 0.6, 0.08, RED, rot=rz(0.4))
        B(1.0, 1.8, 0, 0.08, 0.6, 0.08, RED)
        B(1.0, 2.4, 0, 0.08, 0.08, 0.6, INK)
        B(-0.6, 2.05, 0, 0.4, 0.1, 0.22, INK)
    elif n == "cat":
        c = rgb("f0963c")
        d = rgb("c96f22")
        G = M @ sc(0.72)
        g = lambda *a, **q: b.box(G, *a, **q)
        w = math.sin(t * 2.6)
        g(0, 0.95, 0, 0.42, 0.4, 0.85, c, r=0.2)
        for z in (-0.45, -0.1, 0.25):
            g(0, 1.33, z, 0.43, 0.05, 0.09, d)
        for x in (-1, 1):
            for z in (-1, 1):
                g(x * 0.26, 0.3, z * 0.55, 0.12, 0.32, 0.13, c)
        g(0, 1.75, 0.85, 0.58, 0.48, 0.44, c, r=0.2)
        for x in (-1, 1):
            b.wedge(G, x * 0.36, 2.42, 0.85, 0.19, 0.26, 0.12, d)
        for x in (-1, 1):
            g(x * 0.25, 1.85, 1.29, 0.09, 0.13, 0.03, rgb("3f7d3a"))
        for x in (-1, 1):
            g(x * 0.25, 1.85, 1.32, 0.03, 0.11, 0.02, INK)
        g(0, 1.62, 1.31, 0.07, 0.05, 0.04, rgb("ff8fa3"))
        for x in (-1, 1):
            for y in (-0.08, 0.06):
                g(x * 0.55, 1.6 + y, 1.2, 0.3, 0.015, 0.015, WHITE)
        g(0.1 * w, 1.75, -0.95, 0.09, 0.75, 0.09, c, r=0.09, rot=rz(0.25 * w))
        g(0.27 * w, 2.55, -0.95, 0.1, 0.18, 0.1, d, r=0.09)
    elif n == "dog":
        c = rgb("b9793f") if n == "dog" else rgb("f0963c")
        k = 1.0 if n == "dog" else 0.75
        w = math.sin(t * 9)
        G = M @ sc(k)
        g = lambda *a, **q: b.box(G, *a, **q)
        g(0, 1.05, 0, 0.5, 0.45, 0.95, c, r=0.18)
        for x in (-1, 1):
            for z in (-1, 1):
                g(x * 0.32, 0.35, z * 0.62, 0.15, 0.38, 0.16, c)
        g(0, 1.85, 1.0, 0.52, 0.48, 0.46, c, r=0.16)
        g(0, 1.68, 1.5, 0.24, 0.18, 0.14, WHITE, r=0.08)
        g(0, 1.8, 1.62, 0.1, 0.08, 0.06, INK)
        for x in (-1, 1):
            g(x * 0.24, 1.98, 1.46, 0.08, 0.1, 0.03, INK)
        for x in (-1, 1):
            g(
                x * 0.36,
                2.38 if n == "cat" else 2.1,
                0.95,
                0.14,
                0.22 if n == "cat" else 0.34,
                0.1,
                rgb("8a5527") if n == "dog" else c,
                rot=rz(x * -0.2),
            )
        g(0.25 * w, 1.6, -1.15, 0.09, 0.42, 0.09, c, rot=rx(-0.5) @ rz(0.4 * w))
    elif n == "bird":
        y = 0.3 * math.sin(t * 3)
        w = math.sin(t * 16)
        B(0, 4.8 + y, 0, 0.36, 0.34, 0.55, rgb("3f78c9"), r=0.2)
        O(0, 5.15 + y, 0.5, 0.28, rgb("3f78c9"))
        B(0, 5.1 + y, 0.85, 0.08, 0.07, 0.18, GOLD)
        for x in (-1, 1):
            B(x * 0.7, 4.95 + y, 0, 0.45, 0.05, 0.34, rgb("2c5b9e"), rot=rz(x * 0.7 * w))
    elif n == "statue":
        B(0, 0.6, 0, 1.5, 0.6, 1.5, STEEL)
        B(0, 1.4, 0, 1.2, 0.25, 1.2, STEEL)
        L = folk("man", 3)
        g = rgb("9aa3ad")
        L.update(skin=g, hair=g, shirt=g, pants=g, shoes=g, stripe=False, extra=None, skirt=False, seed=0)
        draw(b, M @ mv(0, 1.6, 0) @ sc(1.25), L, "wave", 0.8, "calm")
    elif n == "box":
        B(0, 0.9, 0, 1.1, 0.9, 1.1, rgb("c99b62"))
        B(0, 1.0, 0, 0.18, 0.82, 1.12, rgb("e6cf9f"))
        B(0, 1.8, 0, 1.12, 0.05, 0.18, rgb("e6cf9f"))
    elif n == "cage":
        for y in (0.1, 5.4):
            B(0, y, 0, 1.8, 0.12, 1.8, STEEL)
        for x in (-1, -0.5, 0, 0.5, 1):
            for z in (-1, 1):
                B(x * 1.7, 2.7, z * 1.7, 0.08, 2.7, 0.08, STEEL)
        for z in (-0.5, 0, 0.5):
            for x in (-1, 1):
                B(x * 1.7, 2.7, z * 1.7, 0.08, 2.7, 0.08, STEEL)
    elif n == "ladder":
        for x in (-1, 1):
            B(x * 0.6, 4, 0, 0.1, 4, 0.1, WOOD)
        for i in range(8):
            B(0, 0.6 + i * 0.9, 0, 0.6, 0.08, 0.08, WOOD)
    elif n == "grave":
        B(0, 1.2, 0, 0.9, 1.2, 0.25, STEEL, r=0.2)
        B(0, 1.5, 0.26, 0.5, 0.08, 0.02, INK)
        B(0, 1.2, 0.26, 0.35, 0.08, 0.02, INK)
        B(0, 0.1, 1.6, 1.0, 0.12, 1.4, rgb("6b4a34"))
    elif n == "well":
        C(0, 0.9, 0, 1.5, 0.9, 1.5, STEEL)
        C(0, 1.75, 0, 1.25, 0.08, 1.25, INK)
        for x in (-1, 1):
            B(x * 1.3, 2.8, 0, 0.12, 1.9, 0.12, WOOD)
        b.wedge(M, 0, 5.2, 0, 1.9, 0.6, 1.3, RED)
    elif n == "clock tower":
        B(0, 6, 0, 1.7, 6, 1.7, rgb("c9a27a"), em=-2)
        C(0, 9.6, 1.72, 1.25, 0.08, 1.25, WHITE, rot=up, em=0.35)
        B(0, 10.0, 1.86, 0.08, 0.5, 0.03, INK, rot=rz(-t * 0.4))
        B(0.3, 9.6, 1.86, 0.36, 0.07, 0.03, INK)
        b.wedge(M, 0, 13.2, 0, 2.2, 1.4, 2.2, RED)
    elif n == "throne":
        B(0, 1.0, 0, 1.3, 1.0, 1.1, GOLD)
        B(0, 3.2, -0.9, 1.3, 2.4, 0.2, GOLD)
        B(0, 2.05, 0.05, 1.0, 0.12, 0.95, RED)
        B(0, 3.2, -0.68, 0.95, 1.7, 0.05, RED)
        for x in (-1, 1):
            O(x * 1.2, 5.7, -0.9, 0.3, GOLD, em=0.2)
    elif n == "telescope":
        for x, z in ((-1, 0.3), (1, 0.3), (0, -0.5)):
            B(x * 0.5, 1.4, z, 0.07, 1.5, 0.07, WOOD, rot=rz(x * 0.3))
        C(0, 3.1, 0.4, 0.34, 1.5, 0.34, STEEL, rot=rx(0.9))
        C(0, 4.0, 1.55, 0.42, 0.15, 0.42, GOLD, rot=rx(0.9))
    elif n == "robot":
        B(0, 2.0, 0, 0.95, 1.1, 0.6, STEEL)
        B(0, 3.8, 0, 0.8, 0.65, 0.65, rgb("cfd8e3"))
        for x in (-1, 1):
            O(x * 0.32, 3.9, 0.66, 0.15, rgb("63e6ff"), em=1.0)
        B(0, 4.8, 0, 0.05, 0.35, 0.05, INK)
        O(0, 5.2, 0, 0.14, RED, em=0.5 + 0.5 * math.sin(t * 8))
        for x in (-1, 1):
            B(x * 1.2, 2.2, 0.3 * math.sin(t * 5) * x, 0.2, 0.9, 0.2, INK)
        for x in (-1, 1):
            B(x * 0.45, 0.5, 0, 0.28, 0.5, 0.35, INK)
    elif n == "fire":
        for i in range(3):
            B(0, 0.2, 0, 0.9, 0.14, 0.14, WOOD, rot=ry(i * 1.05))
        for i in range(12):
            v = (t * 1.5 + i * 0.37) % 1
            b.box(
                M,
                0.5 * math.sin(i * 2.4) * (1 - v),
                0.3 + v * 2.6,
                0.5 * math.cos(i * 2.4) * (1 - v),
                *3 * (0.42 * (1 - v) + 0.03,),
                (1, 0.75 - 0.45 * v, 0.15),
                r=0.05,
                em=1.0,
                rot=ry(i + t * 3),
            )
        b.lamps.append((tuple((M @ mv(0, 1.6, 0.6))[:3, 3]), (3.2, 1.6, 0.5)))
    elif n == "hole":
        C(0, 0.03, 0, 2.0, 0.03, 1.6, rgb("6b4a34"))
        C(0, 0.05, 0, 1.7, 0.04, 1.35, (0.01, 0.01, 0.02))
    elif n == "safe":
        B(0, 1.4, 0, 1.3, 1.4, 1.1, rgb("55606e"))
        B(0, 1.4, 1.1, 1.1, 1.2, 0.06, rgb("6f7c8c"))
        C(0, 1.5, 1.2, 0.4, 0.08, 0.4, GOLD, rot=up)
    elif n == "piano":
        B(0, 1.6, 0, 2.0, 1.6, 0.7, INK)
        B(0, 1.9, 0.95, 1.9, 0.1, 0.4, WHITE)
        for i in range(9):
            B(-1.6 + i * 0.42, 2.03, 0.8, 0.09, 0.05, 0.24, INK)
    elif n == "cake tower":
        for i in range(3):
            C(0, 0.7 + i * 1.2, 0, 2.0 - 0.5 * i, 0.6, 2.0 - 0.5 * i, (rgb("f7a8c4"), WHITE, rgb("f7a8c4"))[i])
        O(0, 3.9, 0, 0.3, RED)
    else:
        B(0, 0.4, 0, 0.4, 0.4, 0.4, GOLD, r=0.1)
