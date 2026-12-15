"""
Generator tekstur PIXEL ART untuk Dark Knight.
Jalankan:  python gen_textures.py        (butuh: pip install pillow numpy)
Hasil:     assets/*.png  (resolusi kecil; game menampilkannya x4 dengan filter 'nearest')
"""
import os
import random

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "assets")
os.makedirs(OUT, exist_ok=True)


def clean_assets():
    for f in os.listdir(OUT):
        if f.endswith(".png"):
            os.remove(os.path.join(OUT, f))

OL = (16, 12, 24, 255)  # warna garis tepi sprite


def C(r, g, b, a=255):
    return (r, g, b, a)


# =================================================================
# KANVAS PIXEL
# =================================================================
class Px:
    def __init__(self, w, h, fill=None):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (w, h), fill or (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.im.putpixel((int(x), int(y)), c)

    def rect(self, x0, y0, x1, y1, c):
        self.d.rectangle([x0, y0, x1, y1], fill=c)

    def line(self, x0, y0, x1, y1, c):
        self.d.line([x0, y0, x1, y1], fill=c)

    def poly(self, pts, c):
        self.d.polygon(pts, fill=c)

    def ell(self, x0, y0, x1, y1, c):
        self.d.ellipse([x0, y0, x1, y1], fill=c)

    def outline(self, col=OL):
        a = np.array(self.im)
        al = a[:, :, 3] > 0
        pad = np.pad(al, 1)
        near = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
        edge = near & ~al
        a[edge] = col
        self.im = Image.fromarray(a, "RGBA")
        self.d = ImageDraw.Draw(self.im)

    def save(self, name):
        self.im.save(os.path.join(OUT, name + ".png"), optimize=True)


def shade(c, k):
    return (max(0, min(255, int(c[0] * k))), max(0, min(255, int(c[1] * k))),
            max(0, min(255, int(c[2] * k))), c[3] if len(c) > 3 else 255)


# =================================================================
# MANUSIA (32x32 piksel; badan menghadap kanan; kaki di baris 29)
# =================================================================
PAL = {
    "aldric": dict(skin=C(232, 190, 150), hair=C(96, 62, 40), armor=C(86, 110, 160), armor2=C(140, 170, 214),
                   trim=C(230, 190, 80), cape=C(48, 70, 140), boots=C(60, 44, 36), eye=C(30, 24, 40)),
    "dark": dict(skin=C(40, 36, 52), hair=C(40, 36, 52), armor=C(34, 32, 46), armor2=C(66, 62, 88),
                 trim=C(170, 32, 44), cape=C(104, 20, 34), boots=C(24, 22, 30), eye=C(255, 56, 56)),
    "kael": dict(skin=C(236, 196, 156), hair=C(232, 202, 112), armor=C(44, 54, 100), armor2=C(84, 100, 168),
                 trim=C(226, 186, 76), cape=C(140, 34, 56), boots=C(40, 34, 40), eye=C(30, 24, 40)),
    "king": dict(skin=C(226, 184, 150), hair=C(220, 220, 226), armor=C(150, 30, 44), armor2=C(220, 220, 226),
                 trim=C(236, 196, 70), cape=C(120, 20, 36), boots=C(60, 40, 36), eye=C(30, 24, 40)),
    "morwen": dict(skin=C(200, 214, 196), hair=C(236, 236, 244), armor=C(88, 50, 128), armor2=C(140, 90, 190),
                   trim=C(120, 230, 190), cape=C(60, 30, 96), boots=C(40, 24, 56), eye=C(120, 255, 200)),
    "soldier_a": dict(skin=C(220, 180, 140), hair=C(70, 50, 40), armor=C(70, 60, 84), armor2=C(118, 106, 140),
                      trim=C(200, 60, 70), cape=C(110, 30, 44), boots=C(40, 32, 36), eye=C(30, 24, 40)),
    "soldier_b": dict(skin=C(220, 180, 140), hair=C(70, 50, 40), armor=C(130, 142, 160), armor2=C(190, 200, 216),
                      trim=C(70, 100, 190), cape=C(60, 80, 150), boots=C(56, 44, 40), eye=C(30, 24, 40)),
    "archer": dict(skin=C(220, 180, 140), hair=C(70, 50, 40), armor=C(70, 96, 64), armor2=C(110, 140, 90),
                   trim=C(150, 110, 60), cape=C(54, 74, 50), boots=C(60, 44, 32), eye=C(30, 24, 40)),
    "guard": dict(skin=C(210, 170, 130), hair=C(60, 44, 36), armor=C(90, 80, 70), armor2=C(140, 130, 116),
                  trim=C(180, 150, 80), cape=C(70, 56, 44), boots=C(46, 36, 30), eye=C(30, 24, 40)),
    "villager1": dict(skin=C(226, 184, 146), hair=C(110, 74, 44), armor=C(122, 90, 60), armor2=C(160, 124, 84),
                      trim=C(210, 190, 140), cape=C(122, 90, 60), boots=C(60, 44, 32), eye=C(30, 24, 40)),
    "villager2": dict(skin=C(214, 170, 136), hair=C(200, 200, 206), armor=C(84, 112, 96), armor2=C(120, 150, 128),
                      trim=C(210, 190, 140), cape=C(84, 112, 96), boots=C(60, 44, 32), eye=C(30, 24, 40)),
    "general": dict(skin=C(210, 170, 132), hair=C(60, 44, 36), armor=C(96, 104, 124), armor2=C(160, 170, 190),
                    trim=C(210, 60, 60), cape=C(120, 24, 40), boots=C(50, 40, 40), eye=C(30, 24, 40)),
}


def sword_px(p, x0, y0, x1, y1, blade=C(214, 222, 236), edge=C(150, 160, 186), grip=C(110, 76, 44), gold=C(226, 186, 76)):
    """Pedang dari genggaman (x0,y0) ke ujung (x1,y1)."""
    p.line(x0, y0, x1, y1, blade)
    dx, dy = x1 - x0, y1 - y0
    n = max(abs(dx), abs(dy), 1)
    ux, uy = dx / n, dy / n
    p.px(x0 + ux * 2, y0 + uy * 2, edge)
    # gagang & pelindung
    p.px(x0, y0, grip)
    p.px(x0 - ux, y0 - uy, grip)
    gx, gy = round(x0 + ux * 1), round(y0 + uy * 1)
    p.px(gx - round(uy), gy + round(ux), gold)
    p.px(gx + round(uy), gy - round(ux), gold)


def human(pal, pose="idle", W=32, H=32, dim=None, helm="none", cape=True, weapon=None, shield=False,
          back_sword=False, crown=False, beard=False, robe=False, staff=False, bow=False, tabard=False,
          extra=None):
    d = dict(hw=8, hh=8, tw=10, th=10, ll=9, al=8)
    if dim:
        d.update(dim)
    hw, hh, tw, th, ll, al = d["hw"], d["hh"], d["tw"], d["th"], d["ll"], d["al"]
    p = Px(W, H)
    cx, g = W // 2, H - 3
    yl = g - ll + 1
    yt = yl - th
    yh = yt - hh
    S = pal

    # ----- parameter pose -----
    ux = 0      # geser badan atas (hurt)
    dy = 0      # turun badan (kneel)
    lf = lb = 0
    lift_f = lift_b = 0
    arm = "down"
    legs = "stand"
    if pose == "walk1":
        lf, lb, lift_b, arm = 2, -2, 2, "swing1"
    elif pose == "walk2":
        lf, lb, lift_f, arm = -2, 2, 2, "swing2"
    elif pose == "jump":
        legs, arm = "jump", "up"
    elif pose == "cast":
        arm = "fwd"
    elif pose in ("windup", "atk1"):
        arm = "up_back"
    elif pose in ("slash", "atk3"):
        arm = "fwd_down"
    elif pose == "atk2":
        arm = "fwd_up"
    elif pose == "hold":
        arm = "hold"
    elif pose == "hurt":
        ux, arm = -2, "up"
    elif pose == "sit":
        legs = "sit"
    elif pose == "kneel":
        legs, dy, arm = "kneel", 5, "clasp"
    elif pose == "aim":
        arm = "fwd"
    elif pose == "stab":
        arm = "fwd"
    elif pose == "cower":
        legs, dy, arm = "kneel", 6, "clasp"
    elif pose == "alert":
        arm = "up"

    ty = yt + dy
    hy = yh + dy
    sx = cx + tw // 2 - 1      # bahu depan
    bx = cx - tw // 2          # bahu belakang

    # ----- jubah (di belakang) -----
    if cape and not robe:
        ctop = ty + 1
        cbot = g - 3 + (dy // 2)
        p.poly([(bx + 1 + ux, ctop), (bx - 4 + ux, cbot - 2), (bx - 2 + ux, cbot), (bx - 1 + ux, cbot - 2),
                (bx + 1 + ux, cbot), (bx + 3 + ux, cbot - 3), (cx + ux, ctop)], S["cape"])
        p.line(bx - 1 + ux, ctop + 2, bx - 3 + ux, cbot - 3, shade(S["cape"], 0.7))

    # ----- pedang di punggung -----
    if back_sword:
        p.line(bx - 3 + ux, ty - 4, cx + 1 + ux, ty + th - 2, C(176, 186, 206))
        p.px(bx - 3 + ux, ty - 5, C(110, 76, 44))
        p.px(bx - 4 + ux, ty - 3, C(226, 186, 76))
        p.px(bx - 2 + ux, ty - 3, C(226, 186, 76))

    # ----- kaki -----
    def leg(x, top, length, col, boot, lift=0):
        L = length - lift
        p.rect(x, top, x + 2, top + L - 1, col)
        p.rect(x, top + L - 2, x + 3, top + L - 1, boot)

    legc = shade(S["armor"], 0.8)
    legf = S["armor"]
    if robe:
        p.poly([(cx - tw // 2, ty + th - 2), (cx + tw // 2, ty + th - 2), (cx + tw // 2 + 2, g),
                (cx - tw // 2 - 2, g)], S["armor"])
        p.line(cx, ty + th, cx, g - 1, shade(S["armor"], 0.75))
        p.rect(cx - tw // 2 - 2, g - 1, cx + tw // 2 + 2, g, S["armor2"])
    elif legs == "stand":
        leg(cx - 4 + lb, yl, ll, legc, S["boots"], lift_b)
        leg(cx + 1 + lf, yl, ll, legf, S["boots"], lift_f)
    elif legs == "jump":
        p.rect(cx - 4, yl, cx - 2, yl + 4, legc)
        p.rect(cx - 6, yl + 4, cx - 3, yl + 5, S["boots"])
        p.rect(cx + 1, yl, cx + 3, yl + 3, legf)
        p.rect(cx + 3, yl + 3, cx + 6, yl + 4, legf)
        p.rect(cx + 5, yl + 4, cx + 7, yl + 5, S["boots"])
    elif legs == "sit":
        p.rect(cx - 5, yl, cx + 6, yl + 2, legc)
        p.rect(cx + 4, yl + 2, cx + 6, g - 1, legf)
        p.rect(cx + 4, g - 1, cx + 8, g, S["boots"])
        p.rect(cx - 5, yl + 3, cx - 3, yl + 3, S["boots"])
    elif legs == "kneel":
        p.rect(cx - 5, g - 1, cx + 1, g, S["boots"])
        p.rect(cx - 1, yl + 2 + dy - 2, cx + 1, g - 1, legc)
        p.rect(cx + 2, yl + 1 + dy - 2, cx + 5, yl + 3 + dy - 2, legf)
        p.rect(cx + 4, yl + 3 + dy - 2, cx + 6, g, legf)
        p.rect(cx + 4, g - 1, cx + 7, g, S["boots"])

    # ----- lengan belakang -----
    if arm not in ("clasp",):
        p.rect(bx - 1 + ux, ty + 1, bx + ux, ty + al - 1, shade(S["armor"], 0.7))

    # ----- badan -----
    if tabard:
        p.rect(cx - tw // 2 + ux, ty, cx + tw // 2 - 1 + ux, ty + th - 1, S["armor"])
        p.rect(cx - 2 + ux, ty + 1, cx + 1 + ux, ty + th - 1, S["trim"])
    else:
        p.rect(cx - tw // 2 + ux, ty, cx + tw // 2 - 1 + ux, ty + th - 1, S["armor"])
        p.rect(cx - tw // 2 + 1 + ux, ty + 1, cx + tw // 2 - 3 + ux, ty + 3, S["armor2"])
    p.rect(cx - tw // 2 + ux, ty + th - 3, cx + tw // 2 - 1 + ux, ty + th - 3, S["trim"])
    p.px(cx + ux, ty + th - 3, C(250, 230, 150))
    p.px(cx - tw // 2 + ux, ty, S["trim"])
    p.px(cx + tw // 2 - 1 + ux, ty, S["trim"])

    # ----- kepala -----
    x0 = cx - hw // 2 + ux
    x1 = x0 + hw - 1
    eye = S["eye"]
    if helm == "none":
        p.rect(x0, hy, x1, hy + hh - 1, S["skin"])
        p.rect(x0, hy, x1, hy + 2, S["hair"])
        p.rect(x0, hy, x0 + 1, hy + hh - 3, S["hair"])
        p.px(x1 - 2, hy + 4, eye)
        p.px(x1, hy + 4, eye)
        if crown:
            p.rect(x0, hy - 1, x1, hy, S["trim"])
            for sxp in (x0, cx + ux, x1):
                p.px(sxp, hy - 2, S["trim"])
                p.px(sxp, hy - 3, C(250, 230, 150))
    elif helm == "helm":
        p.rect(x0, hy, x1, hy + hh - 1, S["armor2"])
        p.rect(x0, hy + 3, x1, hy + 4, shade(S["armor"], 0.45))
        p.rect(cx + ux - 1, hy - 3, cx + ux + 1, hy - 1, S["trim"])
        p.px(x1 - 1, hy + 3, C(240, 220, 160))
        p.rect(x0, hy + hh - 2, x1, hy + hh - 1, S["armor"])
    elif helm == "horned":
        p.rect(x0, hy, x1, hy + hh - 1, S["armor"])
        p.rect(x0, hy + 1, x1, hy + 1, S["armor2"])
        p.rect(x1 - 4, hy + 3, x1, hy + 5, C(8, 6, 12))
        p.px(x1 - 3, hy + 4, eye)
        p.px(x1 - 1, hy + 4, eye)
        bone = C(206, 196, 176)
        p.line(x0, hy + 1, x0 - 2, hy - 4, bone)
        p.line(x1, hy + 1, x1 + 2, hy - 4, bone)
        p.px(x0 - 2, hy - 5, shade(bone, 0.8))
        p.px(x1 + 2, hy - 5, shade(bone, 0.8))
    elif helm == "hood":
        p.rect(x0, hy + 1, x1, hy + hh - 1, S["armor"])
        p.rect(x0 + 1, hy, x1 - 1, hy, S["armor"])
        p.rect(x1 - 4, hy + 3, x1, hy + hh - 2, C(10, 8, 16))
        p.px(x1 - 3, hy + 4, eye)
        p.px(x1 - 1, hy + 4, eye)
    elif helm == "hat":
        p.rect(x0, hy + 2, x1, hy + hh - 1, S["skin"])
        p.rect(x0, hy + 2, x0 + 2, hy + hh + 3, S["hair"])
        p.px(x1 - 2, hy + 4, eye)
        p.px(x1, hy + 4, eye)
        p.rect(x0 - 3, hy + 1, x1 + 3, hy + 2, S["armor"])
        p.poly([(x0, hy + 1), (x1, hy + 1), (cx + ux + 4, hy - 8), (cx + ux + 2, hy - 9)], S["armor"])
        p.px(cx + ux + 1, hy + 1, S["trim"])
    elif helm == "cap":
        p.rect(x0, hy, x1, hy + hh - 1, S["skin"])
        p.rect(x0, hy, x1, hy + 2, S["armor"])
        p.rect(x0, hy, x0 + 1, hy + hh - 3, S["armor"])
        p.px(x1 - 2, hy + 4, eye)
        p.px(x1, hy + 4, eye)
    if beard:
        p.rect(x0 + 2, hy + hh - 2, x1, hy + hh + 1, S["hair"])

    # ----- lengan depan, senjata, perisai -----
    ax, ay = sx + ux, ty + 1        # bahu depan
    arm_c = S["armor2"]
    wpn = weapon

    def draw_arm(pts, hand):
        for (a, b, c2, dd) in pts:
            p.line(a, b, c2, dd, arm_c)
            p.line(a + 1, b, c2 + 1, dd, shade(arm_c, 0.8))
        p.px(hand[0], hand[1], S["skin"] if helm != "horned" else S["armor2"])
        p.px(hand[0] + 1, hand[1], S["skin"] if helm != "horned" else S["armor2"])

    hand = (ax + 1, ay + al - 2)
    if arm in ("down", "swing1", "swing2"):
        off = {"down": 0, "swing1": -1, "swing2": 1}[arm]
        p.rect(ax + off, ay, ax + off + 1, ay + al - 2, arm_c)
        hand = (ax + off, ay + al - 1)
        p.rect(hand[0], hand[1], hand[0] + 1, hand[1], S["skin"] if helm != "horned" else S["armor2"])
        tip = (hand[0] + 3, hand[1] + 7)
    elif arm == "up":
        p.line(ax, ay, ax + 2, ay - 5, arm_c)
        p.line(ax + 1, ay, ax + 3, ay - 5, shade(arm_c, 0.8))
        hand = (ax + 2, ay - 6)
        p.rect(hand[0], hand[1], hand[0] + 1, hand[1] + 1, S["skin"])
        tip = (hand[0] + 2, hand[1] - 8)
    elif arm == "fwd":
        p.rect(ax, ay + 1, ax + al - 3, ay + 2, arm_c)
        hand = (ax + al - 2, ay + 1)
        p.rect(hand[0], hand[1], hand[0] + 1, hand[1] + 1, S["skin"] if helm != "horned" else S["armor2"])
        tip = (hand[0] + 10, hand[1] - 1)
    elif arm == "fwd_up":
        p.rect(ax, ay + 1, ax + al - 4, ay + 2, arm_c)
        hand = (ax + al - 3, ay + 1)
        p.rect(hand[0], hand[1], hand[0] + 1, hand[1] + 1, S["skin"] if helm != "horned" else S["armor2"])
        tip = (hand[0] + 8, hand[1] - 8)
    elif arm == "up_back":
        p.line(ax, ay, ax - 2, ay - 6, arm_c)
        p.line(ax + 1, ay, ax - 1, ay - 6, shade(arm_c, 0.8))
        hand = (ax - 2, ay - 7)
        p.rect(hand[0], hand[1], hand[0] + 1, hand[1] + 1, S["skin"] if helm != "horned" else S["armor2"])
        tip = (hand[0] - 3, hand[1] - 9)
    elif arm == "fwd_down":
        p.line(ax, ay, ax + 6, ay + 5, arm_c)
        p.line(ax, ay + 1, ax + 6, ay + 6, shade(arm_c, 0.8))
        hand = (ax + 6, ay + 5)
        p.rect(hand[0], hand[1], hand[0] + 1, hand[1] + 1, S["skin"] if helm != "horned" else S["armor2"])
        tip = (hand[0] + 8, hand[1] + 6)
    elif arm == "hold":
        p.line(ax, ay, ax + 4, ay + 3, arm_c)
        p.line(ax, ay + 1, ax + 4, ay + 4, shade(arm_c, 0.8))
        hand = (ax + 4, ay + 3)
        p.rect(hand[0], hand[1], hand[0] + 1, hand[1] + 1, S["skin"] if helm != "horned" else S["armor2"])
        tip = (hand[0] + 7, hand[1] - 11)
    elif arm == "clasp":
        p.rect(ax - 1, ay + 3, ax + 3, ay + 4, arm_c)
        hand = (ax + 3, ay + 3)
        p.rect(hand[0], hand[1], hand[0] + 1, hand[1] + 1, S["skin"])
        tip = hand

    if wpn == "sword":
        sword_px(p, hand[0] + 1, hand[1], tip[0], tip[1])
    elif wpn == "greatsword":
        sword_px(p, hand[0] + 1, hand[1], hand[0] + (tip[0] - hand[0]) * 3 // 2, hand[1] + (tip[1] - hand[1]) * 3 // 2,
                 blade=C(190, 200, 222))
    elif wpn == "dagger":
        sword_px(p, hand[0] + 1, hand[1], hand[0] + 4, hand[1] - 3)
    if staff:
        p.line(hand[0] + 1, hand[1] + 6, hand[0] + 1, hand[1] - 14, C(110, 76, 44))
        p.rect(hand[0] - 1, hand[1] - 18, hand[0] + 3, hand[1] - 14, S["trim"])
        p.rect(hand[0], hand[1] - 17, hand[0] + 2, hand[1] - 15, C(230, 255, 240))
    if bow:
        bx0 = hand[0] + 2
        for i in range(-8, 9):
            xx = bx0 + (1 if abs(i) > 4 else 0) + (0 if abs(i) > 2 else 1)
            p.px(xx, hand[1] + i, C(130, 90, 54))
        p.line(bx0, hand[1] - 8, bx0 - 1, hand[1] + 8, C(230, 230, 220))
        if pose == "aim":
            p.line(bx0 - 6, hand[1], bx0 + 3, hand[1], C(220, 220, 200))
    if shield:
        p.rect(ax + 2, ty + 3, ax + 5, ty + 10, S["armor2"])
        p.rect(ax + 3, ty + 4, ax + 4, ty + 9, S["trim"])
        p.rect(ax + 2, ty + 3, ax + 5, ty + 3, shade(S["armor2"], 1.2))

    if extra:
        extra(p, dict(cx=cx, hy=hy, ty=ty, x0=x0, x1=x1, hand=hand, tip=tip, g=g, W=W, H=H, hh=hh, hw=hw,
                      pose=pose, yl=yl, tw=tw, ax=ax, ay=ay))
    p.outline()
    return p


def lie_from(p):
    """Putar sprite jadi berbaring (kepala di kiri, badan menempel tanah)."""
    im = p.im.rotate(90, expand=False)       # kepala ke kiri
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im, (0, 9), im)
    q = Px(*im.size)
    q.im = out
    q.d = ImageDraw.Draw(out)
    return q


def make_humans():
    # --- Aldric (kesatria) ---
    for pose in ("idle", "walk1", "walk2", "jump", "hurt", "sit", "stab"):
        human(PAL["aldric"], pose, helm="none", back_sword=(pose in ("idle", "walk1", "walk2"))).save(f"aldric_{pose}")
    lie_from(human(PAL["aldric"], "hurt", helm="none")).save("aldric_lie")
    human(PAL["aldric"], "hurt", helm="none").save("aldric_hurt")
    human(PAL["aldric"], "sit", helm="none").save("aldric_chained")
    # --- Dark Knight ---
    for pose in ("idle", "walk1", "walk2", "jump", "hold", "atk1", "atk2", "atk3", "cast", "sit", "hurt"):
        bs = pose in ("idle", "walk1", "walk2", "jump", "cast", "sit", "hurt")
        wp = "sword" if pose in ("hold", "atk1", "atk2", "atk3") else None
        human(PAL["dark"], pose, helm="horned", back_sword=bs, weapon=wp).save(f"dark_{pose}")
    lie_from(human(PAL["dark"], "hurt", helm="horned", back_sword=True)).save("dark_lie")
    # --- Kael ---
    human(PAL["kael"], "idle", helm="none").save("kael_idle")
    human(PAL["kael"], "stab", helm="none", weapon="dagger").save("kael_stab")
    for pose in ("idle", "walk1", "walk2", "jump", "windup", "slash", "cast", "hurt", "kneel"):
        wp = "sword" if pose in ("idle", "walk1", "walk2", "jump", "windup", "slash") else None
        human(PAL["kael"], pose, helm="none", crown=True, weapon=wp).save(f"kaelk_{pose}")
    human(PAL["kael"], "slash", helm="none", crown=True, weapon="sword").save("kaelk_dash")
    lie_from(human(PAL["kael"], "hurt", helm="none", crown=True)).save("kaelk_lie")
    # --- Raja & Morwen ---
    human(PAL["king"], "idle", helm="none", crown=True, beard=True, robe=True, cape=False).save("king_idle")
    human(PAL["morwen"], "idle", helm="hat", robe=True, cape=False, staff=True, beard=False).save("morwen_idle")
    human(PAL["morwen"], "cast", helm="hat", robe=True, cape=False, staff=False).save("morwen_cast")
    # --- Prajurit ---
    for nm in ("soldier_a", "soldier_b"):
        for pose in ("idle", "walk1", "walk2", "windup", "slash", "hurt"):
            human(PAL[nm], pose, helm="helm", weapon="sword", shield=(pose in ("idle", "walk1", "walk2", "hurt")),
                  tabard=True).save(f"{nm}_{pose}")
        lie_from(human(PAL[nm], "hurt", helm="helm", tabard=True)).save(f"{nm}_lie")
    human(PAL["soldier_a"], "kneel", helm="cap").save("beggar_kneel")
    lie_from(human(PAL["soldier_a"], "hurt", helm="cap")).save("beggar_lie")
    human(PAL["soldier_a"], "walk1", helm="cap").save("beggar_run")
    for pose in ("idle", "aim"):
        human(PAL["archer"], pose, helm="hood", bow=True).save(f"archer_{pose}")
    for pose in ("idle", "walk1", "walk2", "alert"):
        human(PAL["guard"], pose, helm="helm", weapon="sword", cape=False).save(f"guard_{pose}")
    for nm in ("villager1", "villager2"):
        for pose in ("idle", "cower"):
            human(PAL[nm], pose, helm="none", cape=False).save(f"{nm}_{pose}")
    # --- Jenderal (besar) ---
    big = dict(hw=10, hh=9, tw=14, th=12, ll=11, al=10)
    for pose in ("idle", "walk1", "walk2", "windup", "slash", "hurt"):
        human(PAL["general"], pose, W=48, H=48, dim=big, helm="helm", weapon="greatsword", shield=False).save(f"general_{pose}")


# =================================================================
# MAKHLUK & EFEK
# =================================================================
def make_creatures_fx():
    for i in range(2):
        p = Px(16, 16)
        y = i
        p.ell(3, 3 + y, 12, 12 + y, C(96, 56, 140))
        p.rect(3, 9 + y, 12, 13 + y, C(96, 56, 140))
        for k, xx in enumerate((3, 6, 9, 12)):
            if (k + i) % 2 == 0:
                p.rect(xx, 13 + y, xx + 1, 14 + y, C(96, 56, 140))
        p.ell(4, 4 + y, 9, 8 + y, C(140, 96, 190))
        p.rect(5, 7 + y, 6, 8 + y, C(255, 70, 90))
        p.rect(9, 7 + y, 10, 8 + y, C(255, 70, 90))
        p.outline()
        p.save(f"shade_{i + 1}")
    # gelombang gelap (pemain)
    for i in range(2):
        p = Px(16, 16)
        r = 7 + i
        p.ell(1, 8 - r, 12 + i, 8 + r, C(150, 40, 190))
        p.ell(-3 + i, 8 - r, 8 + i, 8 + r, (0, 0, 0, 0))
        for y in range(16):
            for x in range(16):
                dist = ((x - 3) ** 2 + (y - 8) ** 2) ** 0.5
                a = p.im.getpixel((x, y))
                if a[3] and dist > 7:
                    p.px(x, y, C(220, 90, 255))
        p.rect(5, 7, 12, 8, C(255, 220, 255))
        p.outline(C(40, 8, 60, 255))
        p.save(f"dark_wave_{i + 1}")
    # gelombang cahaya (Kael)
    for i in range(2):
        p = Px(20, 28)
        for y in range(28):
            for x in range(20):
                dist = (((x - 4) / 15.0) ** 2 + ((y - 14) / 13.0) ** 2) ** 0.5
                inner = (((x - 1 - i) / 14.0) ** 2 + ((y - 14) / 11.0) ** 2) ** 0.5
                if dist < 1 and inner > 1:
                    p.px(x, y, C(230, 250, 255) if dist < 0.9 else C(110, 190, 255))
        p.outline(C(40, 80, 140, 255))
        p.save(f"light_wave_{i + 1}")
    p = Px(16, 4)
    p.rect(0, 1, 11, 1, C(200, 170, 120))
    p.rect(12, 0, 14, 2, C(220, 220, 230))
    p.px(15, 1, C(220, 220, 230))
    p.rect(0, 0, 1, 0, C(220, 60, 60))
    p.rect(0, 2, 1, 2, C(220, 60, 60))
    p.save("arrow")
    # gelombang tanah jenderal
    p = Px(16, 10)
    p.poly([(0, 9), (8, 0), (15, 9)], C(190, 160, 110))
    p.poly([(4, 9), (8, 3), (11, 9)], C(120, 96, 70))
    p.outline()
    p.save("shock")
    # tebasan
    for i, (a0, a1) in enumerate(((-70, 20), (-10, 80), (-45, 45))):
        p = Px(32, 32)
        import math
        for ang in range(a0, a1):
            for rr in (13, 14, 15):
                x = 6 + rr * math.cos(math.radians(ang))
                y = 16 + rr * math.sin(math.radians(ang))
                p.px(round(x), round(y), C(255, 230, 235) if rr == 14 else C(230, 80, 100))
        p.save(f"slash_{i + 1}")
    # cincin aura
    p = Px(32, 32)
    for ang in range(0, 360, 2):
        for rr, col in ((14, C(120, 40, 160)), (15, C(220, 120, 255))):
            p.px(round(16 + rr * math.cos(math.radians(ang))), round(16 + rr * math.sin(math.radians(ang))), col)
    p.save("aura")
    # hati
    for nm, col in (("heart_full", C(220, 40, 70)), ("heart_empty", C(60, 40, 60))):
        p = Px(9, 8)
        for (x, y) in ((1, 0), (2, 0), (6, 0), (7, 0)):
            p.px(x, y, col)
        p.rect(0, 1, 8, 3, col)
        p.rect(1, 4, 7, 4, col)
        p.rect(2, 5, 6, 5, col)
        p.rect(3, 6, 5, 6, col)
        p.px(4, 7, col)
        if nm == "heart_full":
            p.px(1, 1, C(255, 170, 190))
            p.px(2, 1, C(255, 170, 190))
        p.outline()
        p.save(nm)


# =================================================================
# PROPS
# =================================================================
def make_props():
    # api unggun + batang kayu untuk duduk (32 x 16)
    for i in range(3):
        p = Px(32, 16)
        p.rect(2, 12, 30, 15, C(88, 58, 36))
        p.rect(2, 12, 30, 12, C(130, 90, 56))
        p.rect(0, 13, 1, 15, C(60, 40, 28))
        p.rect(30, 13, 31, 15, C(60, 40, 28))
        fl = [(2, 5, 7), (4, 7, 9), (3, 6, 8)][i]
        cxf = 20
        p.poly([(cxf - 5, 12), (cxf, 12 - fl[2] - 3), (cxf + 5, 12)], C(230, 90, 30))
        p.poly([(cxf - 3, 12), (cxf + i - 1, 12 - fl[2]), (cxf + 3, 12)], C(250, 170, 50))
        p.poly([(cxf - 1, 12), (cxf, 12 - fl[2] + 3), (cxf + 1, 12)], C(255, 240, 160))
        p.outline()
        p.save(f"campfire_{i + 1}")
    for i in range(2):
        p = Px(8, 20)
        p.rect(3, 6, 4, 19, C(70, 56, 46))
        p.rect(1, 4, 6, 6, C(110, 90, 70))
        p.poly([(1, 4), (3 + i, 0), (6, 4)], C(250, 150, 40))
        p.poly([(2, 4), (3 + i, 1 + i), (5, 4)], C(255, 230, 120))
        p.outline()
        p.save(f"torch_{i + 1}")
    p = Px(16, 40)       # rantai di dinding
    for y in range(0, 36, 3):
        p.rect(6 + (y // 3 % 2), y, 8 + (y // 3 % 2), y + 2, C(150, 156, 170))
    p.rect(2, 34, 13, 38, C(110, 114, 128))
    p.rect(4, 35, 11, 37, C(60, 60, 72))
    p.outline()
    p.save("chain_wall")
    p = Px(16, 40)
    for y in range(0, 14, 3):
        p.rect(6 + (y // 3 % 2), y, 8 + (y // 3 % 2), y + 2, C(150, 156, 170))
    for y in range(30, 40, 3):
        p.rect(6 + (y // 3 % 2), y, 8 + (y // 3 % 2), y + 2, C(150, 156, 170))
    p.outline()
    p.save("chain_broken")
    for nm, ang in (("lever_off", -1), ("lever_on", 1)):
        p = Px(16, 20)
        p.rect(1, 14, 14, 19, C(96, 100, 116))
        p.rect(2, 15, 13, 16, C(140, 146, 164))
        p.line(8, 14, 8 + ang * 5, 3, C(190, 190, 200))
        p.ell(8 + ang * 5 - 2, 1, 8 + ang * 5 + 2, 5, C(220, 60, 60) if ang < 0 else C(90, 220, 110))
        p.outline()
        p.save(nm)
    # gerbang besi (16 x 48)
    p = Px(16, 48)
    p.rect(0, 0, 15, 3, C(90, 94, 108))
    for x in (1, 5, 9, 13):
        p.rect(x, 3, x + 1, 47, C(120, 126, 142))
        p.px(x, 46, C(190, 196, 210))
    p.rect(0, 14, 15, 15, C(90, 94, 108))
    p.rect(0, 32, 15, 33, C(90, 94, 108))
    p.outline()
    p.save("gate")
    # jeruji sel (16 x 48) berkarat
    p = Px(16, 48)
    for x in (1, 5, 9, 13):
        p.rect(x, 0, x + 1, 47, C(136, 96, 70))
        p.px(x, 20, C(176, 120, 80))
    p.rect(0, 10, 15, 11, C(110, 80, 60))
    p.rect(0, 36, 15, 37, C(110, 80, 60))
    p.outline()
    p.save("bars")
    # kotak/peti
    p = Px(16, 16)
    p.rect(0, 0, 15, 15, C(120, 84, 52))
    p.rect(1, 1, 14, 14, C(150, 108, 66))
    p.line(0, 0, 15, 15, C(100, 70, 44))
    p.line(0, 15, 15, 0, C(100, 70, 44))
    p.rect(0, 0, 15, 1, C(90, 62, 40))
    p.rect(0, 14, 15, 15, C(90, 62, 40))
    p.outline()
    p.save("crate")
    # mahkota
    p = Px(12, 8)
    p.rect(0, 4, 11, 7, C(236, 196, 70))
    for x in (0, 5, 10):
        p.rect(x, 0, x + 1, 4, C(236, 196, 70))
    p.px(5, 5, C(220, 50, 70))
    p.px(1, 5, C(60, 130, 230))
    p.px(10, 5, C(60, 130, 230))
    p.outline()
    p.save("crown")
    # takhta (24 x 40)
    p = Px(24, 40)
    p.rect(3, 4, 20, 39, C(120, 24, 40))
    p.rect(5, 6, 18, 28, C(160, 36, 56))
    p.rect(0, 0, 23, 4, C(210, 170, 70))
    for x in (0, 7, 14, 21):
        p.rect(x, 0, x + 2, 2, C(236, 200, 90))
    p.rect(3, 28, 20, 32, C(210, 170, 70))
    p.rect(0, 22, 4, 36, C(190, 150, 60))
    p.rect(19, 22, 23, 36, C(190, 150, 60))
    p.rect(2, 36, 21, 39, C(90, 70, 40))
    p.outline()
    p.save("throne")
    # panji
    p = Px(12, 28)
    p.rect(0, 0, 11, 2, C(210, 170, 70))
    p.rect(1, 3, 10, 22, C(150, 30, 46))
    p.poly([(1, 22), (10, 22), (5, 27)], C(150, 30, 46))
    p.rect(4, 7, 7, 14, C(236, 196, 70))
    p.outline()
    p.save("banner")
    # rumah desa (32 x 28)
    for nm, wall, roof in (("house1", C(96, 70, 56), C(120, 50, 50)), ("house2", C(110, 100, 84), C(70, 70, 100))):
        p = Px(32, 28)
        p.rect(3, 12, 28, 27, wall)
        p.rect(3, 12, 28, 13, shade(wall, 1.2))
        p.poly([(0, 13), (15, 1), (31, 13)], roof)
        p.rect(13, 18, 18, 27, C(60, 40, 30))
        p.rect(6, 16, 9, 20, C(255, 210, 110))
        p.rect(22, 16, 25, 20, C(255, 210, 110))
        p.outline()
        p.save(nm)
    # gerbang istana (32 x 48)
    p = Px(32, 48)
    p.rect(0, 0, 31, 47, C(110, 116, 132))
    p.rect(0, 0, 31, 3, C(150, 156, 172))
    for x in (0, 8, 16, 24):
        p.rect(x, -1, x + 3, 1, C(110, 116, 132))
    p.ell(4, 10, 27, 60, C(30, 24, 34))
    p.rect(4, 36, 27, 47, C(30, 24, 34))
    p.rect(15, 14, 16, 47, C(70, 56, 46))
    p.outline()
    p.save("castle_gate")
    # kotak prasasti Aldric (medali)
    p = Px(8, 8)
    p.ell(1, 1, 6, 6, C(236, 196, 70))
    p.px(3, 3, C(220, 60, 70))
    p.px(4, 3, C(220, 60, 70))
    p.outline()
    p.save("medal")


def make_props2():
    """Properti untuk area baru: Menara Pengawas, Katakomba, Jembatan."""
    # lilin (2 frame)
    for i in range(2):
        p = Px(6, 12)
        p.rect(1, 6, 4, 11, C(226, 220, 196))
        p.rect(1, 6, 1, 9, C(250, 246, 226))
        p.px(4, 8, C(190, 184, 160)); p.px(2, 11, C(190, 184, 160))
        p.px(2, 5 - i, C(255, 200, 80)); p.px(3, 5 - i, C(255, 200, 80))
        p.px(2, 4 - i, C(255, 240, 160)); p.px(3, 3, C(255, 150, 60))
        p.outline()
        p.save(f"candle_{i + 1}")
    # peti mati batu
    p = Px(30, 14)
    p.rect(1, 6, 28, 13, C(98, 92, 96))
    p.rect(1, 6, 28, 7, C(132, 126, 130))
    p.rect(3, 2, 26, 6, C(120, 114, 118))
    p.rect(3, 2, 26, 3, C(150, 144, 148))
    p.rect(14, 3, 15, 5, C(60, 56, 62)); p.rect(12, 4, 17, 4, C(60, 56, 62))
    p.rect(1, 12, 28, 13, C(64, 60, 66))
    p.line(8, 8, 10, 12, C(60, 56, 62)); p.px(22, 9, C(70, 96, 64))
    p.outline(); p.save("coffin")
    # tumpukan tengkorak
    p = Px(16, 10)
    for (x, y) in ((1, 4), (7, 3), (4, 0), (10, 5)):
        p.ell(x, y, x + 5, y + 5, C(186, 178, 160))
        p.px(x + 1, y + 2, C(20, 16, 22)); p.px(x + 3, y + 2, C(20, 16, 22))
        p.px(x + 2, y + 4, C(120, 112, 100))
    p.rect(0, 8, 15, 9, C(150, 142, 126))
    p.outline(); p.save("skull_pile")
    # batu nisan
    p = Px(12, 18)
    p.rect(1, 5, 10, 17, C(110, 108, 118)); p.ell(1, 1, 10, 10, C(110, 108, 118))
    p.rect(1, 5, 2, 17, C(138, 136, 148))
    p.rect(5, 4, 6, 10, C(70, 68, 78)); p.rect(3, 6, 8, 7, C(70, 68, 78))
    p.px(8, 15, C(70, 110, 70)); p.px(9, 14, C(70, 110, 70)); p.px(2, 16, C(70, 110, 70))
    p.outline(); p.save("tombstone")
    # menara pengawas runtuh
    p = Px(32, 58)
    p.rect(4, 14, 27, 57, C(104, 98, 96))
    for y in range(14, 57, 6):
        p.rect(4, y, 27, y, C(70, 66, 66))
        for x in range(4 + (y // 6 % 2) * 4, 27, 8):
            p.rect(x, y, x, y + 5, C(70, 66, 66))
    p.rect(4, 14, 7, 57, C(132, 126, 122)); p.rect(24, 14, 27, 57, C(78, 74, 74))
    p.poly([(2, 14), (6, 7), (10, 12), (15, 3), (20, 11), (25, 6), (29, 14)], C(104, 98, 96))
    p.rect(12, 26, 19, 40, C(28, 24, 30)); p.rect(13, 24, 18, 26, C(28, 24, 30))
    p.rect(13, 34, 18, 40, C(255, 190, 100)); p.rect(14, 35, 17, 39, C(255, 226, 150))
    p.line(8, 44, 12, 52, C(56, 52, 54)); p.line(12, 52, 10, 56, C(56, 52, 54))
    p.rect(15, 0, 15, 8, C(80, 60, 44)); p.poly([(16, 0), (23, 3), (16, 6)], C(150, 40, 50))
    p.rect(2, 54, 6, 57, C(70, 110, 70))
    p.outline(); p.save("tower_ruin")
    # tiang lampu (2 frame)
    for i in range(2):
        p = Px(10, 42)
        p.rect(4, 10, 5, 40, C(52, 54, 66)); p.rect(2, 38, 7, 41, C(70, 72, 86))
        p.rect(2, 4, 7, 11, C(40, 42, 54)); p.rect(1, 3, 8, 4, C(70, 72, 86)); p.px(4, 1, C(70, 72, 86)); p.px(5, 1, C(70, 72, 86))
        col = C(255, 214, 120) if i == 0 else C(255, 196, 96)
        p.rect(3, 5, 6, 10, col); p.rect(4, 6, 5, 9, C(255, 244, 190))
        p.outline(); p.save(f"lamp_post_{i + 1}")
    # pohon mati
    p = Px(32, 50)
    wood = C(54, 42, 44); hi = C(84, 66, 64)
    p.rect(13, 22, 18, 49, wood); p.rect(13, 22, 14, 49, hi)
    for (x0, y0, x1, y1) in ((15, 30, 3, 14), (16, 26, 29, 8), (14, 38, 4, 30), (17, 36, 28, 26), (3, 14, 1, 6), (29, 8, 30, 2), (9, 22, 7, 14)):
        p.line(x0, y0, x1, y1, wood); p.line(x0 + 1, y0, x1 + 1, y1, wood)
    p.rect(11, 47, 20, 49, wood)
    p.outline(); p.save("dead_tree")
    # tong
    p = Px(12, 15)
    p.rect(1, 1, 10, 14, C(112, 78, 48)); p.rect(1, 1, 3, 14, C(144, 104, 64)); p.rect(8, 1, 10, 14, C(80, 56, 36))
    p.rect(0, 3, 11, 4, C(90, 94, 108)); p.rect(0, 10, 11, 11, C(90, 94, 108))
    p.outline(); p.save("barrel")
    # reruntuhan
    p = Px(22, 9)
    for (x, y, w, h, c) in ((0, 4, 8, 5, C(110, 106, 110)), (6, 1, 9, 8, C(130, 126, 130)), (14, 4, 8, 5, C(96, 92, 98)), (9, 6, 6, 3, C(84, 80, 86))):
        p.rect(x, y, x + w - 1, y + h - 1, c); p.rect(x, y, x + w - 1, y, shade(c, 1.25))
    p.outline(); p.save("rubble")
    # pagar jembatan (diulang)
    p = Px(16, 12)
    p.rect(0, 0, 15, 2, C(150, 154, 176)); p.rect(0, 2, 15, 2, C(96, 100, 124))
    for x in (1, 9):
        p.rect(x, 3, x + 3, 9, C(116, 120, 144)); p.rect(x, 3, x, 9, C(150, 154, 176))
        p.rect(x + 1, 5, x + 2, 7, C(70, 74, 96))
    p.rect(0, 10, 15, 11, C(100, 104, 128))
    p.save("railing")


# =================================================================
# TEMA DUNIA: langit, latar jauh/dekat, lantai, platform
# =================================================================
THEMES = {
    "dungeon": dict(sky=((12, 14, 20), (28, 30, 36)), wall=(54, 58, 66), far=(34, 38, 46), near=(22, 24, 30),
                    floor=(70, 74, 84), floor2=(46, 50, 60), top=(110, 116, 130), plat=(86, 90, 104)),
    "forest": dict(sky=((6, 10, 22), (18, 34, 48)), wall=(24, 44, 50), far=(20, 40, 46), near=(10, 22, 28),
                   floor=(52, 44, 40), floor2=(34, 28, 28), top=(52, 110, 74), plat=(70, 56, 44)),
    "village": dict(sky=((14, 10, 30), (84, 40, 40)), wall=(70, 50, 56), far=(44, 30, 50), near=(26, 18, 34),
                    floor=(84, 64, 50), floor2=(56, 42, 36), top=(110, 130, 70), plat=(110, 80, 56)),
    "gate": dict(sky=((8, 10, 28), (40, 40, 80)), wall=(80, 84, 104), far=(40, 44, 70), near=(28, 30, 50),
                 floor=(96, 98, 114), floor2=(62, 64, 78), top=(140, 144, 162), plat=(110, 114, 134)),
    "hall": dict(sky=((16, 14, 30), (36, 30, 56)), wall=(70, 62, 86), far=(54, 46, 70), near=(34, 28, 46),
                 floor=(104, 96, 120), floor2=(66, 58, 80), top=(150, 140, 170), plat=(120, 110, 140)),
    "throne": dict(sky=((20, 8, 20), (60, 20, 40)), wall=(86, 40, 56), far=(66, 28, 46), near=(40, 16, 30),
                   floor=(110, 96, 110), floor2=(70, 56, 70), top=(170, 36, 56), plat=(130, 100, 90)),
    "watchtower": dict(sky=((14, 14, 34), (150, 86, 70)), wall=(64, 58, 56), far=(52, 44, 60), near=(26, 24, 32),
                       floor=(84, 72, 52), floor2=(56, 48, 38), top=(118, 124, 64), plat=(100, 86, 66)),
    "catacomb": dict(sky=((6, 6, 12), (26, 20, 34)), wall=(70, 64, 66), far=(40, 36, 44), near=(24, 20, 28),
                     floor=(74, 68, 72), floor2=(48, 44, 50), top=(132, 124, 120), plat=(96, 90, 92)),
    "bridge": dict(sky=((6, 10, 30), (70, 76, 130)), wall=(90, 94, 116), far=(44, 52, 92), near=(26, 30, 54),
                   floor=(100, 104, 124), floor2=(60, 64, 84), top=(160, 166, 186), plat=(118, 122, 146)),
    "burn": dict(sky=((40, 8, 8), (240, 120, 40)), wall=(80, 30, 24), far=(90, 30, 20), near=(40, 14, 14),
                 floor=(60, 40, 40), floor2=(40, 26, 28), top=(200, 80, 30), plat=(90, 60, 50)),
}


def vgrad(w, h, c0, c1, bands=8):
    p = Px(w, h)
    for y in range(h):
        t = int(y / h * bands) / max(1, bands - 1)
        col = tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(3)) + (255,)
        p.rect(0, y, w - 1, y, col)
    return p


def wrap(fn, x, *a):
    for o in (-256, 0, 256):
        fn(x + o, *a)


def theme_art(name, T):
    rnd = random.Random(hash(name) & 0xFFFF)
    # --- langit ---
    sky = vgrad(4, 64, T["sky"][0], T["sky"][1], bands=7)
    sky.save(f"sky_{name}")
    far = Px(256, 128)
    near = Px(256, 128)
    fc = T["far"] + (255,)
    nc = T["near"] + (255,)
    wc = T["wall"] + (255,)

    if name == "dungeon":
        far.rect(0, 0, 255, 127, shade(fc, 1.0))
        for row in range(0, 128, 8):
            for bx in range(0, 256, 16):
                off = 8 if (row // 8) % 2 else 0
                v = rnd.uniform(0.9, 1.15)
                far.rect(bx + off, row, bx + off + 14, row + 6, shade(wc, v * 0.8))
        for ax in range(16, 256, 64):
            far.rect(ax, 30, ax + 22, 127, shade(fc, 0.5))
            far.ell(ax, 14, ax + 22, 46, shade(fc, 0.5))
        for bx in range(0, 256, 64):
            near.rect(bx + 4, 0, bx + 12, 127, nc)
            near.rect(bx + 2, 0, bx + 14, 6, shade(nc, 1.3))
            for ch in range(0, 50, 3):
                near.rect(bx + 40 + (ch // 3 % 2), ch, bx + 41 + (ch // 3 % 2), ch + 1, shade(wc, 1.2))
    elif name == "forest":
        for x0 in range(-8, 264, 20):
            h = rnd.randint(40, 78)
            for k in range(4):
                far.poly([(x0 - 10 + k * 2, 100 - k * 14 - 0), (x0 + 10 - k * 2, 100 - k * 14), (x0, 100 - k * 14 - h // 3)], fc)
        far.rect(0, 100, 255, 127, fc)
        for x0 in (10, 80, 150, 225):
            near.rect(x0, 30, x0 + 8, 127, nc)
            near.poly([(x0 + 4, 40), (x0 - 18, 14), (x0 - 20, 20), (x0 + 3, 48)], nc)
            near.poly([(x0 + 4, 52), (x0 + 28, 22), (x0 + 30, 28), (x0 + 6, 60)], nc)
            near.ell(x0 - 26, 0, x0 + 36, 28, shade(nc, 1.15))
        for x0 in range(0, 256, 8):
            near.rect(x0, 112 + (x0 // 8 % 3), x0 + 5, 127, shade(nc, 0.85))
    elif name == "village":
        for x0 in range(4, 256, 52):
            hgt = rnd.randint(24, 40)
            far.rect(x0, 128 - hgt - 8, x0 + 30, 119, fc)
            far.poly([(x0 - 3, 128 - hgt - 8), (x0 + 15, 128 - hgt - 26), (x0 + 33, 128 - hgt - 8)], shade(fc, 0.8))
            far.rect(x0 + 6, 128 - hgt, x0 + 10, 128 - hgt + 5, C(255, 190, 90))
            far.rect(x0 + 20, 128 - hgt + 4, x0 + 24, 128 - hgt + 9, C(255, 190, 90))
        far.rect(0, 118, 255, 127, fc)
        for x0 in range(0, 256, 16):
            near.rect(x0 + 2, 90, x0 + 4, 127, nc)
            near.rect(x0 + 10, 94, x0 + 12, 127, nc)
        near.rect(0, 100, 255, 103, nc)
        near.rect(0, 112, 255, 115, nc)
    elif name == "gate":
        for x0 in range(0, 256, 64):
            far.rect(x0 + 10, 40, x0 + 54, 127, fc)
            for k in range(5):
                far.rect(x0 + 10 + k * 10, 34, x0 + 15 + k * 10, 40, fc)
            far.rect(x0 + 24, 20, x0 + 40, 40, shade(fc, 0.9))
            far.poly([(x0 + 22, 20), (x0 + 32, 4), (x0 + 42, 20)], shade(fc, 0.8))
            far.rect(x0 + 30, 58, x0 + 33, 70, C(255, 200, 100))
        for x0 in range(0, 256, 128):
            near.rect(x0 + 10, 40, x0 + 22, 127, nc)
            near.rect(x0 + 6, 36, x0 + 26, 44, shade(nc, 1.3))
            near.rect(x0 + 70, 60, x0 + 82, 127, nc)
    elif name in ("hall", "throne"):
        for x0 in range(0, 256, 64):
            far.rect(x0, 0, x0 + 63, 127, fc)
            far.rect(x0 + 18, 20, x0 + 44, 90, C(50, 70, 140) if name == "hall" else C(170, 60, 90))
            far.poly([(x0 + 18, 20), (x0 + 31, 4), (x0 + 44, 20)], C(50, 70, 140) if name == "hall" else C(170, 60, 90))
            far.rect(x0 + 30, 6, x0 + 32, 90, shade(fc, 0.8))
            far.rect(x0 + 18, 54, x0 + 44, 55, shade(fc, 0.8))
        for x0 in range(0, 256, 128):
            near.rect(x0 + 8, 0, x0 + 24, 127, nc)
            near.rect(x0 + 4, 0, x0 + 28, 8, shade(nc, 1.4))
            near.rect(x0 + 4, 100, x0 + 28, 108, shade(nc, 1.4))
            near.rect(x0 + 12, 12, x0 + 20, 40, C(150, 30, 46))
            near.poly([(x0 + 12, 40), (x0 + 20, 40), (x0 + 16, 48)], C(150, 30, 46))
    elif name == "burn":
        for x0 in range(0, 256, 64):
            hgt = rnd.randint(50, 90)
            far.rect(x0 + 6, 128 - hgt, x0 + 50, 127, fc)
            for k in range(4):
                far.rect(x0 + 6 + k * 12, 128 - hgt - 6, x0 + 11 + k * 12, 128 - hgt, fc)
            far.poly([(x0 + 18, 128 - hgt - 6), (x0 + 28, 128 - hgt - 26), (x0 + 38, 128 - hgt - 6)], shade(fc, 0.8))
        for x0 in range(0, 256, 22):
            hf = rnd.randint(14, 36)
            far.poly([(x0, 127), (x0 + 6, 127 - hf), (x0 + 12, 127)], C(255, 150, 40))
            far.poly([(x0 + 3, 127), (x0 + 7, 127 - hf // 2), (x0 + 11, 127)], C(255, 230, 110))
        for x0 in range(0, 256, 64):
            near.ell(x0, 0, x0 + 90, 30, C(30, 14, 14))
            near.ell(x0 + 30, 10, x0 + 110, 40, C(40, 18, 16))
    elif name == "watchtower":
        import math as _m
        for x in range(256):
            h = 92 + int(8 * _m.sin(x / 256 * 6.2832 * 2) + 5 * _m.sin(x / 256 * 6.2832 * 5))
            far.rect(x, h, x, 127, fc)
        for x0 in (28, 150):
            far.rect(x0, 48, x0 + 22, 100, shade(fc, 0.8))
            far.poly([(x0, 48), (x0 + 5, 41), (x0 + 9, 48), (x0 + 14, 39), (x0 + 22, 48)], shade(fc, 0.8))
            far.rect(x0 + 8, 62, x0 + 12, 72, C(255, 190, 100))
            far.rect(x0 + 17, 28, x0 + 17, 42, shade(fc, 0.7))
            far.poly([(x0 + 18, 28), (x0 + 24, 31), (x0 + 18, 34)], C(150, 40, 50))
        for x0 in range(12, 256, 36):
            far.line(x0, 100, x0, 66, shade(fc, 0.7))
            far.line(x0, 82, x0 - 6, 74, shade(fc, 0.7))
            far.line(x0, 76, x0 + 6, 68, shade(fc, 0.7))
        for x0 in (20, 95, 170, 232):
            near.rect(x0, 40, x0 + 5, 127, nc)
            near.line(x0 + 2, 54, x0 - 14, 36, nc)
            near.line(x0 + 3, 66, x0 + 18, 44, nc)
            near.line(x0 - 14, 36, x0 - 20, 30, nc)
            near.line(x0 + 18, 44, x0 + 24, 40, nc)
        for x0 in (60, 200):
            near.rect(x0, 92, x0 + 22, 127, nc)
            near.poly([(x0, 92), (x0 + 6, 84), (x0 + 11, 92), (x0 + 16, 86), (x0 + 22, 92)], nc)
        for x in range(0, 256, 3):
            near.line(x, 127, x + rnd.randint(-2, 2), 127 - rnd.randint(6, 18), nc)
    elif name == "catacomb":
        far.rect(0, 0, 255, 127, shade(fc, 0.9))
        for row in range(0, 128, 8):
            for bx in range(0, 256, 16):
                off = 8 if (row // 8) % 2 else 0
                far.rect(bx + off, row, bx + off + 14, row + 6, shade(wc, rnd.uniform(0.6, 0.8)))
        for gx in range(0, 256, 32):
            for gy in range(14, 100, 28):
                far.rect(gx + 6, gy, gx + 24, gy + 20, C(8, 6, 10))
                far.rect(gx + 6, gy, gx + 24, gy, C(70, 64, 70))
                far.ell(gx + 11, gy + 5, gx + 19, gy + 13, C(150, 142, 126))
                far.rect(gx + 12, gy + 8, gx + 13, gy + 9, C(8, 6, 10))
                far.rect(gx + 17, gy + 8, gx + 18, gy + 9, C(8, 6, 10))
                far.rect(gx + 13, gy + 13, gx + 17, gy + 15, C(130, 122, 108))
        for x0 in range(0, 256, 128):
            near.rect(x0 + 6, 0, x0 + 30, 127, nc)
            for yy in range(8, 120, 20):
                near.rect(x0 + 4, yy, x0 + 32, yy + 3, shade(nc, 1.5))
            near.rect(x0 + 2, 0, x0 + 34, 6, shade(nc, 1.6))
            for k in range(0, 18, 3):
                near.line(x0 + 34, 6 + k // 2, x0 + 34 + 22 - k, 6 + k, C(150, 146, 156))
            near.line(x0 + 72, 0, x0 + 72, 40, shade(wc, 1.3))
            near.rect(x0 + 70, 40, x0 + 74, 44, shade(wc, 1.3))
    elif name == "bridge":
        for x in range(0, 256, 2):
            if rnd.random() < 0.18:
                far.px(x, rnd.randint(4, 44), C(220, 224, 255))
        for x0 in (40, 120, 196):
            hgt = rnd.randint(40, 60)
            far.rect(x0, 100 - hgt, x0 + 26, 100, fc)
            for k in range(4):
                far.rect(x0 + k * 7, 100 - hgt - 5, x0 + k * 7 + 3, 100 - hgt, fc)
            far.poly([(x0 + 4, 100 - hgt - 5), (x0 + 13, 100 - hgt - 24), (x0 + 22, 100 - hgt - 5)], shade(fc, 0.85))
            far.rect(x0 + 11, 100 - hgt + 12, x0 + 14, 100 - hgt + 20, C(255, 200, 110))
        far.rect(0, 100, 255, 127, shade(fc, 0.55))
        for y in range(102, 127, 3):
            for x in range(rnd.randint(0, 6), 256, 14):
                far.rect(x, y, x + rnd.randint(3, 8), y, C(90, 110, 190))
        for x0 in (46, 126, 202):
            far.rect(x0 + 11, 104, x0 + 14, 120, C(255, 200, 110))
        import math as _m
        for x0 in range(0, 256, 64):
            pts = [(x0 + k, 18 + int(30 * (1 - ((k - 32) / 32.0) ** 2))) for k in range(0, 65, 2)]
            for a, b in zip(pts, pts[1:]):
                near.line(a[0], a[1], b[0], b[1], nc)
            near.line(x0, 18, x0, 127, nc)
        for x0 in range(0, 256, 128):
            near.rect(x0 + 60, 6, x0 + 72, 127, shade(nc, 1.3))
            near.rect(x0 + 57, 6, x0 + 75, 11, shade(nc, 1.7))
    far.save(f"far_{name}")
    near.save(f"near_{name}")

    # --- lantai 16 x 32 ---
    fl = Px(16, 32)
    base = T["floor"] + (255,)
    fl.rect(0, 0, 15, 31, base)
    for y in range(3, 32):
        for x in range(16):
            if rnd.random() < 0.18:
                fl.px(x, y, shade(base, rnd.choice((0.8, 0.7, 1.1))))
    for y in range(8, 32, 8):
        fl.rect(0, y, 15, y, shade(base, 0.7))
    fl.rect(0, 0, 15, 2, T["top"] + (255,))
    fl.rect(0, 3, 15, 3, shade(T["top"] + (255,), 0.6))
    if name == "bridge":
        stone = T["floor"] + (255,)
        fl = Px(16, 32, shade(stone, 0.55))
        fl.rect(0, 0, 15, 7, stone)
        fl.rect(0, 0, 15, 2, T["top"] + (255,))
        fl.rect(0, 7, 15, 7, shade(stone, 0.6))
        fl.rect(7, 3, 7, 6, shade(stone, 0.7))
        fl.rect(3, 8, 12, 31, C(14, 22, 54))              # lubang lengkungan, air gelap di bawah
        fl.ell(3, 8, 12, 17, C(14, 22, 54))
        fl.rect(3, 22, 12, 31, C(24, 40, 96))
        for yy in (24, 27, 30):
            fl.rect(4 + (yy % 3), yy, 8 + (yy % 3), yy, C(70, 96, 170))
        fl.rect(0, 8, 2, 31, shade(stone, 0.75))
        fl.rect(13, 8, 15, 31, shade(stone, 0.5))
        fl.px(3, 8, shade(stone, 0.75)); fl.px(12, 8, shade(stone, 0.5))
    if name == "catacomb":
        for (x, y) in ((3, 14), (10, 22), (6, 28), (12, 12)):
            fl.rect(x, y, x + 2, y, C(160, 152, 136))
            fl.px(x, y + 1, C(160, 152, 136))
    if name == "watchtower":
        for x in range(0, 16, 2):
            fl.px(x, 0, C(70, 92, 44))
            fl.px(x + 1, 1, C(60, 80, 40))
    fl.save(f"floor_{name}")
    # --- platform 16 x 8 ---
    pl = Px(16, 8)
    pc = T["plat"] + (255,)
    pl.rect(0, 0, 15, 7, pc)
    pl.rect(0, 0, 15, 1, shade(pc, 1.35))
    pl.rect(0, 6, 15, 7, shade(pc, 0.6))
    pl.rect(7, 2, 7, 5, shade(pc, 0.7))
    pl.save(f"plat_{name}")


def make_scenery():
    for nm, T in THEMES.items():
        theme_art(nm, T)
    # bulan (untuk langit malam)
    p = Px(24, 24)
    p.ell(2, 2, 21, 21, C(224, 232, 250))
    p.ell(5, 6, 9, 10, C(190, 200, 228))
    p.ell(13, 12, 18, 17, C(190, 200, 228))
    p.outline(C(120, 140, 200, 255))
    p.save("moon")


def make_icon():
    """Ikon aplikasi & layar pembuka: Dark Knight di depan bulan merah."""
    bg = vgrad(64, 64, (10, 4, 16), (96, 18, 30), bands=8)
    bg.ell(34, 6, 58, 30, C(240, 120, 90))
    bg.ell(38, 10, 54, 26, C(255, 160, 120))
    kn = human(PAL["dark"], "idle", helm="horned", back_sword=True).im.resize((64, 64), Image.NEAREST)
    bg.im.alpha_composite(kn, (0, 4))
    big = bg.im.resize((512, 512), Image.NEAREST)
    big.save(os.path.join(OUT, "icon.png"))
    big.save(os.path.join(OUT, "presplash.png"))


def prune_unused_themes():
    """Buang tema dunia yang tidak dipakai story.py (APK lebih kecil)."""
    try:
        import story
    except Exception:
        return
    used = {"forest"}                      # layar judul memakai tema hutan
    for r in story.ROOMS.values():
        used.add(r["theme"])
    for ops in story.CUTSCENES.values():
        for op in ops:
            if op["op"] == "bg":
                used.add(op["theme"])
    have = {f[4:-4] for f in os.listdir(OUT) if f.startswith("sky_")}
    gone = []
    for th in sorted(have - used):
        for pre in ("sky_", "far_", "near_", "floor_", "plat_"):
            fp = os.path.join(OUT, pre + th + ".png")
            if os.path.exists(fp):
                os.remove(fp)
        gone.append(th)
    if gone:
        print("Tema tak terpakai dibuang:", ", ".join(gone))


if __name__ == "__main__":
    clean_assets()
    make_humans()
    make_creatures_fx()
    make_props()
    make_props2()
    make_scenery()
    make_icon()
    try:
        import gen_world
        gen_world.make_all()
    except ImportError:
        pass
    prune_unused_themes()
    print("Selesai:", len(os.listdir(OUT)), "file ->", OUT)
