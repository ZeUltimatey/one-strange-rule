"""Cuts a story into camera shots."""

from . import people as P
from . import places as Q

SIZE = dict(
    wide=(22.0, 8.0, 3.0, 46),
    full=(14.5, 5.4, 2.7, 45),
    medium=(10.2, 0.6, -1.25, 42),
    close=(7.2, 0.1, -1.35, 36),
    low=(9.5, 1.1, -0.9, 48),
    insert=(5.0, 1.6, 0.0, 36),
)


def shoot(story):
    """Cuts every line into shots of about two seconds, always with another size and angle than the shot before."""
    out = []
    angles = [0.42, -0.5, 0.1, -0.22, 0.62, -0.66, 0.28, -0.36]
    index = 0
    moves = ("push", "orbit", "pull", "crane", "push", "orbit2")
    for line in story["scenes"]:
        length, number = (line["dur"], line["n"])
        first = line["framing"] if line["main"] != "everybody" else "wide"
        count = 1 if length < 2.3 else 2 if length < 4.7 else 3
        for x in line["things"]:
            x["t"] = round(min(length - 0.5, max(0.05, (length - 0.4) * x["word"])), 3)
        cuts = [length * j / count for j in range(count)]
        order = {
            "wide": ("wide", "medium", "full"),
            "full": ("full", "close", "wide"),
            "medium": ("medium", "full", "close"),
            "close": ("close", "full", "medium"),
        }[first]
        hand = [
            x for x in line["things"] if x["id"] in P.HAND and x["id"] not in ("balloon", "umbrella", "sign", "broom")
        ]
        if line["thing"] in P.FLOOR:
            order = ("medium", "full", "wide") if first == "close" else ("full", "medium", "wide")
        if number == 0:
            order = ("open", "sign", "medium")
            count = 2 if length < 4.4 else 3
            cuts = [0, min(2.3, length * 0.5), length * 0.76][:count]
        for j, at in enumerate(cuts):
            end = cuts[j + 1] if j + 1 < len(cuts) else length
            size = order[j]
            if hand and j == len(cuts) - 1 and j and (line["main"] != "everybody"):
                size = "insert"
            if out and out[-1]["kind"] == size:
                size = {"wide": "full", "full": "medium", "medium": "close", "close": "low"}.get(size, "full")
            if (
                size == "close"
                and line["action"]
                in ("walk", "run", "sneak", "bow", "dance", "fall", "panic", "cheer", "jump", "float")
                and (line["main"] != "everybody")
            ):
                size = "medium" if out and out[-1]["kind"] != "medium" else "wide"
            if size == "medium" and (not number % 4) and number:
                size = "low"
            if size == "low" and line["place"] in Q.IN:
                size = "medium" if out[-1]["kind"] != "medium" else "full"
            hits = [x["t"] - at + 0.24 for x in line["things"] if x["move"] == "drops_in" and at <= x["t"] < end] + (
                [0.4] if line["action"] == "fall" and (not j) else []
            )
            out.append(
                dict(
                    n=number,
                    t0=round(line["t0"] + at, 3),
                    dur=round(end - at, 3),
                    since=round(at, 3),
                    kind=size,
                    az=angles[index % 8],
                    move=moves[index % 6],
                    hits=hits,
                )
            )
            index += 1
    story["shots"] = out
    return []
