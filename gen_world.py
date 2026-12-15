"""
Tekstur dunia V4: 12 tema, 11 hazard, 12 boss, musuh per dunia.
Dipanggil otomatis oleh gen_textures.py  (python gen_textures.py)
"""
import math
import random

from gen_textures import OUT, PAL, C, Px, human, lie_from, shade, sword_px, vgrad  # noqa: F401


def _rnd(name):
    return random.Random(sum(ord(c) * (i + 3) for i, c in enumerate(name)))


def col(t, a=255):
    return (t[0], t[1], t[2], a)


# =================================================================
# MOTIF (semua dibuat berulang mulus di sumbu-x: lebar 256)
# =================================================================
def ridge(p, c, base, amp, f1=2, f2=5, ph=0.0, bottom=127):
    for x in range(256):
        h = int(base + amp * math.sin(x / 256 * 6.2832 * f1 + ph) + amp * 0.5 * math.sin(x / 256 * 6.2832 * f2 + ph * 2))
        h = max(0, min(h, bottom))
        p.rect(x, h, x, bottom, c)


def stalac(p, c, rnd, n, hmin, hmax, y0=0):
    for i in range(n):
        x = int((i + rnd.random() * 0.6) * 256 / n) + 4
        h = rnd.randint(hmin, hmax)
        w = rnd.randint(3, 6)
        p.poly([(x - w, y0), (x + w, y0), (x, y0 + h)], c)


def spires(p, c, hl, rnd, n, hmin, hmax, base=127, wmin=4, wmax=8):
    for i in range(n):
        x = int((i + rnd.random() * 0.5) * 256 / n) + 8
        h = rnd.randint(hmin, hmax)
        w = rnd.randint(wmin, wmax)
        p.poly([(x - w, base), (x, base - h), (x + w, base)], c)
        p.poly([(x, base), (x, base - h), (x + w, base)], hl)


def pillars(p, c, hl, xs, w, y0=0, y1=127, cap=True):
    for x in xs:
        p.rect(x, y0, x + w, y1, c)
        p.rect(x, y0, x + 1, y1, hl)
        if cap:
            p.rect(x - 2, y0, x + w + 2, y0 + 5, hl)
            p.rect(x - 2, y1 - 5, x + w + 2, y1, hl)


def clouds(p, rnd, n, ymin, ymax, c1, c2):
    for i in range(n):
        x = int((i + rnd.random() * 0.4) * 256 / n)
        y = rnd.randint(ymin, ymax)
        w = rnd.randint(30, 52)
        p.ell(x, y, x + w, y + 8, c2)
        p.ell(x + 6, y - 5, x + w - 8, y + 6, c1)
        p.ell(x + w // 2 - 6, y - 8, x + w // 2 + 10, y + 4, c1)


def bone_arch(p, x0, x1, ytop, c, hl):
    mid = (x0 + x1) // 2
    for k in range(-10, 11):
        t = k / 10.0
        x = int(mid + t * (x1 - x0) / 2)
        y = int(ytop + (1 - math.sqrt(max(0, 1 - t * t))) * 26)
        p.rect(x - 1, y, x, 127, c)
        if k % 3 == 0:
            p.rect(x - 1, y, x, y + 1, hl)


def crystal(p, x, base, h, w, c1, c2, c3):
    p.poly([(x - w, base), (x - w + 1, base - h * 0.6), (x, base - h), (x + w - 1, base - h * 0.6), (x + w, base)], c1)
    p.poly([(x, base), (x, base - h), (x + w - 1, base - h * 0.6), (x + w, base)], c2)
    p.line(x - w // 2, base - 2, x - w // 4, int(base - h * 0.7), c3)


def vein(p, x, y0, y1, c):
    px_ = x
    for y in range(y0, y1):
        px_ += random.choice((-1, 0, 0, 1))
        p.px(px_, y, c)


# =================================================================
# TEMA
# =================================================================
WORLD_THEMES = {
    "skull": dict(sky=((10, 8, 18), (56, 46, 66)), floor=(148, 140, 128), top=(214, 206, 190), plat=(172, 164, 148)),
    "lava": dict(sky=((22, 4, 4), (150, 40, 12)), floor=(62, 40, 38), top=(236, 112, 30), plat=(92, 58, 52)),
    "crystal": dict(sky=((6, 12, 30), (24, 70, 96)), floor=(44, 56, 84), top=(120, 220, 240), plat=(70, 110, 150)),
    "magma": dict(sky=((30, 6, 4), (190, 70, 20)), floor=(40, 30, 34), top=(210, 60, 30), plat=(70, 54, 58)),
    "reaper": dict(sky=((8, 12, 14), (44, 66, 60)), floor=(70, 78, 80), top=(120, 140, 134), plat=(96, 106, 106)),
    "verdant": dict(sky=((6, 26, 28), (60, 120, 80)), floor=(72, 52, 34), top=(86, 176, 70), plat=(110, 80, 50)),
    "zephyr": dict(sky=((60, 110, 190), (214, 236, 250)), floor=(176, 190, 210), top=(240, 248, 255), plat=(200, 214, 232)),
    "volt": dict(sky=((8, 8, 26), (36, 30, 70)), floor=(58, 60, 76), top=(250, 220, 60), plat=(84, 88, 110)),
    "terra": dict(sky=((16, 10, 8), (60, 40, 28)), floor=(92, 66, 44), top=(140, 104, 66), plat=(120, 86, 52)),
    "aqua": dict(sky=((4, 22, 40), (30, 110, 140)), floor=(46, 88, 112), top=(120, 210, 230), plat=(80, 140, 160)),
    "ignis": dict(sky=((30, 8, 6), (170, 50, 20)), floor=(58, 44, 44), top=(236, 90, 30), plat=(88, 66, 62)),
    "lumen": dict(sky=((250, 240, 200), (255, 255, 240)), floor=(220, 216, 208), top=(240, 210, 110), plat=(232, 228, 220)),
}


def far_near(name, far, near, rnd, T):
    D = lambda c, k=1.0: shade(col(c), k)
    fl, top, pl = T["floor"], T["top"], T["plat"]

    if name == "skull":
        far.rect(0, 0, 255, 127, C(40, 36, 46))
        for row in range(0, 128, 8):
            for bx in range(0, 256, 16):
                far.rect(bx + (8 if row // 8 % 2 else 0), row, bx + (8 if row // 8 % 2 else 0) + 14, row + 6,
                         shade(C(70, 64, 76), rnd.uniform(0.7, 1.0)))
        for x0 in range(0, 256, 64):
            bone_arch(far, x0 + 4, x0 + 60, 10, C(176, 168, 150), C(230, 224, 206))
        for x0 in (28, 156):
            far.ell(x0, 24, x0 + 26, 50, C(200, 192, 174))
            far.rect(x0 + 5, 33, x0 + 10, 40, C(10, 8, 14)); far.rect(x0 + 16, 33, x0 + 21, 40, C(10, 8, 14))
            far.rect(x0 + 8, 46, x0 + 18, 52, C(180, 172, 154))
            far.px(x0 + 7, 36, C(255, 70, 60)); far.px(x0 + 18, 36, C(255, 70, 60))
        for x0 in range(0, 256, 64):
            for yy in range(0, 120, 7):
                near.ell(x0 + 4, yy, x0 + 14, yy + 6, C(150, 142, 126))
                near.rect(x0 + 8, yy + 2, x0 + 10, yy + 4, C(70, 64, 70))
            for yy in range(10, 110, 22):
                near.line(x0 + 14, yy, x0 + 26, yy + 8, C(170, 162, 144)); near.line(x0 + 4, yy, x0 - 8, yy + 8, C(170, 162, 144))
    elif name == "lava":
        far.rect(0, 0, 255, 127, C(34, 14, 14))
        stalac(far, C(60, 28, 24), rnd, 14, 14, 40)
        ridge(far, C(46, 20, 18), 78, 10, 2, 6)
        for y in range(100, 128):
            far.rect(0, y, 255, y, C(210, 70 + (y - 100) * 3, 18))
        for x in range(0, 256, 6):
            far.rect(x, 100 + (x // 6 % 3), x + 3, 100 + (x // 6 % 3), C(255, 214, 90))
        ridge(far, C(30, 12, 12), 96, 8, 3, 7, 1.0, bottom=99)
        stalac(near, C(38, 18, 16), rnd, 7, 30, 70)
        for x0 in (30, 110, 190):
            near.rect(x0, 40, x0 + 14, 127, C(26, 12, 12))
            for yy in range(50, 120, 13):
                near.line(x0 + 3, yy, x0 + 9, yy + 5, C(255, 120, 30)); near.px(x0 + 9, yy + 5, C(255, 220, 100))
    elif name == "crystal":
        far.rect(0, 0, 255, 127, C(10, 22, 44))
        ridge(far, C(14, 34, 62), 88, 8, 2, 5)
        for i in range(9):
            x = int(i * 28 + 10 + rnd.random() * 8)
            crystal(far, x, 112, rnd.randint(34, 70), rnd.randint(5, 8), C(40, 150, 190), C(100, 220, 240), C(220, 255, 255))
        for i in range(5):
            x = int(i * 52 + 20)
            crystal(far, x, 112, rnd.randint(20, 36), 4, C(170, 70, 200), C(230, 130, 250), C(255, 220, 255))
        for i in range(8):
            x = int(i * 34 + 6)
            near.poly([(x - 5, 0), (x + 5, 0), (x, rnd.randint(24, 62))], C(30, 90, 130))
            near.poly([(x, 0), (x + 5, 0), (x, rnd.randint(24, 62))], C(70, 170, 210))
        for i in range(6):
            crystal(near, int(i * 44 + 14), 127, rnd.randint(30, 56), 6, C(24, 74, 112), C(60, 150, 190), C(190, 240, 255))
    elif name == "magma":
        far.rect(0, 0, 255, 127, C(50, 16, 12))
        for x0 in (40, 170):
            far.poly([(x0 - 40, 100), (x0, 44), (x0 + 40, 100)], C(40, 14, 12))
            far.poly([(x0 - 6, 52), (x0, 44), (x0 + 6, 52), (x0 + 3, 60), (x0 - 3, 60)], C(255, 150, 40))
            far.rect(x0 - 1, 40, x0 + 1, 48, C(255, 230, 120))
        for y in range(96, 128):
            far.rect(0, y, 255, y, C(220, 80 + (y - 96) * 2, 24))
        for x in range(0, 256, 5):
            far.rect(x, 98 + (x // 5 % 4) * 3, x + 3, 98 + (x // 5 % 4) * 3, C(255, 220, 110))
        for x0 in range(10, 256, 40):
            far.ell(x0, 60 - (x0 % 3) * 4, x0 + 22, 82, C(90, 40, 34, 160))
        spires(near, C(24, 14, 16), C(60, 34, 34), rnd, 8, 34, 80, base=127, wmin=5, wmax=9)
        for x in range(0, 256, 9):
            near.px(x + rnd.randint(0, 5), rnd.randint(30, 120), C(255, 160, 60))
    elif name == "reaper":
        far.rect(0, 0, 255, 127, C(20, 30, 32))
        for x0 in (50, 178):
            far.rect(x0, 30, x0 + 10, 110, C(46, 58, 58)); far.rect(x0 + 40, 30, x0 + 50, 110, C(46, 58, 58))
            for k in range(-8, 9):
                far.rect(x0 + 5 + 25 + k * 3, 24 + abs(k) // 2, x0 + 6 + 25 + k * 3, 30, C(46, 58, 58))
            far.rect(x0 + 10, 30, x0 + 40, 40, C(34, 44, 44))
        for x in range(8, 256, 20):
            far.rect(x, 108 - (x % 3) * 3, x + 8, 120, C(54, 66, 66)); far.ell(x, 102 - (x % 3) * 3, x + 8, 112, C(54, 66, 66))
        for i in range(14):
            x, y = rnd.randint(4, 250), rnd.randint(20, 100)
            far.rect(x, y, x + 1, y + 2, C(190, 240, 220)); far.px(x, y - 1, C(120, 200, 180))
        for x in range(0, 256, 8):
            near.rect(x, 80, x + 1, 127, C(18, 24, 26)); near.poly([(x - 1, 80), (x, 74), (x + 2, 80)], C(18, 24, 26))
        near.rect(0, 96, 255, 98, C(18, 24, 26)); near.rect(0, 112, 255, 114, C(18, 24, 26))
        for x0 in (44, 188):
            near.rect(x0, 40, x0 + 5, 127, C(18, 24, 26))
            near.line(x0 + 2, 56, x0 - 14, 40, C(18, 24, 26)); near.line(x0 + 3, 70, x0 + 20, 50, C(18, 24, 26))
    elif name == "verdant":
        far.rect(0, 0, 255, 127, C(24, 60, 50))
        for x0 in range(-6, 262, 34):
            far.rect(x0 + 10, 56, x0 + 18, 127, C(44, 34, 28))
            far.ell(x0 - 6, 18, x0 + 34, 70, C(36, 110, 64)); far.ell(x0 + 2, 8, x0 + 26, 40, C(52, 140, 76))
        for x0 in (30, 100, 170, 230):
            near.rect(x0, 0, x0 + 12, 127, C(40, 30, 24)); near.rect(x0, 0, x0 + 3, 127, C(70, 52, 38))
            near.ell(x0 - 22, 0, x0 + 34, 34, C(22, 80, 44))
            for k in range(3):
                vx = x0 + 14 + k * 5
                near.line(vx, 24, vx + (k - 1) * 2, 70 + k * 10, C(50, 150, 70))
        for x in range(0, 256, 6):
            near.line(x, 127, x + rnd.randint(-2, 2), 127 - rnd.randint(8, 22), C(34, 130, 56))
        for i in range(12):
            near.px(rnd.randint(0, 252), rnd.randint(30, 110), C(255, 240, 150))
    elif name == "zephyr":
        far.rect(0, 0, 255, 127, C(120, 170, 220))
        clouds(far, rnd, 7, 20, 90, C(250, 252, 255), C(206, 226, 246))
        for x0 in (30, 150):
            far.rect(x0, 40, x0 + 14, 127, C(190, 206, 230)); far.poly([(x0 - 3, 40), (x0 + 7, 14), (x0 + 17, 40)], C(170, 190, 220))
        ridge(far, C(206, 220, 240), 106, 5, 2, 4)
        pillars(near, C(228, 236, 248), C(250, 252, 255), (20, 150), 14, 0, 127)
        for x0 in (60, 190):
            near.rect(x0, 20, x0 + 1, 60, C(200, 210, 230)); near.poly([(x0 + 1, 20), (x0 + 16, 27), (x0 + 1, 34)], C(90, 150, 230))
        for i in range(10):
            y = rnd.randint(10, 110); x = rnd.randint(0, 220)
            near.line(x, y, x + rnd.randint(14, 30), y, C(255, 255, 255)); near.line(x + 6, y + 2, x + 20, y + 2, C(230, 244, 255))
    elif name == "volt":
        far.rect(0, 0, 255, 127, C(26, 28, 46))
        for x0 in range(0, 256, 32):
            far.rect(x0 + 1, 10, x0 + 30, 118, C(40, 44, 68)); far.rect(x0 + 1, 10, x0 + 30, 11, C(70, 76, 108))
            far.rect(x0 + 6, 30, x0 + 10, 60, C(20, 22, 36)); far.rect(x0 + 18, 70, x0 + 24, 100, C(20, 22, 36))
        for y in (22, 80):
            far.rect(0, y, 255, y + 3, C(60, 64, 92)); far.rect(0, y + 1, 255, y + 1, C(110, 116, 150))
        for x0 in (40, 168):
            far.rect(x0, 70, x0 + 6, 118, C(80, 84, 110)); far.ell(x0 - 6, 54, x0 + 12, 72, C(110, 116, 150))
            pts = [(x0 + 3, 54), (x0 + 8, 40), (x0 + 1, 34), (x0 + 9, 20), (x0 + 4, 8)]
            for a, b in zip(pts, pts[1:]):
                far.line(a[0], a[1], b[0], b[1], C(255, 240, 120))
        for x0 in (12, 100, 196):
            near.rect(x0, 40, x0 + 8, 127, C(18, 20, 32))
            for k in range(4):
                near.rect(x0 - 3, 46 + k * 16, x0 + 11, 49 + k * 16, C(36, 40, 62))
            near.px(x0 + 4, 44, C(255, 240, 120)); near.px(x0 + 4, 45, C(255, 255, 200))
        near.rect(0, 118, 255, 122, C(18, 20, 32))
    elif name == "terra":
        far.rect(0, 0, 255, 127, C(50, 36, 28))
        for row in range(0, 128, 10):
            for bx in range(0, 256, 18):
                off = 9 if row // 10 % 2 else 0
                far.rect(bx + off, row, bx + off + 16, row + 8, shade(C(78, 58, 42), rnd.uniform(0.7, 1.05)))
        for i in range(26):
            x, y = rnd.randint(0, 252), rnd.randint(4, 120)
            far.rect(x, y, x + 2, y + 1, C(240, 190, 60)); far.px(x + 1, y, C(255, 240, 150))
        for x0 in range(10, 256, 64):
            far.rect(x0, 0, x0 + 6, 127, C(70, 48, 28)); far.rect(x0, 0, x0 + 1, 127, C(110, 80, 48))
        for x0 in range(0, 256, 64):
            near.rect(x0, 18, x0 + 64, 25, C(56, 38, 24)); near.rect(x0, 18, x0 + 64, 19, C(96, 68, 40))
            near.rect(x0 + 30, 6, x0 + 33, 18, C(48, 32, 20))
        for x0 in (32, 160):
            near.line(x0, 25, x0, 50, C(30, 24, 20)); near.rect(x0 - 3, 50, x0 + 3, 58, C(255, 200, 90)); near.rect(x0 - 1, 52, x0 + 1, 56, C(255, 244, 190))
        spires(near, C(36, 26, 20), C(60, 44, 32), rnd, 6, 18, 36, wmin=6, wmax=10)
    elif name == "aqua":
        far.rect(0, 0, 255, 127, C(14, 70, 96))
        for x0 in range(0, 256, 64):
            far.rect(x0 + 6, 20, x0 + 16, 127, C(40, 118, 140)); far.rect(x0 + 46, 20, x0 + 56, 127, C(40, 118, 140))
            for k in range(-10, 11):
                far.rect(x0 + 31 + k * 2, 14 + abs(k), x0 + 32 + k * 2, 24, C(40, 118, 140))
            far.rect(x0 + 17, 30, x0 + 45, 127, C(20, 90, 116))
        for i in range(30):
            x, y = rnd.randint(0, 250), rnd.randint(4, 110)
            far.px(x, y, C(160, 230, 240)); far.px(x + 1, y + 1, C(120, 200, 224))
        for x0 in (22, 90, 170, 226):
            near.rect(x0, 0, x0 + 8, 127, C(120, 210, 230, 150))
            for k in range(8):
                near.rect(x0 + 1 + (k % 3) * 2, 8 + k * 15, x0 + 2 + (k % 3) * 2, 14 + k * 15, C(230, 250, 255, 200))
        for x in range(0, 256, 3):
            near.rect(x, 118 + (x // 3 % 3), x, 127, C(20, 80, 110))
        for i in range(10):
            x, y = rnd.randint(6, 250), rnd.randint(30, 110)
            near.ell(x, y, x + 3, y + 3, C(180, 235, 245)); near.px(x + 1, y + 1, C(255, 255, 255))
    elif name == "ignis":
        far.rect(0, 0, 255, 127, C(60, 20, 16))
        for x0 in (34, 134, 226):
            far.poly([(x0 - 54, 112), (x0, 40), (x0 + 54, 112)], C(46, 20, 18))
            far.poly([(x0 - 12, 56), (x0, 40), (x0 + 12, 56), (x0 + 6, 64), (x0 - 6, 64)], C(255, 130, 34))
            far.line(x0, 60, x0 - 10, 108, C(255, 110, 30)); far.line(x0 + 3, 62, x0 + 16, 108, C(255, 110, 30))
        ridge(far, C(34, 16, 16), 102, 6, 3, 6)
        for x0 in range(0, 256, 64):
            near.ell(x0 - 10, 0, x0 + 70, 26, C(30, 14, 14)); near.ell(x0 + 20, 8, x0 + 90, 34, C(40, 18, 16))
        spires(near, C(24, 14, 14), C(50, 30, 28), rnd, 7, 24, 60, wmin=4, wmax=8)
        for i in range(26):
            near.px(rnd.randint(0, 255), rnd.randint(24, 120), C(255, 150, 40))
    elif name == "lumen":
        far.rect(0, 0, 255, 127, C(252, 244, 220))
        for x0 in range(0, 256, 64):
            far.poly([(x0 + 32, 0), (x0 + 6, 127), (x0 + 58, 127)], C(255, 250, 220, 120))
            far.rect(x0 + 8, 18, x0 + 18, 127, C(236, 222, 180)); far.rect(x0 + 46, 18, x0 + 56, 127, C(236, 222, 180))
            far.rect(x0 + 6, 14, x0 + 20, 20, C(214, 180, 90)); far.rect(x0 + 44, 14, x0 + 58, 20, C(214, 180, 90))
            far.ell(x0 + 22, 30, x0 + 42, 64, C(255, 236, 160)); far.ell(x0 + 26, 36, x0 + 38, 58, C(255, 252, 230))
        pillars(near, C(236, 232, 224), C(255, 254, 250), (8, 136), 18, 0, 127)
        for x0 in (8, 136):
            for yy in range(14, 118, 12):
                near.rect(x0 + 6, yy, x0 + 7, yy + 8, C(210, 206, 196))
            near.rect(x0 - 2, 108, x0 + 20, 112, C(214, 180, 90))
        for i in range(30):
            near.px(rnd.randint(0, 255), rnd.randint(0, 124), C(255, 240, 170))


def make_themes():
    for name, T in WORLD_THEMES.items():
        rnd = _rnd(name)
        vgrad(4, 64, T["sky"][0], T["sky"][1], bands=7).save(f"sky_{name}")
        far, near = Px(256, 128), Px(256, 128)
        far_near(name, far, near, rnd, T)
        far.save(f"far_{name}")
        near.save(f"near_{name}")
        base = col(T["floor"])
        fl = Px(16, 32, base)
        for y in range(3, 32):
            for x in range(16):
                if rnd.random() < 0.18:
                    fl.px(x, y, shade(base, rnd.choice((0.78, 0.68, 1.12))))
        for y in range(8, 32, 8):
            fl.rect(0, y, 15, y, shade(base, 0.7))
        fl.rect(0, 0, 15, 2, col(T["top"]))
        fl.rect(0, 3, 15, 3, shade(col(T["top"]), 0.6))
        if name == "lava" or name == "magma" or name == "ignis":
            for (x, y) in ((3, 12), (9, 20), (5, 27), (12, 15)):
                fl.rect(x, y, x + 2, y, C(255, 120, 30)); fl.px(x + 1, y + 1, C(255, 200, 80))
        if name == "crystal":
            for (x, y) in ((4, 14), (11, 22)):
                fl.rect(x, y, x, y + 2, C(140, 230, 250)); fl.px(x, y - 1, C(230, 255, 255))
        if name == "verdant":
            for x in range(0, 16, 2):
                fl.px(x, 0, C(60, 150, 56)); fl.px(x + 1, 1, C(50, 130, 50))
        if name == "aqua":
            fl.rect(0, 0, 15, 1, C(160, 230, 245)); fl.rect(0, 2, 15, 3, C(60, 150, 180))
        if name == "volt":
            for x in (2, 6, 10, 14):
                fl.rect(x, 0, x + 1, 2, C(30, 30, 40))
        if name == "lumen":
            fl.rect(0, 4, 15, 4, C(214, 180, 90))
        fl.save(f"floor_{name}")
        pc = col(T["plat"])
        pl = Px(16, 8, pc)
        pl.rect(0, 0, 15, 1, shade(pc, 1.35))
        pl.rect(0, 6, 15, 7, shade(pc, 0.6))
        pl.rect(7, 2, 7, 5, shade(pc, 0.72))
        if name in ("lava", "magma", "ignis"):
            pl.rect(0, 7, 15, 7, C(255, 120, 30))
        if name == "crystal":
            pl.rect(0, 0, 15, 0, C(220, 255, 255))
        if name == "lumen":
            pl.rect(0, 0, 15, 0, C(240, 210, 110))
        if name == "aqua":
            pl.rect(0, 7, 15, 7, C(100, 200, 230))
        pl.save(f"plat_{name}")


# =================================================================
# HAZARD (ubin berulang horizontal; 1 piksel = 4 satuan layar)
# =================================================================
def make_hazards():
    # duri logam
    p = Px(16, 12)
    for x0 in (0, 8):
        p.poly([(x0, 11), (x0 + 3, 0), (x0 + 7, 11)], C(150, 156, 172))
        p.poly([(x0 + 3, 11), (x0 + 3, 0), (x0 + 7, 11)], C(96, 100, 120))
    p.rect(0, 10, 15, 11, C(60, 62, 76))
    p.outline(); p.save("hz_spikes")
    # jebakan tulang (rahang)
    p = Px(16, 12)
    for x0 in (0, 8):
        p.poly([(x0, 11), (x0 + 2, 2), (x0 + 4, 11)], C(226, 218, 196))
        p.poly([(x0 + 4, 11), (x0 + 6, 4), (x0 + 8, 11)], C(200, 192, 170))
    p.rect(0, 9, 15, 11, C(120, 110, 96))
    p.px(3, 1, C(255, 80, 70)); p.px(11, 3, C(255, 80, 70))
    p.outline(); p.save("hz_bone_trap")
    # lava (2 frame)
    for i in range(2):
        p = Px(16, 8, C(214, 66, 18))
        p.rect(0, 0, 15, 1, C(255, 214, 90))
        for x in range(0, 16, 4):
            p.rect(x + i * 2, 3, x + 1 + i * 2, 3, C(255, 170, 50))
        p.rect(0, 5, 15, 7, C(150, 36, 14))
        p.px(4 + i * 5, 1, C(255, 250, 200)); p.px(11 - i * 4, 2, C(255, 250, 200))
        p.save(f"hz_lava_{i + 1}")
    # semburan lava (2 frame)
    for i in range(2):
        p = Px(16, 20)
        p.rect(0, 16, 15, 19, C(214, 66, 18))
        for x0 in (1, 8):
            h = 12 + i * 3
            p.poly([(x0, 16), (x0 + 3, 16 - h), (x0 + 6, 16)], C(255, 120, 30))
            p.poly([(x0 + 1, 16), (x0 + 3, 16 - h + 4), (x0 + 5, 16)], C(255, 210, 90))
            p.px(x0 + 3, 16 - h - 2 + i, C(255, 250, 200))
        p.save(f"hz_lava_burst_{i + 1}")
    # kristal tajam
    p = Px(16, 14)
    for x0, h in ((0, 10), (6, 14), (11, 9)):
        p.poly([(x0, 13), (x0 + 2, 13 - h), (x0 + 5, 13)], C(60, 180, 220))
        p.poly([(x0 + 2, 13), (x0 + 2, 13 - h), (x0 + 5, 13)], C(150, 235, 250))
    p.rect(0, 12, 15, 13, C(30, 80, 120))
    p.outline(); p.save("hz_crystal")
    # racun (2 frame)
    for i in range(2):
        p = Px(16, 8, C(70, 170, 50))
        p.rect(0, 0, 15, 1, C(160, 240, 100))
        p.rect(0, 5, 15, 7, C(40, 110, 40))
        for (x, y) in ((2 + i * 5, 2), (9 - i * 3, 3), (13, 2 + i)):
            p.ell(x, y, x + 2, y + 2, C(200, 255, 150))
        p.save(f"hz_poison_{i + 1}")
    # angin (2 frame): pusaran biru bergaris tepi (terlihat di latar terang & gelap)
    for i in range(2):
        p = Px(16, 24)
        for y in (3, 9, 15, 21):
            xo = (y * 2 + i * 6) % 16
            for k in range(0, 11):
                x = (xo + k) % 16
                yy = y + (1 if k > 7 else 0)
                p.px(x, yy, C(255, 255, 255))
                p.px(x, yy + 1, C(70, 130, 220))
                p.px(x, yy - 1, C(150, 200, 250))
        for (x, y) in ((5 + i * 4, 6), (12 - i * 3, 17), (2 + i * 6, 23)):
            p.rect(x, y, x + 1, y + 1, C(255, 255, 255))
        p.save(f"hz_wind_{i + 1}")
    # listrik (2 frame)
    for i in range(2):
        p = Px(16, 16)
        pts = [(1, 8), (4, 4 + i * 4), (7, 11 - i * 3), (10, 3 + i * 5), (13, 9), (15, 6 + i * 3)]
        for a, b in zip(pts, pts[1:]):
            p.line(a[0], a[1], b[0], b[1], C(255, 244, 120))
        for a in pts:
            p.px(a[0], a[1], C(255, 255, 255))
        p.rect(0, 13, 15, 15, C(60, 64, 90)); p.rect(0, 13, 15, 13, C(120, 126, 160))
        p.save(f"hz_shock_{i + 1}")
    # gempa
    p = Px(16, 10)
    p.rect(0, 6, 15, 9, C(96, 70, 48))
    p.line(1, 6, 5, 9, C(30, 20, 16)); p.line(5, 9, 8, 5, C(30, 20, 16)); p.line(8, 5, 12, 9, C(30, 20, 16))
    for (x, y, w) in ((2, 3, 3), (9, 2, 4), (13, 4, 2)):
        p.rect(x, y, x + w - 1, y + 2, C(130, 102, 72)); p.rect(x, y, x + w - 1, y, C(170, 138, 100))
    p.outline(); p.save("hz_quake")
    # air (2 frame)
    for i in range(2):
        p = Px(16, 8, C(40, 130, 200))
        p.rect(0, 0, 15, 1, C(170, 230, 250))
        for x in range(0, 16, 4):
            p.rect((x + i * 2) % 16, 3, (x + i * 2) % 16 + 1, 3, C(120, 200, 240))
        p.rect(0, 5, 15, 7, C(20, 80, 150))
        p.save(f"hz_water_{i + 1}")
    # cahaya (2 frame): tiang cahaya emas yang jelas terlihat
    for i in range(2):
        p = Px(16, 32)
        for x in range(16):
            for y in range(32):
                a = int(230 * (1 - abs(x - 7.5) / 8.0) * (0.45 + 0.55 * y / 32.0))
                if a > 0:
                    p.px(x, y, C(255, 205, 70, a))
        p.rect(5, 0, 10, 31, C(255, 226, 120, 230))
        p.rect(7, 0, 8, 31, C(255, 252, 230))
        p.rect(0, 29, 15, 31, C(214, 150, 40))
        p.rect(0, 29, 15, 29, C(255, 220, 110))
        for (x, y) in ((3 + i * 3, 8), (11 - i * 3, 18), (4 + i * 2, 24)):
            p.rect(x, y, x + 1, y + 1, C(255, 255, 255))
        p.outline(C(170, 110, 20, 255))
        p.save(f"hz_light_{i + 1}")


# =================================================================
# BOSS (48 x 48 piksel, kaki/dasar di baris 45; menghadap kanan)
# poses: idle, walk1, walk2, windup, slash, cast, hurt
# =================================================================
from PIL import ImageDraw  # noqa: E402

BOSS_POSES = ("idle", "walk1", "walk2", "windup", "slash", "cast", "hurt")
BIG = dict(hw=10, hh=9, tw=14, th=12, ll=11, al=10)


def under(p, fn):
    """Gambar sesuatu DI BELAKANG sprite yang sudah ada (sayap, rambut panjang, dll)."""
    tmp = Px(p.w, p.h)
    fn(tmp)
    tmp.im.alpha_composite(p.im)
    p.im = tmp.im
    p.d = ImageDraw.Draw(p.im)


def pal(skin, hair, armor, armor2, trim, cape, boots, eye):
    return dict(skin=skin, hair=hair, armor=armor, armor2=armor2, trim=trim, cape=cape, boots=boots, eye=eye)


GOLD = C(236, 196, 70)

BOSS_PAL = {
    "skull": pal(C(222, 214, 194), C(170, 162, 144), C(58, 50, 68), C(176, 168, 150), GOLD, C(76, 30, 76), C(40, 34, 46), C(255, 70, 60)),
    "reaper": pal(C(210, 204, 190), C(30, 30, 36), C(22, 24, 30), C(64, 74, 80), C(120, 255, 200), C(14, 16, 20), C(16, 18, 22), C(120, 255, 200)),
    "verdant": pal(C(226, 184, 146), C(90, 60, 36), C(44, 100, 56), C(112, 172, 92), GOLD, C(30, 70, 40), C(52, 40, 30), C(30, 24, 40)),
    "zephyr": pal(C(232, 196, 160), C(240, 240, 250), C(184, 206, 234), C(244, 250, 255), C(90, 160, 240), C(120, 170, 230), C(90, 110, 150), C(30, 24, 40)),
    "volt": pal(C(236, 200, 166), C(255, 230, 80), C(50, 40, 100), C(124, 104, 204), C(255, 230, 60), C(36, 28, 80), C(30, 24, 60), C(255, 240, 120)),
    "terra": pal(C(214, 170, 130), C(70, 50, 36), C(112, 82, 52), C(150, 142, 134), GOLD, C(82, 58, 38), C(50, 38, 30), C(30, 24, 40)),
    "aqua": pal(C(226, 214, 200), C(110, 206, 255), C(30, 92, 172), C(96, 174, 232), C(186, 244, 255), C(24, 70, 140), C(24, 50, 100), C(200, 250, 255)),
    "ignis": pal(C(230, 180, 140), C(250, 110, 40), C(150, 40, 24), C(240, 122, 42), C(255, 214, 80), C(112, 24, 20), C(60, 24, 20), C(255, 230, 120)),
    "lumen": pal(C(246, 226, 196), C(252, 224, 130), C(238, 232, 216), C(255, 253, 242), GOLD, C(255, 246, 214), C(214, 190, 120), C(120, 180, 255)),
}


def ex_skull(p, c):
    x0, x1, hy, hh, cx = c["x0"], c["x1"], c["hy"], c["hh"], c["cx"]
    bone, dark = C(228, 220, 200), C(14, 10, 18)
    p.rect(x0, hy, x1, hy + hh - 1, bone)
    p.rect(x0 + 1, hy + hh - 3, x1 - 1, hy + hh - 1, C(200, 192, 172))
    p.rect(x0 + 2, hy + 3, x0 + 4, hy + 6, dark)
    p.rect(x1 - 4, hy + 3, x1 - 2, hy + 6, dark)
    p.px(x0 + 3, hy + 5, C(255, 70, 60)); p.px(x1 - 3, hy + 5, C(255, 70, 60))
    p.px(cx, hy + 7, dark)
    for x in range(x0 + 2, x1 - 1, 2):
        p.px(x, hy + hh - 2, dark)
    p.rect(x0, hy - 2, x1, hy - 1, GOLD)
    for xx, yy in ((x0, hy - 3), (cx, hy - 5), (x1, hy - 3)):
        p.px(xx, yy, GOLD); p.px(xx, yy - 1, C(255, 240, 160))
    p.px(cx, hy - 2, C(220, 50, 60))


def ex_reaper(p, c):
    hx, hy_ = c["hand"]
    p.line(hx + 1, hy_ + 16, hx + 3, hy_ - 20, C(110, 80, 52))
    p.poly([(hx + 3, hy_ - 20), (hx + 15, hy_ - 19), (hx + 18, hy_ - 13), (hx + 11, hy_ - 16), (hx + 3, hy_ - 15)], C(206, 216, 226))
    p.line(hx + 4, hy_ - 19, hx + 15, hy_ - 18, C(255, 255, 255))
    p.rect(c["cx"] - 8, c["g"] - 4, c["cx"] + 8, c["g"] - 1, C(14, 16, 20))   # ujung jubah compang-camping


def ex_verdant(p, c):
    x0, x1, hy = c["x0"], c["x1"], c["hy"]
    w = C(160, 120, 66)
    for (a, b, cc, d) in ((x0 + 2, hy, x0 - 1, hy - 6), (x0 - 1, hy - 6, x0 - 3, hy - 9), (x0, hy - 4, x0 + 2, hy - 8),
                          (x1 - 2, hy, x1 + 1, hy - 6), (x1 + 1, hy - 6, x1 + 3, hy - 9), (x1, hy - 4, x1 - 2, hy - 8)):
        p.line(a, b, cc, d, w)
    p.px(x0 - 3, hy - 10, C(90, 190, 80)); p.px(x1 + 3, hy - 10, C(90, 190, 80))


def ex_zephyr(p, c):
    x0, x1, hy = c["x0"], c["x1"], c["hy"]
    for sgn, xx in ((-1, x0), (1, x1)):
        p.poly([(xx, hy + 2), (xx + sgn * 9, hy - 3), (xx + sgn * 6, hy), (xx + sgn * 10, hy + 1), (xx + sgn * 3, hy + 5)], C(250, 252, 255))
        p.line(xx, hy + 2, xx + sgn * 9, hy - 3, C(150, 200, 250))


def ex_volt(p, c):
    x0, x1, hy, cx = c["x0"], c["x1"], c["hy"], c["cx"]
    y = C(255, 232, 80)
    for pts in (((x0, hy + 1), (x0 + 1, hy - 6), (x0 + 3, hy + 1)), ((x0 + 3, hy + 1), (x0 + 5, hy - 9), (x0 + 7, hy + 1)),
                ((x0 + 6, hy + 1), (x0 + 9, hy - 6), (x1, hy + 1))):
        p.poly(list(pts), y)
    hx, hy_ = c["hand"]
    z = [(hx + 1, hy_ - 14), (hx + 4, hy_ - 18), (hx, hy_ - 21), (hx + 4, hy_ - 25)]
    for a, b in zip(z, z[1:]):
        p.line(a[0], a[1], b[0], b[1], C(255, 250, 150))


def ex_terra(p, c):
    cx, ty, tw = c["cx"], c["ty"], c["tw"]
    rock, hl = C(126, 116, 108), C(184, 170, 156)
    for x0_ in (cx - tw // 2 - 3, cx + tw // 2 - 3):
        p.rect(x0_, ty, x0_ + 5, ty + 5, rock)
        p.rect(x0_, ty, x0_ + 5, ty, hl)
        p.px(x0_ + 2, ty + 3, C(70, 62, 58))


def ex_aqua(p, c):
    hx, hy_ = c["hand"]
    x0, hy, hh = c["x0"], c["hy"], c["hh"]
    under(p, lambda q: q.rect(x0 - 2, hy + 2, x0 + 1, hy + hh + 10, C(110, 206, 255)))
    p.ell(hx - 1, hy_ - 8, hx + 5, hy_ - 2, C(120, 214, 255))
    p.px(hx + 1, hy_ - 6, C(255, 255, 255)); p.px(hx + 2, hy_ - 7, C(255, 255, 255))
    for k in range(3):
        p.px(hx - 3 + k * 4, hy_ - 11 + (k % 2), C(180, 240, 255))


def ex_ignis(p, c):
    cx, hy = c["cx"], c["hy"]
    p.poly([(cx - 4, hy), (cx - 2, hy - 9), (cx, hy - 3), (cx + 2, hy - 11), (cx + 4, hy)], C(255, 120, 30))
    p.poly([(cx - 2, hy), (cx, hy - 6), (cx + 1, hy - 2), (cx + 2, hy)], C(255, 220, 90))
    tx, ty_ = c["tip"]
    for k in range(3):
        p.px(tx - 2 - k * 2, ty_ - 1 + (k % 2), C(255, 150, 40)); p.px(tx - 1 - k * 2, ty_ + 1, C(255, 220, 90))


def ex_lumen(p, c):
    cx, hy = c["cx"], c["hy"]
    p.ell(cx - 7, hy - 9, cx + 7, hy - 4, C(240, 200, 90))
    p.ell(cx - 5, hy - 8, cx + 5, hy - 5, (0, 0, 0, 0))

    def wings(q):
        for sgn in (-1, 1):
            base = cx + sgn * 5
            for k in range(4):
                q.poly([(base, c["ty"] + 1 + k * 2), (base + sgn * (16 - k * 2), c["ty"] - 8 + k * 4),
                        (base + sgn * (12 - k * 2), c["ty"] + 6 + k * 3)], C(255, 252, 238) if k % 2 == 0 else C(236, 226, 196))
    under(p, wings)


HUMAN_BOSS = {
    # style: (helm, weapon, staff, robe, cape, extra)
    "skull": ("none", "greatsword", False, False, True, ex_skull),
    "reaper": ("hood", None, False, False, True, ex_reaper),
    "verdant": ("helm", "greatsword", False, False, True, ex_verdant),
    "zephyr": ("helm", "greatsword", False, False, True, ex_zephyr),
    "volt": ("none", None, True, True, False, ex_volt),
    "terra": ("helm", "greatsword", False, False, True, ex_terra),
    "aqua": ("none", None, True, True, False, ex_aqua),
    "ignis": ("helm", "greatsword", False, False, True, ex_ignis),
    "lumen": ("none", "greatsword", False, False, False, ex_lumen),
}


def human_boss(style, pose):
    helm, weapon, staff, robe, cape, extra = HUMAN_BOSS[style]
    pp = "hurt" if pose == "hurt" else pose
    return human(BOSS_PAL[style], pp, W=48, H=48, dim=BIG, helm=helm, weapon=weapon, staff=staff, robe=robe,
                 cape=cape, extra=extra)


# ---------------- Naga Kepala Tiga ----------------
def dragon(pose):
    p = Px(48, 48)
    sc, sc2, belly, horn = C(156, 44, 32), C(206, 76, 44), C(240, 176, 90), C(232, 222, 192)
    pale = pose == "hurt"
    if pale:
        sc, sc2 = C(200, 120, 110), C(230, 160, 140)
    bob = 1 if pose == "walk2" else 0
    lx = {"walk1": (2, -2), "walk2": (-2, 2)}.get(pose, (0, 0))
    p.poly([(2, 41 + bob), (12, 33 + bob), (14, 43 + bob), (6, 44 + bob)], sc)          # ekor
    p.px(1, 42 + bob, sc2)
    p.rect(13 + lx[0], 39 + bob, 18 + lx[0], 45, sc); p.rect(12 + lx[0], 44, 20 + lx[0], 45, C(60, 30, 24))
    p.rect(26 + lx[1], 39 + bob, 31 + lx[1], 45, sc); p.rect(25 + lx[1], 44, 33 + lx[1], 45, C(60, 30, 24))
    p.poly([(12, 30 + bob), (3, 12 + bob), (24, 26 + bob)], sc2)                         # sayap
    p.line(12, 30 + bob, 5, 15 + bob, sc); p.line(14, 29 + bob, 12, 18 + bob, sc)
    p.ell(9, 26 + bob, 34, 44 + bob, sc)
    p.ell(14, 35 + bob, 32, 44 + bob, belly)
    for k in range(4):
        p.rect(12 + k * 5, 27 + bob, 13 + k * 5, 28 + bob, sc2)
    heads = {
        "idle": [(30, 9), (36, 18), (33, 28)], "walk1": [(30, 8), (36, 17), (33, 27)], "walk2": [(30, 10), (36, 19), (33, 29)],
        "windup": [(24, 6), (29, 12), (27, 21)], "slash": [(36, 16), (37, 25), (36, 33)],
        "cast": [(35, 8), (38, 18), (37, 28)], "hurt": [(30, 27), (33, 33), (31, 37)],
    }[pose]
    fire = pose in ("windup", "slash", "cast")
    for (hx, hy) in heads:
        sx_, sy_ = 30, 31 + bob
        for off in (-1, 0, 1):
            p.line(sx_, sy_ + off, hx - 3, hy + 2 + off, sc)
        p.poly([(hx - 4, hy - 3), (hx + 3, hy - 2), (hx + 5, hy + 1), (hx + 3, hy + 3), (hx - 4, hy + 3)], sc2)
        p.line(hx - 3, hy - 3, hx - 6, hy - 6, horn)
        p.px(hx, hy - 1, C(255, 236, 60) if not pale else C(255, 255, 255))
        if fire:
            p.rect(hx + 4, hy, hx + 5, hy + 1, C(255, 220, 90))
            p.poly([(hx + 5, hy - 2), (hx + 5 + (4 if pose == "windup" else 6), hy + 1), (hx + 5, hy + 4)], C(255, 130, 30))
            p.poly([(hx + 5, hy), (hx + 8, hy + 1), (hx + 5, hy + 2)], C(255, 230, 120))
    p.outline()
    return p


# ---------------- Ular Kristal ----------------
def serpent(pose):
    p = Px(48, 48)
    paths = {
        "idle": ([(4, 43), (12, 36), (20, 43), (28, 34), (34, 24)], (38, 16)),
        "walk1": ([(4, 43), (12, 38), (20, 42), (28, 33), (34, 22)], (38, 14)),
        "walk2": ([(4, 43), (12, 35), (20, 44), (28, 35), (34, 26)], (38, 18)),
        "windup": ([(4, 43), (12, 40), (22, 42), (30, 34), (30, 20)], (31, 11)),
        "slash": ([(4, 43), (14, 41), (26, 42), (36, 40), (42, 38)], (45, 36)),
        "cast": ([(4, 43), (12, 38), (20, 42), (30, 32), (36, 20)], (38, 12)),
        "hurt": ([(4, 43), (14, 41), (24, 43), (30, 40), (32, 36)], (35, 34)),
    }[pose]
    pts, head = paths
    pts = pts + [head]
    seq = []
    for a, b in zip(pts, pts[1:]):
        for s in range(6):
            seq.append((a[0] + (b[0] - a[0]) * s / 6.0, a[1] + (b[1] - a[1]) * s / 6.0))
    n = len(seq)
    for i, (x, y) in enumerate(seq):
        r = 2 + 3 * i / n
        cc = (C(60, 170, 214), C(140, 232, 250), C(70, 130, 220), C(200, 90, 220))[(i // 3) % 4]
        if pose == "hurt":
            cc = C(200, 230, 240)
        p.poly([(x - r, y), (x, y - r), (x + r, y), (x, y + r)], cc)
        p.px(x - 1, y - 1, C(240, 255, 255))
    hx, hy = head
    p.ell(hx - 4, hy - 4, hx + 6, hy + 3, C(70, 190, 230))
    p.poly([(hx + 5, hy - 1), (hx + 9, hy), (hx + 5, hy + 2)], C(140, 232, 250))
    p.px(hx + 1, hy - 2, C(255, 80, 200)); p.px(hx + 2, hy - 2, C(255, 80, 200))
    p.px(hx + 6, hy + 2, C(255, 255, 255)); p.px(hx + 3, hy + 3, C(255, 255, 255))
    p.line(hx + 9, hy, hx + 12, hy - 1, C(230, 50, 70)); p.line(hx + 9, hy, hx + 12, hy + 1, C(230, 50, 70))
    p.poly([(hx - 3, hy - 4), (hx - 1, hy - 9), (hx + 1, hy - 4)], C(150, 235, 250))
    if pose == "cast":
        p.ell(hx + 6, hy - 9, hx + 12, hy - 3, C(255, 110, 230)); p.px(hx + 8, hy - 7, C(255, 255, 255))
    p.outline()
    return p


# ---------------- Golem Batuan Magma ----------------
def golem(pose):
    p = Px(48, 48)
    rock, rock2, dark = C(104, 84, 78), C(140, 114, 100), C(52, 40, 38)
    lava, lava2 = C(255, 120, 30), C(255, 214, 90)
    if pose == "hurt":
        rock, rock2 = C(150, 130, 124), C(190, 170, 160)
    lx = {"walk1": (2, -2), "walk2": (-2, 2)}.get(pose, (0, 0))
    p.rect(13 + lx[0], 36, 21 + lx[0], 45, rock); p.rect(12 + lx[0], 43, 22 + lx[0], 45, dark)
    p.rect(26 + lx[1], 36, 34 + lx[1], 45, rock); p.rect(25 + lx[1], 43, 35 + lx[1], 45, dark)
    p.rect(11, 17, 36, 38, rock)
    p.rect(11, 17, 36, 19, rock2)
    p.rect(11, 17, 13, 38, rock2)
    for (x, y, w, h) in ((14, 22, 5, 4), (27, 28, 6, 5), (15, 31, 4, 4)):
        p.rect(x, y, x + w, y + h, dark)
    p.rect(21, 24, 26, 31, lava); p.rect(22, 25, 25, 30, lava2)
    for (a, b, c2, d) in ((14, 27, 18, 31), (30, 20, 33, 26), (28, 34, 32, 37)):
        p.line(a, b, c2, d, lava)
    p.rect(19, 6, 29, 16, rock); p.rect(19, 6, 29, 7, rock2)
    p.rect(21, 10, 23, 11, lava2); p.rect(26, 10, 28, 11, lava2)
    p.rect(21, 14, 27, 14, dark)
    p.poly([(19, 6), (16, 1), (22, 6)], rock2); p.poly([(29, 6), (32, 1), (26, 6)], rock2)
    arm = {
        "idle": [(5, 20, 11, 36), (36, 20, 42, 36)], "walk1": [(5, 21, 11, 37), (36, 19, 42, 35)],
        "walk2": [(5, 19, 11, 35), (36, 21, 42, 37)], "windup": [(6, 2, 11, 20), (36, 2, 41, 20)],
        "slash": [(5, 26, 11, 40), (36, 26, 46, 34)], "cast": [(36, 20, 46, 26), (4, 22, 10, 34)],
        "hurt": [(6, 26, 12, 42), (35, 26, 41, 42)],
    }[pose]
    for (x0, y0, x1, y1) in arm:
        p.rect(x0, y0, x1, y1, rock); p.rect(x0, y0, x1, y0 + 1, rock2)
        fy = y0 if pose == "windup" else y1 - 5
        p.rect(x0 - 1, fy, x1 + 1, fy + 5, dark if pose != "hurt" else rock)
        p.px(x0 + 1, fy + 2, lava)
    if pose == "cast":
        p.ell(43, 16, 48, 22, lava); p.px(45, 18, lava2)
    p.outline()
    return p


def make_bosses():
    n = 0
    for style in HUMAN_BOSS:
        for pose in BOSS_POSES:
            human_boss(style, pose).save(f"boss_{style}_{pose}")
            n += 1
    for style, fn in (("lava_dragon", dragon), ("crystal", serpent), ("magma_golem", golem)):
        for pose in BOSS_POSES:
            fn(pose).save(f"boss_{style}_{pose}")
            n += 1
    return n


# =================================================================
# MUSUH KHAS TIAP DUNIA  (prajurit sold_<dunia>, pemanah arch_<dunia>, bayangan shade_<tema>)
# =================================================================
def ex_skel(p, c):
    x0, x1, hy, hh, cx = c["x0"], c["x1"], c["hy"], c["hh"], c["cx"]
    bone, dark = C(226, 218, 198), C(14, 10, 18)
    p.rect(x0, hy, x1, hy + hh - 1, bone)
    p.rect(x0 + 1, hy + hh - 2, x1 - 1, hy + hh - 1, C(196, 188, 168))
    p.rect(x0 + 1, hy + 3, x0 + 2, hy + 4, dark); p.rect(x1 - 2, hy + 3, x1 - 1, hy + 4, dark)
    p.px(x1 - 1, hy + 4, C(255, 70, 60))
    for x in range(x0 + 2, x1 - 1, 2):
        p.px(x, hy + hh - 2, dark)


def ex_shards(p, c):
    cx, ty, tw = c["cx"], c["ty"], c["tw"]
    for x in (cx - tw // 2 - 1, cx + tw // 2 - 2):
        p.poly([(x, ty), (x + 1, ty - 4), (x + 3, ty)], C(150, 235, 250))
        p.px(x + 1, ty - 2, C(255, 255, 255))


def ex_flame(p, c):
    cx, hy = c["cx"], c["hy"]
    p.poly([(cx - 2, hy), (cx - 1, hy - 5), (cx, hy - 2), (cx + 1, hy - 6), (cx + 2, hy)], C(255, 130, 30))
    p.px(cx, hy - 2, C(255, 224, 100))


def ex_fin(p, c):
    cx, hy = c["cx"], c["hy"]
    p.poly([(cx - 3, hy), (cx - 1, hy - 6), (cx + 3, hy)], C(120, 210, 235))
    p.line(cx, hy, cx, hy - 4, C(220, 250, 255))


def ex_halo(p, c):
    cx, hy = c["cx"], c["hy"]
    p.ell(cx - 4, hy - 6, cx + 4, hy - 3, C(240, 200, 90))
    p.ell(cx - 3, hy - 5, cx + 3, hy - 4, (0, 0, 0, 0))


def ex_lamp(p, c):
    cx, hy = c["cx"], c["hy"]
    p.rect(cx - 1, hy - 3, cx + 1, hy - 1, C(90, 80, 70))
    p.rect(cx, hy - 2, cx, hy - 2, C(255, 230, 120))
    p.px(cx + 1, hy, C(255, 230, 120))


def ex_spark(p, c):
    x0, x1, hy = c["x0"], c["x1"], c["hy"]
    for (a, b) in ((x0, hy - 1), (x0 + 2, hy - 4), (x1 - 2, hy - 3)):
        p.px(a, b, C(255, 240, 100)); p.px(a, b + 1, C(255, 250, 200))


def ex_wing(p, c):
    x0, hy = c["x0"], c["hy"]
    p.poly([(x0, hy + 2), (x0 - 5, hy - 2), (x0 - 2, hy + 4)], C(250, 252, 255))


# (palet prajurit, helm, perisai, extra)
SOLDIER_DEFS = {
    "skull": (pal(C(226, 218, 198), C(190, 182, 164), C(66, 58, 74), C(184, 176, 156), C(210, 200, 170), C(70, 34, 70), C(40, 34, 46), C(255, 70, 60)), "none", True, ex_skel),
    "lava_dragon": (pal(C(200, 90, 50), C(60, 20, 16), C(110, 30, 22), C(210, 80, 40), C(255, 190, 60), C(80, 16, 14), C(46, 18, 16), C(255, 230, 60)), "horned", False, None),
    "crystal": (pal(C(200, 235, 245), C(150, 220, 240), C(70, 140, 190), C(170, 230, 250), C(220, 130, 240), C(60, 110, 170), C(40, 80, 130), C(255, 90, 210)), "helm", True, ex_shards),
    "magma_golem": (pal(C(140, 110, 96), C(60, 44, 40), C(84, 66, 62), C(140, 114, 100), C(255, 130, 34), C(50, 34, 32), C(36, 26, 26), C(255, 200, 80)), "helm", True, None),
    "reaper": (pal(C(200, 210, 200), C(30, 30, 40), C(38, 30, 54), C(90, 80, 120), C(120, 255, 190), C(24, 20, 36), C(20, 16, 28), C(120, 255, 190)), "hood", False, None),
    "verdant": (pal(C(226, 190, 150), C(86, 60, 36), C(52, 110, 60), C(120, 178, 92), C(230, 200, 90), C(36, 80, 44), C(56, 42, 30), C(30, 24, 40)), "cap", True, None),
    "zephyr": (pal(C(232, 200, 168), C(240, 240, 250), C(180, 200, 232), C(240, 248, 255), C(90, 160, 240), C(120, 170, 230), C(90, 110, 150), C(30, 24, 40)), "helm", True, ex_wing),
    "volt": (pal(C(236, 204, 170), C(255, 230, 80), C(56, 54, 76), C(250, 220, 60), C(255, 235, 90), C(40, 36, 64), C(30, 28, 44), C(255, 240, 120)), "cap", False, ex_spark),
    "terra": (pal(C(214, 172, 132), C(70, 50, 36), C(110, 80, 52), C(160, 130, 90), C(255, 215, 90), C(80, 56, 38), C(50, 38, 30), C(30, 24, 40)), "helm", True, ex_lamp),
    "aqua": (pal(C(226, 214, 200), C(110, 206, 255), C(40, 100, 176), C(110, 184, 236), C(190, 244, 255), C(30, 80, 150), C(24, 56, 108), C(200, 250, 255)), "helm", True, ex_fin),
    "ignis": (pal(C(230, 180, 140), C(250, 110, 40), C(150, 40, 24), C(236, 118, 42), C(255, 214, 80), C(112, 24, 20), C(60, 24, 20), C(255, 230, 120)), "helm", True, ex_flame),
    "lumen": (pal(C(246, 226, 196), C(252, 224, 130), C(236, 230, 214), C(255, 253, 242), C(240, 200, 90), C(255, 246, 214), C(214, 190, 120), C(120, 180, 255)), "helm", True, ex_halo),
}

# palet pemanah (tudung) per dunia: (armor, armor2, trim, mata)
ARCHER_DEFS = {
    "skull": (C(56, 50, 66), C(160, 152, 136), C(200, 190, 160), C(255, 70, 60)),
    "lava_dragon": (C(110, 30, 22), C(210, 90, 40), C(255, 190, 60), C(255, 230, 60)),
    "crystal": (C(60, 120, 176), C(160, 226, 246), C(220, 130, 240), C(255, 90, 210)),
    "magma_golem": (C(70, 54, 50), C(130, 104, 92), C(255, 130, 34), C(255, 200, 80)),
    "reaper": (C(34, 28, 50), C(84, 74, 112), C(120, 255, 190), C(120, 255, 190)),
    "verdant": (C(44, 96, 52), C(112, 170, 88), C(230, 200, 90), C(250, 240, 150)),
    "zephyr": (C(170, 192, 226), C(236, 246, 255), C(90, 160, 240), C(60, 90, 160)),
    "volt": (C(50, 48, 70), C(240, 210, 60), C(255, 235, 90), C(255, 240, 120)),
    "terra": (C(100, 74, 48), C(156, 124, 84), C(255, 215, 90), C(255, 230, 140)),
    "aqua": (C(34, 90, 164), C(100, 176, 230), C(190, 244, 255), C(220, 252, 255)),
    "ignis": (C(140, 36, 22), C(230, 112, 40), C(255, 214, 80), C(255, 230, 120)),
    "lumen": (C(230, 224, 206), C(255, 252, 238), C(240, 200, 90), C(120, 180, 255)),
}

# bayangan: (badan, terang, mata) per TEMA
SHADE_DEFS = {
    "skull": (C(150, 146, 160), C(206, 202, 214), C(255, 80, 70)),
    "lava": (C(190, 70, 36), C(250, 140, 60), C(255, 240, 90)),
    "crystal": (C(60, 150, 200), C(150, 230, 250), C(255, 100, 220)),
    "magma": (C(120, 50, 40), C(220, 100, 50), C(255, 220, 90)),
    "reaper": (C(60, 90, 90), C(140, 200, 190), C(130, 255, 200)),
    "verdant": (C(70, 150, 70), C(150, 220, 110), C(255, 240, 120)),
    "zephyr": (C(160, 190, 230), C(236, 246, 255), C(70, 110, 200)),
    "volt": (C(210, 190, 50), C(255, 240, 130), C(80, 60, 200)),
    "terra": (C(140, 100, 60), C(206, 160, 100), C(255, 220, 100)),
    "aqua": (C(50, 130, 200), C(140, 210, 245), C(255, 255, 255)),
    "ignis": (C(190, 50, 30), C(255, 120, 50), C(255, 235, 110)),
    "lumen": (C(240, 220, 150), C(255, 250, 225), C(255, 180, 60)),
}


def make_world_enemies():
    for key, (pl, helm, shield, ex) in SOLDIER_DEFS.items():
        for pose in ("idle", "walk1", "walk2", "windup", "slash"):
            human(pl, pose, helm=helm, weapon="sword", shield=(pose in ("idle", "walk1", "walk2")),
                  tabard=True, extra=ex).save(f"sold_{key}_{pose}")
        lie_from(human(pl, "hurt", helm=helm, tabard=True, extra=ex)).save(f"sold_{key}_lie")
    for key, (a1, a2, tr, eye) in ARCHER_DEFS.items():
        pl = pal(C(220, 184, 144), C(70, 50, 40), a1, a2, tr, a1, C(50, 40, 34), eye)
        for pose in ("idle", "aim"):
            human(pl, pose, helm="hood", bow=True).save(f"arch_{key}_{pose}")
    for theme, (body, light, eye) in SHADE_DEFS.items():
        for i in range(2):
            p = Px(16, 16)
            y = i
            p.ell(3, 3 + y, 12, 12 + y, body)
            p.rect(3, 9 + y, 12, 13 + y, body)
            for k, xx in enumerate((3, 6, 9, 12)):
                if (k + i) % 2 == 0:
                    p.rect(xx, 13 + y, xx + 1, 14 + y, body)
            p.ell(4, 4 + y, 9, 8 + y, light)
            p.rect(5, 7 + y, 6, 8 + y, eye)
            p.rect(9, 7 + y, 10, 8 + y, eye)
            p.outline()
            p.save(f"shade_{theme}_{i + 1}")


def make_all():
    make_themes()
    make_hazards()
    make_bosses()
    make_world_enemies()
