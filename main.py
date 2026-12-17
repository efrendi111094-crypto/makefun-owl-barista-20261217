#!/usr/bin/env python3
"""Sleepy owl barista pouring a hilariously crooked latte-art heart.

Deterministic, stdlib-only 1024x1024 PNG renderer (zlib + struct).
Writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
"""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)

CREAM = (255, 241, 214)
WALL = (238, 205, 168)
TEAL = (31, 122, 120)
TEAL_D = (18, 84, 86)
CORAL = (240, 104, 84)
GOLD = (245, 178, 66)
BROWN = (96, 56, 34)
BROWN_D = (62, 36, 24)
OWL = (146, 96, 62)
OWL_D = (108, 66, 40)
OWL_L = (214, 170, 120)
BELLY = (250, 228, 190)
WHITE = (255, 252, 244)
PINK = (255, 158, 150)
COFFEE = (122, 70, 36)
COFFEE_D = (84, 44, 22)
MILK = (255, 248, 230)
SKY = (255, 196, 130)
WOOD = (140, 84, 48)
WOOD_D = (98, 56, 32)
DARK = (44, 34, 40)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def rect(x, y, w, h, c):
    x0, y0 = max(0, int(x)), max(0, int(y))
    x1, y1 = min(W, int(x + w)), min(H, int(y + h))
    row = bytes(c) * max(0, x1 - x0)
    for yy in range(y0, y1):
        i = (yy * W + x0) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c):
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        rect(cx - dx, yy, dx * 2 + 1, 1, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(xs[i], yy, xs[i + 1] - xs[i] + 1, 1, c)


def line(x1, y1, x2, y2, thick, c):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, thick / 2, c)


def rrect(x, y, w, h, r, c):
    rect(x + r, y, w - 2 * r, h, c)
    rect(x, y + r, w, h - 2 * r, c)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)):
        circle(cx, cy, r, c)


def arc(cx, cy, r, a0, a1, thick, c):
    for i in range(91):
        a = math.radians(a0 + (a1 - a0) * i / 90)
        circle(cx + r * math.cos(a), cy + r * math.sin(a), thick / 2, c)


FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    'E': ("11111", "10000", "10000", "11100", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11100", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'Y': ("10001", "01010", "00100", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '.': ("00000", "00000", "00000", "00000", "00000", "00000", "00100"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ' ': ("00000",) * 7,
}


def text(s, cx, y, scale, c, shadow=None):
    w = len(s) * 6 * scale - scale
    if shadow:
        text(s, cx + scale, y + scale, scale, shadow)
    x = cx - w / 2
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[' '])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    rect(x + gx * scale, y + gy * scale, scale, scale, c)
        x += 6 * scale


def sparkle(cx, cy, r, c):
    poly([(cx, cy - r), (cx + r * .22, cy - r * .22), (cx + r, cy),
          (cx + r * .22, cy + r * .22), (cx, cy + r),
          (cx - r * .22, cy + r * .22), (cx - r, cy),
          (cx - r * .22, cy - r * .22)], c)


def steam(cx, cy, scale, c):
    for i in range(44):
        t = i / 43
        circle(cx + math.sin(t * 5.0) * 18 * scale, cy - t * 104 * scale,
               (6.5 - 2.5 * t) * scale, c)


def heart(cx, cy, s, c, tilt=0):
    # crooked heart: one lobe big, one small, tip kicked sideways
    circle(cx - 34 * s, cy - 26 * s, 40 * s, c)
    circle(cx + 40 * s, cy - 34 * s, 27 * s, c)
    poly([(cx - 70 * s, cy - 8 * s), (cx + 64 * s, cy - 16 * s),
          (cx + (10 + tilt) * s, cy + 84 * s)], c)


def bean(cx, cy, r, c):
    ellipse(cx, cy, r, r * 1.35, c)
    arc(cx, cy, r * .62, -70, 250, 5, BROWN_D)


def draw():
    # cozy cafe wall, sunrise window left, menu board right
    for yy in range(H):
        t = yy / H
        rect(0, yy, W, 1, (int(244 - 26 * t), int(214 - 52 * t), int(172 - 58 * t)))
    for x in range(0, W, 146):
        rect(x, 0, 3, 780, (232, 192, 146))
    rrect(48, 84, 300, 392, 84, WOOD_D)
    rrect(68, 104, 260, 352, 70, SKY)
    circle(150, 330, 74, GOLD)
    circle(150, 330, 58, (255, 214, 104))
    ellipse(252, 190, 64, 26, WHITE)
    ellipse(216, 210, 50, 22, WHITE)
    poly([(68, 456), (168, 356), (268, 456)], (150, 118, 92))
    poly([(196, 456), (282, 386), (328, 456)], (120, 92, 72))
    rect(190, 104, 12, 352, WOOD_D)
    rect(68, 268, 260, 12, WOOD_D)
    # menu board
    rrect(700, 78, 276, 300, 22, WOOD_D)
    rrect(720, 98, 236, 260, 16, (52, 74, 72))
    text("MENU", 838, 122, 7, GOLD)
    rect(764, 182, 148, 5, CREAM)
    for i, label in enumerate(("LATTE", "MOCHA", "SLEEPY")):
        y = 208 + i * 52
        text(label, 806, y, 4, CREAM)
        for j in range(3):
            circle(910 + j * 18, y + 12, 5, GOLD)
    # hanging lamps + bunting of beans
    for cx in (452, 614):
        rect(cx - 4, 0, 8, 78, DARK)
        poly([(cx - 62, 142), (cx + 62, 142), (cx + 28, 74), (cx - 28, 74)], CORAL)
        circle(cx, 150, 24, (255, 226, 130))
    # shelf with cups
    rect(640, 448, 340, 20, WOOD)
    for i, col in enumerate((CORAL, TEAL, GOLD, PINK)):
        x = 664 + i * 82
        rrect(x, 398, 58, 50, 10, col)
        arc(x + 62, 422, 17, -80, 80, 9, col)
    # counter
    rect(0, 800, W, 224, WOOD)
    rect(0, 800, W, 30, (178, 112, 64))
    for x in range(60, W, 180):
        rect(x, 856, 8, 168, WOOD_D)
    ellipse(430, 846, 320, 34, (84, 46, 28))
    # croissant plate left
    ellipse(150, 838, 118, 30, (196, 200, 214))
    ellipse(150, 830, 104, 26, WHITE)
    for dx, r in ((-58, 34), (-20, 44), (22, 44), (60, 32)):
        ellipse(150 + dx, 806 - abs(dx) * .12, r, r * .72, (222, 150, 66))
        ellipse(150 + dx, 796 - abs(dx) * .12, r * .7, r * .42, (246, 188, 102))
    # scattered beans on counter
    for cx, cy in ((330, 900), (386, 930), (908, 916), (852, 946), (96, 936)):
        bean(cx, cy, 17, COFFEE_D)
    # ---- owl body ----
    ellipse(430, 922, 230, 38, (84, 46, 28))
    # feet
    for cx in (352, 508):
        for dx in (-26, 0, 26):
            ellipse(cx + dx, 916, 17, 12, GOLD)
    # tail feathers peeking left
    for dy in (0, 44, 88):
        poly([(252, 700 + dy), (168, 756 + dy), (262, 786 + dy)], OWL_D)
    # big round body, ruffled edge feathers
    ellipse(430, 640, 218, 268, OWL_D)
    ellipse(430, 628, 208, 258, OWL)
    for a in range(0, 360, 18):
        rad = math.radians(a)
        x = 430 + 204 * math.cos(rad)
        y = 628 + 254 * math.sin(rad)
        if y > 430:
            circle(x, y, 26, OWL)
    # belly + apron
    ellipse(430, 700, 150, 182, BELLY)
    for row in range(4):
        for col in range(3):
            arc(372 + col * 58, 640 + row * 52, 24, 15, 165, 7, OWL_L)
    poly([(322, 612), (538, 612), (566, 856), (294, 856)], TEAL)
    poly([(322, 612), (538, 612), (546, 676), (314, 676)], TEAL_D)
    line(340, 616, 316, 540, 16, CORAL)
    line(520, 616, 544, 540, 16, CORAL)
    rrect(378, 742, 104, 78, 16, (22, 104, 104))
    heart(430, 766, 0.42, CORAL, tilt=6)
    # left wing resting, sleepy droop
    ellipse(252, 680, 62, 138, OWL_D)
    ellipse(262, 676, 50, 126, OWL)
    for i in range(3):
        arc(262, 620 + i * 58, 34, 30, 160, 8, OWL_D)
    # head: ear tufts, face disc
    poly([(282, 392), (250, 268), (356, 330)], OWL_D)
    poly([(578, 392), (612, 268), (504, 330)], OWL_D)
    poly([(296, 372), (278, 300), (344, 340)], OWL)
    poly([(564, 372), (584, 300), (516, 340)], OWL)
    ellipse(430, 452, 204, 186, OWL_D)
    ellipse(430, 442, 194, 176, OWL)
    ellipse(362, 452, 96, 108, BELLY)
    ellipse(498, 452, 96, 108, BELLY)
    ellipse(430, 520, 104, 78, BELLY)
    # ruffled crown feathers
    for dx, dy, r in ((-70, -150, 30), (-24, -168, 34), (28, -166, 32),
                      (76, -146, 28), (0, -140, 30)):
        circle(430 + dx, 442 + dy, r, OWL)
    # barista cap, tilted
    poly([(330, 330), (540, 302), (552, 352), (340, 382)], CORAL)
    ellipse(436, 312, 112, 44, CORAL)
    ellipse(436, 300, 92, 36, (248, 128, 108))
    text("CAFE", 440, 316, 4, WHITE)
    # eyes: left wide awake-ish, right half-shut sleepy lid
    ellipse(362, 452, 52, 62, WHITE)
    circle(374, 466, 27, DARK)
    circle(383, 456, 9, WHITE)
    ellipse(498, 452, 52, 62, WHITE)
    circle(506, 478, 24, DARK)
    circle(514, 470, 8, WHITE)
    # heavy lid over right eye + lashes
    ellipse(498, 424, 56, 44, OWL)
    ellipse(498, 408, 56, 34, OWL)
    arc(498, 452, 54, 8, 172, 11, BROWN_D)
    for dx in (-38, 0, 38):
        line(498 + dx, 486 - abs(dx) * .18, 498 + dx - 8, 508 - abs(dx) * .18, 8, BROWN_D)
    arc(362, 398, 50, 205, 330, 12, BROWN_D)
    arc(498, 392, 50, 212, 332, 12, BROWN_D)
    # beak: small open yawn
    poly([(402, 516), (458, 516), (430, 556)], GOLD)
    ellipse(430, 532, 17, 13, (196, 92, 62))
    ellipse(318, 532, 36, 21, PINK)
    ellipse(544, 532, 36, 21, PINK)
    # sleepy Zzz floating up-right of head
    text("Z", 618, 344, 5, TEAL_D)
    text("Z", 646, 292, 7, TEAL)
    text("Z", 668, 226, 9, CORAL)
    # ---- right wing holding milk pitcher, pouring ----
    line(596, 640, 700, 548, 66, OWL_D)
    line(596, 640, 700, 548, 52, OWL)
    # pitcher: tilted steel jug
    poly([(668, 470), (796, 438), (824, 560), (700, 596)], (196, 204, 216))
    poly([(668, 470), (796, 438), (806, 492), (682, 524)], (226, 232, 242))
    poly([(796, 438), (852, 470), (806, 512)], (196, 204, 216))
    arc(682, 520, 44, 96, 268, 16, (150, 158, 174))
    ellipse(732, 462, 62, 20, MILK)
    # wing tip gripping handle
    ellipse(676, 548, 40, 30, OWL)
    for i in range(3):
        line(652 + i * 22, 532, 646 + i * 22, 566, 10, OWL_D)
    # milk stream: wobbly thin ribbon down into mug
    for i in range(60):
        t = i / 59
        x = 838 + math.sin(t * 7.0) * 7 + t * 6
        y = 478 + t * 196
        circle(x, y, 7 - 2 * t, MILK)
    circle(846, 682, 16, MILK)
    # ---- giant mug foreground right with crooked heart ----
    ellipse(800, 920, 196, 34, (84, 46, 28))
    arc(966, 792, 74, -82, 82, 34, CORAL)
    arc(966, 792, 74, -82, 82, 20, (248, 128, 108))
    poly([(628, 676), (952, 676), (920, 912), (660, 912)], CORAL)
    poly([(628, 676), (700, 676), (688, 912), (660, 912)], (248, 128, 108))
    ellipse(790, 676, 162, 52, (196, 58, 52))
    ellipse(790, 670, 150, 46, COFFEE)
    ellipse(790, 666, 132, 38, COFFEE_D)
    # the hilariously crooked heart, off-centre and tilted
    heart(782, 648, 0.78, MILK, tilt=26)
    circle(884, 652, 13, MILK)
    circle(692, 686, 10, MILK)
    steam(716, 612, 0.9, WHITE)
    steam(884, 606, 1.0, WHITE)
    # mug label
    rrect(712, 776, 156, 74, 20, WHITE)
    text("OWL", 790, 792, 6, TEAL_D)
    # sparkles + banner
    for cx, cy, r in ((118, 540, 28), (950, 540, 24), (600, 150, 22)):
        sparkle(cx, cy, r, GOLD)
    rrect(172, 928, 680, 72, 34, TEAL_D)
    rrect(172, 920, 680, 72, 34, TEAL)
    text("BREWED... ALMOST!", 512, 942, 5, WHITE, shadow=TEAL_D)


def chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff))


def main():
    draw()
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    assert len(png) <= 1048576, len(png)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    with open(path, "rb") as f:
        head = f.read(24)
    assert head[:8] == b"\x89PNG\r\n\x1a\n"
    w, h = struct.unpack(">II", head[16:24])
    assert (w, h) == (1024, 1024), (w, h)
    print(f"wrote {path}: {w}x{h}, {len(png)} bytes")


if __name__ == "__main__":
    main()
