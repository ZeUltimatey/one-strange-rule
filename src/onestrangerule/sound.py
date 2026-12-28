"""Narration timing, voice clean-up, generated music and sound effects."""

import wave

import numpy as np

from .cutting import shoot
from .voice import speak

R = 44100  # samples per second


def clear(a, sr):
    n = int(len(a) * R / sr)
    X = np.fft.rfft(a)
    Y = np.zeros(n // 2 + 1, complex)
    m = min(len(X), len(Y))
    Y[:m] = X[:m] * n / len(a)
    f = np.maximum(np.fft.rfftfreq(n, 1 / R), 1)
    P = np.abs(Y) ** 2
    b = lambda lo, hi: 10 * np.log10(P[(f >= lo) & (f < hi)].sum() + 1e-09)
    bell = lambda fc, db, w: db * np.exp(-((np.log2(f / fc) / w) ** 2))
    body = b(100, 1000)
    up = lambda have, want: float(np.clip(want - have, 0, 8))
    db = (
        bell(300, -5, 0.8)
        + bell(1700, 2, 0.7)
        + bell(3400, up(b(2000, 4000) - body, -6.5), 0.8)
        + up(b(4000, 7000) - body, -8) / (1 + (5200 / f) ** 4)
        - 40 / (1 + (f / 75) ** 6)
    )
    x = np.fft.irfft(Y * 10 ** (db / 20), n)
    w = int(0.03 * R)
    e = np.sqrt(np.convolve(x * x, np.ones(w) / w, "same")) + 1e-05
    th = np.percentile(e, 75)
    return x * np.minimum(1.4, (th / np.maximum(e, th * 0.35)) ** 0.35)


def ax(d):
    return np.arange(int(d * R)) / R


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def pluck(m, d=0.6):
    t = ax(d)
    f = hz(m)
    return sum((np.sin(2 * np.pi * f * k * t) * np.exp(-t * (5 + 2.5 * k)) / k for k in range(1, 7))) * np.minimum(
        1, t / 0.003
    )


def lead(m, d):
    t = ax(d)
    return (
        sum((np.sin(2 * np.pi * hz(m) * q * k * t) / k**1.6 for k in range(1, 6) for q in (0.997, 1.003)))
        * np.minimum(1, t / 0.02)
        * np.minimum(1, np.maximum(0, d - t) / 0.05)
    )


CH = {
    "Am": (45, (57, 60, 64)),
    "Dm": (50, (57, 62, 65)),
    "E": (40, (56, 59, 64)),
    "C": (48, (60, 64, 67)),
    "F": (41, (57, 60, 65)),
    "G": (43, (59, 62, 67)),
}


def lips(lines, D):
    """How open the mouth is on every frame, 0 to 1, from the loudness of the voice."""
    m = np.zeros(int(D * 24) + 2)
    for t, a in lines:
        k = R // 24
        e = np.array([np.sqrt((a[i : i + k] ** 2).mean()) for i in range(0, len(a) - k, k)])
        e = np.clip(e / (np.percentile(e, 92) + 1e-06), 0, 1)
        e = np.where(e < 0.14, 0, e**0.8)
        i = int(t * 24)
        m[i : i + len(e)] = np.maximum(m[i : i + len(e)], e[: len(m) - i])
    return [round(float(v), 2) for v in m]


def build(sb, voice, seed, out):
    """Adds t0/dur/chunks/duration to the storyboard and writes the mixed track."""
    rng = np.random.default_rng(seed)
    T = 0.25
    lines = []
    chunks = []
    long = len(sb["scenes"]) > 10
    clips = [clear(*speak(q["narration"], voice, sb.get("speed", 1.08))) for q in sb["scenes"]]
    pad = 0.3
    if long:
        pad = (
            max(pad, (62 - 0.25 - 1.0 - sum((len(a) / R for a in clips))) / len(clips))
            if (62 - 1.25 - sum((len(a) / R for a in clips))) / len(clips) < sb.get("max_pad", 1.0)
            else pad
        )
    for q, a in zip(sb["scenes"], clips):
        d = len(a) / R
        q["t0"] = round(T - 0.12 if lines else 0, 3)
        lines.append((T, a))
        w = q["narration"].split()
        wt = [len(x) + (4 if x[-1] in ".!?," else 0) for x in w]
        acc = 0
        cur = []
        for x, k in zip(w, wt):
            cur.append((x, T + d * acc / sum(wt)))
            acc += k
            if (
                x[-1] in ".!?,"
                and len(cur) > 1
                or x[-1] in ".!?"
                or len(cur) == 3
                or (sum((len(y) for y, _ in cur)) > 13)
            ):
                chunks.append((cur, T + d * acc / sum(wt) + 0.08))
                cur = []
        if cur:
            chunks.append((cur, T + d + 0.08))
        T += d + pad
    D = sb["duration"] = round(T + 0.7, 2)
    sb["chunks"] = chunks
    for j, q in enumerate(sb["scenes"]):
        q["n"] = j
    for q, nx in zip(sb["scenes"], [s["t0"] for s in sb["scenes"][1:]] + [D]):
        q["dur"] = round(nx - q["t0"], 3)
    sb["wants"] = shoot(sb)
    sb["beats"] = [round(a, 3) for ws, _ in chunks for _, a in ws]
    sb["mouth"] = lips(lines, D)
    N = int(D * R)
    mus, fx, vo = (np.zeros(N), np.zeros(N), np.zeros(N))

    def add(b, s, t, g=1):
        i = int(max(0, t) * R)
        n = min(len(s), N - i)
        if n > 0:
            b[i : i + n] += s[:n] * g

    def band(d, lo, hi):
        n = int(d * R)
        X = np.fft.rfft(rng.standard_normal(n))
        f = np.fft.rfftfreq(n, 1 / R)
        X[(f < lo) | (f > hi)] = 0
        x = np.fft.irfft(X, n)
        return x / x.std()

    tone = sb.get("tone", "bright")
    B = 60 / (rng.integers(132, 170) if tone == "bright" else rng.integers(84, 96))
    progs = (
        ["C", "G", "Am", "F"],
        ["Am", "F", "C", "G"],
        ["C", "F", "C", "G"],
        ["Am", "Dm", "E", "Am"],
        ["F", "G", "C", "Am"],
    )
    prog = progs[rng.integers(5)]
    hat = band(0.05, 5000, 12000) * np.exp(-ax(0.05) * 90)
    i = 0
    while tone != "bright" and i * 4 * B < D:
        root, n = CH[(["Am", "F", "Dm", "E"] if tone == "dark" else ["C", "Am", "F", "G"])[i % 4]]
        t = i * 4 * B
        d = ax(4.4 * B)
        add(
            mus,
            sum(
                (
                    np.sin(2 * np.pi * hz(m) * d * q) * g
                    for m, g in ((root - 12 if tone == "dark" else root, 0.5), *((x, 0.16) for x in n))
                    for q in (0.998, 1.002)
                )
            )
            * np.sin(np.pi * np.minimum(1, d / (4.4 * B))) ** 0.6,
            t - 0.2 * B,
            0.42,
        )
        for b in range(8):
            if rng.random() < (0.45 if tone == "dark" else 0.7):
                add(mus, pluck(n[rng.integers(3)] + (24 if tone == "dark" else 12), 1.4), t + b * B / 2, 0.2)
        i += 1
    while tone == "bright" and i * 4 * B < D:
        root, n = CH[prog[i % 4]]
        t = i * 4 * B
        for b in range(4):
            add(
                mus,
                pluck(root + (7 if b == 2 else 0), 0.5) if b % 2 == 0 else sum((pluck(q, 0.22) for q in n)) * 0.33,
                t + b * B,
                0.55 if b % 2 == 0 else 0.75,
            )
            add(mus, hat, t + b * B, 0.05)
            add(mus, hat, t + (b + 0.5) * B, 0.035)
        for b, d in ((0, 1), (1, 0.5), (1.5, 0.5), (2, 1), (3, 0.9)):
            add(mus, lead(n[rng.integers(3)] + 12, d * B), t + b * B, 0.045)
        i += 1

    def whoosh(t, d=0.3, g=0.09):
        add(fx, band(d, 500, 3500) * np.sin(np.pi * ax(d) / d) ** 2, t, g)

    def thud(t):
        d = ax(0.4)
        add(
            fx,
            (np.sin(2 * np.pi * (85 * d - 45 * d * d)) + 0.3 * rng.standard_normal(len(d)) * np.exp(-d * 60))
            * np.exp(-d * 13),
            t,
            0.6,
        )

    def boing(t):
        d = ax(0.28)
        add(
            fx,
            np.sin(2 * np.pi * np.cumsum(260 + 460 * (d / 0.28) ** 0.6 + 25 * np.sin(2 * np.pi * 22 * d)) / R)
            * np.exp(-d * 8),
            t,
            0.11,
        )

    def ding(t):
        for j, m in enumerate((84, 88, 91, 96)):
            add(
                fx,
                sum((np.sin(2 * np.pi * hz(m) * k * ax(0.7)) / k**2 for k in (1, 2, 3))) * np.exp(-ax(0.7) * 7),
                t + j * 0.055,
                0.05,
            )

    def step(t, g):
        d = ax(0.07)
        add(
            fx,
            (np.sin(2 * np.pi * (130 - 500 * d) * d) + 0.5 * band(0.07, 300, 2500)[: len(d)] * 0.5) * np.exp(-d * 60),
            t,
            g * 1.6,
        )

    def sting(t):
        d = ax(0.5)
        add(fx, sum((np.sin(2 * np.pi * hz(m) * d * (1 - 0.03 * d)) for m in (50, 56, 62))) * np.exp(-d * 6), t, 0.07)

    def pop(t):
        d = ax(0.1)
        add(fx, np.sin(2 * np.pi * np.cumsum(380 + 3000 * d) / R) * np.exp(-d * 28), t, 0.2)

    for j, q in enumerate(sb["scenes"]):
        t = q["t0"]
        if j:
            whoosh(t - 0.1, 0.25, 0.05)
        if q["action"] == "fall":
            whoosh(t, 0.35, 0.12)
            thud(t + 0.32)
        if q["action"] == "run":
            whoosh(t + 0.1, 0.6, 0.13)
        if q["action"] in ("cheer", "dance", "jump_back"):
            boing(t + 0.1)
        if q["action"] in ("walk", "run", "sneak"):
            for v, g in [dict(walk=(0.35, 0.1), run=(0.185, 0.16), sneak=(0.6, 0.05))[q["action"]]]:
                for i in range(int((q["dur"] - 0.2) / v)):
                    step(t + 0.1 + i * v, g)
        for x in q["things"]:
            pop(t + x["t"])
            if x["move"] in ("comes_closer", "walks_past", "flies"):
                whoosh(t + x["t"], 0.6, 0.08)
            if x["move"] == "drops_in":
                whoosh(t + x["t"], 0.24, 0.09)
                thud(t + x["t"] + 0.24)
        if q["emotion"] == "shocked":
            sting(t + 0.02)
        if q["emotion"] == "happy" or q["emotion"] == "proud":
            if j % 2:
                ding(t + 0.3)
        if q["air"] == "rain":
            add(fx, band(q["dur"], 900, 9000), t, 0.016)
        if q["air"] in ("leaves", "fog", "snow"):
            add(fx, band(q["dur"], 150, 900) * (0.6 + 0.4 * np.sin(ax(q["dur"]) * 1.7)), t, 0.02)
    for k in sb["shots"]:
        if k["since"]:
            whoosh(k["t0"] - 0.07, 0.16, 0.07)
            if k["kind"] == "insert":
                thud(k["t0"] + 0.02)
    for t, a in lines:
        loud = a[np.abs(a) > 0.02]
        if len(loud):
            add(vo, a / np.sqrt((loud**2).mean()) * 0.19, t)
    e = np.convolve(np.abs(vo), np.ones(R // 6) / (R // 6), "same")
    duck = 1 - 0.74 * np.clip(e / 0.05, 0, 1)
    F = np.fft.rfft(mus)
    f = np.maximum(np.fft.rfftfreq(N, 1 / R), 1)
    mus = np.fft.irfft(F * (1 - 0.5 * np.exp(-(np.log2(f / 2800) ** 2))), N)
    x = (mus * 0.36 * duck + fx * 0.8 * (0.6 + 0.4 * duck) + vo) * np.clip((D - np.arange(N) / R) / 0.4, 0, 1)
    x = x * 0.8 / np.abs(x).max()
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(R)
        w.writeframes((x * 32767).astype("<i2").tobytes())
    return sb
