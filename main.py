#!/usr/bin/env python3
"""Draw the Cutest Puppy -- one cute puppy portrait, drawn with code.

Pure Python standard library only: a hand-rolled RGB buffer, scanline
shape fills, 2x supersampling for smooth edges, and a hand-rolled PNG
encoder (struct + zlib). Writes /output/entry.png.
"""
import binascii
import hashlib
import math
import os
import struct
import zlib

OUT = "/output/entry.png"
W, H = 900, 900          # final canvas
SS = 2                   # supersample factor
BW, BH = W * SS, H * SS  # buffer size

# ---- palette -------------------------------------------------------
CREAM   = (255, 243, 224)
PEACH   = (255, 224, 194)
PEACH_D = (255, 205, 170)
ROSE    = (244, 190, 178)
FUR     = (232, 176, 106)   # golden puppy fur
FUR_D   = (214, 154, 82)
FUR_L   = (247, 214, 164)   # light cream fur
EAR     = (146, 94, 46)     # floppy ear brown
EAR_D   = (122, 74, 33)
DARK    = (58, 38, 26)      # eyes / outline brown
NOSE    = (94, 52, 44)
PINK    = (244, 143, 143)
PINK_L  = (250, 178, 178)
TONGUE  = (245, 130, 145)
WHITE   = (255, 255, 255)
GREEN   = (168, 208, 141)
GREEN_D = (139, 188, 110)
RED     = (226, 92, 84)
SKY     = (255, 236, 205)

buf = bytearray(BW * BH * 3)


def _span(y, x0, x1, rgb):
    """Fill one horizontal run on buffer row y (supersampled coords)."""
    if y < 0 or y >= BH:
        return
    x0 = max(0, x0)
    x1 = min(BW - 1, x1)
    if x1 < x0:
        return
    base = (y * BW + x0) * 3
    n = x1 - x0 + 1
    buf[base:base + n * 3] = bytes(rgb) * n


def ellipse(cx, cy, rx, ry, rgb):
    """Filled ellipse, supersampled coords."""
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _span(yy, int(math.ceil(cx - dx)), int(math.floor(cx + dx)), rgb)


def circle(cx, cy, r, rgb):
    ellipse(cx, cy, r, r, rgb)


def poly(points, rgb):
    """Filled polygon via scanlines, supersampled coords."""
    ys = [p[1] for p in points]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= yy < y1) or (y1 <= yy < y0):
                xs.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
        if len(xs) >= 2:
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                _span(yy, int(math.ceil(xs[k])), int(math.floor(xs[k + 1])), rgb)


def blend_circle(cx, cy, r, rgb, alpha):
    """Soft translucent circle (blush), supersampled coords."""
    for yy in range(int(cy - r), int(cy + r) + 1):
        t = (yy - cy) / r
        if abs(t) > 1 or yy < 0 or yy >= BH:
            continue
        dx = r * math.sqrt(1 - t * t)
        for xx in range(int(cx - dx), int(cx + dx) + 1):
            if 0 <= xx < BW:
                i = (yy * BW + xx) * 3
                for c in range(3):
                    buf[i + c] = int(buf[i + c] * (1 - alpha) + rgb[c] * alpha)


def arc(cx, cy, r, a0, a1, rgb, thick):
    """Draw an arc as a chain of small filled circles."""
    steps = max(8, int(abs(a1 - a0) * r / 6))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(cx + r * math.cos(a), cy + r * math.sin(a), thick, rgb)


def heart(cx, cy, s, rgb):
    """A small heart from two circles and a triangle."""
    circle(cx - s * 0.32, cy - s * 0.18, s * 0.36, rgb)
    circle(cx + s * 0.32, cy - s * 0.18, s * 0.36, rgb)
    poly([(cx - s * 0.62, cy - s * 0.05), (cx + s * 0.62, cy - s * 0.05),
          (cx, cy + s * 0.75)], rgb)


def paw_print(cx, cy, s, rgb):
    """Tiny paw print: one big pad + three toes."""
    ellipse(cx, cy + s * 0.35, s * 0.55, s * 0.42, rgb)
    for dx in (-s * 0.55, 0, s * 0.55):
        circle(cx + dx, cy - s * 0.35, s * 0.26, rgb)


# ---- background: warm gradient sky, sun, clouds, grass ------------
for yy in range(BH):
    t = yy / BH
    r = int(CREAM[0] * (1 - t) + PEACH[0] * t)
    g = int(CREAM[1] * (1 - t) + PEACH[1] * t)
    b = int(CREAM[2] * (1 - t) + PEACH[2] * t)
    _span(yy, 0, BW - 1, (r, g, b))

# soft sun, top right
for i, (rr, col) in enumerate([(260, (255, 226, 150)), (210, (255, 236, 178)),
                               (165, (255, 244, 205))]):
    circle(1450, 330, rr, col)

# clouds: clusters of white ellipses
for cx, cy, s in [(330, 260, 1.0), (1330, 210, 0.85), (1150, 560, 0.6)]:
    ellipse(cx, cy, 150 * s, 52 * s, WHITE)
    ellipse(cx - 95 * s, cy + 18 * s, 95 * s, 42 * s, WHITE)
    ellipse(cx + 95 * s, cy + 18 * s, 95 * s, 42 * s, WHITE)

# grass band along the bottom
ellipse(900, 1780, 1300, 260, GREEN)
ellipse(900, 1800, 1300, 220, GREEN_D)
for x in range(60, 1800, 90):  # grass tufts
    poly([(x, 1560), (x + 14, 1500), (x + 28, 1560)], GREEN_D)
    poly([(x + 34, 1565), (x + 48, 1510), (x + 62, 1565)], GREEN)

# soft round rug under the puppy
ellipse(900, 1560, 560, 150, ROSE)
ellipse(900, 1550, 480, 120, (250, 208, 196))

# ---- props: red ball + paw prints ----------------------------------
circle(330, 1560, 105, RED)
ellipse(330, 1560, 105, 105, RED)
arc(330, 1560, 105, math.radians(200), math.radians(340), WHITE, 16)
circle(330, 1560, 26, WHITE)
paw_print(1420, 1620, 42, (196, 120, 96))
paw_print(1560, 1480, 36, (196, 120, 96))
paw_print(250, 1700, 36, (196, 120, 96))

# ---- puppy: tail, body, paws ---------------------------------------
# wagging tail, right side, attached to the body and curling up
arc(1240, 1150, 120, math.radians(95), math.radians(-20), FUR_D, 44)
circle(1353, 1109, 50, FUR_L)

# body: sitting, big and round
ellipse(900, 1180, 330, 330, FUR)
ellipse(900, 1250, 210, 250, FUR_L)          # cream chest patch
ellipse(900, 1000, 120, 60, FUR_L)           # neck fluff

# back paws peeking out at the sides
ellipse(620, 1470, 95, 60, FUR_L)
ellipse(1180, 1470, 95, 60, FUR_L)

# front paws, side by side, with toe lines
for cx in (770, 1030):
    ellipse(cx, 1470, 110, 78, FUR_L)
    for dx in (-38, 0, 38):
        ellipse(cx + dx, 1515, 9, 26, FUR_D)

# ---- head: floppy ears first, then face -----------------------------
# left ear (viewer left): smooth droopy flap hanging beside the head
poly([(760, 570), (690, 565), (605, 625), (545, 760), (540, 895),
      (585, 995), (665, 1015), (715, 930), (725, 760), (735, 640)], EAR)
poly([(700, 640), (655, 665), (615, 760), (615, 885),
      (650, 955), (685, 930), (690, 760), (695, 680)], EAR_D)
# right ear (mirror)
poly([(1040, 570), (1110, 565), (1195, 625), (1255, 760), (1260, 895),
      (1215, 995), (1135, 1015), (1085, 930), (1075, 760), (1065, 640)], EAR)
poly([(1100, 640), (1145, 665), (1185, 760), (1185, 885),
      (1150, 955), (1115, 930), (1110, 760), (1105, 680)], EAR_D)

# head
ellipse(900, 760, 330, 300, FUR)
# forehead tuft
ellipse(830, 500, 55, 70, FUR_L)
ellipse(900, 480, 55, 78, FUR_L)
ellipse(970, 500, 55, 70, FUR_L)

# muzzle: two cream cheeks + chin
ellipse(800, 920, 130, 105, FUR_L)
ellipse(1000, 920, 130, 105, FUR_L)
ellipse(900, 990, 150, 95, FUR_L)

# blush
blend_circle(640, 900, 62, PINK, 0.45)
blend_circle(1160, 900, 62, PINK, 0.45)

# ---- eyes: big, round, glossy ---------------------------------------
for cx in (740, 1060):
    circle(cx, 700, 92, DARK)                 # eye
    circle(cx, 700, 88, (32, 22, 16))         # pupil depth
    circle(cx - 28, 668, 34, WHITE)           # big highlight
    circle(cx + 30, 728, 15, WHITE)           # small highlight
    # upper lash line
    arc(cx, 700, 96, math.radians(200), math.radians(340), DARK, 10)

# eyebrows: tiny raised arcs of lighter fur
arc(740, 590, 70, math.radians(215), math.radians(325), FUR_L, 12)
arc(1060, 590, 70, math.radians(215), math.radians(325), FUR_L, 12)

# nose: soft rounded triangle
poly([(900, 850), (830, 880), (845, 945), (900, 960),
      (955, 945), (970, 880)], NOSE)
ellipse(900, 885, 62, 26, NOSE)
circle(872, 878, 14, (255, 255, 255))         # nose shine

# mouth: little "w" smile + tongue
arc(838, 950, 62, math.radians(15), math.radians(165), DARK, 9)
arc(962, 950, 62, math.radians(15), math.radians(165), DARK, 9)
ellipse(900, 1065, 62, 78, TONGUE)            # tongue peeking out
ellipse(900, 1035, 40, 22, (232, 110, 125))   # tongue shading

# ---- floating hearts -------------------------------------------------
heart(420, 420, 55, PINK)
heart(1400, 480, 42, PINK_L)
heart(1500, 700, 30, PINK)

# ---- downsample 2x2 box average --------------------------------------
out = bytearray(W * H * 3)
for y in range(H):
    for x in range(W):
        i0 = ((2 * y) * BW + 2 * x) * 3
        i1 = i0 + 3
        i2 = i0 + BW * 3
        i3 = i2 + 3
        o = (y * W + x) * 3
        for c in range(3):
            out[o + c] = (buf[i0 + c] + buf[i1 + c] + buf[i2 + c] + buf[i3 + c] + 2) // 4


# ---- hand-rolled PNG encoder -----------------------------------------
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    return c + struct.pack(">I", binascii.crc32(typ + data) & 0xFFFFFFFF)


def encode_png(w, h, rgb):
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)  # filter: None
        raw += rgb[y * stride:(y + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


png = encode_png(W, H, bytes(out))
os.makedirs("/output", exist_ok=True)
with open(OUT, "wb") as f:
    f.write(png)
print(f"wrote {OUT}: {len(png)} bytes, {W}x{H}, "
      f"sha256={hashlib.sha256(png).hexdigest()}")
