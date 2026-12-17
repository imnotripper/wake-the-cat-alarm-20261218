#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat — a program-drawn sight gag.

A red alarm clock is giving it everything it has: leaning in with a
megaphone pressed toward the cat's ear, a cymbal in its other hand, bells
rattling, sweat flying, legs running on the spot.  The orange cat, loafed
on a teal cushion with one paw clamped over its ear, is dreaming about a
fish.  The floor tells the rest of the story: a dropped cymbal, a tipped
bucket in its own puddle, and a snapped-off wind-up key.  No text — the
joke has to read at thumbnail size.

Rendered by a small stdlib-only rasterizer (no third-party packages: the
grading image is a bare Python) at 2x and downscaled to exactly
1024x1024 so the outlines stay smooth.  Writes entry.png into
$MAKEFUN_OUTPUT_DIR (default /output), where the grader looks for it.
"""

import math
import os
import struct
import zlib

S = 2  # supersampling factor; final image is 1024x1024
W = 1024 * S

INK = (37, 32, 56)
BG_TOP = (24, 30, 68)
BG_BOT = (52, 44, 96)
FLOOR = (58, 42, 78)
RUG = (122, 59, 94)
RUG_IN = (146, 78, 112)
MOON = (250, 232, 170)
STAR = (214, 224, 255)
RED = (232, 67, 79)
RED_DARK = (178, 38, 54)
CREAM = (255, 243, 214)
GOLD = (255, 201, 60)
GOLD_DARK = (224, 156, 32)
CAT = (245, 154, 60)
CAT_DARK = (201, 106, 30)
CAT_CREAM = (255, 226, 178)
PINK = (242, 139, 130)
NOSE = (226, 96, 110)
TEAL = (46, 168, 160)
TEAL_DARK = (28, 122, 118)
TEAL_LT = (110, 205, 196)
MEGA = (255, 201, 60)
MEGA_IN = (84, 62, 92)
SOUND = (255, 226, 130)
SWEAT = (140, 205, 250)
BUBBLE = (44, 52, 104)
BUBBLE_RIM = (190, 205, 250)
FISH = (120, 205, 230)
WATER = (110, 180, 235)
WHITE = (255, 253, 248)


def sc(v):
    return v * S


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Canvas:
    """A tiny RGB rasterizer over a bytearray, coordinates in 1024-space."""

    def __init__(self):
        self.px = bytearray(W * W * 3)
        for y in range(W):
            t = y / (W - 1)
            self.span(y, 0, W - 1, lerp(BG_TOP, BG_BOT, t))

    def span(self, y, x0, x1, color):
        if y < 0 or y >= W:
            return
        x0 = max(0, int(x0))
        x1 = min(W - 1, int(x1))
        if x1 < x0:
            return
        i = (y * W + x0) * 3
        self.px[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(int(sc(y0)), int(sc(y1))):
            self.span(y, sc(x0), sc(x1), color)

    def ellipse(self, cx, cy, rx, ry, color, outline=None, lw=5):
        if outline is not None:
            self.ellipse(cx, cy, rx + lw, ry + lw, outline)
        for yy in range(int(sc(cy - ry)), int(sc(cy + ry)) + 1):
            dy = (yy / S - cy) / ry
            if abs(dy) > 1:
                continue
            dx = rx * math.sqrt(1 - dy * dy)
            self.span(yy, sc(cx - dx), sc(cx + dx), color)

    def circle(self, cx, cy, r, color, outline=None, lw=5):
        self.ellipse(cx, cy, r, r, color, outline, lw)

    def ellipse_rot(self, cx, cy, rx, ry, deg, color, outline=None, lw=5):
        if outline is not None:
            self.ellipse_rot(cx, cy, rx + lw, ry + lw, deg, outline)
        a = math.radians(deg)
        ca, sa = math.cos(a), math.sin(a)
        ext = math.sqrt(rx * rx + ry * ry)
        for yy in range(int(sc(cy - ext)), int(sc(cy + ext)) + 1):
            y = yy / S - cy
            run = None
            for xx in range(int(sc(cx - ext)), int(sc(cx + ext)) + 1):
                x = xx / S - cx
                u = (x * ca + y * sa) / rx
                v = (-x * sa + y * ca) / ry
                inside = u * u + v * v <= 1
                if inside and run is None:
                    run = xx
                elif not inside and run is not None:
                    self.span(yy, run, xx - 1, color)
                    run = None
            if run is not None:
                self.span(yy, run, int(sc(cx + ext)), color)

    def poly(self, points, color, outline=None, lw=5):
        ys = [p[1] for p in points]
        for yy in range(int(sc(min(ys))), int(sc(max(ys))) + 1):
            y = yy / S
            nodes = []
            n = len(points)
            for i in range(n):
                x1, y1 = points[i]
                x2, y2 = points[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.span(yy, sc(nodes[i]), sc(nodes[i + 1]), color)
        if outline is not None:
            n = len(points)
            for i in range(n):
                self.line(points[i], points[(i + 1) % n], lw, outline)

    def stamp(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def line(self, p1, p2, width, color):
        x1, y1 = p1
        x2, y2 = p2
        dist = math.hypot(x2 - x1, y2 - y1)
        steps = max(1, int(dist / max(1.0, width / 3)))
        for i in range(steps + 1):
            t = i / steps
            self.stamp(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                       width / 2, color)

    def arc(self, cx, cy, rx, ry, a0, a1, width, color):
        sweep = abs(a1 - a0)
        steps = max(2, int(sweep * max(rx, ry) / 90))
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            self.stamp(cx + rx * math.cos(a), cy + ry * math.sin(a),
                       width / 2, color)

    def rounded_rect(self, x0, y0, x1, y1, r, color, outline=None, lw=5):
        if outline is not None:
            self.rounded_rect(x0 - lw, y0 - lw, x1 + lw, y1 + lw,
                              r + lw, outline)
        self.rect(x0 + r, y0, x1 - r, y1, color)
        self.rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, color)

    def sparkle(self, cx, cy, r, color):
        pts = []
        for i in range(8):
            a = math.pi / 4 * i - math.pi / 2
            rad = r if i % 2 == 0 else r * 0.32
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        self.poly(pts, color)

    def drop(self, cx, cy, r, color, deg=0):
        a = math.radians(deg)
        tip = (cx + 1.9 * r * math.sin(a), cy - 1.9 * r * math.cos(a))
        left = (cx - r * math.cos(a), cy - r * math.sin(a))
        right = (cx + r * math.cos(a), cy + r * math.sin(a))
        self.poly([tip, left, right], color)
        self.circle(cx, cy, r, color)

    def spiral(self, cx, cy, r0, turns, width, color):
        steps = 90
        prev = None
        for i in range(steps + 1):
            t = i / steps
            a = turns * 2 * math.pi * t
            r = r0 * (1 - 0.75 * t)
            p = (cx + r * math.cos(a), cy + r * 0.55 * math.sin(a))
            if prev is not None:
                self.line(prev, p, width, color)
            prev = p


def draw():
    c = Canvas()

    # --- night sky: stars, crescent moon -------------------------------
    for x, y, r in ((90, 90, 13), (210, 150, 9), (350, 70, 11),
                    (640, 90, 10), (740, 180, 8), (120, 250, 8),
                    (430, 190, 8), (960, 90, 11), (60, 380, 7)):
        c.sparkle(x, y, r, STAR)
    c.circle(505, 118, 56, MOON)
    c.circle(535, 100, 50, lerp(BG_TOP, BG_BOT, 0.10))

    # --- floor and rug --------------------------------------------------
    c.rect(0, 772, 1024, 1024, FLOOR)
    c.line((0, 772), (1024, 772), 6, INK)
    c.ellipse(512, 872, 470, 112, RUG, INK, 5)
    c.ellipse(512, 872, 392, 84, RUG_IN)
    c.ellipse(512, 872, 300, 58, RUG)
    for x in (180, 844):
        c.circle(x, 872, 8, RUG_IN)

    # --- the cat's cushion ----------------------------------------------
    c.ellipse(695, 852, 300, 42, (44, 32, 62))
    c.rounded_rect(425, 648, 968, 848, 78, TEAL, INK, 6)
    c.rounded_rect(452, 672, 941, 824, 60, TEAL_LT)
    c.rounded_rect(478, 694, 915, 802, 46, TEAL)
    for x, y in ((520, 730), (620, 712), (880, 726), (790, 780),
                 (540, 788), (905, 782)):
        c.circle(x, y, 9, TEAL_LT)
    for x, y in ((452, 848), (941, 848)):
        c.circle(x, y, 10, GOLD, INK, 4)

    # --- alarm clock: legs running on the spot --------------------------
    for x in (104, 132):
        c.line((x, 806), (x - 30, 806), 8, SOUND)
    c.line((195, 665), (150, 770), 26, RED_DARK)
    c.line((315, 665), (380, 745), 26, RED_DARK)
    c.ellipse_rot(138, 792, 52, 24, -12, INK)
    c.ellipse_rot(138, 784, 52, 20, -12, GOLD)
    c.ellipse_rot(398, 768, 52, 24, 14, INK)
    c.ellipse_rot(398, 760, 52, 20, 14, GOLD)

    # --- alarm clock: left arm with a cymbal ----------------------------
    c.line((105, 545), (62, 496), 26, RED_DARK)
    c.circle(60, 492, 20, CREAM, INK, 4)
    c.ellipse_rot(84, 456, 68, 21, -18, GOLD, INK, 5)
    c.ellipse_rot(84, 448, 28, 11, -18, GOLD_DARK)
    c.arc(84, 456, 96, 50, 158, 230, 8, SOUND)

    # --- alarm clock: right arm reaching for the megaphone --------------
    c.line((400, 545), (468, 492), 26, RED_DARK)
    c.circle(472, 490, 20, CREAM, INK, 4)

    # --- alarm clock: bells, hammer, body -------------------------------
    c.line((185, 385), (150, 338), 16, INK)
    c.line((330, 385), (368, 338), 16, INK)
    c.ellipse_rot(142, 322, 80, 50, -28, GOLD, INK, 6)
    c.ellipse_rot(378, 322, 80, 50, 28, GOLD, INK, 6)
    c.arc(124, 306, 46, 26, 150, 250, 9, CREAM)
    c.arc(396, 306, 46, 26, 290, 30, 9, CREAM)
    c.line((258, 368), (258, 316), 12, INK)
    c.circle(258, 304, 21, RED, INK, 5)
    for cx, a0, a1 in ((142, 140, 240), (378, 300, 40)):
        c.arc(cx, 322, 110, 80, a0, a1, 8, SOUND)
    c.circle(258, 528, 188, RED, INK, 7)
    c.circle(258, 528, 146, CREAM, INK, 5)
    for i in range(12):
        a = math.radians(i * 30)
        r1, r2 = (118, 136) if i % 3 == 0 else (126, 136)
        c.line((258 + r1 * math.cos(a), 528 + r1 * math.sin(a)),
               (258 + r2 * math.cos(a), 528 + r2 * math.sin(a)),
               9 if i % 3 == 0 else 6, INK)

    # clock face: squeezed eyes, angled brows, shouting mouth
    c.line((168, 478), (208, 502), 13, INK)
    c.line((208, 502), (168, 526), 13, INK)
    c.line((348, 478), (308, 502), 13, INK)
    c.line((308, 502), (348, 526), 13, INK)
    c.line((160, 452), (216, 472), 12, INK)
    c.line((356, 452), (300, 472), 12, INK)
    c.ellipse(258, 592, 44, 54, (120, 30, 44), INK, 5)
    c.ellipse(258, 618, 30, 24, PINK)
    c.ellipse(258, 556, 36, 16, WHITE)
    c.ellipse(150, 572, 26, 15, PINK)
    c.ellipse(366, 572, 26, 15, PINK)
    # sweat flying off the effort
    for x, y, r, d in ((62, 470, 15, -50), (92, 560, 12, -75),
                       (452, 420, 13, 55), (430, 610, 11, 80),
                       (258, 238, 12, 0)):
        c.drop(x, y, r, SWEAT, d)

    # --- the cat: loaf body, stripes, belly ----------------------------
    c.ellipse(692, 642, 268, 166, CAT, INK, 7)
    c.ellipse(672, 712, 172, 84, CAT_CREAM)
    for x, y in ((500, 540), (580, 518), (660, 510)):
        c.line((x, y), (x + 14, y + 52), 15, CAT_DARK)
    # tail curled round the front, ink-outlined so it reads over the belly
    c.arc(838, 720, 150, 88, -16, 165, 58, INK)
    c.arc(838, 720, 150, 88, -16, 165, 46, CAT)
    for a in (30, 64, 98):
        rad = math.radians(a)
        x = 838 + 150 * math.cos(rad)
        y = 720 + 88 * math.sin(rad)
        c.line((x - 8, y - 18), (x + 8, y + 18), 12, CAT_DARK)
    # front paw dangling over the cushion edge
    c.ellipse_rot(548, 768, 34, 66, 14, CAT, INK, 5)
    c.ellipse_rot(548, 818, 36, 26, 14, CAT_CREAM, INK, 4)
    for dx in (-14, 0, 14):
        c.line((548 + dx, 806), (548 + dx, 826), 5, CAT_DARK)

    # --- the cat: head, ears, blissful face -----------------------------
    c.poly([(862, 408), (900, 292), (946, 414)], CAT, INK, 6)
    c.poly([(882, 392), (902, 328), (924, 396)], PINK)
    c.poly([(706, 398), (642, 452), (706, 490)], CAT, INK, 6)
    c.poly([(694, 420), (662, 448), (696, 466)], PINK)
    c.circle(798, 508, 150, CAT, INK, 7)
    for x in (742, 798, 854):
        c.line((x, 368), (x, 402), 13, CAT_DARK)
    c.ellipse(798, 578, 86, 62, CAT_CREAM)
    # closed, contented eyes
    c.arc(726, 512, 36, 24, 12, 168, 11, INK)
    c.arc(872, 512, 36, 24, 12, 168, 11, INK)
    # nose and a tiny satisfied mouth
    c.ellipse(798, 558, 17, 12, NOSE, INK, 4)
    c.arc(782, 572, 17, 14, 8, 160, 7, INK)
    c.arc(814, 572, 17, 14, 20, 172, 7, INK)
    c.ellipse(688, 566, 28, 16, PINK)
    c.ellipse(908, 566, 28, 16, PINK)
    # whiskers
    for y0, y1 in ((548, 536), (572, 572), (596, 608)):
        c.line((712, y0), (648, y1), 6, CREAM)
        c.line((890, y0), (968, y1), 6, CREAM)

    # --- megaphone, pressed toward the cat's ear (over the body) -------
    c.line((428, 532), (466, 498), 24, RED_DARK)
    c.poly([(440, 396), (600, 342), (600, 542), (440, 488)], MEGA, INK, 6)
    c.poly([(440, 396), (488, 380), (488, 504), (440, 488)], RED)
    c.line((488, 380), (488, 504), 6, INK)
    c.ellipse(600, 442, 44, 102, CREAM, INK, 6)
    c.ellipse(605, 442, 28, 82, MEGA_IN)
    c.line((464, 488), (464, 540), 16, INK)
    c.circle(466, 492, 19, CREAM, INK, 4)
    # sound arcs bursting past the paw, above and below it
    for r in (86, 124, 162):
        c.arc(618, 442, r, r * 1.14, -62, -20, 11, SOUND)
    for r in (86, 120):
        c.arc(618, 442, r, r * 1.14, 34, 64, 11, SOUND)

    # the punchline: one paw clamped firmly over the near ear
    c.ellipse_rot(668, 472, 74, 42, -32, CAT, INK, 6)
    c.ellipse_rot(640, 492, 40, 26, -32, CAT_CREAM)
    for dx in (-22, 0, 22):
        c.line((668 + dx, 446), (656 + dx, 478), 6, CAT_DARK)

    # --- dream bubbles: the cat is dreaming of a fish -------------------
    c.circle(966, 348, 15, BUBBLE, BUBBLE_RIM, 5)
    c.circle(968, 282, 24, BUBBLE, BUBBLE_RIM, 5)
    c.circle(872, 168, 72, BUBBLE, BUBBLE_RIM, 6)
    c.poly([(902, 168), (942, 138), (942, 198)], FISH, INK, 4)
    c.ellipse_rot(856, 168, 52, 32, 0, FISH, INK, 4)
    c.poly([(850, 140), (872, 116), (884, 142)], FISH, INK, 4)
    c.circle(830, 158, 7, INK)
    c.arc(852, 168, 22, 24, 110, 250, 6, INK)
    c.circle(806, 196, 6, BUBBLE_RIM)
    c.circle(790, 176, 4, BUBBLE_RIM)

    # --- failed props on the floor --------------------------------------
    # dropped cymbal
    c.ellipse(168, 912, 96, 26, GOLD, INK, 5)
    c.ellipse(168, 900, 40, 17, GOLD_DARK, INK, 4)
    c.circle(168, 894, 10, INK)
    # tipped bucket in its own puddle
    c.ellipse(402, 928, 118, 24, WATER)
    c.ellipse(402, 928, 72, 14, SWEAT)
    c.poly([(330, 856), (428, 838), (446, 916), (352, 928)], TEAL, INK, 6)
    c.ellipse_rot(382, 850, 52, 15, -10, TEAL_DARK, INK, 4)
    c.arc(388, 884, 58, 40, 180, 330, 8, INK)
    for x, y in ((300, 906), (512, 918), (468, 946)):
        c.drop(x, y, 9, SWEAT, 0)
    # the clock's wind-up key, snapped off in the struggle
    c.line((596, 922), (668, 906), 13, GOLD_DARK)
    c.ellipse_rot(692, 892, 34, 20, -38, GOLD, INK, 5)
    c.ellipse_rot(700, 922, 34, 20, 30, GOLD, INK, 5)
    c.circle(668, 906, 13, GOLD, INK, 4)
    # a sprung spring, for good measure
    c.spiral(838, 922, 52, 2.5, 8, SWEAT)

    return c


def downscale(canvas):
    """Box-average the 2x canvas down to 1024x1024 RGB rows."""
    src = canvas.px
    rows = []
    stride = W * 3
    for y in range(1024):
        top = (2 * y) * stride
        bot = top + stride
        row = bytearray(1024 * 3)
        for x in range(1024):
            i = top + 6 * x
            j = bot + 6 * x
            o = 3 * x
            row[o] = (src[i] + src[i + 3] + src[j] + src[j + 3]) // 4
            row[o + 1] = (src[i + 1] + src[i + 4] +
                          src[j + 1] + src[j + 4]) // 4
            row[o + 2] = (src[i + 2] + src[i + 5] +
                          src[j + 2] + src[j + 5]) // 4
        rows.append(bytes(row))
    return rows


def write_png(path, rows):
    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    raw = b"".join(b"\x00" + row for row in rows)
    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(raw, 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), downscale(draw()))


if __name__ == "__main__":
    main()
