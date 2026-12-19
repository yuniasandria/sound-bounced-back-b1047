"""The sound bounced back: a tiny alarm clock rings at a cat asleep
under a soundproof glass dome, and its own noise flattens it.
Pure standard library; writes one 1024x1024 PNG, no text anywhere.
"""
import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024
CW, CH = W * S, H * S
buf = bytearray(CW * CH * 3)


def put_span(y, x0, x1, rgb):
    if y < 0 or y >= CH:
        return
    x0 = max(0, x0)
    x1 = min(CW - 1, x1)
    if x1 < x0:
        return
    i = (y * CW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(rgb) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, rgb):
    for y in range(int(y0 * S), int(y1 * S) + 1):
        put_span(y, int(x0 * S), int(x1 * S), rgb)


def ellipse(cx, cy, rx, ry, rgb):
    cyi, ryi = cy * S, ry * S
    for y in range(int(cyi - ryi), int(cyi + ryi) + 1):
        t = (y - cyi) / ryi
        if abs(t) > 1:
            continue
        dx = rx * S * math.sqrt(1 - t * t)
        put_span(y, int(cx * S - dx), int(cx * S + dx), rgb)


def polygon(pts, rgb):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys) * S), int(max(ys) * S) + 1):
        yy = y / S
        xs = []
        for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
            if (ay <= yy < by) or (by <= yy < ay):
                xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            put_span(y, int(xs[i] * S), int(xs[i + 1] * S), rgb)


def stamp(cx, cy, r, rgb):
    ellipse(cx, cy, r, r, rgb)


def line(x0, y0, x1, y1, w, rgb):
    n = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2))
    for i in range(n + 1):
        t = i / n
        stamp(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, rgb)


def arc(cx, cy, rx, ry, a0, a1, w, rgb):
    n = max(8, int(abs(a1 - a0) * max(rx, ry) / 3))
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        stamp(cx + rx * math.cos(a), cy + ry * math.sin(a), w / 2, rgb)


def curve(pts, w, rgb):
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        line(ax, ay, bx, by, w, rgb)


# palette
CREAM = (252, 240, 214)
WALL = (250, 226, 188)
FLOOR = (222, 172, 120)
INK = (43, 36, 48)
ORANGE = (244, 141, 44)
ORANGE_D = (214, 105, 28)
BELLY = (255, 226, 178)
PINK = (244, 150, 150)
RED = (214, 48, 49)
RED_D = (168, 32, 40)
FACE = (255, 250, 235)
GOLD = (250, 196, 66)
TEAL = (38, 140, 140)
TEAL_D = (26, 106, 112)
GLASS = (205, 232, 244)
GLASS_D = (110, 180, 214)
BLUE = (66, 140, 220)
WHITE = (255, 255, 255)
WOOD = (150, 96, 58)

# room
rect(0, 0, W, 800, WALL)
rect(0, 800, W, H, FLOOR)
line(0, 800, W, 800, 8, WOOD)
ellipse(512, 880, 470, 78, (232, 190, 138))          # rug
ellipse(512, 880, 470, 78, (232, 190, 138))
arc(512, 880, 400, 60, 0, math.tau, 7, (214, 164, 108))

# sun patch through an unseen window
polygon([(60, 60), (300, 60), (210, 430), (40, 430)], (253, 234, 196))

# ---- bed (right, under the dome) ----
rect(330, 700, 970, 770, WOOD)
rect(330, 655, 970, 712, TEAL)
rect(330, 655, 970, 682, TEAL_D)
for x in range(380, 960, 72):                          # blanket stripes
    line(x, 688, x - 18, 708, 9, TEAL_D)
rect(345, 600, 540, 672, WHITE)                        # pillow
arc(442, 636, 96, 36, 0, math.tau, 8, (226, 222, 210))
rect(355, 770, 385, 830, WOOD)
rect(915, 770, 945, 830, WOOD)

# ---- glass dome fill (behind cat) ----
for y in range(int(238 * S), int(700 * S)):
    yy = y / S
    t = (yy - 700) / 462
    if abs(t) > 1:
        continue
    dx = 352 * math.sqrt(1 - t * t)
    put_span(y, int((652 - dx) * S), int((652 + dx) * S), GLASS)
rect(330, 655, 970, 712, TEAL)                         # blanket back over glass base
rect(330, 655, 970, 682, TEAL_D)
rect(345, 600, 540, 672, WHITE)
arc(442, 636, 96, 36, 0, math.tau, 8, (226, 222, 210))

# ---- the cat: enormous, curled, utterly asleep ----
ellipse(678, 562, 288, 168, ORANGE)                   # body loaf
ellipse(716, 640, 168, 72, BELLY)                      # cream belly
for dx, dy, r in ((560, 452, 52), (668, 428, 58), (782, 448, 52), (868, 500, 44)):
    arc(dx, dy, r, r * 0.72, math.pi * 1.08, math.pi * 1.72, 17, ORANGE_D)
# tail wrapping the front, banded
curve([(918, 640), (880, 712), (760, 742), (620, 740), (520, 716)], 46, ORANGE)
for x, y in ((852, 700), (742, 728), (632, 730)):
    line(x, y - 20, x - 10, y + 20, 15, ORANGE_D)
stamp(512, 712, 26, BELLY)                             # tail tip
# head resting on the pillow
polygon([(356, 452), (372, 356), (446, 424)], ORANGE)  # ears
polygon([(472, 420), (548, 348), (556, 452)], ORANGE)
polygon([(374, 436), (384, 384), (424, 424)], PINK)
polygon([(492, 420), (534, 380), (540, 436)], PINK)
ellipse(452, 528, 138, 122, ORANGE)                    # head
ellipse(452, 584, 82, 58, BELLY)                       # muzzle
arc(398, 522, 34, 26, math.pi * 0.12, math.pi * 0.88, 11, INK)   # closed eyes
arc(508, 522, 34, 26, math.pi * 0.12, math.pi * 0.88, 11, INK)
polygon([(438, 566), (468, 566), (453, 584)], PINK)    # nose
arc(436, 588, 18, 14, math.pi * 0.05, math.pi * 0.95, 8, INK)    # content mouth
arc(472, 588, 18, 14, math.pi * 0.05, math.pi * 0.95, 8, INK)
for sx, sy, ex, ey in ((330, 560, 268, 548), (332, 588, 272, 592),
                       (574, 560, 636, 548), (572, 588, 632, 592)):
    line(sx, sy, ex, ey, 6, INK)                       # whiskers
ellipse(560, 676, 66, 34, ORANGE)                      # front paw draped out
for dx in (-30, 0, 30):
    line(560 + dx, 656, 560 + dx, 682, 7, ORANGE_D)
# sleep bubbles drifting inside the dome (no letters, just bubbles)
for cx, cy, r in ((596, 372, 17), (648, 322, 24), (714, 268, 32)):
    arc(cx, cy, r, r, 0, math.tau, 8, GLASS_D)
    stamp(cx - r * 0.35, cy - r * 0.35, r * 0.22, WHITE)

# dome outline + shine over the cat
arc(652, 700, 352, 462, math.pi, math.tau, 13, GLASS_D)
arc(652, 700, 322, 428, math.pi * 1.18, math.pi * 1.52, 15, WHITE)
line(300, 700, 1004, 700, 14, GLASS_D)
stamp(652, 232, 20, GLASS_D)                           # dome knob

# ---- sound arcs: out of the clock, bouncing off the dome ----
for r in (34, 66, 98):
    arc(252, 540, r, r, -0.58, 0.58, 14, RED)
# rebound chevrons flying back at the clock
for cx, cy in ((330, 428), (318, 540), (330, 652)):
    line(cx + 34, cy - 34, cx - 16, cy, 16, BLUE)
    line(cx - 16, cy, cx + 34, cy + 34, 16, BLUE)
# impact starburst where the rebound lands
for a in range(8):
    ang = a * math.tau / 8 + 0.3
    line(238 + 26 * math.cos(ang), 470 + 26 * math.sin(ang),
         238 + 58 * math.cos(ang), 470 + 58 * math.sin(ang), 11, GOLD)

# ---- the clock: tiny, leaning back, flattened by its own noise ----
# legs braced
line(140, 660, 104, 756, 17, INK)
line(196, 660, 238, 756, 17, INK)
ellipse(96, 764, 34, 14, INK)
ellipse(248, 764, 34, 14, INK)
# arms straining toward the dome
curve([(238, 586), (292, 560), (322, 520)], 16, INK)
stamp(326, 514, 17, INK)
curve([(108, 596), (66, 640), (52, 688)], 16, INK)
stamp(50, 694, 16, INK)
# bells (one dented) + hammer
ellipse(104, 408, 56, 40, GOLD)
arc(104, 408, 56, 40, 0, math.tau, 9, INK)
ellipse(232, 396, 58, 42, GOLD)
arc(232, 396, 58, 42, 0, math.tau, 9, INK)
arc(244, 382, 26, 18, math.pi * 1.05, math.pi * 1.75, 9, (196, 138, 30))  # dent crease
line(168, 424, 168, 384, 13, INK)
stamp(168, 376, 19, RED)
# motion arcs around the bells
arc(104, 408, 84, 64, math.pi * 0.9, math.pi * 1.7, 10, INK)
arc(232, 396, 86, 66, math.pi * 1.25, math.pi * 2.05, 10, INK)
# body + face
ellipse(168, 552, 118, 124, RED)
ellipse(168, 552, 96, 102, FACE)
arc(168, 552, 118, 124, 0, math.tau, 10, RED_D)
for a in range(12):                                    # tick marks, no numerals
    ang = a * math.tau / 12
    line(168 + 78 * math.cos(ang), 552 + 84 * math.sin(ang),
         168 + 90 * math.cos(ang), 552 + 97 * math.sin(ang), 7, INK)
line(168, 552, 168, 492, 11, INK)                      # hands
line(168, 552, 214, 578, 11, INK)
stamp(168, 552, 12, RED)
# screaming face: squeezed eyes, wide open mouth
line(112, 512, 142, 528, 10, INK)
line(112, 544, 142, 528, 10, INK)
line(224, 512, 194, 528, 10, INK)
line(224, 544, 194, 528, 10, INK)
ellipse(168, 606, 34, 42, (120, 30, 40))
ellipse(168, 628, 22, 16, PINK)
# sweat flying off
for cx, cy in ((52, 452), (292, 452), (36, 540), (306, 620)):
    polygon([(cx, cy - 26), (cx - 15, cy + 12), (cx + 15, cy + 12)], BLUE)
    stamp(cx, cy + 10, 15, BLUE)
# popped spring spiralling out of its side
pts = []
for i in range(41):
    t = i / 40
    pts.append((62 - 34 * t + 15 * math.sin(t * math.tau * 3), 640 + 66 * t))
curve(pts, 8, INK)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        r0 = (2 * y) * CW * 3
        r1 = (2 * y + 1) * CW * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            raw += bytes((
                (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) >> 2,
                (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4]) >> 2,
                (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5]) >> 2,
            ))

    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    out = os.environ.get("ENTRY_OUT")
    if out:
        os.makedirs(out, exist_ok=True)
        write_png(os.path.join(out, "entry.png"))
        return
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(outdir, exist_ok=True)
        write_png(os.path.join(outdir, "entry.png"))
    except OSError:
        write_png("entry.png")


if __name__ == "__main__":
    main()
