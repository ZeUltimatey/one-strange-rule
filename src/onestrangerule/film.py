"""Puts the story on stage: who stands where, what they do, and where the camera is, for any moment of the video."""

import math
import random

import cairo
import numpy as np

from . import people as P
from . import places as Q
from .blocks import FONT, Bag, H, Stage, W, board, mv, rx, ry, rz, sc, sm
from .cutting import SIZE

FPS = 30

ACT = {
    "walk by": "walk",
    "stare": "stare",
    "run away": "run",
    "cheer": "cheer",
    "laugh": "laugh",
    "sleep": "sleep",
    "point": "point",
    "panic": "panic",
    "bow": "bow",
    "cry": "cry",
}

FEEL = {
    "cheer": "happy",
    "laugh": "happy",
    "run away": "scared",
    "panic": "scared",
    "cry": "sad",
    "stare": "calm",
    "point": "shocked",
}


class Film:
    """Draws any moment of a finished storyboard with frame()."""

    def __init__(self, sb):
        self.sb = sb
        self.dur = sb["duration"]
        self.st = Stage()
        seed = sb["seed"]
        self.st.sign = self.st.texture(board(sb["sign"]))
        self.lamps = {}
        self.signs = {}
        self.hero = P.folk(sb["hero"], seed, P.SHIRT[seed % 6])
        self.cast = {
            k: dict(self.hero) if v == "twin" else P.folk(v.strip("*"), seed + 7 * i + 3)
            for i, (k, v) in enumerate(sb["cast"].items())
        }
        self.crowd = [P.folk(P.KINDS[(i * 5 + seed) % 6], seed + i * 13) for i in range(18)]
        w = sb["wears"]
        for i, L in enumerate(self.crowd):
            L["wear"] = w
        for k, L in self.cast.items():
            L["wear"] = "nothing" if sb["cast"][k] == "twin" or sb["cast"][k][-1] == "*" else w
        for q in sb["scenes"]:
            k = (q["place"], q["time"])
            if k not in self.lamps:
                b, self.lamps[k] = Q.build(*k, seed, True)
                self.signs[k] = b.faces
                self.st.keep(k, b)

    def close(self):
        self.st.c.release()

    def look(self, who, n):
        return self.hero if who == "me" else self.cast.get(who) or self.crowd[(n * 5 + 1) % 18]

    def spots(self, q):
        """Where the other people of the town stand."""
        r = random.Random(f"{self.sb['seed']}{q['place']}")
        if q["place"] == "classroom":
            return [(x, z - 0.35) for z in (-6, -1.6, 2.8) for x in (-5.2, 5.2, -9.2, 9.2)][:10]
        if q["place"] in Q.IN and (q["crowd"] == "stare" or q["main"] == "everybody") and (q["place"] != "town hall"):
            return [
                (-2.6, -4.4),
                (-0.3, -5.8),
                (2.3, -4.6),
                (4.6, -6.2),
                (6.6, -4.0),
                (1.2, -7.6),
                (-1.4, -7.4),
                (3.6, -8.2),
                (-7.6, -2.6),
            ]
        if q["place"] in Q.IN:
            return [(-5.5, -4.5), (5.4, -5), (-8.2, -1.5), (8, -2.2), (-3.4, -7.2)][
                : 3 if q["place"] in ("home", "bedroom", "basement") else 5
            ]
        return [
            ((i % 9 - 4) * 2.7 + r.uniform(-0.7, 0.7), (-3.1 if i < 9 else -5.9) + r.uniform(-0.7, 0.7))
            for i in range(18)
        ]

    def frame(self, now):
        story = self.sb
        i = max([j for j, x in enumerate(story["shots"]) if now >= x["t0"] - 1e-06] or [0])
        shot = story["shots"][i]
        line = story["scenes"][shot["n"]]
        shot_time = now - shot["t0"]
        line_time = now - line["t0"]
        line_length = line["dur"]
        key = (line["place"], line["time"])
        inside = line["place"] in Q.IN
        bag = Bag()
        bag.faces += self.signs[key]
        event = line["event"]
        number = line["n"]
        side = -1 if number % 2 else 1
        mouth = self.mouth(now)
        group = line["main"] == "everybody"
        action = story["does"] if group and number == 0 else line["action"]
        spot = np.zeros(3)
        look = self.look(line["main"], number)
        mood = line["emotion"]
        yaw = 0.16 * side
        scale = 1.0
        if group:
            action = (
                story["does"] if line["crowd"] == "follow the rule" or action in ("stand", "look_around") else action
            )
        bed = action == "sleep" and (not group)
        if bed and line["place"] == "bedroom":
            spot = np.array((-5.4, 1.5, -6.8))
            yaw = 0
        elif bed:
            if inside:
                P.thing(bag, mv(0, 0, -1), "bed", 0)
            spot = np.array((0, 1.5 if inside else 0, -1))
            yaw = 0 if inside else 0.5
        speed = {"walk": 3.4, "run": 9.0, "sneak": 1.7}.get(action, 0)
        if speed and (not group) and (not line["other"]):
            lim = 3.0 if inside or line["place"] == "forest" else 5.5
            spot[0] = max(-lim, min(lim, (line_time - line_length / 2) * speed)) * side
            yaw = 1.05 * side
        if event == "hero grows huge" and (not group):
            scale = 1 + 2.2 * sm(line_time, 0.2, min(line_length, 2.2))
        if event == "hero shrinks" and (not group):
            scale = 1 - 0.72 * sm(line_time, 0.2, min(line_length, 1.8))
        if action == "sit" and look["kind"] == "mayor" and (line["place"] == "town hall"):
            spot = np.array((0, 1.95, -7.2))
            yaw = 0.0
        focus_spot = spot.copy()
        head = look["k"] * 4.55 * scale
        big = line["thing"] in ("car", "bus", "statue", "clock tower", "clock", "piano") and line["thing"] in P.FLOOR
        other = None if group else line["other"]
        hand = line["thing"] if line["thing"] in P.HAND else None
        shown = (
            not line["things"]
            or (line["thing"] in P.FLOOR and event != "it falls from the sky")
            or line_time >= line["things"][0]["t"] - 0.15
        )
        hand = hand if shown else None
        floats = event == "everyone floats"
        if not group:
            if other:
                spot = spot + np.array((-1.75 * side, 0, 0))
                yaw = 0.8 * side
            elif hand and action in ("stand", "talk", "think", "look_around", "stare", "freeze"):
                action = "hold"
            if shot["kind"] == "insert":
                action = "hold"
            place = mv(*spot) @ ry(yaw) @ sc(scale)
            who = line["main"] == "me"
            wear = look["wear"] if not who else "nothing"
            if hand and wear in P.HAND:
                wear = "nothing"
            if (
                action == "cry"
                and wear == "balloon"
                or (
                    action in ("cry", "hide", "think", "knock", "whisper")
                    and wear in ("umbrella", "pillow", "book", "clock", "sign")
                )
            ):
                wear = "nothing"
            if action == "sleep" and wear in ("pillow", "balloon", "umbrella", "lantern", "candle", "sign"):
                wear = "nothing"
            P.draw(
                bag,
                place,
                look,
                "float" if floats else action,
                line_time,
                mood,
                mouth if action in ("talk", "whisper") and (who or not other) else 0,
                line_length,
                hand,
                wear=wear,
            )
        if other:
            other_look = self.look(other, number + 3)
            other_spot = focus_spot + np.array((1.75 * side, 0, -0.1))
            enter = (
                (1 - sm(line_time, 0, 0.45)) * 3
                if number and line["other_action"] not in ("sleep", "sit") and (number % 3 == 0)
                else 0
            )
            P.draw(
                bag,
                mv(other_spot[0] + enter * side, 0, other_spot[2]) @ ry(-0.8 * side),
                other_look,
                "walk" if enter > 0.1 else "float" if floats else line["other_action"],
                line_time + 0.4,
                line["other_emotion"],
                mouth if action not in ("talk", "whisper") and line["other_action"] in ("talk", "whisper") else 0,
                line_length,
                wear="nothing" if other == "me" else None,
            )
            head = max(head, other_look["k"] * 4.55)
        thing_at = None
        if line["thing"] in P.FLOOR and shown and (not (line["thing"] == "bed" and bed)):
            z = -6.2 if line["thing"] in ("clock tower", "bus") else -4.2 if big else -1.3
            x = {"hole": 2.6, "door": 2.9, "fire": 2.8, "dog": 2.3, "cat": 2.1, "bird": 1.7}.get(
                line["thing"], 3.3
            ) * -side
            z = 1.0 if line["thing"] in ("hole", "dog", "cat") else z
            x = x if not other else 0
            z = z if not other else -3.4
            v = line_time - (line["things"][0]["t"] if line["things"] else -9)
            y = 0
            if event == "it falls from the sky":
                y = max(0, 26 * (1 - min(1, max(0, v) / 0.24) ** 2))
            grow = 1 if y or v > 0.3 else 0.6 + 0.4 * sm(v, -0.1, 0.2)
            thing_at = np.array((focus_spot[0] * 0.6 + x if not speed else x * 0.4, y, z))
            P.thing(
                bag,
                mv(*thing_at) @ ry(-0.35 * np.sign(x) if line["thing"] != "bed" else 0) @ sc(grow),
                line["thing"],
                now,
            )
        size = shot["kind"]
        hits = [shot_time - height for height in shot["hits"] if 0 <= shot_time - height < 0.45]
        progress = min(1, shot_time / max(0.1, shot["dur"]))
        angle = shot["az"] * (0.62 if inside else 1)
        focus = focus_spot.copy()
        dof = 0.0
        if size == "open":
            distance, height, aim, fov = (
                30 - 15.5 * sm(progress, -0.15, 1.0),
                13 - 7.6 * sm(progress, -0.1, 1),
                2.7,
                46,
            )
            angle = 0.34 - 0.34 * progress
        elif size == "sign":
            focus = np.array((-5.4, 0, -3.2) if line["place"] != "forest" else (-4.6, 0, -2.4))
            distance, height, aim, fov = (13.2 - 1.5 * progress, 4.2, 3.4, 42)
            angle = 0.3 - 0.12 * progress
        else:
            distance, height, aim, fov = SIZE[size]
            if size in ("medium", "close"):
                height += head
                aim += head
            if size == "low":
                aim += head
            if group:
                distance, aim = {"wide": (20, 2.6)}.get(size, (distance * 1.12, aim))
                focus = np.array((0, 0, -2.6))
            if other:
                distance *= {"close": 1.8, "medium": 1.5, "low": 1.45}.get(size, 1.08)
            if speed and (not other) and (size in ("medium", "close", "low")):
                angle += yaw * 0.62
            if size == "insert":
                focus = spot.copy()
                c_, s_ = (math.cos(yaw), math.sin(yaw))
                off = {"hold": (0, 1.75)}.get(action, (1.0, 0.9))
                focus += np.array((off[0] * c_ + off[1] * s_, 0, -off[0] * s_ + off[1] * c_)) * look["k"]
                aim = (2.9 if action == "hold" else 2.4) * look["k"]
                height = aim + 1.0
                angle = yaw + 0.25 * side
                dof = 0.8
            if bed:
                height += 4.2
                aim = 1.9
                focus = focus + np.array((0, 0, 0.6))
                distance *= 0.95
            if scale != 1:
                distance *= max(0.55, scale**0.85)
                height *= max(0.4, scale**0.4)
            if big and size in ("full", "wide"):
                focus = focus * 0.5 + np.array((thing_at[0], 0, thing_at[2])) * 0.5 if thing_at is not None else focus
                distance *= 1.2
                aim += 1.0
            elif thing_at is not None and size in ("medium", "close") and (shot["since"] == 0):
                focus = focus + np.array((thing_at[0] - focus[0], 0, 0)) * 0.35
                distance *= 1.25
            mv_ = shot["move"]
            distance *= {"push": 1.07 - 0.17 * progress, "pull": 0.9 + 0.16 * progress}.get(mv_, 1.0)
            angle += {"orbit": -0.13 + 0.26 * progress, "orbit2": 0.13 - 0.26 * progress}.get(mv_, 0)
            height += {"crane": 1.5 - 1.8 * progress}.get(mv_, 0) * (distance / 12)
            dof = max(dof, {"close": 0.85, "medium": 0.45, "low": 0.4}.get(size, 0))
        if (action == "float" or floats) and size not in ("open", "sign", "insert"):
            lift = 1.7 * sm(line_time, 0, 1.6) if not group else 1.5
            aim += lift
            height += lift * 0.7
            distance *= 1.08
        if inside:
            distance = min(distance, 16.5)
        punch = 1 - 0.07 * (1 - sm(shot_time, 0, 0.18)) if i else 1
        distance *= punch
        eye = focus + np.array((distance * math.sin(angle), height, distance * math.cos(angle)))
        target = focus + np.array((0, aim, 0))
        eye[1] = max(0.6, eye[1])
        if inside:
            eye[0] = max(-11.6, min(11.6, eye[0]))
        eye += np.array((0.05 * math.sin(now * 1.3), 0.04 * math.sin(now * 1.7 + 1), 0)) * distance * 0.09
        shake = sum((0.55 * (1 - v / 0.45) ** 2 * math.sin(v * 70) for v in hits)) + (
            0.16 * math.sin(now * 47) * sm(line_time, 0, 0.3) if event == "ground shakes" else 0
        )
        eye[1] += shake
        target[1] += shake * 0.7
        self.people(
            bag, line, now, line_time, number, focus_spot, eye, target, group, other, size, inside, floats, thing_at
        )
        dim = 0.62 if inside else 1
        lamps = self.lamps[key] + bag.lamps
        if event == "lights go out":
            v = sm(line_time, line_length * 0.45, line_length * 0.45 + 0.12)
            dim *= 1 - 0.86 * v
            lamps = lamps if v < 0.5 else bag.lamps
        self.air(bag, event, now, line_time, focus, eye)
        fade = sm(now, self.dur - 0.35, self.dur)
        raw = self.st.frame(
            key,
            bag,
            (eye, target, fov, 0),
            line["time"],
            (focus[0], 2, focus[2] - 3),
            lamps,
            fog=0.028 if event == "fog" else 0.01 if line["place"] == "forest" and line["time"] == "night" else 0,
            dark=fade,
            dof=dof,
            seed=story["seed"],
            dim=dim,
        )
        picture = np.frombuffer(raw, np.uint8).reshape(H, W, 4)[::-1].copy()
        self.caps(picture, now)
        return picture

    def people(
        self, bag, line, now, line_time, number, focus_spot, eye, target, group, other, size, inside, floats, thing_at
    ):
        crowd = line["crowd"]
        if crowd == "nobody" and (not group):
            return
        crowd_action = ACT.get(crowd)
        rule = crowd == "follow the rule" or (group and (not crowd_action))
        every = self.spots(line)
        ray = np.array((target[0] - eye[0], target[2] - eye[2]))
        reach = np.linalg.norm(ray)
        ray /= reach
        for index, (x, z) in enumerate(every):
            look = self.crowd[index]
            if (
                not group
                and look is self.look(line["main"], number)
                or (other and look is self.look(other, number + 3))
            ):
                continue
            action = crowd_action or (self.sb["does"] if self.sb["does"] not in ("stand",) else "walk")
            action = (
                action
                if not (rule and group and (line["action"] not in ("stand", "look_around", "walk")) and number)
                else line["action"]
            )
            yaw = 0.0
            y = 0.0
            mood = FEEL.get(crowd, "calm" if not group else line["emotion"])
            seat = line["place"] == "classroom"
            way = 1 if index % 2 else -1
            if action in ("walk", "run", "sneak") and (not seat):
                if inside:
                    action = "look_around" if action == "walk" else action
                speed = {"walk": 2.7, "run": 8.5, "sneak": 1.5}.get(action, 0)
                if speed:
                    span = 12.5
                    z -= 0 if group else 1.6
                    x = (
                        (x + span + way * speed * (now + index * 0.7)) % (2 * span) - span
                        if action != "run"
                        else x + way * speed * max(0, line_time - 0.04 * index)
                    )
                    yaw = 1.45 * way
                if speed and inside:
                    x = max(-11, min(11, x))
            elif crowd in ("stare", "point", "laugh", "cheer", "bow") and (not group):
                yaw = math.atan2(focus_spot[0] - x, focus_spot[2] - z)
            elif crowd in ("stare",) or action == "stare":
                yaw = math.atan2(eye[0] - x, eye[2] - z)
            else:
                yaw = 0.5 * math.sin(index * 2.1)
            if seat:
                yaw = yaw * 0.3
                if action not in ("cheer", "sleep", "stare"):
                    action = "sit"
                if action == "sleep":
                    action = "sit"
                    mood = "calm"
                if action == "sit":
                    y = 0.15
                else:
                    z -= 1.0 if z < 3 else 0
            offset = np.array((x - eye[0], z - eye[2]))
            along = offset @ ray
            side = abs(offset[0] * ray[1] - offset[1] * ray[0])
            moving = action in ("walk", "run", "sneak") and (not seat)
            if (
                along < 3.5
                or (
                    not moving
                    and (not group)
                    and (
                        along < reach + 0.8
                        and side < 1.9 + 0.1 * (reach - along)
                        or (side < 1.25 and along < reach + 6 and (size != "wide"))
                    )
                )
                or (not moving and (not group) and (math.hypot(x - focus_spot[0], z - focus_spot[2]) < 2.3))
                or (not moving and thing_at is not None and (math.hypot(x - thing_at[0], z - thing_at[2]) < 2.6))
                or (size == "sign" and along < reach + 2.5 and (side < 4.2))
            ):
                continue
            if size in ("close", "insert") and side > 6:
                continue
            pop = 1.0
            if line["event"] == "everyone vanishes":
                pop = 1 - sm(line_time, 0.35 + 0.05 * index, 0.55 + 0.05 * index)
            if pop < 0.05:
                continue
            wear = (
                look["wear"]
                if action != "sleep" or look["wear"] not in ("umbrella", "lantern", "candle", "sign", "balloon")
                else "nothing"
            )
            P.draw(
                bag,
                mv(x, y, z) @ ry(yaw) @ sc(pop),
                look,
                "float" if floats else action,
                now * (1 + 0.06 * (index % 5)) + index * 0.9 if action not in ("fall",) else line_time,
                mood,
                0.35 * abs(math.sin(now * 9 + index)) if action == "talk" else 0,
                wear=wear,
                gaze=None if action != "stare" else 0,
            )

    def air(self, bag, event, now, line_time, focus, eye):
        if event not in ("rain", "snow", "confetti"):
            return
        r = random.Random(9)
        count = {"rain": 330, "snow": 260, "confetti": 240}[event]
        I = np.eye(4)
        for i in range(count):
            x, z, o, v = (r.uniform(-15, 15) + focus[0], r.uniform(-14, 13) + focus[2], r.random(), r.uniform(0.8, 1.2))
            if math.hypot(x - eye[0], z - eye[2]) < 5:
                continue
            if event == "rain":
                bag.box(
                    I, x, 20 - (now * 26 * v + o * 20) % 20, z, 0.025, 0.55, 0.025, (0.72, 0.84, 1.0), r=0.01, em=0.35
                )
            elif event == "snow":
                bag.box(
                    I,
                    x + math.sin(now + i),
                    18 - (now * 3 * v + o * 18) % 18,
                    z,
                    *3 * (0.09,),
                    (1, 1, 1),
                    r=0.05,
                    em=0.5,
                )
            else:
                bag.box(
                    I,
                    x + 0.6 * math.sin(now * 2 + i),
                    18 - (now * 4.4 * v + o * 18) % 18,
                    z,
                    0.13,
                    0.02,
                    0.09,
                    P.SHIRT[i % 8],
                    r=0.01,
                    em=0.35,
                    rot=rx(now * 5 + i) @ rz(now * 3 + i),
                )

    def mouth(self, T):
        m = self.sb["mouth"]
        i = int(T * 24)
        return m[i] if 0 <= i < len(m) else 0

    def caps(self, im, T):
        """Two or three words at a time, big and in the middle of the lower half, clear of the buttons of the apps."""
        for ws, e in self.sb["chunks"]:
            if ws[0][1] <= T < e:
                S_ = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, 320)
                c = cairo.Context(S_)
                c.select_font_face(FONT, 0, 1)
                c.set_font_size(112)
                sp = c.text_extents(" ").x_advance
                tw = sum((c.text_extents(w).x_advance for w, _ in ws)) + sp * (len(ws) - 1)
                v = min(1, (T - ws[0][1]) / 0.12)
                k = min(1, 900 / tw) * (0.8 + 0.2 * (1 - (1 - v) ** 3))
                c.translate(540, 185)
                c.scale(k, k)
                x = -tw / 2
                for w, a in ws:
                    adv = c.text_extents(w).x_advance
                    c.move_to(x, 0)
                    c.text_path(w)
                    c.set_line_join(1)
                    c.set_source_rgb(0.05, 0.04, 0.08)
                    c.set_line_width(30)
                    c.stroke_preserve()
                    c.set_source_rgb(
                        *((1, 0.86, 0.16) if a <= T < a + 0.42 and w is [y for y, z in ws if z <= T][-1] else (1, 1, 1))
                    )
                    c.fill()
                    x += adv + sp
                S_.flush()
                o = np.ndarray((320, W, 4), np.uint8, S_.get_data())
                al = o[:, :, 3:4].astype(np.uint16)
                z = im[1130:1450]
                z[:] = (o + z * (255 - al) // 255).clip(0, 255).astype(np.uint8)
                return
