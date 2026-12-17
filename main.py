#!/usr/bin/env python3
"""The Halo Is Crooked, the Paw Is Guilty.

One close-up cartoon frame, drawn with the standard library only:
an orange cat sits squarely on a computer keyboard, caught mid-crime.
One paw is raised in a flat "wasn't me" denial, the other is still
planted on the keys, its tail rests on the big coral Enter key, and
the glowing monitor behind it is full of the gibberish it just typed
(plus one envelope already flying away as sent). A crooked halo sells
the innocent act. Writes a 1024x1024 PNG to /output/entry.png
(or $MAKEFUN_OUTPUT_DIR/entry.png when that is set).
"""
import math
import os
import random
import struct
import zlib

S = 2                      # supersample factor, downscaled at the end
W = 1024 * S
H = 1024 * S
canvas = bytearray(W * H * 3)


def put(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            canvas[i:i + 3] = bytes(color)
        else:
            for c in range(3):
                canvas[i + c] = int(canvas[i + c] * (1 - alpha)
                                    + color[c] * alpha)


def box(x0, y0, x1, y1):
    return (max(0, int(x0 * S)), max(0, int(y0 * S)),
            min(W - 1, int(x1 * S)), min(H - 1, int(y1 * S)))


def rect(x, y, w, h, color, alpha=1.0):
    x0, y0, x1, y1 = box(x, y, x + w, y + h)
    for yy in range(y0, y1 + 1):
        for xx in range(x0, x1 + 1):
            put(xx, yy, color, alpha)


def rrect(x, y, w, h, r, color, alpha=1.0):
    x0, y0, x1, y1 = box(x, y, x + w, y + h)
    for yy in range(y0, y1 + 1):
        fy = yy / S
        for xx in range(x0, x1 + 1):
            fx = xx / S
            cx = min(max(fx, x + r), x + w - r)
            cy = min(max(fy, y + r), y + h - r)
            if (fx - cx) ** 2 + (fy - cy) ** 2 <= r * r:
                put(xx, yy, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0, rot=0.0):
    reach = max(rx, ry)
    x0, y0, x1, y1 = box(cx - reach, cy - reach, cx + reach, cy + reach)
    cosr, sinr = math.cos(rot), math.sin(rot)
    for yy in range(y0, y1 + 1):
        fy = yy / S - cy
        for xx in range(x0, x1 + 1):
            fx = xx / S - cx
            u = fx * cosr + fy * sinr
            v = -fx * sinr + fy * cosr
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                put(xx, yy, color, alpha)


def ring(cx, cy, rx, ry, thick, color, alpha=1.0, rot=0.0,
         start=0.0, end=2 * math.pi):
    steps = max(24, int(abs(end - start) * max(rx, ry) / 3))
    prev = None
    cosr, sinr = math.cos(rot), math.sin(rot)
    for i in range(steps + 1):
        t = start + (end - start) * i / steps
        u, v = rx * math.cos(t), ry * math.sin(t)
        p = (cx + u * cosr - v * sinr, cy + u * sinr + v * cosr)
        if prev is not None:
            capsule(prev[0], prev[1], p[0], p[1], thick, color, alpha)
        prev = p


def capsule(xa, ya, xb, yb, thick, color, alpha=1.0):
    r = thick / 2
    x0, y0, x1, y1 = box(min(xa, xb) - r, min(ya, yb) - r,
                         max(xa, xb) + r, max(ya, yb) + r)
    dx, dy = xb - xa, yb - ya
    length2 = dx * dx + dy * dy or 1.0
    for yy in range(y0, y1 + 1):
        fy = yy / S
        for xx in range(x0, x1 + 1):
            fx = xx / S
            t = max(0.0, min(1.0, ((fx - xa) * dx + (fy - ya) * dy)
                             / length2))
            px, py = xa + t * dx, ya + t * dy
            if (fx - px) ** 2 + (fy - py) ** 2 <= r * r:
                put(xx, yy, color, alpha)


def poly(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    y0, y1 = box(0, min(ys), 0, max(ys))[1], box(0, min(ys), 0, max(ys))[3]
    n = len(points)
    for yy in range(y0, y1 + 1):
        fy = yy / S
        nodes = []
        for i in range(n):
            xa, ya = points[i]
            xb, yb = points[(i + 1) % n]
            if (ya <= fy < yb) or (yb <= fy < ya):
                nodes.append(xa + (fy - ya) * (xb - xa) / (yb - ya))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            xa = max(0, int(nodes[i] * S))
            xb = min(W - 1, int(nodes[i + 1] * S))
            for xx in range(xa, xb + 1):
                put(xx, yy, color, alpha)


def outline(points, thick, color, alpha=1.0):
    for i in range(len(points)):
        xa, ya = points[i]
        xb, yb = points[(i + 1) % len(points)]
        capsule(xa, ya, xb, yb, thick, color, alpha)


# palette
INK = (43, 32, 54)
NAVY_TOP = (34, 36, 74)
NAVY_BOT = (74, 48, 92)
DESK = (96, 58, 74)
DESK_DARK = (74, 42, 60)
FRAME = (38, 40, 64)
SCREEN = (16, 74, 84)
SCREEN_GLOW = (42, 150, 150)
MINT = (196, 245, 220)
WHITE = (255, 252, 244)
CORAL = (244, 96, 84)
GOLD = (250, 196, 74)
SLATE = (52, 54, 82)
KEY = (232, 226, 214)
KEY_DARK = (176, 170, 162)
KEY_BLUE = (108, 168, 220)
CAT = (246, 150, 56)
CAT_DARK = (214, 104, 36)
CAT_LIGHT = (252, 182, 96)
CREAM = (255, 236, 204)
PINK = (248, 138, 150)
GREEN = (64, 170, 110)


def background():
    for yy in range(H):
        t = yy / H
        color = tuple(int(NAVY_TOP[c] * (1 - t) + NAVY_BOT[c] * t)
                      for c in range(3))
        row = bytes(color) * W
        canvas[yy * W * 3:(yy + 1) * W * 3] = row
    rng = random.Random(7)
    for _ in range(46):                      # dim room bokeh
        ellipse(rng.uniform(0, 1024), rng.uniform(0, 640),
                rng.uniform(4, 15), rng.uniform(4, 15),
                (150, 160, 220), alpha=0.10)
    ellipse(700, 280, 430, 300, SCREEN_GLOW, alpha=0.16)   # screen glow
    poly([(0, 760), (1024, 700), (1024, 1024), (0, 1024)], DESK)
    poly([(0, 760), (1024, 700), (1024, 736), (0, 800)], DESK_DARK)


def monitor():
    ellipse(716, 742, 210, 26, INK, alpha=0.35)            # shadow
    rrect(688, 500, 56, 190, 14, FRAME)                    # stand neck
    ellipse(716, 706, 150, 30, FRAME)                      # stand foot
    rrect(438, 62, 556, 452, 34, FRAME)                    # bezel
    rrect(466, 90, 500, 396, 20, SCREEN)                   # screen
    rrect(466, 90, 500, 64, 20, (22, 96, 104))             # title bar
    for i, dot in enumerate((CORAL, GOLD, GREEN)):
        ellipse(500 + i * 40, 122, 13, 13, dot)
    rrect(640, 108, 290, 28, 14, (120, 210, 200), alpha=0.45)
    # gibberish the cat just typed: uneven mint word-bars, some coral
    rng = random.Random(42)
    y = 182
    while y < 448:
        x = 496 + rng.choice((0, 0, 26, 54))
        while x < 880:
            w = rng.uniform(26, 86)
            color = CORAL if rng.random() < 0.14 else MINT
            alpha = 0.95 if rng.random() < 0.8 else 0.55
            rrect(x, y, min(w, 928 - x), 17, 8, color, alpha=alpha)
            x += w + rng.uniform(14, 30)
        y += 42
    rrect(496, 452, 20, 26, 4, CORAL)                      # cursor block
    # one envelope already sent, flying off the top corner
    for i in range(3):
        capsule(918 - i * 34, 150 + i * 30, 876 - i * 34, 150 + i * 30,
                9, MINT, alpha=0.7 - i * 0.18)
    poly([(884, 66), (986, 66), (986, 140), (884, 140)], WHITE)
    outline([(884, 66), (986, 66), (986, 140), (884, 140)], 8, INK)
    poly([(884, 70), (935, 112), (986, 70)], (255, 214, 170))
    capsule(884, 72, 935, 114, 8, INK)
    capsule(986, 72, 935, 114, 8, INK)


def keyboard():
    ellipse(512, 962, 480, 52, INK, alpha=0.35)
    top_l, top_r = (86, 742), (946, 692)
    bot_r, bot_l = (992, 968), (36, 1000)
    poly([top_l, top_r, bot_r, bot_l], SLATE)
    outline([top_l, top_r, bot_r, bot_l], 10, INK)

    def lerp(a, b, t):
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

    def point(u, v):
        return lerp(lerp(top_l, top_r, u), lerp(bot_l, bot_r, u), v)

    rng = random.Random(11)
    for row in range(4):
        v0 = 0.07 + row * 0.225
        v1 = v0 + 0.175
        for col in range(12):
            u0 = 0.035 + col * 0.0785
            u1 = u0 + 0.066
            quad = [point(u0, v0), point(u1, v0),
                    point(u1, v1), point(u0, v1)]
            roll = rng.random()
            if row == 1 and col == 11:
                color = CORAL            # the big Enter key, tail's target
            elif roll < 0.10:
                color = KEY_BLUE
            elif roll < 0.22:
                color = GOLD
            else:
                color = KEY
            if row >= 2 and 5 <= col <= 7:
                color = KEY_DARK         # squashed flat under the cat
            poly(quad, color)
            outline(quad, 5, (120, 116, 128))
            cx = sum(p[0] for p in quad) / 4
            cy = sum(p[1] for p in quad) / 4
            if row == 1 and col == 11:   # return arrow on Enter
                capsule(cx + 16, cy - 12, cx + 16, cy + 6, 8, WHITE)
                capsule(cx + 16, cy + 6, cx - 14, cy + 6, 8, WHITE)
                poly([(cx - 26, cy + 6), (cx - 8, cy - 4),
                      (cx - 8, cy + 16)], WHITE)
            elif rng.random() < 0.75:    # key legend dash
                capsule(cx - 11, cy, cx + 11, cy, 7, (130, 126, 140))
    # spacebar, half hidden under the cat
    quad = [point(0.30, 0.945), point(0.72, 0.945),
            point(0.72, 1.0), point(0.30, 1.0)]
    poly(quad, KEY)
    outline(quad, 5, (120, 116, 128))


def flying_keys():
    for (cx, cy, rot, color) in ((196, 660, -0.5, KEY),
                                 (856, 600, 0.45, KEY_BLUE),
                                 (764, 668, -0.3, GOLD)):
        cosr, sinr = math.cos(rot), math.sin(rot)
        pts = []
        for (u, v) in ((-34, -24), (34, -24), (34, 24), (-34, 24)):
            pts.append((cx + u * cosr - v * sinr,
                        cy + u * sinr + v * cosr))
        poly(pts, color)
        outline(pts, 6, INK)
        capsule(cx - 12, cy, cx + 12, cy, 8, (130, 126, 140))
    for (x, y, dx, dy) in ((150, 716, -34, 22), (902, 664, 36, 18),
                           (812, 724, 26, 30)):
        capsule(x, y, x + dx, y + dy, 8, MINT, alpha=0.75)


def tail():
    # curls around the right side and lands its tip on the Enter key
    path = [(610, 800), (742, 836), (842, 816), (902, 772), (918, 742)]
    for i in range(len(path) - 1):
        capsule(path[i][0], path[i][1], path[i + 1][0], path[i + 1][1],
                58, CAT)
    for (x, y) in ((700, 826), (796, 828), (876, 790)):
        capsule(x - 8, y - 24, x + 8, y + 24, 16, CAT_DARK)
    ellipse(918, 738, 34, 26, CREAM, rot=-0.5)             # tail tip
    for ang in (-0.9, -0.45, 0.0, 0.45):                   # press burst
        capsule(918 + 44 * math.cos(ang), 738 + 44 * math.sin(ang),
                918 + 68 * math.cos(ang), 738 + 68 * math.sin(ang),
                9, GOLD)


def body():
    ellipse(428, 648, 262, 238, CAT)                       # seated bulk
    ellipse(428, 706, 168, 168, CREAM)                     # belly
    ellipse(222, 800, 118, 82, CAT, rot=0.35)              # haunches
    ellipse(634, 800, 118, 82, CAT, rot=-0.35)
    ellipse(238, 856, 92, 44, CREAM, rot=0.15)             # back feet
    ellipse(618, 856, 92, 44, CREAM, rot=-0.15)
    for x in (206, 244, 586, 624):                         # toe lines
        capsule(x, 832, x, 872, 7, CAT_DARK)
    for (x, y, rot) in ((252, 560, 0.5), (238, 640, 0.25),
                        (604, 560, -0.5), (618, 640, -0.25)):
        capsule(x - 30 * math.sin(rot), y - 30 * math.cos(rot),
                x + 30 * math.sin(rot), y + 30 * math.cos(rot),
                17, CAT_DARK)


def planted_paw():
    capsule(560, 640, 668, 782, 96, CAT)                   # arm to keys
    capsule(596, 700, 640, 756, 20, CAT_DARK)              # arm stripe
    ellipse(690, 806, 84, 54, CAT, rot=-0.18)              # paw flat down
    ellipse(694, 826, 74, 36, CREAM, rot=-0.18)            # cream toes
    for dx in (-46, -16, 16, 46):                          # toe splits
        capsule(690 + dx, 796, 690 + dx * 1.15, 838, 8, CAT_DARK)
    for ang in (3.6, 4.1, 4.7, 5.3, 5.9):                  # click burst
        capsule(690 + 104 * math.cos(ang), 812 + 74 * math.sin(ang),
                690 + 136 * math.cos(ang), 812 + 98 * math.sin(ang),
                10, GOLD)


def raised_paw():
    capsule(300, 620, 182, 514, 92, CAT)                   # denial arm
    capsule(262, 574, 220, 540, 19, CAT_DARK)
    ellipse(148, 458, 80, 90, CAT, rot=0.25)               # paw to viewer
    ellipse(148, 478, 47, 41, PINK, rot=0.25)              # main pad
    for (x, y) in ((92, 406), (142, 388), (192, 406)):
        ellipse(x, y, 22, 28, PINK, rot=0.2)               # toe beans
    for ang in (2.5, 3.0, 3.55):                          # "stop" ticks
        capsule(148 + 110 * math.cos(ang), 458 + 114 * math.sin(ang),
                148 + 142 * math.cos(ang), 458 + 148 * math.sin(ang),
                10, MINT)


def head():
    # ears: left flattened in guilt, right still up
    poly([(268, 268), (196, 330), (330, 372)], CAT)
    poly([(272, 292), (232, 328), (312, 352)], PINK)
    poly([(520, 214), (612, 108), (636, 300)], CAT)
    poly([(540, 226), (596, 152), (612, 282)], PINK)
    ellipse(428, 392, 224, 208, CAT)                       # skull
    ellipse(300, 500, 96, 74, CAT_LIGHT, rot=0.4)          # cheeks
    ellipse(556, 500, 96, 74, CAT_LIGHT, rot=-0.4)
    for dx in (-72, 0, 72):                                # forehead stripes
        capsule(428 + dx, 206, 428 + dx * 0.8, 262, 19, CAT_DARK)
    for (x, y, rot) in ((238, 420, 1.2), (618, 420, -1.2)):
        capsule(x - 26 * math.sin(rot), y - 26 * math.cos(rot),
                x + 26 * math.sin(rot), y + 26 * math.cos(rot),
                16, CAT_DARK)
    ellipse(428, 502, 118, 84, CREAM)                      # muzzle
    ellipse(428, 462, 30, 21, PINK)                        # nose
    capsule(428, 482, 428, 502, 8, INK)
    ring(404, 500, 26, 20, 8, INK, start=0.15 * math.pi,
         end=0.95 * math.pi)                               # innocent w mouth
    ring(452, 500, 26, 20, 8, INK, start=0.05 * math.pi,
         end=0.85 * math.pi)
    ellipse(292, 478, 34, 20, PINK, alpha=0.55)            # blush
    ellipse(564, 478, 34, 20, PINK, alpha=0.55)
    for side in (-1, 1):                                   # whiskers
        for i, dy in enumerate((-16, 8, 32)):
            capsule(428 + side * 96, 478 + dy,
                    428 + side * (238 + i * 8), 458 + dy * 1.7,
                    7, WHITE, alpha=0.85)
    # huge innocent eyes, pupils slid sideways toward the screen
    for cx in (338, 518):
        ellipse(cx, 384, 62, 76, WHITE)
        ellipse(cx + 20, 362, 34, 44, GREEN)
        ellipse(cx + 24, 360, 17, 30, INK)
        ellipse(cx + 12, 338, 13, 13, WHITE)
        ellipse(cx + 34, 384, 7, 7, WHITE)
        ring(cx, 384, 62, 76, 9, INK, start=math.pi * 1.02,
             end=math.pi * 1.98)                           # upper lid line
    # brows raised as high as they go
    ring(338, 300, 58, 34, 13, CAT_DARK, start=math.pi * 1.12,
         end=math.pi * 1.88)
    ring(518, 300, 58, 34, 13, CAT_DARK, start=math.pi * 1.12,
         end=math.pi * 1.88)
    # one guilty sweat drop
    poly([(648, 300), (622, 362), (674, 362)], (140, 210, 250))
    ellipse(648, 364, 27, 24, (140, 210, 250))
    ellipse(638, 356, 8, 12, WHITE, alpha=0.8)
    # the crooked halo, doing its best
    ring(420, 138, 118, 34, 17, GOLD, rot=-0.16)
    ring(420, 138, 118, 34, 6, (255, 226, 150), rot=-0.16)


def sparkles():
    for (cx, cy, r) in ((112, 180, 26), (150, 300, 17), (960, 470, 20)):
        poly([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28),
              (cx + r, cy), (cx + r * 0.28, cy + r * 0.28),
              (cx, cy + r), (cx - r * 0.28, cy + r * 0.28),
              (cx - r, cy), (cx - r * 0.28, cy - r * 0.28)], GOLD)


def write_png(path):
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        top = (2 * y) * W * 3
        bot = (2 * y + 1) * W * 3
        for x in range(1024):
            i = top + 2 * x * 3
            j = bot + 2 * x * 3
            for c in range(3):
                raw.append((canvas[i + c] + canvas[i + 3 + c]
                            + canvas[j + c] + canvas[j + 3 + c]) // 4)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024,
                                        8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    background()
    monitor()
    keyboard()
    tail()
    body()
    planted_paw()
    head()
    raised_paw()
    flying_keys()
    sparkles()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
