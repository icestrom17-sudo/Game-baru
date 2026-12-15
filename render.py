import math
import os
import random

from kivy.core.image import Image as CoreImage
from kivy.graphics import Color, Ellipse, Rectangle

ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
_NORM = (0, 1, 1, 1, 1, 0, 0, 0)     # koordinat tekstur Kivy (baris 0 = atas gambar)
_FLIP = (1, 1, 0, 1, 0, 0, 1, 0)
P = 4                                  # 1 piksel gambar = 4 satuan layar
CS = 6                                 # skala sprite di cutscene
CS_FLOOR = 150                         # garis lantai cutscene (dari bawah layar)


class LazyTex(dict):
    """Kamus tekstur yang memuat PNG hanya saat pertama kali dipakai.
    Game mulai lebih cepat dan memori lebih hemat (hanya tema/sprite yang sedang tampil)."""

    def __init__(self):
        super().__init__()
        self._files = set()
        self._bad = set()
        if os.path.isdir(ASSET_DIR):
            for fn in os.listdir(ASSET_DIR):
                if fn.endswith(".png") and fn[:-4] not in ("icon", "presplash"):
                    self._files.add(fn[:-4])

    def _load(self, name):
        try:
            t = CoreImage(os.path.join(ASSET_DIR, name + ".png")).texture
            t.mag_filter = "nearest"
            t.min_filter = "nearest"
            if name.startswith(("floor_", "plat_", "far_", "near_", "railing")):
                t.wrap = "repeat"
            dict.__setitem__(self, name, t)
            return t
        except Exception as e:
            print("Gagal memuat", name, e)
            self._bad.add(name)
            return None

    def get(self, name, default=None):
        t = dict.get(self, name)
        if t is not None:
            return t
        if name in self._files and name not in self._bad:
            return self._load(name)
        return default

    def __getitem__(self, name):
        t = self.get(name)
        if t is None:
            raise KeyError(name)
        return t

    def __contains__(self, name):
        return name in self._files and name not in self._bad

    def __bool__(self):
        return bool(self._files)


def load_textures():
    return LazyTex()


class Renderer:

    def _init_render(self):
        self.tex = load_textures()

    # ------------------------------------------------------------
    # dasar
    # ------------------------------------------------------------
    def _has(self, name):
        return name in self.tex

    def _blit(self, name, x, y, w, h, flip=False, color=(1, 1, 1, 1)):
        t = self.tex.get(name)
        if t is None:
            return
        Color(*color)
        Rectangle(texture=t, pos=(x, y), size=(w, h), tex_coords=_FLIP if flip else _NORM)

    def _blit_px(self, name, x, y, scale=P, flip=False, color=(1, 1, 1, 1)):
        """Gambar sprite di ukuran aslinya x skala. (x, y) = pojok kiri-bawah."""
        t = self.tex.get(name)
        if t is None:
            return
        self._blit(name, x, y, t.width * scale, t.height * scale, flip, color)

    def _tile(self, name, x, y, w, h, u0, u1, v0=0.0, v1=1.0):
        t = self.tex.get(name)
        if t is None:
            return
        b, tp = 1.0 - v0, 1.0 - v1
        Color(1, 1, 1, 1)
        Rectangle(texture=t, pos=(x, y), size=(w, h), tex_coords=(u0, b, u1, b, u1, tp, u0, tp))

    def _rect(self, x, y, w, h, color):
        Color(*color)
        Rectangle(pos=(x, y), size=(w, h))

    # ------------------------------------------------------------
    # latar
    # ------------------------------------------------------------
    def _draw_theme(self, theme, cam, floor_h, scale=5, far_par=0.12, near_par=0.32, floor_scale=4):
        W, H = self.width, self.height
        self._blit("sky_" + theme, 0, 0, W, H)
        if not self.tex:
            # Mode tanpa tekstur: bentuk geometri sementara, bukan aset gambar.
            palettes = {
                "dungeon": (0.055, 0.045, 0.085, 1), "forest": (0.035, 0.10, 0.075, 1),
                "village": (0.12, 0.075, 0.065, 1), "bridge": (0.075, 0.07, 0.10, 1),
                "gate": (0.10, 0.055, 0.065, 1), "throne": (0.075, 0.025, 0.045, 1),
                "hall": (0.09, 0.075, 0.11, 1), "burn": (0.16, 0.055, 0.025, 1),
                "catacomb": (0.045, 0.04, 0.06, 1), "watchtower": (0.055, 0.075, 0.11, 1),
            }
            self._rect(0, 0, W, H, palettes.get(theme, (0.06, 0.06, 0.09, 1)))
            self._rect(0, 0, W, floor_h, (0.16, 0.14, 0.17, 1))
            self._rect(0, floor_h, W, 3, (0.38, 0.30, 0.27, 1))
            for i in range(8):
                xx = (i * 173 - int(cam * 0.12)) % (W + 180) - 90
                self._rect(xx, floor_h + 25 + (i % 3) * 18, 42, 90 + (i % 2) * 45, (0.10, 0.09, 0.13, 0.8))
            return
        if theme in ("village", "gate"):
            self._blit_px("moon", W - 220, H - 200, 6, color=(1, 1, 1, 0.9))
        tile_w = 256 * scale
        bg_h = 128 * scale
        y0 = floor_h - 10 * scale + 4
        for nm, par in (("far_", far_par), ("near_", near_par)):
            u0 = cam * par / tile_w
            self._tile(nm + theme, 0, y0, W, bg_h, u0, u0 + W / tile_w)
        fw = 16 * floor_scale
        fh = 32 * floor_scale
        u0 = cam / fw
        self._tile("floor_" + theme, 0, 0, W, floor_h, u0, u0 + W / fw, 1 - floor_h / fh, 1)

    # ------------------------------------------------------------
    # util sprite pemain / musuh
    # ------------------------------------------------------------
    def _human(self, skin, pose, x, ground_y, flip=False, color=(1, 1, 1, 1), scale=P):
        name = "%s_%s" % (skin, pose)
        if name not in self.tex:
            name = "%s_idle" % skin
        t = self.tex.get(name)
        if t is None:
            # Siluet sementara agar game tetap bisa dimainkan tanpa file tekstur.
            colors = {"dark": (0.12, 0.08, 0.18, 1), "aldric": (0.35, 0.35, 0.42, 1),
                      "kaelk": (0.48, 0.12, 0.15, 1), "general": (0.42, 0.35, 0.22, 1),
                      "guard": (0.30, 0.34, 0.42, 1), "soldier_a": (0.28, 0.32, 0.40, 1),
                      "soldier_b": (0.36, 0.27, 0.22, 1), "archer": (0.18, 0.32, 0.22, 1),
                      "morwen": (0.30, 0.16, 0.42, 1), "beggar": (0.38, 0.32, 0.25, 1)}
            c = colors.get(skin, (0.28, 0.27, 0.32, 1))
            if color != (1, 1, 1, 1):
                c = tuple(min(1, c[i] * color[i]) for i in range(3)) + (color[3],)
            self._rect(x - 24 * scale / P, ground_y + 4, 48 * scale / P, 76 * scale / P, c)
            self._rect(x - 18 * scale / P, ground_y + 80 * scale / P, 36 * scale / P, 30 * scale / P, (0.62, 0.48, 0.38, c[3]))
            self._rect(x - 22 * scale / P, ground_y + 4, 18 * scale / P, 10 * scale / P, (0.12, 0.10, 0.12, c[3]))
            self._rect(x + 4 * scale / P, ground_y + 4, 18 * scale / P, 10 * scale / P, (0.12, 0.10, 0.12, c[3]))
            return
        w, h = t.width * scale, t.height * scale
        self._blit(name, x - w / 2, ground_y - 2 * scale, w, h, flip, color)

    def _player_pose(self):
        sk = self.skin
        if self.chained:
            return "aldric", "chained"
        if self.rest_state in ("seated",) or (self.rest_state == "sitting_down" and self.rest_t > 0.2) \
                or (self.rest_state == "standing_up" and self.rest_t < 0.15):
            return sk, "sit"
        if self.hurt_t > 0:
            return sk, "hurt"
        if self.cast_t > 0 and sk == "dark":
            return sk, "cast"
        if self.atk_t > 0 and sk == "dark":
            total = getattr(self, "_atk_total", self.SWORD_TIME) or self.SWORD_TIME
            p = 1 - self.atk_t / max(0.05, total)
            wkey = getattr(self, "atk_weapon", getattr(self, "current_weapon", "shadow_blade"))
            if wkey == "spear":
                return sk, ("atk1" if p < 0.4 else "atk2")   # pose lebih "tusuk"
            if wkey == "greatsword":
                return sk, ("atk1" if p < 0.25 else "atk2" if p < 0.55 else "atk3")
            return sk, ("atk1" if p < 0.3 else "atk2" if p < 0.6 else "atk3")
        if getattr(self, "cast_t", 0) > 0 and sk == "dark" and getattr(self, "current_weapon", "") in ("bow", "crossbow"):
            return sk, "cast"   # pose tembak untuk ranged
        moving = abs(self.pvx) > 10 and self.kb == 0
        if not self.grounded:
            return sk, "jump"
        if moving:
            return sk, "walk1" if int(self.walk_t) % 2 == 0 else "walk2"
        if self.hold_t > 0 and sk == "dark":
            return sk, "hold"
        return sk, "idle"

    # ------------------------------------------------------------
    # DRAW UTAMA
    # ------------------------------------------------------------
    def draw_game(self):
        self.canvas.before.clear()
        with self.canvas.before:
            if self.mode == "play" and self.room:
                self._draw_play()
            elif self.mode == "cutscene" and self.cs:
                self._draw_cutscene()
            elif self.mode == "title":
                self._draw_title()
            elif self.mode == "credits":
                self._rect(0, 0, self.width, self.height, (0, 0, 0, 1))
                self._blit_px("dark_idle", self.width / 2 - 96, 40, 6)

    # ------------------------------------------------------------
    def _draw_title(self):
        W, H = self.width, self.height
        self._draw_theme("forest", self.t * 20, 120)
        self._blit_px("moon", W * 0.12, H - 230, 8, color=(1, 1, 1, 0.9))
        self._blit_px("dark_idle", W * 0.70, 120 - 12, 9)
        self._rect(0, 0, W, H, (0, 0, 0, 0.35))

    # ------------------------------------------------------------
    def _draw_play(self):
        room = self.room
        W, H = self.width, self.height
        cam = self.cam_x
        if self.shake_t > 0:
            cam += random.uniform(-7, 7)
        self._cam = cam
        sx = lambda x: x - cam

        self._draw_theme(room["theme"], cam, self.FLOOR)
        FL = self.FLOOR

        # tempat sembunyi
        for (x, w) in room["hides"]:
            X = sx(x)
            if -w < X < W:
                self._rect(X, FL, w, 190, (0.0, 0.0, 0.05, 0.62))
                self._rect(X, FL + 190, w, 4, (0.0, 0.0, 0.05, 0.3))

        # props
        if room["theme"] == "bridge":
            u0 = cam / 64.0
            self._tile("railing", 0, FL, W, 48, u0, u0 + W / 64.0)
        for (name, x, y) in room["props"]:
            X = sx(x)
            if -300 < X < W + 300:
                self._draw_prop(name, X, FL + y)

        # tuas
        for i in room["interacts"]:
            if i["kind"] == "lever":
                self._blit_px("lever_on" if i["done"] else "lever_off", sx(i["x"]) - 32, FL - 4)

        # platform
        theme = room["theme"]
        for (x, top, w) in room["platforms"]:
            X = sx(x)
            if -w < X < W:
                self._tile("plat_" + theme, X, top - 32, w, 32, 0, w / 64.0)

        # dinding
        for w in room["walls"]:
            if w["open"]:
                continue
            X = sx(w["x"])
            if -200 < X < W + 200:
                sp = w.get("sprite", "gate")
                if sp == "castle_gate":
                    self._blit(sp, X - 70, FL - 4, 200, w["h"])
                else:
                    self._blit(sp, X - 8, FL - 4, w["w"] + 16, w["h"])

        # Bahaya lantai khusus setiap stage
        for hz in room.get("hazards", []):
            X = sx(hz["x"])
            if -hz["w"] < X < W:
                self._draw_hazard(hz, X, FL)

        # NPC
        for n in self.npcs:
            pose = "cower" if n["cower"] > 0 else "idle"
            self._human(n["skin"], pose, sx(n["x"]), FL, self.px < n["x"])
        b = self.beggar
        if b and b["state"] != "gone":
            pose = {"kneel": "kneel", "dead": "lie", "run": "run"}[b["state"]]
            self._human("beggar", pose, sx(b["x"]), FL, flip=(b["state"] == "kneel" and self.px < b["x"]))

        # musuh
        for e in self.enemies:
            self._draw_enemy(e, sx)

        # proyektil
        for p in self.projs:
            self._draw_proj(p, sx)

        self._draw_player(sx)
        self._draw_fx(sx)
        self._draw_hud()

        # cahaya api
        for cf in room["campfires"]:
            fl = 0.10 + 0.04 * math.sin(self.t * 9)
            Color(1, 0.55, 0.15, fl)
            Ellipse(pos=(sx(cf) - 140, FL - 40), size=(280, 200))

        if self.flash_t > 0 and self.flash_col:
            self._rect(0, 0, W, H, tuple(self.flash_col) + (min(0.55, self.flash_t * 3),))
        self._draw_dialog_box()

    def _skin_or(self, e, default):
        """Skin musuh dunia (mis. sold_skull); jika sprite-nya tak ada, pakai bawaan."""
        sk = e.get("skin") or default
        return sk if ("%s_idle" % sk) in self.tex else default

    def _boss_skin(self, e):
        """Sprite boss sesuai dunianya (boss_<gaya>); jika tak ada, pakai Jenderal biasa."""
        sty = e.get("boss_style") or e.get("style") or ""
        if sty and ("boss_%s_idle" % sty) in self.tex:
            return "boss_" + sty
        return "general"

    # tipe bahaya -> (nama tekstur, animasi 2 frame?, geser-y dari lantai)
    HAZARD_TEX = {
        "spikes": ("hz_spikes", False, -4), "bone_trap": ("hz_bone_trap", False, -4),
        "lava": ("hz_lava", True, -28), "lava_burst": ("hz_lava_burst", True, -16),
        "crystal": ("hz_crystal", False, -4), "poison": ("hz_poison", True, -28),
        "wind": ("hz_wind", True, 0), "shock": ("hz_shock", True, -12),
        "quake": ("hz_quake", False, -8), "water": ("hz_water", True, -28),
        "light": ("hz_light", True, -4),
    }

    def _draw_hazard(self, hz, X, FL):
        spec = self.HAZARD_TEX.get(hz.get("type", "spikes"))
        name = None
        if spec:
            name = spec[0] + ("_%d" % (int(self.t * 5) % 2 + 1) if spec[1] else "")
        t = self.tex.get(name) if name else None
        if t is None:
            # cadangan bila tekstur tidak ada
            self._rect(X, FL - 5, hz["w"], 12, (0.95, 0.18, 0.08, 0.88))
            self._rect(X + 8, FL + 8, max(0, hz["w"] - 16), 3, (1.0, 0.58, 0.18, 0.7))
            return
        tw, th = t.width * P, t.height * P
        x = 0.0
        while x < hz["w"] - 1:
            seg = min(tw, hz["w"] - x)
            Color(1, 1, 1, 1)
            Rectangle(texture=t, pos=(X + x, FL + spec[2]), size=(seg, th),
                      tex_coords=(0, 1, seg / tw, 1, seg / tw, 0, 0, 0))
            x += tw

    def _draw_prop(self, name, x, y):
        if name.startswith("campfire"):
            name = "campfire_%d" % (int(self.t * 8) % 3 + 1)
            self._blit_px(name, x - 64, y)
            return
        if name == "torch":
            name = "torch_%d" % (int(self.t * 6) % 2 + 1)
            Color(1, 0.7, 0.3, 0.10)
            Ellipse(pos=(x - 70, y - 20), size=(140, 140))
            self._blit_px(name, x - 16, y)
            return
        if name.startswith("candle"):
            name = "candle_%d" % (int(self.t * 7) % 2 + 1)
            Color(1, 0.8, 0.4, 0.12)
            Ellipse(pos=(x - 45, y - 10), size=(90, 90))
        elif name.startswith("lamp_post"):
            name = "lamp_post_%d" % (int(self.t * 5) % 2 + 1)
            Color(1, 0.82, 0.45, 0.10)
            Ellipse(pos=(x - 90, y + 40), size=(180, 150))
        if name == "chain_wall" and self.flags.get("chain_broken"):
            name = "chain_broken"
        t = self.tex.get(name)
        if t is None:
            # Placeholder objek sederhana; tekstur dapat ditambahkan pengguna nanti.
            self._rect(x - 18, y, 36, 42, (0.30, 0.25, 0.20, 1))
            self._rect(x - 12, y + 42, 24, 8, (0.48, 0.36, 0.22, 1))
            return
        sc = P
        if name in ("house1", "house2"):
            sc = 6
        self._blit_px(name, x - t.width * sc / 2, y, sc)

    # ------------------------------------------------------------
    def _draw_player(self, sx):
        skin, pose = self._player_pose()
        x = sx(self.px)
        col = (1, 1, 1, 1)
        if getattr(self, "shadow_mode", False):
            # tint ungu gelap + sedikit flicker
            pulse = 0.85 + 0.15 * math.sin(self.t * 8)
            col = (0.55 * pulse, 0.25 * pulse, 0.95, 1)
        elif self.invuln > 0 and int(self.t * 14) % 2 == 0:
            col = (1, 0.6, 0.6, 0.45)
        elif self.hurt_t > 0:
            col = (1, 0.5, 0.5, 1)
        elif self._player_hidden():
            col = (0.55, 0.55, 0.7, 0.75)
        lower = 8 if pose == "sit" else 0
        self._human(skin, pose, x, self.py - lower, self.facing < 0, col)
        # aura kecil saat mode bayangan
        if getattr(self, "shadow_mode", False):
            r = 38 + 8 * math.sin(self.t * 6)
            self._rect(x - r, self.py + 20, r * 2, 6, (0.5, 0.15, 0.9, 0.25))

        # tebasan / efek senjata berbeda
        if self.atk_t > 0:
            total = getattr(self, "_atk_total", self.SWORD_TIME) or self.SWORD_TIME
            p = 1 - self.atk_t / max(0.05, total)
            wkey = getattr(self, "atk_weapon", getattr(self, "current_weapon", "shadow_blade"))
            nm = "slash_1" if p < 0.34 else "slash_2" if p < 0.67 else "slash_3"
            a = max(0.0, 1.0 - abs(p - 0.5) * 1.4)
            # warna & offset berbeda per senjata
            if wkey == "void_reaper":
                col = (0.95, 0.25, 1.0, a)           # ungu terang ultimate
                ox = 18
            elif wkey == "greatsword":
                col = (1.0, 0.75, 0.35, a)          # emas berat
                ox = 8
            elif wkey == "spear":
                col = (0.55, 0.95, 1.0, a)           # biru tusukan
                ox = 28
            else:
                col = (0.85, 0.55, 1.0, a)           # ungu shadow blade
                ox = 0
            if self.facing > 0:
                self._blit_px(nm, x - 14 + ox, self.py - 9, P, False, col)
            else:
                self._blit_px(nm, x - 114 - ox, self.py - 9, P, True, col)
            # spektral tambahan untuk greatsword (swing lebar)
            if wkey == "greatsword" and 0.3 < p < 0.75:
                self._rect(x + (40 if self.facing > 0 else -110), self.py + 30, 90, 8, (1, 0.8, 0.3, a * 0.45))
            # garis tusukan untuk spear
            if wkey == "spear" and 0.15 < p < 0.7:
                lx = x + (20 if self.facing > 0 else -20)
                self._rect(lx, self.py + 55, 110 * self.facing, 4, (0.6, 1, 1, a * 0.6))
            # void reaper: dual slash lebar
            if wkey == "void_reaper" and 0.2 < p < 0.8:
                self._rect(x + (30 if self.facing > 0 else -130), self.py + 25, 120, 10, (0.8, 0.2, 1.0, a * 0.5))
                self._rect(x + (20 if self.facing > 0 else -100), self.py + 55, 100, 6, (0.6, 0.1, 0.9, a * 0.4))

    # ------------------------------------------------------------
    def _draw_enemy(self, e, sx):
        x = sx(e["x"])
        if x < -250 or x > self.width + 250:
            return
        k, y = e["kind"], e["y"]
        flip = e["face"] < 0
        tint = (1, 0.45, 0.45, 1) if e["flash"] > 0 else ((0.8, 0.65, 1, 1) if e["fear"] > 0 else (1, 1, 1, 1))
        if not e["alive"]:
            if k == "soldier":
                self._human(self._skin_or(e, "soldier_a"), "lie", x, y, flip, (0.75, 0.75, 0.8, 1))
            elif k == "general":
                a = max(0.0, 1 - e["death_t"] / 1.6)
                if a > 0:
                    self._human(self._boss_skin(e), "hurt", x, y, flip, (1, 1, 1, a), scale=P)
            else:
                a = max(0.0, 1 - e["death_t"] / 0.4)
                if a > 0 and k in ("shade",):
                    fr = "shade_%s_1" % self.room["theme"]
                    self._blit_px(fr if fr in self.tex else "shade_1", x - 32, y - 12, P, flip, (1, 1, 1, a))
            return
        st = e["state"]
        walk = "walk1" if int(e["walk"]) % 2 == 0 else "walk2"
        if k == "soldier":
            pose = "windup" if st == "windup" else "slash" if st == "swing" else walk if st in ("patrol", "chase") else "idle"
            self._human(self._skin_or(e, "soldier_a"), pose, x, y, flip, tint)
        elif k == "archer":
            self._human(self._skin_or(e, "archer"), "aim" if st == "aim" else "idle", x, y, flip, tint)
        elif k == "guard":
            pose = "alert" if st == "alert" else walk
            self._human("guard", pose, x, y, flip, tint)
            if st == "alert":
                self._rect(x - 4, y + 150, 8, 22, (1, 0.2, 0.2, 1))
                self._rect(x - 4, y + 124, 8, 8, (1, 0.2, 0.2, 1))
        elif k == "shade":
            n = 1 if int(self.t * 4) % 2 == 0 else 2
            fr = "shade_%s_%d" % (self.room["theme"], n)
            if fr not in self.tex:
                fr = "shade_%d" % n
            self._blit_px(fr, x - 32, y - 12, P, flip, tint)
        elif k == "general":
            skin = self._boss_skin(e)
            if st in ("wind_slam", "wind_charge", "jump_atk"):
                pose = "windup"
            elif st in ("slam", "charge", "spin"):
                pose = "slash"
            elif st == "shoot":
                pose = "cast" if skin != "general" else "windup"
            else:
                pose = walk if st == "idle" and e["walk"] > 0 else "idle"
            self._human(skin, pose, x, y, flip, tint)
            if st in ("wind_slam", "wind_charge"):
                self._rect(x - 40, y + 150, 80, 6, (1, 0.2, 0.2, 0.9))
        elif k == "kael":
            if st == "down":
                pose = "kneel"
            elif e["y"] > self.FLOOR + 2 or st == "jump":
                pose = "jump"
            elif st in ("wind_dash", "combo_wind"):
                pose = "windup"
            elif st in ("dash", "combo_hit"):
                pose = "slash"
            elif st in ("wind_wave", "wave2"):
                pose = "cast"
            elif st == "idle":
                pose = walk
            else:
                pose = "idle"
            if e["phase"] == 2 and tint == (1, 1, 1, 1):
                tint = (1, 0.8, 0.8, 1)
            self._human("kaelk", pose, x, y, flip, tint)
            if st in ("wind_dash", "wind_wave", "combo_wind"):
                self._rect(x - 30, y + 140, 60, 6, (1, 0.9, 0.3, 0.9))

    def _draw_proj(self, p, sx):
        x = sx(p["x"])
        k = p["kind"]
        flip = p["vx"] < 0
        fr = int(self.t * 10) % 2 + 1
        if k == "dark_wave":
            self._blit_px("dark_wave_%d" % fr, x - 32, p["y"] - 32, P, flip)
        elif k == "light_wave":
            self._blit_px("light_wave_%d" % fr, x - 40, p["y"] - 56, P, flip)
        elif k == "arrow":
            self._blit_px("arrow", x - 32, p["y"] - 8, P, flip)
        elif k == "shock":
            self._blit_px("shock", x - 32, p["y"] - 20, P, flip)

    def _draw_fx(self, sx):
        for f in self.fx:
            k = f["t"] / f["dur"]
            x = sx(f["x"])
            if f["k"] == "burst":
                col = f.get("col", (1, 1, 1))
                n = 14 if f.get("big") else 8
                for i in range(n):
                    a = i * 6.2832 / n + 0.4
                    d = (14 + 52 * k) * (1.3 if f.get("big") else 1.0)
                    s = 8 if k < 0.5 else 4
                    self._rect(x + math.cos(a) * d - s / 2, f["y"] + math.sin(a) * d - s / 2, s, s, tuple(col) + (1 - k,))
            elif f["k"] == "tele":
                for i in range(7):
                    ox = (i - 3) * 8
                    h = 150 * (1 - k)
                    self._rect(x + ox - 4, f["y"] - 60 + (k * 40 * (i % 3)), 8, h, (0.7, 0.35, 1.0, (1 - k) * 0.8))
            elif f["k"] == "aura":
                r = self.AURA_RADIUS * (0.2 + 0.8 * k)
                self._blit("aura", x - r, f["y"] - r, 2 * r, 2 * r, False, (1, 1, 1, 1 - k))

    # ------------------------------------------------------------
    def _draw_hud(self):
        W, H = self.width, self.height
        for i in range(self.MAX_HP):
            self._blit_px("heart_full" if i < self.hp else "heart_empty", 22 + i * 44, H - 62, P)
        # Mana bar
        mw = 180
        mx, my = 22, H - 88
        self._rect(mx - 2, my - 2, mw + 4, 14, (0, 0, 0, 0.75))
        self._rect(mx, my, mw, 10, (0.12, 0.08, 0.2, 1))
        mfrac = max(0.0, min(1.0, getattr(self, "mana", 0) / max(1, getattr(self, "MAX_MANA", 100))))
        col = (0.75, 0.35, 1.0, 1) if mfrac >= 1.0 else (0.45, 0.25, 0.85, 1)
        if getattr(self, "shadow_mode", False):
            col = (0.9, 0.2, 1.0, 1)
            mfrac = max(0.0, getattr(self, "shadow_t", 0) / max(1, getattr(self, "SHADOW_DURATION", 60)))
        self._rect(mx, my, mw * mfrac, 10, col)
        # indikator mode bayangan
        if getattr(self, "shadow_mode", False):
            self._rect(0, 0, W, H, (0.25, 0.05, 0.4, 0.12))
        boss = self._boss()
        if boss and boss["alive"] and not self.dialog:
            bw = 520
            x = W / 2 - bw / 2
            y = H - 128
            self._rect(x - 4, y - 4, bw + 8, 20, (0, 0, 0, 0.8))
            self._rect(x, y, bw, 12, (0.25, 0.05, 0.08, 1))
            frac = max(0.0, boss["hp"]) / boss["maxhp"]
            self._rect(x, y, bw * frac, 12, (0.85, 0.15, 0.2, 1))

    def _draw_dialog_box(self):
        W, H = self.width, self.height
        if self.dialog:
            self._rect(30, 16, W - 60, 190, (0.03, 0.02, 0.07, 0.9))
            self._rect(30, 16, W - 60, 4, (0.6, 0.5, 0.8, 0.9))
            self._rect(30, 202, W - 60, 4, (0.6, 0.5, 0.8, 0.9))

    # ------------------------------------------------------------
    # CUTSCENE
    # ------------------------------------------------------------
    def _draw_cutscene(self):
        cs = self.cs
        W, H = self.width, self.height
        th = cs["theme"]
        self._draw_theme(th, 0, CS_FLOOR, scale=6, far_par=0, near_par=0, floor_scale=6)
        cam = 0
        if self.shake_t > 0:
            cam = random.uniform(-8, 8)
        for aid, a in cs["actors"].items():
            spr = a["spr"]
            t = self.tex.get(spr)
            if t is None:
                ax = W * a["x"] + cam
                self._rect(ax - 34, CS_FLOOR, 68, 115, (0.20, 0.17, 0.25, 1))
                self._rect(ax - 24, CS_FLOOR + 115, 48, 42, (0.62, 0.48, 0.38, 1))
                continue
            w, h = t.width * CS, t.height * CS
            x = W * a["x"] - w / 2 + cam
            y = CS_FLOOR - 2 * CS + a["dy"]
            if spr == "throne":
                y = CS_FLOOR - 4
            self._blit(spr, x, y, w, h, a["flip"])
        if cs["fade"] > 0:
            self._rect(0, 0, W, H, (0, 0, 0, cs["fade"]))
        if self.flash_t > 0 and self.flash_col:
            self._rect(0, 0, W, H, tuple(self.flash_col) + (min(0.7, self.flash_t * 3),))
        if self.narr and cs["fade"] < 0.95:
            self._rect(0, 0, W, H, (0, 0, 0, 0.6))
        self._draw_dialog_box()
