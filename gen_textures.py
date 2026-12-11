"""
Generator tekstur untuk Dark Knight: Revenge of Light.
Jalankan:  python gen_textures.py
Butuh:     pip install pillow numpy
Hasil:     folder assets/*.png
"""
import os
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
os.makedirs(OUT, exist_ok=True)
random.seed(7)
np.random.seed(7)


# =================================================================
# HELPER GAMBAR (supersampling supaya tepi halus)
# =================================================================
class S:
    """Kanvas: koordinat dalam 'satuan game', digambar besar lalu diperkecil."""

    def __init__(self, w, h, k=8, out=2):
        self.w, self.h, self.k, self.out = w, h, k, out
        self.im = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im, "RGBA")

    def _p(self, pts):
        return [(x * self.k, y * self.k) for x, y in pts]

    def poly(self, pts, fill):
        self.d.polygon(self._p(pts), fill=fill)

    def ell(self, x0, y0, x1, y1, fill):
        k = self.k
        self.d.ellipse([x0 * k, y0 * k, x1 * k, y1 * k], fill=fill)

    def rect(self, x0, y0, x1, y1, fill, r=0):
        k = self.k
        if r:
            self.d.rounded_rectangle([x0 * k, y0 * k, x1 * k, y1 * k], radius=r * k, fill=fill)
        else:
            self.d.rectangle([x0 * k, y0 * k, x1 * k, y1 * k], fill=fill)

    def line(self, pts, fill, w=1.0):
        self.d.line(self._p(pts), fill=fill, width=max(1, int(w * self.k)), joint="curve")

    def glow(self, cx, cy, r, color, a=1.0, power=2.0):
        k = self.k
        R = int(r * k)
        yy, xx = np.ogrid[-R:R, -R:R]
        dist = np.sqrt(xx * xx + yy * yy) / R
        al = np.clip(1 - dist, 0, 1) ** power * a
        patch = np.zeros((2 * R, 2 * R, 4), np.uint8)
        patch[..., 0], patch[..., 1], patch[..., 2] = color[0], color[1], color[2]
        patch[..., 3] = (al * 255).astype(np.uint8)
        layer = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
        layer.paste(Image.fromarray(patch, "RGBA"), (int(cx * k) - R, int(cy * k) - R))
        self.im = Image.alpha_composite(self.im, layer)
        self.d = ImageDraw.Draw(self.im, "RGBA")

    def finish(self, name, rim=None):
        size = (self.w * self.out, self.h * self.out)
        im = self.im.resize(size, Image.LANCZOS)
        if rim:
            a = im.getchannel("A")
            dil = a.filter(ImageFilter.MaxFilter(3))
            ol = Image.new("RGBA", im.size, rim[:3] + (255,))
            ol.putalpha(dil.point(lambda v: int(v * rim[3] / 255)))
            im = Image.alpha_composite(ol, im)
        if not name.endswith(".png"):
            name += ".png"
        im.save(os.path.join(OUT, name))
        return im


def add_noise(im, amt):
    arr = np.array(im).astype(np.int16)
    n = np.random.randint(-amt, amt + 1, arr.shape[:2])[:, :, None]
    arr[:, :, :3] += n
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def grad_v(w, h, stops):
    arr = np.zeros((h, w, 4), np.float32)
    ys = np.linspace(0, 1, h)
    for c in range(4):
        arr[:, :, c] = np.interp(ys, [s[0] for s in stops], [s[1][c] for s in stops])[:, None]
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def lerp(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(len(c1)))


# =================================================================
# PEMAIN  (100 x 130 satuan, badan di tengah x=50, kaki di y=126)
# =================================================================
def player(name, lf=0.0, lb=0.0, bob=0.0, sway=0.0, tuck=False, pose=None):
    s = S(100, 130)
    CAPE = (16, 14, 26, 255)
    CAPE2 = (32, 28, 50, 255)
    ARM = (34, 36, 54, 255)
    ARM_L = (74, 82, 112, 255)
    HOOD = (20, 20, 34, 255)

    # jubah robek
    s.poly([(48, 58 + bob), (38, 62 + bob), (26 + sway, 96), (14 + sway * 1.4, 120),
            (24 + sway * 1.2, 112), (28 + sway * 1.2, 126), (37 + sway, 114),
            (42 + sway * .6, 128), (50, 112), (58, 98), (60, 64 + bob)], CAPE)
    s.poly([(48, 62 + bob), (40, 66 + bob), (34 + sway * .8, 100), (42 + sway * .6, 112), (52, 96)], CAPE2)

    # kaki
    if pose == "sit":
        s.rect(40, 94, 70, 104, (14, 14, 24, 255), r=4)
        s.rect(58, 100, 68, 124, (14, 14, 24, 255), r=3)
        s.ell(56, 119, 80, 129, (10, 10, 18, 255))
        s.rect(42, 92, 78, 104, (22, 22, 36, 255), r=4)
        s.rect(68, 100, 79, 124, (22, 22, 36, 255), r=3)
        s.ell(66, 119, 90, 129, (14, 14, 24, 255))
        s.ell(69, 94, 79, 104, (70, 76, 104, 255))
    elif pose == "crouch":
        s.line([(40, 106), (58, 113)], (14, 14, 24, 255), 11)
        s.line([(58, 113), (54, 124)], (14, 14, 24, 255), 10)
        s.ell(46, 120, 68, 129, (10, 10, 18, 255))
        s.line([(46, 106), (66, 113)], (22, 22, 36, 255), 11)
        s.line([(66, 113), (63, 124)], (22, 22, 36, 255), 10)
        s.ell(55, 120, 78, 129, (14, 14, 24, 255))
        s.ell(62, 108, 71, 117, (70, 76, 104, 255))
    else:
        y1 = 112 if tuck else 122
        s.rect(36 + lb, 98, 46 + lb, y1, (14, 14, 24, 255), r=3)
        s.ell(33 + lb, y1 - 5, 52 + lb, y1 + 5, (10, 10, 18, 255))
        s.rect(50 + lf, 98, 61 + lf, y1, (22, 22, 36, 255), r=3)
        s.ell(48 + lf, y1 - 5, 68 + lf, y1 + 5, (14, 14, 24, 255))
        s.ell(51 + lf, 104, 60 + lf, 112, (70, 76, 104, 255))

    # badan zirah
    s.rect(33, 58 + bob, 68, 102 + bob, ARM, r=6)
    s.rect(38, 62 + bob, 62, 82 + bob, (50, 54, 78, 255), r=4)
    s.line([(50, 63 + bob), (50, 90 + bob)], (90, 100, 135, 160), 0.9)
    s.rect(33, 92 + bob, 68, 98 + bob, (68, 52, 30, 255))
    s.rect(46, 91 + bob, 56, 99 + bob, (176, 140, 60, 255), r=1)

    # bahu berduri
    s.poly([(28, 64 + bob), (44, 54 + bob), (42, 74 + bob)], ARM_L)
    s.poly([(56, 60 + bob), (80, 56 + bob), (72, 78 + bob), (60, 76 + bob)], ARM_L)
    s.poly([(80, 56 + bob), (90, 50 + bob), (78, 66 + bob)], (110, 120, 150, 255))

    # lengan depan (pose normal: digambar terpisah sebagai overlay agar bisa ganti senjata)
    if pose == "sit":
        s.line([(66, 72), (72, 88)], ARM, 8)
        s.ell(69, 86, 81, 98, (14, 14, 22, 255))
    elif pose == "crouch":
        s.line([(66, 72 + bob), (70, 92 + bob)], ARM, 8)
        s.ell(66, 90 + bob, 76, 100 + bob, (14, 14, 22, 255))

    # tudung
    s.poly([(44, 6 + bob), (34, 28 + bob), (30, 58 + bob), (46, 68 + bob), (68, 62 + bob), (70, 38 + bob)], HOOD)
    s.ell(33, 24 + bob, 70, 68 + bob, HOOD)
    s.line([(44, 7 + bob), (68, 38 + bob), (67, 60 + bob)], (92, 108, 150, 190), 1.0)
    # wajah kosong + mata menyala
    s.ell(46, 34 + bob, 70, 62 + bob, (4, 4, 8, 255))
    s.glow(60, 47 + bob, 8, (110, 210, 255), 0.7)
    s.ell(55, 44 + bob, 61, 48 + bob, (170, 235, 255, 255))
    s.ell(63, 44 + bob, 69, 48 + bob, (170, 235, 255, 255))
    s.finish(name, rim=(110, 140, 195, 150))


def gen_player():
    player("player_idle", 0, 0, 0, 0)
    player("player_run1", 9, -9, -1, 7)
    player("player_run2", -9, 9, -1, 5)
    player("player_jump", 6, -2, 0, 12, tuck=True)
    player("player_crouch", bob=10, sway=3, pose="crouch")
    player("player_sit", pose="sit")


# =================================================================
# PERLENGKAPAN (overlay 200 x 130, pusat badan di x=100 => x sprite + 50)
# =================================================================
ARM_C = (34, 36, 54, 255)
RIM_P = (110, 140, 195, 150)
GOLD = (214, 172, 64, 255)
LEATHER = (84, 56, 34, 255)


def _blade(s, pts_line, width=5):
    s.line(pts_line, (196, 204, 222, 255), width)
    s.line(pts_line, (255, 255, 255, 170), width * 0.28)


def arm_down():
    s = S(200, 130)
    s.line([(116, 72), (123, 92)], ARM_C, 8)
    s.ell(119, 90, 128, 99, (14, 14, 22, 255))
    s.finish("arm_down", rim=RIM_P)


def arm_gun():
    s = S(200, 130)
    s.line([(116, 70), (134, 74)], ARM_C, 8)
    s.rect(128, 66, 148, 76, (46, 48, 62, 255), r=2)
    s.rect(144, 67, 152, 72, (30, 32, 44, 255), r=1)
    s.poly([(130, 76), (138, 76), (136, 88), (129, 88)], (66, 44, 30, 255))
    s.line([(130, 67), (148, 67)], (140, 150, 180, 230), 0.9)
    s.ell(125, 70, 138, 83, (14, 14, 22, 255))
    s.finish("arm_gun", rim=RIM_P)


def sword_back():
    s = S(200, 130)
    # pedang di punggung: gagang & pelindung mengintip di balik bahu belakang
    _blade(s, [(82, 58), (118, 116)], 5)
    s.line([(76, 34), (81, 56)], LEATHER, 4.2)
    s.line([(78, 38), (80, 52)], (40, 24, 18, 255), 1.0)
    s.line([(68, 55), (94, 61)], GOLD, 3.6)
    s.ell(70, 27, 80, 37, GOLD)
    s.ell(73, 30, 77, 34, (120, 220, 255, 255))
    s.finish("sword_back", rim=(60, 70, 100, 150))


def holster(name, full):
    s = S(200, 130)
    # tali dada
    s.line([(88, 60), (113, 100)], (70, 48, 30, 255), 3.6)
    s.line([(88, 60), (113, 100)], (110, 80, 50, 200), 1.0)
    # kantong pistol di pinggang
    s.rect(106, 94, 120, 114, LEATHER, r=2)
    s.rect(106, 94, 120, 98, (112, 80, 50, 255), r=1)
    s.rect(112, 106, 114, 109, GOLD)
    if full:
        s.poly([(107, 95), (118, 95), (115, 85), (106, 88)], (56, 58, 74, 255))
        s.line([(107, 90), (115, 88)], (150, 160, 190, 220), 0.9)
    else:
        s.ell(107, 93, 119, 98, (12, 8, 6, 255))
    s.finish(name)


def sword_held():
    s = S(40, 130)
    # pivot tangan di (20, 106)
    s.glow(20, 40, 22, (130, 200, 255), 0.25)
    s.poly([(15, 94), (25, 94), (24, 20), (20, 3), (16, 20)], (206, 214, 232, 255))
    s.poly([(20, 94), (25, 94), (24, 20), (20, 3)], (150, 162, 190, 255))
    s.line([(20, 88), (20, 12)], (255, 255, 255, 190), 1.1)
    s.rect(7, 91, 33, 97, GOLD, r=2)
    s.ell(5, 90, 12, 98, GOLD)
    s.ell(28, 90, 35, 98, GOLD)
    s.rect(17, 97, 23, 115, LEATHER, r=1)
    for yy in (100, 105, 110):
        s.line([(17, yy), (23, yy + 3)], (40, 24, 18, 255), 1.0)
    s.ell(15, 114, 25, 124, GOLD)
    s.ell(18, 117, 22, 121, (120, 220, 255, 255))
    s.finish("sword_held", rim=(150, 190, 230, 150))


# =================================================================
# MUSUH
# =================================================================
def crawler(name, step):
    s = S(48, 36)
    leg = (30, 16, 44, 255)
    for i, lx in enumerate((12, 21, 30, 38)):
        off = 3 * step * (1 if i % 2 == 0 else -1)
        s.line([(lx, 24), (lx + off - 3, 32), (lx + off - 5, 34)], leg, 2.2)
    s.poly([(6, 28), (8, 14), (18, 7), (30, 7), (40, 14), (42, 28)], (92, 44, 128, 255))
    s.ell(6, 8, 42, 34, (92, 44, 128, 255))
    s.rect(6, 24, 42, 31, (58, 26, 82, 255), r=3)
    for sx in (13, 20, 27, 34):
        s.poly([(sx, 10), (sx + 3, 1), (sx + 6, 10)], (150, 90, 190, 255))
    s.line([(24, 8), (24, 26)], (60, 26, 84, 255), 1.0)
    s.line([(14, 12), (16, 25)], (60, 26, 84, 255), 1.0)
    s.line([(34, 12), (32, 25)], (60, 26, 84, 255), 1.0)
    s.ell(31, 15, 46, 30, (70, 32, 100, 255))
    s.glow(40, 21, 7, (255, 70, 70), 0.8)
    s.ell(36, 18, 41, 23, (255, 120, 110, 255))
    s.ell(41, 18, 45, 22, (255, 120, 110, 255))
    s.finish(name, rim=(150, 100, 200, 140))


def flyer(name, wing_up):
    s = S(64, 48)
    wc = (120, 165, 245, 120)
    if wing_up:
        s.poly([(28, 22), (6, 2), (14, 18), (4, 12), (24, 28)], wc)
        s.poly([(36, 22), (58, 2), (50, 18), (60, 12), (40, 28)], wc)
    else:
        s.poly([(28, 26), (4, 36), (14, 30), (6, 42), (26, 32)], wc)
        s.poly([(36, 26), (60, 36), (50, 30), (58, 42), (38, 32)], wc)
    s.line([(32, 18), (24, 8)], (60, 80, 140, 255), 1.2)
    s.line([(32, 18), (40, 8)], (60, 80, 140, 255), 1.2)
    s.ell(24, 28, 40, 44, (30, 46, 92, 255))
    s.ell(20, 16, 44, 36, (48, 72, 130, 255))
    s.ell(22, 18, 42, 30, (72, 104, 170, 140))
    s.glow(32, 26, 9, (255, 220, 80), 0.85)
    s.ell(27, 21, 37, 31, (255, 225, 90, 255))
    s.ell(30, 23, 34, 29, (60, 30, 10, 255))
    s.finish(name, rim=(130, 170, 240, 140))


def spitter():
    s = S(56, 56)
    s.poly([(24, 56), (26, 34), (32, 34), (34, 56)], (40, 70, 52, 255))
    s.poly([(24, 52), (6, 40), (14, 54)], (46, 86, 62, 255))
    s.poly([(34, 52), (50, 42), (44, 55)], (46, 86, 62, 255))
    for ang in range(0, 360, 40):
        a = math.radians(ang)
        cx, cy = 28 + math.cos(a) * 20, 26 + math.sin(a) * 19
        tx, ty = 28 + math.cos(a) * 27, 26 + math.sin(a) * 26
        px, py = -math.sin(a) * 4, math.cos(a) * 4
        s.poly([(cx + px, cy + py), (tx, ty), (cx - px, cy - py)], (170, 90, 60, 255))
    s.ell(8, 6, 48, 46, (112, 42, 32, 255))
    s.ell(12, 8, 40, 30, (150, 70, 52, 160))
    for sx, sy in ((14, 30), (40, 28), (20, 14), (36, 12)):
        s.ell(sx, sy, sx + 5, sy + 5, (80, 28, 24, 255))
    s.ell(17, 16, 39, 38, (50, 12, 10, 255))
    s.glow(28, 27, 12, (255, 150, 50), 0.9)
    s.ell(21, 20, 35, 34, (255, 170, 70, 255))
    s.ell(24, 23, 32, 31, (255, 240, 170, 255))
    s.finish("spitter", rim=(190, 100, 70, 140))


def bullets():
    s = S(24, 24)
    s.glow(12, 12, 12, (255, 220, 90), 0.9)
    s.ell(6, 6, 18, 18, (255, 240, 150, 255))
    s.ell(8, 8, 16, 16, (255, 255, 255, 255))
    s.finish("player_bullet")
    s = S(28, 28)
    s.glow(14, 14, 14, (255, 110, 40), 0.9)
    s.ell(7, 7, 21, 21, (110, 20, 20, 255))
    s.ell(9, 9, 19, 19, (255, 130, 50, 255))
    s.ell(11, 11, 17, 17, (255, 230, 150, 255))
    s.finish("enemy_bullet")


def pistol():
    s = S(40, 20)
    s.rect(2, 4, 30, 11, (46, 48, 62, 255), r=2)
    s.rect(28, 5, 39, 9, (30, 32, 44, 255), r=1)
    s.poly([(6, 10), (16, 10), (13, 19), (5, 19)], (60, 40, 28, 255))
    s.line([(4, 5), (28, 5)], (130, 140, 170, 220), 1.0)
    s.rect(18, 10, 22, 14, (20, 20, 28, 255))
    s.finish("pistol", rim=(110, 120, 150, 150))


def slash():
    N = 256
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    r1 = ((xx - 80) / 170) ** 2 + ((yy - 128) / 116) ** 2
    r2 = ((xx - 50) / 160) ** 2 + ((yy - 128) / 100) ** 2
    a = np.clip((1 - r1) * 6, 0, 1) * np.clip((r2 - 1) * 6, 0, 1)
    a *= np.clip(1.15 - np.abs(yy - 128) / 150.0, 0, 1)
    core = Image.fromarray((a * 255).astype(np.uint8), "L")
    halo = core.filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.8))
    im = Image.new("RGBA", (N, N), (140, 205, 255, 0))
    im.putalpha(halo)
    white = Image.new("RGBA", (N, N), (240, 250, 255, 0))
    white.putalpha(core)
    im = Image.alpha_composite(im, white)
    im.save(os.path.join(OUT, "slash.png"))


# =================================================================
# BOSS  (180 x 230; badan di x=40..140, dasar jubah y=226)
# =================================================================
def boss(name, vulnerable, sword):
    s = S(180, 230)
    robe = (24, 16, 34, 255) if not vulnerable else (84, 14, 92, 255)
    cloak = (40, 10, 54, 255) if not vulnerable else (110, 24, 120, 255)
    bone = (228, 222, 202, 255)
    bone_d = (170, 164, 148, 255)

    # jubah luar compang-camping
    s.poly([(90, 62), (38, 106), (20, 196), (32, 226), (48, 212), (60, 228), (76, 214),
            (90, 228), (104, 214), (120, 228), (132, 212), (148, 226), (160, 196), (142, 106)], cloak)
    # dalam jubah
    s.poly([(56, 112), (124, 112), (134, 224), (46, 224)], robe)
    s.poly([(62, 112), (72, 112), (66, 224), (50, 224)], (255, 255, 255, 14))
    # rusuk
    s.ell(66, 118, 114, 186, (6, 4, 10, 255))
    s.glow(90, 152, 30, (190, 70, 255) if not vulnerable else (255, 220, 90), 0.55)
    s.line([(90, 120), (90, 184)], bone_d, 2.5)
    for i in range(5):
        yy = 126 + i * 11
        w = 22 - abs(i - 1.5) * 2.5
        s.line([(90, yy), (90 - w, yy + 4)], bone, 2.6)
        s.line([(90, yy), (90 + w, yy + 4)], bone, 2.6)
    # bahu bertulang
    for side in (-1, 1):
        cx = 90 + side * 42
        s.ell(cx - 14, 104, cx + 14, 128, bone_d)
        s.poly([(cx - 8, 108), (cx + side * 4, 82), (cx + 8, 108)], bone)
        s.poly([(cx + side * 10, 112), (cx + side * 24, 94), (cx + side * 4, 106)], bone)
    # lengan kiri (kosong)
    s.line([(50, 124), (40, 160), (48, 190)], bone_d, 5)
    s.ell(42, 186, 56, 200, bone)
    for i in range(4):
        s.line([(44 + i * 3.5, 196), (43 + i * 3.5, 208)], bone, 1.8)
    # lengan kanan
    s.line([(130, 124), (148, 150), (150, 168)], bone_d, 5)
    s.ell(143, 164, 158, 178, bone)
    if sword:
        s.line([(150, 170), (166, 70)], (200, 208, 224, 255), 7)
        s.line([(150, 170), (166, 70)], (255, 255, 255, 190), 2.0)
        s.poly([(160, 68), (166, 52), (172, 70)], (220, 226, 240, 255))
        s.rect(138, 160, 164, 168, (176, 140, 60, 255), r=2)
    # tengkorak
    s.glow(90, 92, 34, (200, 60, 70), 0.20)
    s.ell(62, 64, 118, 116, bone)
    s.rect(72, 104, 108, 126, bone, r=5)
    s.rect(72, 104, 108, 126, (0, 0, 0, 0))
    for tx in range(76, 106, 6):
        s.line([(tx, 114), (tx, 126)], (90, 84, 70, 255), 1.4)
    s.line([(76, 120), (104, 120)], (90, 84, 70, 255), 1.4)
    s.ell(70, 84, 86, 102, (8, 4, 10, 255))
    s.ell(94, 84, 110, 102, (8, 4, 10, 255))
    s.glow(78, 93, 11, (255, 40, 40), 0.9)
    s.glow(102, 93, 11, (255, 40, 40), 0.9)
    s.ell(74, 89, 82, 97, (255, 90, 80, 255))
    s.ell(98, 89, 106, 97, (255, 90, 80, 255))
    s.poly([(90, 100), (85, 110), (95, 110)], (8, 4, 10, 255))
    s.line([(98, 66), (104, 80), (100, 88)], (110, 104, 88, 200), 1.2)
    # mahkota
    gold = (222, 178, 56, 255)
    s.rect(64, 62, 116, 74, gold, r=2)
    for px, h in ((66, 22), (78, 34), (90, 42), (102, 34), (114, 22)):
        s.poly([(px - 6, 64), (px + 6, 64), (px, 64 - h)], gold)
    for px in (74, 90, 106):
        s.ell(px - 3, 64, px + 3, 71, (200, 40, 60, 255))
    s.finish(name, rim=(120, 70, 150, 150) if not vulnerable else (255, 220, 110, 200))


def sword_stuck():
    s = S(60, 170)
    s.glow(30, 150, 30, (110, 200, 255), 0.55)
    s.poly([(24, 58), (36, 58), (34, 150), (30, 162), (26, 150)], (206, 214, 232, 255))
    s.poly([(30, 58), (36, 58), (34, 150), (30, 162)], (150, 162, 190, 255))
    s.line([(30, 60), (30, 148)], (255, 255, 255, 200), 1.2)
    s.rect(6, 46, 54, 58, (190, 148, 60, 255), r=3)
    s.ell(2, 44, 12, 60, (190, 148, 60, 255))
    s.ell(48, 44, 58, 60, (190, 148, 60, 255))
    s.rect(26, 14, 34, 46, (70, 44, 30, 255), r=2)
    for yy in (20, 28, 36):
        s.line([(26, yy), (34, yy + 4)], (40, 24, 18, 255), 1.2)
    s.ell(22, 4, 38, 20, (190, 148, 60, 255))
    s.ell(27, 9, 33, 15, (120, 220, 255, 255))
    s.finish("sword_stuck", rim=(150, 190, 230, 150))


def throne():
    s = S(240, 400)
    # lengkungan gotik di belakang
    def arch(shrink, col):
        left, right = [], []
        for i in range(0, 21):
            th = i / 20 * math.pi / 2
            left.append((120 - (100 - shrink) * math.cos(th), 200 - (180 - shrink) * math.sin(th)))
            right.append((120 + (100 - shrink) * math.cos(th), 200 - (180 - shrink) * math.sin(th)))
        pts = [(20 + shrink, 396)] + left + right[::-1] + [(220 - shrink, 396)]
        s.poly(pts, col)
    arch(0, (22, 18, 32, 255))
    arch(14, (13, 10, 20, 255))
    for yy in range(60, 396, 34):
        s.line([(24, yy), (36, yy)], (34, 28, 48, 255), 1.5)
        s.line([(204, yy + 12), (216, yy + 12)], (34, 28, 48, 255), 1.5)
    # sandaran
    s.rect(62, 150, 178, 340, (34, 28, 46, 255), r=14)
    s.rect(72, 160, 168, 330, (24, 20, 34, 255), r=10)
    s.line([(120, 166), (120, 326)], (46, 40, 62, 255), 1.5)
    # duri atas
    for i in range(5):
        px = 76 + i * 22
        h = 50 if i == 2 else 36
        s.poly([(px - 9, 156), (px + 9, 156), (px, 156 - h)], (92, 86, 108, 255))
    # tengkorak hiasan
    s.ell(104, 112, 136, 146, (210, 204, 188, 255))
    s.ell(109, 124, 117, 133, (10, 6, 12, 255))
    s.ell(123, 124, 131, 133, (10, 6, 12, 255))
    s.glow(113, 128, 7, (255, 60, 60), 0.8)
    s.glow(127, 128, 7, (255, 60, 60), 0.8)
    # lengan kursi
    for x0, x1 in ((34, 60), (180, 206)):
        s.rect(x0, 296, x1, 346, (42, 36, 56, 255), r=6)
        s.ell(x0 - 2, 280, x1 + 2, 306, (190, 184, 168, 255))
    # dudukan & alas
    s.rect(40, 334, 200, 356, (52, 44, 68, 255), r=4)
    s.rect(26, 356, 214, 396, (30, 26, 42, 255), r=3)
    s.rect(26, 356, 214, 362, (64, 56, 84, 255))
    # nyala ungu di sisi
    s.glow(30, 300, 22, (170, 70, 240), 0.5)
    s.glow(210, 300, 22, (170, 70, 240), 0.5)
    s.finish("throne", rim=(100, 70, 140, 130))


# =================================================================
# LINGKUNGAN
# =================================================================
def platform_tile():
    W, H = 128, 64
    im = Image.new("RGBA", (W, H), (58, 58, 84, 255))
    d = ImageDraw.Draw(im)
    mortar = (30, 30, 48, 255)
    rows = [(14, 39, 0), (39, 64, 32)]
    rnd = random.Random(3)
    for y0, y1, off in rows:
        xs = [off, off + 64]
        for bx in xs:
            shade = rnd.randint(-8, 8)
            col = (62 + shade, 64 + shade, 92 + shade, 255)
            d.rectangle([bx % W, y0, (bx % W) + 63, y1], fill=col)
            d.rectangle([bx % W, y0, (bx % W) + 63, y0 + 2], fill=(col[0] + 14, col[1] + 14, col[2] + 18, 255))
        # wrap: kalau blok melewati tepi, gambar sisanya
        if off:
            d.rectangle([0, y0, off - 1, y1], fill=(60, 62, 90, 255))
            d.rectangle([0, y0, off - 1, y0 + 2], fill=(76, 78, 108, 255))
        for bx in xs:
            d.line([(bx % W, y0), (bx % W, y1)], fill=mortar, width=2)
        d.line([(0, y0), (W, y0)], fill=mortar, width=2)
    d.rectangle([0, 0, W, 13], fill=(84, 90, 124, 255))
    d.rectangle([0, 0, W, 2], fill=(140, 152, 192, 255))
    # lumut menetes
    drip = (44, 96, 90, 255)
    tip = (96, 190, 170, 255)
    for x in range(0, W, 8):
        h = rnd.randint(4, 10)
        d.rectangle([x, 0, x + 5, h], fill=drip)
        d.rectangle([x + 1, h, x + 4, h + 1], fill=drip)
        if rnd.random() < 0.5:
            d.rectangle([x + 1, 0, x + 3, 1], fill=tip)
    d.line([(0, H - 2), (W, H - 2)], fill=(20, 20, 32, 255), width=2)
    im = add_noise(im, 6)
    # gelap ke bawah
    shade = grad_v(W, H, [(0, (0, 0, 0, 0)), (1, (0, 0, 10, 90))])
    im = Image.alpha_composite(im, shade)
    im.save(os.path.join(OUT, "platform.png"))


def floor_tile():
    W, H = 128, 256
    base = grad_v(W, H, [(0, (62, 56, 86, 255)), (0.12, (44, 40, 64, 255)), (1, (16, 14, 28, 255))])
    d = ImageDraw.Draw(base, "RGBA")
    rnd = random.Random(11)
    # batu & kerikil (wrap horizontal)
    for _ in range(46):
        x, y = rnd.randint(0, W), rnd.randint(30, H - 4)
        rw, rh = rnd.randint(8, 26), rnd.randint(5, 14)
        dark = rnd.random() < 0.6
        col = (10, 8, 20, 90) if dark else (110, 106, 140, 60)
        for ox in (-W, 0, W):
            d.ellipse([x + ox, y, x + ox + rw, y + rh], fill=col)
    # retakan
    for _ in range(7):
        x, y = rnd.randint(0, W), rnd.randint(40, H - 40)
        pts = [(x, y)]
        for _ in range(4):
            x += rnd.randint(-10, 10)
            y += rnd.randint(6, 16)
            pts.append((x, y))
        for ox in (-W, 0, W):
            d.line([(px + ox, py) for px, py in pts], fill=(8, 6, 16, 200), width=2)
    # lapisan lumut atas
    d.rectangle([0, 0, W, 5], fill=(40, 92, 88, 255))
    d.rectangle([0, 0, W, 1], fill=(120, 210, 190, 255))
    for x in range(0, W, 4):
        h = rnd.randint(4, 18)
        d.rectangle([x, 0, x + 2, h], fill=(36, 84, 80, 255))
        if rnd.random() < 0.35:
            d.rectangle([x, h - 1, x + 2, h], fill=(100, 190, 170, 255))
    d.line([(0, 0), (W, 0)], fill=(150, 230, 210, 255), width=1)
    base = add_noise(base, 7)
    base.save(os.path.join(OUT, "floor.png"))


def spikes_tile():
    s = S(32, 32)
    s.rect(0, 28, 32, 32, (36, 16, 26, 255))
    for x0 in (1, 17):
        s.poly([(x0, 29), (x0 + 7.5, 2), (x0 + 15, 29)], (118, 28, 44, 255))
        s.poly([(x0, 29), (x0 + 7.5, 2), (x0 + 7.5, 29)], (206, 68, 82, 255))
        s.line([(x0 + 7.5, 4), (x0 + 7.5, 26)], (255, 170, 170, 130), 0.7)
    s.finish("spikes", rim=(240, 120, 130, 110))
    # pastikan ujung kiri/kanan tidak kena rim yang terpotong
    im = Image.open(os.path.join(OUT, "spikes.png")).convert("RGBA")
    im.save(os.path.join(OUT, "spikes.png"))


def door():
    s = S(64, 192)
    s.glow(32, 110, 44, (100, 170, 255), 0.45)
    s.rect(2, 8, 62, 192, (50, 50, 72, 255), r=26)
    s.rect(6, 12, 58, 192, (34, 34, 52, 255), r=22)
    steps = 14
    for i in range(steps):
        t = i / (steps - 1)
        c = lerp((40, 80, 160, 255), (190, 230, 255, 255), t)
        m = 10 + t * 14
        s.rect(m, 16 + t * 22, 64 - m, 192, c, r=max(2, 20 - t * 14))
    for i in range(5):
        yy = 60 + i * 24
        s.line([(18, yy), (32, yy - 7), (46, yy)], (220, 245, 255, 90), 1.2)
    s.poly([(26, 6), (38, 6), (32, 18)], (150, 150, 180, 255))
    for yy in (40, 86, 132):
        s.rect(2, yy, 8, yy + 8, (84, 86, 116, 255))
        s.rect(56, yy + 12, 62, yy + 20, (84, 86, 116, 255))
    s.finish("door", rim=(150, 190, 240, 130))


def bench():
    s = S(100, 70)
    s.glow(82, 22, 30, (255, 190, 90), 0.55)
    s.rect(10, 42, 70, 54, (96, 98, 126, 255), r=3)
    s.rect(10, 42, 70, 46, (140, 144, 176, 255), r=2)
    s.rect(15, 54, 24, 68, (66, 68, 92, 255))
    s.rect(56, 54, 65, 68, (66, 68, 92, 255))
    s.ell(12, 40, 30, 46, (60, 130, 110, 255))
    s.rect(80, 14, 84, 68, (36, 32, 40, 255))
    s.rect(70, 12, 90, 14, (36, 32, 40, 255))
    s.rect(78, 16, 86, 32, (50, 40, 30, 255), r=2)
    s.ell(78, 18, 86, 30, (255, 200, 100, 255))
    s.ell(80, 20, 84, 28, (255, 245, 200, 255))
    s.finish("bench", rim=(150, 150, 190, 110))


def mask_icons():
    for name, fill, eye in (("mask_full", (235, 242, 255, 255), (10, 10, 20, 255)),
                            ("mask_empty", (50, 54, 72, 210), (20, 20, 30, 255))):
        s = S(32, 32)
        s.poly([(8, 8), (4, 1), (11, 5)], fill)
        s.poly([(24, 8), (28, 1), (21, 5)], fill)
        s.poly([(16, 3), (27, 8), (27, 19), (16, 30), (5, 19), (5, 8)], fill)
        s.poly([(8, 12), (14, 15), (13, 20), (8, 17)], eye)
        s.poly([(24, 12), (18, 15), (19, 20), (24, 17)], eye)
        s.line([(16, 20), (16, 27)], eye, 1.0)
        s.finish(name, rim=(160, 180, 220, 150) if name == "mask_full" else (90, 96, 124, 180))


# =================================================================
# LATAR BELAKANG
# =================================================================
def sky():
    im = grad_v(16, 512, [(0, (4, 4, 14, 255)), (0.5, (14, 12, 38, 255)),
                          (0.8, (30, 22, 58, 255)), (1, (46, 30, 72, 255))])
    im.save(os.path.join(OUT, "sky.png"))


def moon():
    s = S(128, 128)
    s.glow(64, 64, 64, (170, 190, 255), 0.55, power=2.4)
    s.ell(32, 32, 96, 96, (222, 230, 250, 255))
    s.ell(36, 34, 94, 92, (238, 244, 255, 255))
    for cx, cy, r in ((52, 52, 7), (76, 60, 5), (60, 78, 6), (80, 80, 4)):
        s.ell(cx - r, cy - r, cx + r, cy + r, (190, 200, 228, 255))
    s.finish("moon")


def ridge(W, base, amps, seed):
    rnd = random.Random(seed)
    comps = [(k, a, rnd.uniform(0, 6.28)) for k, a in amps]
    return [base + sum(a * math.sin(2 * math.pi * k * x / W + ph) for k, a, ph in comps)
            for x in range(W + 1)]


def bg_far():
    s = S(1024, 512, k=2, out=1)
    far = ridge(1024, 300, [(2, 38), (3, 22), (7, 12), (13, 6)], 1)
    s.poly([(0, 512)] + [(x, y) for x, y in enumerate(far)] + [(1024, 512)], (34, 32, 72, 255))
    near = ridge(1024, 340, [(2, 26), (5, 16), (9, 9), (17, 5)], 2)

    def tower(x, w, h):
        base = near[int(x)] + 10
        col = (22, 20, 48, 255)
        s.rect(x - w / 2, base - h, x + w / 2, base, col)
        for i in range(4):
            s.rect(x - w / 2 + i * w / 4, base - h - 8, x - w / 2 + i * w / 4 + w / 8, base - h, col)
        s.poly([(x - w / 2 - 4, base - h * 0.55), (x, base - h - 52), (x + w / 2 + 4, base - h * 0.55)], col)
        s.rect(x - 3, base - h * 0.7, x + 3, base - h * 0.7 + 12, (255, 190, 90, 255))

    for x, w, h in ((150, 46, 120), (420, 38, 90), (560, 56, 150), (790, 40, 100), (930, 34, 80)):
        tower(x, w, h)
    s.poly([(0, 512)] + [(x, y) for x, y in enumerate(near)] + [(1024, 512)], (22, 20, 48, 255))
    im = s.im.resize((1024, 512), Image.LANCZOS)
    # kabut tipis di bawah
    a = np.array(im.getchannel("A")).astype(np.float32) / 255.0
    ys = np.linspace(0, 1, 512)[:, None]
    fog_a = np.clip((ys - 0.55) / 0.45, 0, 1) * 0.55 * a
    fog = np.zeros((512, 1024, 4), np.uint8)
    fog[..., 0], fog[..., 1], fog[..., 2] = 92, 80, 140
    fog[..., 3] = (fog_a * 255).astype(np.uint8)
    im = Image.alpha_composite(im, Image.fromarray(fog, "RGBA"))
    im.save(os.path.join(OUT, "bg_far.png"))


def bg_near():
    s = S(1024, 512, k=2, out=1)
    col = (12, 11, 26, 255)
    rnd = random.Random(5)

    def wrap(fn, x, *a):
        for ox in (-1024, 0, 1024):
            fn(x + ox, *a)

    def branch(x, y, ang, ln, depth, w):
        if depth == 0 or ln < 6:
            return
        x2, y2 = x + math.cos(ang) * ln, y - math.sin(ang) * ln
        s.line([(x, y), (x2, y2)], col, w)
        for da in (-0.5, 0.45):
            branch(x2, y2, ang + da + rnd.uniform(-0.2, 0.2), ln * rnd.uniform(0.62, 0.78), depth - 1, w * 0.68)

    def tree(x, base, h):
        branch(x, base, math.pi / 2 + rnd.uniform(-0.12, 0.12), h * 0.38, 6, 9)

    def pillar(x, base, h, w):
        top = base - h
        s.poly([(x - w / 2, base), (x - w / 2, top + 10), (x - w / 4, top), (x + 2, top + 14),
                (x + w / 2, top - 6), (x + w / 2, base)], col)
        s.rect(x - w / 2 - 6, base - 12, x + w / 2 + 6, base, col)

    def arch(x, base, w, h):
        s.rect(x - w / 2, base - h, x - w / 2 + 16, base, col)
        s.rect(x + w / 2 - 16, base - h + 30, x + w / 2, base, col)
        s.ell(x - w / 2, base - h - w / 2 + 10, x + w / 2, base - h + w / 2 + 10, col)
        s.ell(x - w / 2 + 16, base - h - w / 2 + 26, x + w / 2 - 16, base - h + w / 2 + 6, (0, 0, 0, 0))

    ground = ridge(1024, 450, [(3, 14), (7, 9), (16, 5)], 9)
    for x, h in ((90, 300), (370, 250), (700, 330), (940, 220)):
        wrap(tree, x, 470, h)
    for x, h, w in ((250, 190, 40), (560, 150, 46), (840, 210, 38)):
        wrap(pillar, x, 470, h, w)
    wrap(arch, 480, 470, 150, 190)
    s.poly([(0, 512)] + [(x, y) for x, y in enumerate(ground)] + [(1024, 512)], col)
    im = s.im.resize((1024, 512), Image.LANCZOS)
    im.save(os.path.join(OUT, "bg_near.png"))


# =================================================================
# ICON & PRESPLASH
# =================================================================
def icon():
    s = S(256, 256, k=4, out=2)
    bgc = grad_v(256 * 4, 256 * 4, [(0, (8, 8, 24, 255)), (1, (36, 24, 60, 255))])
    s.im.alpha_composite(bgc)
    s.d = ImageDraw.Draw(s.im, "RGBA")
    s.glow(128, 118, 118, (120, 150, 255), 0.45, power=2.2)
    s.poly([(128, 24), (62, 110), (46, 256), (210, 256), (194, 110)], (14, 14, 26, 255))
    s.ell(64, 56, 192, 190, (14, 14, 26, 255))
    s.line([(128, 26), (188, 108), (196, 250)], (96, 112, 160, 200), 3)
    s.ell(82, 98, 176, 190, (3, 3, 8, 255))
    s.glow(110, 142, 30, (110, 210, 255), 0.9)
    s.glow(150, 142, 30, (110, 210, 255), 0.9)
    s.ell(98, 132, 122, 148, (190, 240, 255, 255))
    s.ell(138, 132, 162, 148, (190, 240, 255, 255))
    s.finish("icon.png")
    Image.open(os.path.join(OUT, "icon.png")).save(os.path.join(OUT, "presplash.png"))


def build_preview():
    names = ["player_idle", "player_run1", "player_run2", "player_jump", "player_crouch", "player_sit",
             "arm_down", "arm_gun", "sword_back", "holster_full", "holster_empty", "sword_held", "crawler_1", "crawler_2",
             "flyer_1", "flyer_2", "spitter", "boss_idle", "boss_vuln", "sword_stuck", "slash", "pistol",
             "player_bullet", "enemy_bullet", "mask_full", "mask_empty", "door", "bench", "spikes", "moon"]
    W = 1500
    sheet = grad_v(W, 760, [(0, (8, 8, 22, 255)), (1, (34, 24, 58, 255))])
    x = y = 10
    rowh = 0
    for n in names:
        im = Image.open(os.path.join(OUT, n + ".png")).convert("RGBA")
        sc = 1.0
        if im.height > 300:
            sc = 300 / im.height
        im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
        if x + im.width > W - 10:
            x, y, rowh = 10, y + rowh + 10, 0
        sheet.alpha_composite(im, (x, y))
        x += im.width + 12
        rowh = max(rowh, im.height)
    sheet.save(os.path.join(os.path.dirname(OUT), "_preview_sprites.png"))

    env = grad_v(1024, 900, [(0, (6, 6, 18, 255)), (1, (46, 30, 72, 255))])
    for i, n in enumerate(("bg_far", "bg_near")):
        env.alpha_composite(Image.open(os.path.join(OUT, n + ".png")).convert("RGBA").resize((1024, 400)), (0, 20 + i * 220))
    pt = Image.open(os.path.join(OUT, "platform.png")).convert("RGBA")
    fl = Image.open(os.path.join(OUT, "floor.png")).convert("RGBA")
    for i in range(0, 1024, 128):
        env.alpha_composite(pt, (i, 700))
        env.alpha_composite(fl.crop((0, 0, 128, 160)), (i, 760))
    env.save(os.path.join(os.path.dirname(OUT), "_preview_env.png"))


if __name__ == "__main__":
    gen_player()
    arm_down()
    arm_gun()
    sword_back()
    holster("holster_full", True)
    holster("holster_empty", False)
    sword_held()
    crawler("crawler_1", 1)
    crawler("crawler_2", -1)
    flyer("flyer_1", True)
    flyer("flyer_2", False)
    spitter()
    bullets()
    pistol()
    slash()
    boss("boss_idle", False, True)
    boss("boss_vuln", True, False)
    sword_stuck()
    throne()
    platform_tile()
    floor_tile()
    spikes_tile()
    door()
    bench()
    mask_icons()
    sky()
    moon()
    bg_far()
    bg_near()
    icon()
    build_preview()
    print("Selesai ->", OUT)
