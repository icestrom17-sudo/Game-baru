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


def load_textures():
    tex = {}
    if not os.path.isdir(ASSET_DIR):
        return tex
    for fn in os.listdir(ASSET_DIR):
        if not fn.endswith(".png"):
            continue
        name = fn[:-4]
        if name in ("icon", "presplash"):
            continue
        try:
            t = CoreImage(os.path.join(ASSET_DIR, fn)).texture
            t.mag_filter = "nearest"
            t.min_filter = "nearest"
            if name.startswith(("floor_", "plat_", "far_", "near_", "railing")):
                t.wrap = "repeat"
            tex[name] = t
        except Exception as e:
            print("Gagal memuat", fn, e)
    return tex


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
            p = 1 - self.atk_t / self.SWORD_TIME
            return sk, ("atk1" if p < 0.3 else "atk2" if p < 0.6 else "atk3")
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
        if self.invuln > 0 and int(self.t * 14) % 2 == 0:
            col = (1, 0.6, 0.6, 0.45)
        elif self.hurt_t > 0:
            col = (1, 0.5, 0.5, 1)
        elif self._player_hidden():
            col = (0.55, 0.55, 0.7, 0.75)
        lower = 8 if pose == "sit" else 0
        self._human(skin, pose, x, self.py - lower, self.facing < 0, col)

        # tebasan
        if self.atk_t > 0:
            p = 1 - self.atk_t / self.SWORD_TIME
            nm = "slash_1" if p < 0.34 else "slash_2" if p < 0.67 else "slash_3"
            a = max(0.0, 1.0 - abs(p - 0.5))
            if self.facing > 0:
                self._blit_px(nm, x - 14, self.py - 9, P, False, (1, 1, 1, a))
            else:
                self._blit_px(nm, x - 114, self.py - 9, P, True, (1, 1, 1, a))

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
                self._human(e["skin"], "lie", x, y, flip, (0.75, 0.75, 0.8, 1))
            elif k == "general":
                a = max(0.0, 1 - e["death_t"] / 1.6)
                if a > 0:
                    self._human("general", "hurt", x, y, flip, (1, 1, 1, a), scale=P)
            else:
                a = max(0.0, 1 - e["death_t"] / 0.4)
                if a > 0 and k in ("shade",):
                    self._blit_px("shade_1", x - 32, y - 12, P, flip, (1, 1, 1, a))
            return
        st = e["state"]
        walk = "walk1" if int(e["walk"]) % 2 == 0 else "walk2"
        if k == "soldier":
            pose = "windup" if st == "windup" else "slash" if st == "swing" else walk if st in ("patrol", "chase") else "idle"
            self._human(e["skin"], pose, x, y, flip, tint)
        elif k == "archer":
            self._human("archer", "aim" if st == "aim" else "idle", x, y, flip, tint)
        elif k == "guard":
            pose = "alert" if st == "alert" else walk
            self._human("guard", pose, x, y, flip, tint)
            if st == "alert":
                self._rect(x - 4, y + 150, 8, 22, (1, 0.2, 0.2, 1))
                self._rect(x - 4, y + 124, 8, 8, (1, 0.2, 0.2, 1))
        elif k == "shade":
            fr = "shade_1" if int(self.t * 4) % 2 == 0 else "shade_2"
            self._blit_px(fr, x - 32, y - 12, P, flip, tint)
        elif k == "general":
            pose = "windup" if st in ("wind_slam", "wind_charge") else "slash" if st in ("slam", "charge") else \
                (walk if st == "idle" and e["walk"] > 0 else "idle")
            self._human("general", pose, x, y, flip, tint)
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
