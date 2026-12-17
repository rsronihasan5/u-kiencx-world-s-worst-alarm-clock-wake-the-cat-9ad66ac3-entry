#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

Pure-stdlib renderer. Draws one caption-free scene at 2x and box-downsamples
to a deterministic 1024x1024 PNG: an orange cat has turned a frantic twin-bell
alarm clock into its bed, head pillowed on one bell, dreaming of fish, while
the squashed clock shouts through a megaphone and tickles it with a feather.
No text anywhere in the picture.
"""
import math
import os
import struct
import sys
import zlib

S = 2                      # supersample factor
W = H = 1024 * S
OUT_W = OUT_H = 1024

# palette
INK    = (38, 34, 64)
WALL_T = (52, 64, 112)
WALL_B = (238, 164, 116)
FLOOR  = (122, 78, 86)
FLOOR_D= (104, 64, 74)
RUG    = (64, 140, 150)
RUG_D  = (48, 112, 124)
CREAM  = (255, 243, 214)
RED    = (214, 64, 64)
RED_D  = (168, 42, 52)
GOLD   = (248, 190, 72)
GOLD_D = (216, 146, 44)
CAT    = (244, 140, 52)
CAT_D  = (214, 104, 34)
CAT_L  = (252, 176, 96)
BELLY  = (255, 224, 178)
PINK   = (248, 150, 160)
TEAL   = (52, 168, 176)
TEAL_D = (34, 128, 140)
WHITE  = (255, 252, 246)
SKY    = (255, 196, 110)
SUN    = (255, 224, 130)
PURPLE = (116, 92, 168)
BROWN  = (110, 72, 48)
GREY   = (150, 156, 172)
BLUE   = (96, 170, 230)


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def _row(self, y, x0, x1, col):
        if y < 0 or y >= H:
            return
        x0 = max(0, x0); x1 = min(W - 1, x1)
        if x1 < x0:
            return
        i = (y * W + x0) * 3
        n = x1 - x0 + 1
        self.px[i:i + n * 3] = bytes(col) * n

    def rect(self, x, y, w, h, col):
        x, y, w, h = int(x * S), int(y * S), int(w * S), int(h * S)
        for yy in range(y, y + h):
            self._row(yy, x, x + w - 1, col)

    def ellipse(self, cx, cy, rx, ry, col, rot=0.0):
        if rot:
            pts = []
            cr, sr = math.cos(rot), math.sin(rot)
            for i in range(72):
                a = 2 * math.pi * i / 72
                ex, ey = rx * math.cos(a), ry * math.sin(a)
                pts.append((cx + ex * cr - ey * sr, cy + ex * sr + ey * cr))
            self.polygon(pts, col)
            return
        cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
        y0, y1 = int(cy - ry), int(cy + ry)
        for yy in range(y0, y1 + 1):
            t = (yy - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self._row(yy, int(cx - dx), int(cx + dx), col)

    def polygon(self, pts, col):
        pts = [(x * S, y * S) for x, y in pts]
        ys = [p[1] for p in pts]
        y0, y1 = int(min(ys)), int(max(ys))
        n = len(pts)
        for yy in range(y0, y1 + 1):
            xs = []
            for i in range(n):
                x1, y1p = pts[i]
                x2, y2p = pts[(i + 1) % n]
                if y1p == y2p:
                    continue
                if min(y1p, y2p) <= yy < max(y1p, y2p):
                    xs.append(x1 + (yy - y1p) * (x2 - x1) / (y2p - y1p))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self._row(yy, int(xs[i]), int(xs[i + 1]), col)

    def line(self, x1, y1, x2, y2, w, col):
        # capsule: thick segment with round caps
        dx, dy = x2 - x1, y2 - y1
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln * w / 2, dx / ln * w / 2
        self.polygon([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
                      (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], col)
        self.ellipse(x1, y1, w / 2, w / 2, col)
        self.ellipse(x2, y2, w / 2, w / 2, col)

    def polyline(self, pts, w, col):
        for a, b in zip(pts, pts[1:]):
            self.line(a[0], a[1], b[0], b[1], w, col)

    def arc(self, cx, cy, r, a0, a1, w, col, ry=None):
        ry = r if ry is None else ry
        steps = max(8, int(abs(a1 - a0) * r / 6))
        pts = [(cx + r * math.cos(a0 + (a1 - a0) * i / steps),
                cy + ry * math.sin(a0 + (a1 - a0) * i / steps))
               for i in range(steps + 1)]
        self.polyline(pts, w, col)

    def bezier(self, p0, p1, p2, p3, w, col):
        pts = []
        for i in range(41):
            t = i / 40
            mt = 1 - t
            x = mt**3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t**3 * p3[0]
            y = mt**3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t**3 * p3[1]
            pts.append((x, y))
        self.polyline(pts, w, col)
        return pts

    def outlined_ellipse(self, cx, cy, rx, ry, col, ow=7, rot=0.0):
        self.ellipse(cx, cy, rx + ow, ry + ow, INK, rot)
        self.ellipse(cx, cy, rx, ry, col, rot)

    def outlined_polygon(self, pts, col, ow=7):
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        big = []
        for x, y in pts:
            dx, dy = x - cx, y - cy
            ln = math.hypot(dx, dy) or 1.0
            big.append((x + dx / ln * ow, y + dy / ln * ow))
        self.polygon(big, INK)
        self.polygon(pts, col)


def drop(c, x, y, s, col=BLUE, rot=0.0):
    c.ellipse(x, y, s * 0.62 + 4, s * 0.8 + 4, INK, rot)
    c.ellipse(x, y, s * 0.62, s * 0.8, col, rot)
    c.polygon([(x - s * 0.5, y - s * 0.35), (x + s * 0.5, y - s * 0.35),
               (x, y - s * 1.45)], INK)
    c.polygon([(x - s * 0.38, y - s * 0.3), (x + s * 0.38, y - s * 0.3),
               (x, y - s * 1.28)], col)
    c.ellipse(x - s * 0.2, y + s * 0.15, s * 0.16, s * 0.26, WHITE, rot)


def background(c):
    # dawn wall gradient
    for y in range(0, 1024, 4):
        t = y / 1024
        if y < 800:
            tt = y / 800
            col = tuple(int(WALL_T[i] + (WALL_B[i] - WALL_T[i]) * tt * tt)
                        for i in range(3))
            c.rect(0, y, 1024, 4, col)
    # fading stars, top corners
    for x, y, s in [(70, 60, 7), (180, 40, 5), (920, 55, 6), (985, 130, 5),
                    (60, 170, 5), (330, 45, 5), (700, 38, 5)]:
        c.line(x - s, y, x + s, y, 4, (255, 240, 200))
        c.line(x, y - s, x, y + s, 4, (255, 240, 200))
    # window with sunrise, upper left
    c.rect(58, 78, 252, 300, INK)
    c.rect(72, 92, 224, 272, SKY)
    c.ellipse(150, 300, 62, 62, SUN)
    c.ellipse(150, 300, 80, 80, (255, 214, 140))
    c.ellipse(150, 300, 62, 62, SUN)
    for x, y, w in [(105, 150, 70), (215, 205, 84), (120, 255, 56)]:
        c.ellipse(x, y, w / 2, 15, (255, 226, 190))
        c.ellipse(x + 22, y - 12, w / 3, 14, (255, 226, 190))
    c.rect(72, 330, 224, 34, (226, 130, 96))          # sill hills
    c.rect(176, 92, 14, 272, INK)
    c.rect(72, 218, 224, 14, INK)
    # curtains, one yanked crooked by the ringing
    c.polygon([(58, 70), (128, 70), (104, 392), (58, 392)], PURPLE)
    c.polygon([(310, 70), (244, 70), (292, 360), (330, 392)], PURPLE)
    for x in (82, 102):
        c.line(x, 84, x - 14, 380, 6, (92, 70, 140))
    c.line(272, 84, 306, 352, 6, (92, 70, 140))
    c.rect(44, 58, 288, 18, BROWN)
    c.ellipse(44, 67, 14, 14, GOLD_D)
    c.ellipse(332, 67, 14, 14, GOLD_D)
    # floor + boards
    c.rect(0, 800, 1024, 224, FLOOR)
    for y in (848, 902, 962):
        c.rect(0, y, 1024, 6, FLOOR_D)
    for x, y in [(150, 800), (520, 848), (860, 800), (300, 902), (700, 962)]:
        c.rect(x, y, 6, 52, FLOOR_D)
    # big rug under the pair
    c.outlined_ellipse(512, 928, 448, 86, RUG, 6)
    c.ellipse(512, 928, 392, 64, RUG_D)
    c.ellipse(512, 928, 330, 46, RUG)
    for x in range(180, 880, 70):
        c.ellipse(x, 928 + (18 if (x // 70) % 2 else -18), 13, 7, GOLD)


def clock(c):
    # legs, braced and slipping under the cat's weight
    c.line(360, 862, 300, 952, 30, INK)
    c.line(360, 862, 300, 952, 18, RED_D)
    c.line(650, 862, 726, 940, 30, INK)
    c.line(650, 862, 726, 940, 18, RED_D)
    c.outlined_ellipse(292, 958, 52, 20, RED_D, 6)
    c.outlined_ellipse(742, 946, 52, 20, RED_D, 6)
    # skid marks
    for i in range(3):
        c.arc(742, 972, 34 + i * 18, math.radians(195), math.radians(330),
              6, (70, 48, 58))
    # bells (cat will pillow on the right one)
    for bx, tilt in [(172, -0.55), (798, 0.55)]:
        c.line(500 + (bx - 500) * 0.62, 512, bx, 486, 26, INK)
        c.ellipse(bx, 486, 98, 82, INK, rot=tilt * 0.35)
        c.ellipse(bx, 486, 90, 74, GOLD, rot=tilt * 0.35)
        c.ellipse(bx - 30, 454, 42, 24, (255, 226, 150), rot=-0.5)
        c.ellipse(bx + tilt * 62, 532, 56, 20, GOLD_D, rot=tilt * 0.35)
    # handle arc between bells, bent under the cat
    c.arc(502, 452, 238, math.radians(205), math.radians(335), 20, INK, ry=120)
    c.arc(502, 452, 238, math.radians(205), math.radians(335), 10, GREY, ry=120)
    # hammer whacking the left bell
    c.line(502, 400, 240, 404, 14, INK)
    c.outlined_ellipse(232, 406, 26, 26, RED, 6)
    # squashed body
    c.outlined_ellipse(502, 668, 292, 248, RED, 9)
    c.ellipse(502, 668, 292, 248, RED)
    c.ellipse(400, 560, 150, 90, (232, 96, 88), rot=-0.5)
    c.outlined_ellipse(502, 668, 238, 198, CREAM, 8)
    c.arc(502, 668, 222, 0, 2 * math.pi, 6, (226, 198, 160), ry=184)
    # tick marks only -- no numerals, no text
    for i in range(12):
        a = 2 * math.pi * i / 12
        big = i % 3 == 0
        r0 = 168 if big else 182
        c.line(502 + r0 * math.cos(a), 668 + r0 * 0.83 * math.sin(a),
               502 + 206 * math.cos(a), 668 + 206 * 0.83 * math.sin(a),
               13 if big else 8, INK)
    # ---- face: frantic, exhausted, shouting up at the cat ----
    # raised, angled brows
    c.line(356, 540, 448, 572, 17, INK)
    c.line(648, 540, 556, 572, 17, INK)
    # bulging eyes looking up
    for ex in (408, 596):
        c.outlined_ellipse(ex, 618, 52, 60, WHITE, 7)
        c.ellipse(ex + 6, 592, 20, 24, INK)
        c.ellipse(ex + 13, 582, 7, 9, WHITE)
        # bloodshot veins
        c.line(ex - 42, 640, ex - 22, 628, 5, RED)
        c.line(ex + 44, 642, ex + 24, 630, 5, RED)
        # heavy bags underneath
        c.arc(ex, 664, 40, math.radians(25), math.radians(155), 7,
              (196, 160, 140), ry=22)
    # wide-open shouting mouth with tongue
    c.outlined_ellipse(502, 786, 74, 58, (120, 36, 48), 8)
    c.ellipse(502, 812, 48, 30, PINK)
    c.line(478, 796, 478, 826, 6, (224, 110, 130))
    c.polygon([(448, 742), (556, 742), (544, 772), (460, 772)], WHITE)
    c.line(502, 744, 502, 770, 6, (210, 200, 190))
    # flushed cheeks
    c.ellipse(352, 716, 40, 24, (250, 170, 150))
    c.ellipse(652, 716, 40, 24, (250, 170, 150))
    # sweat flying off
    drop(c, 150, 600, 24, rot=-0.7)
    drop(c, 104, 700, 18, rot=-1.0)
    drop(c, 214, 716, 16, rot=-0.5)


def arms_and_props(c):
    # left arm reaching up with the feather (feather itself drawn over cat)
    c.bezier((262, 736), (150, 720), (118, 640), (168, 566), 34, INK)
    c.bezier((262, 736), (150, 720), (118, 640), (168, 566), 20, RED_D)
    c.outlined_ellipse(172, 560, 30, 30, CREAM, 6)
    # sound arcs from the left bell + motion ticks (megaphone drawn later)
    for r in (42, 78, 114):
        c.arc(168, 472, r, math.radians(140), math.radians(262), 11,
              (255, 214, 90), ry=r * 0.82)
    for x1, y1, x2, y2 in [(104, 404, 62, 370), (150, 370, 126, 320),
                           (268, 362, 292, 314), (92, 510, 42, 506)]:
        c.line(x1, y1, x2, y2, 12, GOLD)


def megaphone(c):
    # right arm hoisting a megaphone at the cat's ear, drawn over the cat
    c.bezier((748, 736), (848, 752), (902, 716), (898, 668), 34, INK)
    c.bezier((748, 736), (848, 752), (902, 716), (898, 668), 20, RED_D)
    # cone tapering from the flared opening down to the hand
    c.outlined_polygon([(896, 682), (800, 604), (944, 482), (928, 664)],
                       TEAL, 8)
    c.polygon([(896, 682), (848, 604), (932, 536), (922, 664)], TEAL_D)
    c.ellipse(872, 543, 96, 41, INK, rot=-0.68)
    c.ellipse(872, 543, 86, 33, (190, 240, 240), rot=-0.68)
    c.ellipse(872, 543, 50, 18, TEAL_D, rot=-0.68)
    c.line(866, 696, 930, 678, 16, INK)
    c.outlined_ellipse(898, 660, 31, 31, CREAM, 6)
    for i in range(3):
        c.arc(898, 660, 20 - i * 2, math.radians(300 + i * 40),
              math.radians(420 + i * 40), 6, INK)


def cat(c):
    # tail curling up around the left bell, tip flicking in its sleep
    c.bezier((238, 430), (96, 430), (84, 300), (196, 252), 62, INK)
    c.bezier((238, 430), (96, 430), (84, 300), (196, 252), 46, CAT)
    for x, y, a in [(128, 392, 0.9), (104, 322, 0.4), (140, 268, -0.3)]:
        c.line(x - 20 * math.cos(a), y - 20 * math.sin(a),
               x + 20 * math.cos(a), y + 20 * math.sin(a), 17, CAT_D)
    c.ellipse(202, 252, 27, 23, CAT_L, rot=-0.6)
    # hind leg dangling off the left side, toes splayed
    c.bezier((300, 452), (212, 500), (196, 586), (226, 656), 78, INK)
    c.bezier((300, 452), (212, 500), (196, 586), (226, 656), 60, CAT)
    c.outlined_ellipse(232, 672, 52, 40, CAT_L, 7, rot=0.3)
    for dx in (-30, -10, 12, 32):
        c.line(232 + dx, 692, 232 + dx * 1.25, 714, 8, INK)
        c.ellipse(232 + dx * 1.25, 718, 9, 11, PINK)
    # body sprawled across the top of the clock like a mattress topper:
    # rump bump, dipped back, sagging underside (Chaikin-smoothed outline)
    pts = [(168, 438), (182, 330), (286, 268), (468, 282), (642, 276),
           (764, 330), (748, 438), (624, 496), (468, 516), (316, 502),
           (206, 482)]
    for _ in range(3):
        sm = []
        for a, b in zip(pts, pts[1:] + pts[:1]):
            sm.append((a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25))
            sm.append((a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75))
        pts = sm
    c.outlined_polygon(pts, CAT, 8)
    # back stripes: short strokes following the spine
    for x, y0 in [(330, 306), (428, 292), (526, 290), (622, 300)]:
        c.polyline([(x, y0), (x - 14, y0 + 34), (x - 10, y0 + 68)], 15, CAT_D)
    # haunch and shoulder creases so the loaf reads as a cat
    c.arc(300, 404, 92, math.radians(-58), math.radians(72), 10, CAT_D, ry=104)
    c.arc(688, 396, 78, math.radians(108), math.radians(238), 10, CAT_D, ry=92)
    # front paw draped down over the clock's face, lazily muffling it
    c.bezier((676, 452), (724, 540), (716, 630), (676, 700), 76, INK)
    c.bezier((676, 452), (724, 540), (716, 630), (676, 700), 58, CAT)
    for y in (528, 592):
        c.line(692, y, 736, y + 14, 16, CAT_D)
    c.outlined_ellipse(668, 716, 54, 44, CAT_L, 7, rot=-0.25)
    for dx in (-32, -11, 11, 32):
        c.line(668 + dx, 738, 668 + dx * 1.2, 762, 8, INK)
        c.ellipse(668 + dx * 1.2, 766, 9, 11, PINK)
    # head pillowed on the right bell, cheek squished flat
    c.polygon([(742, 330), (716, 222), (806, 282)], INK)
    c.polygon([(748, 322), (732, 244), (792, 286)], CAT)
    c.polygon([(752, 306), (744, 264), (780, 288)], PINK)
    c.polygon([(884, 300), (946, 214), (962, 330)], INK)
    c.polygon([(890, 300), (938, 238), (948, 322)], CAT)
    c.polygon([(902, 292), (932, 258), (936, 308)], PINK)
    c.outlined_ellipse(838, 402, 138, 122, CAT, 8, rot=0.08)
    c.ellipse(800, 330, 92, 52, CAT_L, rot=-0.15)
    # forehead stripes
    for x in (782, 826, 870):
        c.line(x, 292, x - 6, 336, 15, CAT_D)
    # blissfully shut eyes (happy arcs), one ear folded against the noise
    c.arc(778, 404, 34, math.radians(18), math.radians(162), 11, INK, ry=24)
    c.arc(888, 398, 34, math.radians(18), math.radians(162), 11, INK, ry=24)
    # muzzle, tiny nose, contented smile, drool of deep sleep
    c.ellipse(838, 470, 74, 48, BELLY)
    c.polygon([(820, 446), (856, 446), (838, 466)], PINK)
    c.arc(816, 462, 24, math.radians(15), math.radians(150), 8, INK, ry=18)
    c.arc(860, 462, 24, math.radians(30), math.radians(165), 8, INK, ry=18)
    drop(c, 884, 512, 13)
    # whiskers, utterly relaxed and drooping
    for x1, y1, x2, y2 in [(772, 458, 694, 442), (770, 478, 696, 484),
                           (772, 496, 706, 524), (904, 452, 978, 430),
                           (906, 474, 982, 478), (902, 494, 968, 520)]:
        c.line(x1, y1, x2, y2, 6, (255, 244, 224))
    # rosy cheek
    c.ellipse(742, 462, 30, 18, (250, 168, 128))
    c.ellipse(934, 452, 28, 17, (250, 168, 128))


def feather_and_dream(c):
    # feather tickling the belly to zero effect: a narrow pink plume
    c.line(172, 560, 500, 438, 10, INK)
    c.ellipse(402, 468, 118, 34, INK, rot=-0.42)
    c.ellipse(402, 468, 110, 27, (248, 168, 205), rot=-0.42)
    c.ellipse(414, 458, 84, 16, (252, 205, 228), rot=-0.42)
    for t in range(7):
        x = 322 + t * 27
        y = 502 - t * 12
        c.line(x, y, x + 4, y - 30, 5, (238, 150, 195))
        c.line(x, y, x + 26, y + 16, 5, (238, 150, 195))
    c.line(286, 520, 506, 432, 7, (190, 110, 150))
    # tickle sparkles where feather meets belly
    for x, y in [(524, 470), (548, 510), (500, 528)]:
        c.line(x - 13, y, x + 13, y, 6, GOLD)
        c.line(x, y - 13, x, y + 13, 6, GOLD)
    # dream bubble: the cat is dreaming of a fish, not waking up
    c.outlined_ellipse(724, 226, 24, 20, WHITE, 5)
    c.outlined_ellipse(764, 186, 36, 30, WHITE, 5)
    c.outlined_ellipse(848, 128, 118, 84, WHITE, 7)
    c.ellipse(862, 128, 58, 34, TEAL, rot=-0.08)
    c.polygon([(812, 128), (762, 92), (766, 164)], TEAL_D)
    c.polygon([(850, 100), (884, 76), (892, 108)], GOLD)
    c.ellipse(896, 118, 8, 8, INK)
    c.ellipse(899, 115, 3, 3, WHITE)
    c.arc(868, 128, 30, math.radians(-70), math.radians(70), 7, TEAL_D, ry=34)
    for x, y, s in [(796, 84, 9), (930, 78, 7), (806, 176, 7)]:
        c.ellipse(x, y, s, s, BLUE)
        c.ellipse(x - s // 3, y - s // 3, s // 3, s // 3, WHITE)


def floor_props(c):
    # spilled coffee, already tried
    c.ellipse(150, 968, 108, 26, BROWN)
    c.ellipse(196, 956, 58, 16, (140, 96, 60))
    c.outlined_polygon([(96, 902), (176, 902), (162, 962), (110, 962)],
                       WHITE, 7)
    c.rect(100, 916, 72, 16, RED)
    c.arc(182, 930, 26, math.radians(-80), math.radians(80), 12, INK, ry=30)
    c.arc(182, 930, 26, math.radians(-80), math.radians(80), 6, WHITE, ry=30)
    # toy mouse, ignored
    c.ellipse(872, 958, 62, 34, INK, rot=-0.12)
    c.ellipse(872, 958, 55, 28, GREY, rot=-0.12)
    c.ellipse(920, 942, 30, 24, GREY)
    c.ellipse(906, 916, 17, 17, GREY)
    c.ellipse(906, 916, 9, 9, PINK)
    c.ellipse(934, 938, 5, 5, INK)
    c.ellipse(950, 950, 8, 6, PINK)
    c.bezier((818, 962), (756, 982), (724, 946), (748, 918), 9, PINK)
    # dropped cymbal, also already tried
    c.outlined_ellipse(560, 982, 86, 24, GOLD, 6)
    c.ellipse(560, 976, 34, 13, GOLD_D)
    c.ellipse(560, 972, 13, 7, (255, 226, 150))


def render():
    c = Canvas()
    background(c)
    clock(c)
    arms_and_props(c)
    cat(c)
    megaphone(c)
    feather_and_dream(c)
    floor_props(c)
    # box downsample 2x -> 1024x1024
    src = c.px
    raw = bytearray()
    for y in range(OUT_H):
        raw.append(0)
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        for x in range(OUT_W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            raw.append((src[i0] + src[i0 + 3] + src[i1] + src[i1 + 3]) >> 2)
            raw.append((src[i0 + 1] + src[i0 + 4] + src[i1 + 1] + src[i1 + 4]) >> 2)
            raw.append((src[i0 + 2] + src[i0 + 5] + src[i1 + 2] + src[i1 + 5]) >> 2)
    return bytes(raw)


def png_bytes(raw):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    ihdr = struct.pack(">IIBBBBB", OUT_W, OUT_H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main(argv):
    out_dir = argv[1] if len(argv) > 1 else os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(render())
    assert len(data) <= 1048576, len(data)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
