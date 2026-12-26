"""Procedurally draw a wordless western standoff: robot vacuum vs one sock.

Offline, Pillow only. Renders at 2x and downsamples to a crisp 1024x1024 PNG.
No text anywhere in the image.
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample factor
W = H = 1024


def sc(v):
    return int(round(v * S))


def box(b):
    return [sc(x) for x in b]


def pts(p):
    return [(sc(x), sc(y)) for x, y in p]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(img, y0, y1, stops):
    """Vertical gradient between (pos, color) stops, pos in 0..1."""
    d = ImageDraw.Draw(img)
    for y in range(y0, y1):
        t = (y - y0) / max(1, (y1 - y0 - 1))
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]
            p1, c1 = stops[i + 1]
            if p0 <= t <= p1:
                col = lerp(c0, c1, (t - p0) / max(1e-6, p1 - p0))
                break
        else:
            col = stops[-1][1]
        d.line([(0, sc(y)), (sc(W), sc(y))], fill=col, width=S)


def star(cx, cy, r_out, r_in, rot=-math.pi / 2, n=5):
    out = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = rot + i * math.pi / n
        out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def cactus(d, x, y, h, col, dark):
    w = h * 0.16
    d.rounded_rectangle(box([x - w / 2, y - h, x + w / 2, y]), radius=sc(w / 2),
                        fill=col, outline=dark, width=sc(4))
    # arms
    for side, ay, ah in ((-1, 0.62, 0.34), (1, 0.48, 0.28)):
        ax = x + side * w * 1.15
        top = y - h * ay
        d.line(pts([(x + side * w / 2, top + h * ah * 0.55), (ax, top + h * ah * 0.55)]),
               fill=col, width=sc(w * 0.72))
        d.rounded_rectangle(box([ax - w * 0.36, top, ax + w * 0.36, top + h * ah]),
                            radius=sc(w * 0.36), fill=col, outline=dark, width=sc(4))
    for fx in (-0.22, 0.0, 0.22):
        d.line(pts([(x + fx * w, y - h + 12), (x + fx * w, y - 10)]),
               fill=dark, width=sc(3))


def draw_scene():
    ink = (34, 30, 44)
    img = Image.new("RGB", (sc(W), sc(H)), (38, 92, 96))
    # ---- living-room wall (deep teal) over a wooden floor
    gradient(img, 0, 648, [
        (0.0, (30, 74, 82)), (0.55, (42, 102, 104)), (1.0, (58, 118, 112)),
    ])
    gradient(img, 645, 1024, [
        (0.0, (172, 112, 66)), (0.45, (152, 94, 54)), (1.0, (122, 72, 42)),
    ])
    d = ImageDraw.Draw(img, "RGBA")
    # floorboards: horizontals + seams fanning from the back wall
    for y in (682, 728, 788, 862, 950):
        d.line(pts([(0, y), (1024, y)]), fill=(92, 54, 32, 150), width=sc(4))
    for xb in (-260, 40, 330, 512, 700, 990, 1290):
        d.line(pts([(512 + (xb - 512) * 0.28, 648), (xb, 1024)]),
               fill=(92, 54, 32, 110), width=sc(4))
    # skirting board where wall meets floor
    d.rectangle(box([0, 618, 1024, 648]), fill=(238, 226, 204))
    d.line(pts([(0, 618), (1024, 618)]), fill=ink, width=sc(4))

    # ---- big picture window: the western sunset is outside, the duel is in
    win = Image.new("RGB", (sc(W), sc(H)), (38, 24, 74))
    gradient(win, 64, 614, [
        (0.0, (38, 24, 74)), (0.35, (110, 44, 96)), (0.62, (205, 80, 74)),
        (0.85, (244, 141, 66)), (1.0, (252, 196, 96)),
    ])
    wd = ImageDraw.Draw(win, "RGBA")
    for r, a in ((255, 26), (198, 40), (155, 60)):  # sun glow, centre stage
        wd.ellipse(box([512 - r, 505 - r, 512 + r, 505 + r]), fill=(255, 205, 110, a))
    wd.ellipse(box([512 - 120, 505 - 120, 512 + 120, 505 + 120]), fill=(255, 224, 150))
    wd.ellipse(box([512 - 120, 505 - 120, 512 + 120, 505 + 120]),
               outline=(255, 240, 190), width=sc(4))
    for cx, cy, cw, col in [(320, 150, 250, (88, 40, 92, 170)),
                            (705, 120, 270, (76, 34, 86, 170)),
                            (300, 268, 200, (150, 58, 96, 150)),
                            (730, 252, 215, (168, 66, 92, 150)),
                            (275, 372, 165, (214, 96, 84, 130)),
                            (755, 362, 175, (224, 104, 82, 130))]:
        wd.rounded_rectangle(box([cx - cw / 2, cy - 12, cx + cw / 2, cy + 12]),
                             radius=sc(12), fill=col)
        wd.rounded_rectangle(box([cx - cw / 3, cy + 15, cx + cw / 3, cy + 32]),
                             radius=sc(8), fill=col)
    for bx, by, s in [(380, 165, 15), (430, 138, 11), (610, 155, 13), (652, 188, 10)]:
        wd.arc(box([bx - s, by - s * 0.7, bx, by + s * 0.7]), 200, 340,
               fill=(30, 18, 48), width=sc(4))
        wd.arc(box([bx, by - s * 0.7, bx + s, by + s * 0.7]), 200, 340,
               fill=(30, 18, 48), width=sc(4))
    mesa_far, mesa_near = (122, 52, 84), (84, 36, 68)
    wd.polygon(pts([(178, 614), (178, 478), (255, 478), (282, 436), (408, 436),
                    (432, 478), (462, 614)]), fill=mesa_far)
    wd.polygon(pts([(846, 614), (846, 468), (782, 468), (758, 420), (640, 420),
                    (616, 468), (580, 614)]), fill=mesa_far)
    wd.polygon(pts([(178, 614), (178, 545), (292, 545), (320, 508), (420, 508),
                    (448, 614)]), fill=mesa_near)
    wd.polygon(pts([(846, 614), (846, 538), (742, 538), (716, 498), (622, 498),
                    (598, 614)]), fill=mesa_near)
    for y, x0, x1 in [(462, 292, 398), (528, 205, 300), (448, 652, 748), (522, 752, 828)]:
        wd.line(pts([(x0, y), (x1, y)]), fill=(255, 170, 110, 90), width=sc(5))
    wd.rectangle(box([178, 578, 846, 614]), fill=(226, 138, 78))  # desert strip
    mask = Image.new("L", (sc(W), sc(H)), 0)
    ImageDraw.Draw(mask).rounded_rectangle(box([178, 64, 846, 614]),
                                           radius=sc(26), fill=255)
    img.paste(win, (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    # window frame + sill
    d.rounded_rectangle(box([178, 64, 846, 614]), radius=sc(26),
                        outline=ink, width=sc(16))
    d.rounded_rectangle(box([178, 64, 846, 614]), radius=sc(26),
                        outline=(240, 222, 192), width=sc(8))
    d.rounded_rectangle(box([158, 610, 866, 640]), radius=sc(8),
                        fill=(240, 222, 192), outline=ink, width=sc(5))
    # curtains tied back at both sides of the window
    for flip in (1, -1):
        cx0 = 512 + flip * 334
        drape = [(cx0, 70), (cx0 - flip * 78, 70), (cx0 - flip * 58, 300),
                 (cx0 - flip * 72, 462), (cx0 - flip * 34, 606), (cx0, 606)]
        d.polygon(pts(drape), fill=(214, 150, 62), outline=ink, width=sc(6))
        for off in (18, 40, 60):
            d.line(pts([(cx0 - flip * off, 84), (cx0 - flip * (off - 8), 300),
                        (cx0 - flip * (off + 6), 462), (cx0 - flip * (off - 14), 592)]),
                   fill=(176, 112, 40), width=sc(5))
        d.line(pts([(cx0 - flip * 76, 462), (cx0, 486)]), fill=(150, 58, 52), width=sc(14))
    d.line(pts([(138, 52), (886, 52)]), fill=(92, 58, 36), width=sc(10))  # rod
    for fx in (132, 892):
        d.ellipse(box([fx - 13, 39, fx + 13, 65]), fill=(146, 92, 52),
                  outline=ink, width=sc(4))

    # wall clock at high noon (wordless: ticks only, both hands up)
    ccx, ccy, cr = 88, 182, 56
    d.ellipse(box([ccx - cr, ccy - cr, ccx + cr, ccy + cr]),
              fill=(248, 242, 228), outline=ink, width=sc(7))
    for i in range(12):
        a = i * math.pi / 6
        d.line(pts([(ccx + (cr - 13) * math.sin(a), ccy - (cr - 13) * math.cos(a)),
                    (ccx + (cr - 6) * math.sin(a), ccy - (cr - 6) * math.cos(a))]),
               fill=ink, width=sc(4))
    d.line(pts([(ccx, ccy), (ccx, ccy - 30)]), fill=ink, width=sc(8))
    d.line(pts([(ccx, ccy), (ccx + 3, ccy - 44)]), fill=(216, 84, 78), width=sc(6))
    d.ellipse(box([ccx - 6, ccy - 6, ccx + 6, ccy + 6]), fill=ink)

    # framed cactus print on the right wall (no words, just the picture)
    d.rounded_rectangle(box([894, 106, 988, 254]), radius=sc(8),
                        fill=(110, 44, 96), outline=(92, 58, 36), width=sc(10))
    d.ellipse(box([916, 150, 966, 200]), fill=(255, 205, 110))
    d.rectangle(box([902, 222, 980, 246]), fill=(226, 138, 78))
    cactus(d, 941, 240, 72, (38, 96, 66), (22, 62, 44))

    # the vacuum's charging dock, abandoned against the left wall
    d.polygon(pts([(14, 686), (146, 686), (122, 656), (26, 656)]),
              fill=(52, 56, 72), outline=ink, width=sc(5))  # dock ramp
    d.rounded_rectangle(box([22, 580, 116, 664]), radius=sc(14),
                        fill=(64, 70, 88), outline=ink, width=sc(6))
    d.rounded_rectangle(box([40, 598, 98, 624]), radius=sc(8), fill=(40, 42, 56))
    for gx in (52, 78):  # charging contacts
        d.rounded_rectangle(box([gx, 636, gx + 12, 652]), radius=sc(3),
                            fill=(250, 196, 64), outline=ink, width=sc(3))
    d.ellipse(box([62, 582, 76, 594]), fill=(110, 230, 150), outline=ink, width=sc(3))
    d.arc(box([96, 640, 168, 712]), 90, 210, fill=ink, width=sc(5))  # loose cable

    # potted cactus on the floor at the right, echoing the window desert
    cactus(d, 958, 748, 178, (38, 96, 66), (22, 62, 44))
    d.polygon(pts([(922, 742), (994, 742), (984, 824), (932, 824)]),
              fill=(196, 96, 58), outline=ink, width=sc(6))
    d.rectangle(box([916, 730, 1000, 752]), fill=(216, 116, 72), outline=ink, width=sc(5))

    # ---- the rug arena (perspective trapezoid, woven pattern)
    rug = [(150, 688), (874, 688), (992, 972), (32, 972)]
    d.polygon(pts([(x, y + 14) for x, y in rug]), fill=(90, 40, 34, 160))  # rug shadow
    d.polygon(pts(rug), fill=(158, 42, 44), outline=(84, 24, 30), width=sc(6))

    def rug_inset(t):
        cx, cy = 512, 830
        return [(cx + (x - cx) * (1 - t), cy + (y - cy) * (1 - t * 0.92)) for x, y in rug]

    for t, col, wdt in [(0.055, (240, 198, 120), 7), (0.11, (38, 92, 96), 10),
                        (0.17, (240, 198, 120), 5), (0.22, (196, 74, 58), 14)]:
        ring = rug_inset(t)
        d.line(pts(ring + [ring[0]]), fill=col, width=sc(wdt), joint="curve")
    # diamond row across the rug
    for i in range(7):
        cx = 205 + i * 102
        cy = 905
        d.polygon(pts([(cx, cy - 26), (cx + 30, cy), (cx, cy + 26), (cx - 30, cy)]),
                  fill=(240, 198, 120), outline=(84, 24, 30), width=sc(3))
        d.polygon(pts([(cx, cy - 12), (cx + 14, cy), (cx, cy + 12), (cx - 14, cy)]),
                  fill=(38, 92, 96))
    for i in range(5):
        cx = 312 + i * 100
        d.polygon(pts([(cx, 742 - 15), (cx + 18, 742), (cx, 742 + 15), (cx - 18, 742)]),
                  fill=(240, 198, 120, 200))
    # fringe on the near edge
    for i in range(25):
        x = 55 + i * 38
        d.line(pts([(x, 972), (x - 4, 1002)]), fill=(240, 214, 160), width=sc(5))

    # long shadows thrown toward the viewer
    d.ellipse(box([95, 742, 545, 845]), fill=(70, 28, 40, 110))
    d.polygon(pts([(690, 800), (845, 800), (935, 985), (760, 985)]),
              fill=(70, 28, 40, 100))

    # dust puffs behind the robot (it rolled in fast, then stopped)
    for cx, cy, r, a in [(92, 730, 34, 150), (128, 762, 26, 170), (70, 775, 20, 130),
                         (150, 720, 18, 120)]:
        d.ellipse(box([cx - r, cy - r * 0.7, cx + r, cy + r * 0.7]),
                  fill=(238, 196, 150, a))

    # ================= ROBOT VACUUM (left, sheriff) =================
    # body: squat disc seen at a slight angle
    d.ellipse(box([118, 618, 512, 812]), fill=(52, 56, 72), outline=ink, width=sc(7))
    d.ellipse(box([118, 600, 512, 794]), fill=(226, 230, 238), outline=ink, width=sc(7))
    # lower bumper band (front, facing the sock)
    d.arc(box([118, 600, 512, 794]), -38, 62, fill=(64, 70, 88), width=sc(30))
    d.arc(box([150, 616, 480, 778]), -30, 55, fill=(120, 200, 220), width=sc(9))
    # top plate
    d.ellipse(box([158, 622, 472, 762]), fill=(244, 246, 250), outline=(170, 178, 196),
              width=sc(5))
    d.ellipse(box([196, 640, 434, 744]), outline=(196, 204, 220), width=sc(4))
    # lidar turret
    d.ellipse(box([222, 596, 330, 668]), fill=(64, 70, 88), outline=ink, width=sc(6))
    d.ellipse(box([238, 604, 314, 652]), fill=(96, 104, 126))
    d.ellipse(box([262, 612, 290, 638]), fill=(255, 92, 84), outline=ink, width=sc(4))
    d.ellipse(box([270, 616, 280, 626]), fill=(255, 220, 210))
    # sheriff star badge on top
    d.polygon(pts(star(392, 706, 34, 15)), fill=(250, 196, 64), outline=(160, 104, 20),
              width=sc(4))
    d.ellipse(box([384, 698, 400, 714]), fill=(255, 226, 140), outline=(160, 104, 20),
              width=sc(3))
    # buttons
    for bx, by in [(300, 722), (338, 732)]:
        d.ellipse(box([bx - 11, by - 8, bx + 11, by + 8]), fill=(120, 200, 220),
                  outline=ink, width=sc(3))
    # angry eyes locked on the sock (front-right of the dome)
    for ex, ey in [(414, 650), (468, 668)]:
        d.ellipse(box([ex - 26, ey - 21, ex + 26, ey + 21]), fill=(255, 255, 255),
                  outline=ink, width=sc(5))
        d.ellipse(box([ex + 6, ey - 10, ex + 24, ey + 10]), fill=ink)  # pupil far right
        d.ellipse(box([ex + 12, ey - 6, ex + 17, ey - 1]), fill=(255, 255, 255))
    d.line(pts([(386, 616), (440, 638)]), fill=ink, width=sc(12))   # brow \ 
    d.line(pts([(498, 634), (446, 652)]), fill=ink, width=sc(12))   # brow /
    # grim mouth slit
    d.line(pts([(438, 716), (486, 724)]), fill=ink, width=sc(7))
    # front bumper sensors, so the disc reads as a vacuum, not a plate
    for sx2, sy2 in [(472, 758), (492, 738), (500, 714)]:
        d.ellipse(box([sx2 - 8, sy2 - 6, sx2 + 8, sy2 + 6]), fill=(120, 200, 220),
                  outline=ink, width=sc(3))
    # spinning side brush at the front corner, bristles fanned like fingers
    # twitching over a holster
    bx, by = 498, 776
    for ang in (-0.85, -0.45, -0.05, 0.35, 0.75):
        ex2 = bx + 66 * math.cos(ang)
        ey2 = by + 40 * math.sin(ang) + 16
        d.line(pts([(bx, by), (ex2, ey2)]), fill=ink, width=sc(11))
        d.line(pts([(bx, by), (ex2, ey2)]), fill=(250, 196, 64), width=sc(7))
    d.ellipse(box([bx - 14, by - 11, bx + 14, by + 11]), fill=(64, 70, 88),
              outline=ink, width=sc(4))
    # wheel hint
    d.ellipse(box([196, 776, 262, 816]), fill=(40, 42, 56), outline=ink, width=sc(5))

    # ================= THE SOCK (right, gunslinger) =================
    # sock silhouette: upright leg, heel at back-right, toe pointing left
    sock_pts = [
        (692, 392), (700, 520), (694, 640), (668, 700), (622, 736), (596, 772),
        (600, 806), (640, 824), (742, 824), (812, 812), (838, 772), (830, 700),
        (822, 540), (818, 392),
    ]
    # smooth the silhouette through a mask so stripes clip to the sock
    mask = Image.new("L", (sc(W), sc(H)), 0)
    md = ImageDraw.Draw(mask)
    md.polygon(pts(sock_pts), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(sc(6)))
    sock_layer = Image.new("RGBA", (sc(W), sc(H)), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sock_layer)
    sd.rectangle(box([560, 360, 880, 850]), fill=(246, 240, 226, 255))
    # heel + toe patches
    sd.ellipse(box([762, 700, 868, 832]), fill=(216, 84, 78, 255))
    sd.ellipse(box([548, 716, 680, 850]), fill=(216, 84, 78, 255))
    # cuff stripes
    sd.rectangle(box([560, 392, 880, 428]), fill=(216, 84, 78, 255))
    sd.rectangle(box([560, 436, 880, 462]), fill=(38, 130, 140, 255))
    sd.rectangle(box([560, 470, 880, 488]), fill=(216, 84, 78, 255))
    # knit shading on the right edge
    sd.rectangle(box([788, 360, 880, 850]), fill=(226, 214, 192, 255))
    img.paste(sock_layer, (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    d.line(pts(sock_pts + [sock_pts[0]]), fill=ink, width=sc(7), joint="curve")
    # cuff opening
    d.ellipse(box([692, 372, 818, 414]), fill=(120, 96, 84), outline=ink, width=sc(6))
    d.ellipse(box([714, 382, 796, 406]), fill=(70, 52, 48))
    # toe stitching
    d.arc(box([596, 724, 690, 824]), 95, 265, fill=(150, 52, 50), width=sc(5))
    # spur on the heel
    d.polygon(pts(star(852, 792, 26, 11, n=8)), fill=(250, 196, 64),
              outline=(160, 104, 20), width=sc(3))
    d.ellipse(box([844, 784, 860, 800]), fill=(120, 80, 30))

    # sock's face: one visible eye, narrowed, staring left; gritted mouth
    ex, ey = 726, 560
    d.ellipse(box([ex - 24, ey - 20, ex + 24, ey + 20]), fill=(255, 255, 255),
              outline=ink, width=sc(6))
    d.ellipse(box([ex - 23, ey - 9, ex - 5, ey + 9]), fill=ink)  # pupil far left
    d.ellipse(box([ex - 19, ey - 7, ex - 13, ey - 1]), fill=(255, 255, 255))
    d.line(pts([(752, 524), (700, 542)]), fill=ink, width=sc(11))  # angry brow
    # second eye peeking at the edge
    d.ellipse(box([770, 544, 806, 578]), fill=(255, 255, 255), outline=ink, width=sc(5))
    d.ellipse(box([772, 553, 788, 569]), fill=ink)
    d.line(pts([(806, 530), (766, 540)]), fill=ink, width=sc(9))
    # gritted teeth
    d.rounded_rectangle(box([700, 612, 762, 640]), radius=sc(10), fill=(255, 255, 255),
                        outline=ink, width=sc(5))
    for tx in (716, 731, 746):
        d.line(pts([(tx, 614), (tx, 638)]), fill=ink, width=sc(3))
    d.line(pts([(702, 626), (760, 626)]), fill=ink, width=sc(3))
    # nervous sweat drop
    d.polygon(pts([(668, 512), (648, 552), (668, 566), (688, 552)]),
              fill=(120, 205, 245), outline=(50, 120, 180), width=sc(4))
    d.ellipse(box([656, 540, 666, 554]), fill=(220, 245, 255))
    # tiny arm hovering over an imaginary holster
    d.line(pts([(812, 600), (862, 648), (838, 700)]), fill=ink, width=sc(34),
           joint="curve")
    d.line(pts([(812, 600), (862, 648), (838, 700)]), fill=(246, 240, 226), width=sc(24),
           joint="curve")
    for fx in range(3):  # fingers twitching
        d.line(pts([(838, 700), (822 + fx * 14, 728)]), fill=(246, 240, 226), width=sc(11))
    # gun belt slung low, holster holding a lint roller under the hand
    d.polygon(pts([(686, 664), (834, 652), (836, 686), (690, 698)]),
              fill=(104, 62, 34), outline=ink, width=sc(5))
    d.rounded_rectangle(box([738, 658, 782, 690]), radius=sc(7),
                        fill=(250, 196, 64), outline=(160, 104, 20), width=sc(5))
    d.polygon(pts(star(760, 674, 13, 6)), fill=(255, 226, 140))
    d.rounded_rectangle(box([818, 700, 872, 778]), radius=sc(12),
                        fill=(146, 92, 52), outline=ink, width=sc(6))
    d.line(pts([(824, 726), (866, 726)]), fill=(104, 62, 34), width=sc(6))
    # lint roller poking out of the holster, handle up toward the fingers
    d.line(pts([(852, 716), (870, 654)]), fill=ink, width=sc(16))
    d.line(pts([(852, 716), (870, 654)]), fill=(216, 84, 78), width=sc(10))
    d.rounded_rectangle(box([830, 616, 910, 654]), radius=sc(16),
                        fill=(248, 246, 240), outline=ink, width=sc(5))
    d.line(pts([(842, 628), (898, 628)]), fill=(196, 204, 220), width=sc(4))
    d.line(pts([(842, 642), (898, 642)]), fill=(196, 204, 220), width=sc(4))

    # cowboy hat, tilted low over the cuff
    hat = (146, 92, 52)
    hat_dark = (104, 62, 34)
    d.polygon(pts([(690, 388), (700, 306), (730, 284), (782, 284), (814, 306), (824, 388)]),
              fill=hat, outline=ink, width=sc(6))
    d.polygon(pts([(694, 356), (820, 356), (824, 388), (690, 388)]), fill=(84, 40, 36))
    d.polygon(pts(star(757, 372, 15, 7)), fill=(250, 196, 64), outline=(160, 104, 20),
              width=sc(3))
    d.ellipse(box([606, 366, 908, 428]), fill=hat, outline=ink, width=sc(7))
    d.ellipse(box([606, 366, 908, 428]), outline=hat_dark, width=sc(3))
    d.arc(box([640, 376, 874, 420]), 15, 165, fill=hat_dark, width=sc(5))

    # ================= tumbleweed crossing between them =================
    tx, ty, tr = 550, 842, 50
    d.ellipse(box([tx - tr, ty - tr * 0.82, tx + tr, ty + tr * 0.82]),
              fill=(232, 190, 120, 200))
    rng2 = random.Random(3)
    for _ in range(46):
        a1, a2 = rng2.uniform(0, 6.28), rng2.uniform(0, 6.28)
        r1, r2 = rng2.uniform(0.35, 1.0) * tr, rng2.uniform(0.35, 1.0) * tr
        d.line(pts([(tx + r1 * math.cos(a1), ty + r1 * 0.82 * math.sin(a1)),
                    (tx + r2 * math.cos(a2), ty + r2 * 0.82 * math.sin(a2))]),
               fill=(122, 78, 38), width=sc(5))
    d.ellipse(box([tx - tr, ty - tr * 0.82, tx + tr, ty + tr * 0.82]),
              outline=(110, 68, 32), width=sc(6))
    # motion ticks trailing the tumbleweed
    for mx, my in [(462, 822), (472, 850), (460, 876)]:
        d.line(pts([(mx, my), (mx + 34, my)]), fill=(255, 220, 170, 170), width=sc(6))

    # tension spark where the locked gazes meet, midway between the rivals
    sx, sy = 578, 562
    for ang in (0.4, 1.2, 2.0, 2.8, 3.6, 4.4, 5.2, 6.0):
        d.line(pts([(sx + 13 * math.cos(ang), sy + 13 * math.sin(ang)),
                    (sx + 32 * math.cos(ang), sy + 32 * math.sin(ang))]),
               fill=ink, width=sc(10))
        d.line(pts([(sx + 13 * math.cos(ang), sy + 13 * math.sin(ang)),
                    (sx + 32 * math.cos(ang), sy + 32 * math.sin(ang))]),
               fill=(255, 226, 120), width=sc(6))
    d.ellipse(box([sx - 10, sy - 10, sx + 10, sy + 10]), fill=(255, 240, 170),
              outline=ink, width=sc(3))

    # vignette
    vig = Image.new("L", (sc(W), sc(H)), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse(box([-260, -200, 1284, 1224]), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(sc(120)))
    dark = Image.new("RGB", (sc(W), sc(H)), (24, 12, 34))
    img = Image.composite(img, dark, vig)

    return img.resize((W, H), Image.LANCZOS)


def main():
    out = Path(__file__).resolve().parent / "entry.png"
    draw_scene().save(out)
    print(out)


if __name__ == "__main__":
    main()
