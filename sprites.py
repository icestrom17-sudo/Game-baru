"""
Penggambar tekstur untuk DarkKnightGame.
Kalau file di assets/ tidak ada, game otomatis memakai gambar vektor lama (_vec_*).
"""
import math
import os

from kivy.core.image import Image as CoreImage
from kivy.graphics import Color, Rectangle, Ellipse, Triangle, PushMatrix, PopMatrix, Rotate

ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
# Tekstur Kivy yang dimuat dari file tersimpan "terbalik" secara vertikal,
# jadi koordinat bawah-kiri gambar adalah v=1 dan atas adalah v=0.
_NORM = (0, 1, 1, 1, 1, 0, 0, 0)
_FLIP = (1, 1, 0, 1, 0, 0, 1, 0)
_SKIP = ("icon", "presplash")


def load_textures():
    tex = {}
    if not os.path.isdir(ASSET_DIR):
        return tex
    for fn in os.listdir(ASSET_DIR):
        if not fn.endswith(".png"):
            continue
        name = fn[:-4]
        if name in _SKIP:
            continue
        try:
            t = CoreImage(os.path.join(ASSET_DIR, fn)).texture
            t.mag_filter = "linear"
            t.min_filter = "linear"
            tex[name] = t
        except Exception as e:  # file rusak -> pakai gambar vektor
            print("Gagal memuat tekstur", fn, e)
    for name in ("platform", "floor", "spikes", "bg_far", "bg_near"):
        if name in tex:
            tex[name].wrap = "repeat"
    return tex


class SpriteMixin:

    def _init_sprites(self):
        self.tex = load_textures()

    def _has(self, *names):
        return all(n in self.tex for n in names)

    # ---------------------------------------------------------
    def _blit(self, name, x, y, w, h, flip=False, color=(1, 1, 1, 1)):
        Color(*color)
        Rectangle(texture=self.tex[name], pos=(x, y), size=(w, h),
                  tex_coords=_FLIP if flip else _NORM)

    def _tile(self, name, x, y, w, h, u0, u1, v0=0.0, v1=1.0):
        Color(1, 1, 1, 1)
        # v0/v1 ditulis dengan v=0 di bawah gambar dan v=1 di atas; ubah ke koordinat Kivy
        b, tp = 1.0 - v0, 1.0 - v1
        Rectangle(texture=self.tex[name], pos=(x, y), size=(w, h),
                  tex_coords=(u0, b, u1, b, u1, tp, u0, tp))

    # ---------------------------------------------------------
    # LATAR
    # ---------------------------------------------------------
    def _draw_background(self):
        if not self._has("sky", "bg_far", "bg_near", "floor"):
            return self._vec_background()

        self._blit("sky", 0, 0, self.width, self.height)
        if "moon" in self.tex:
            self._blit("moon", self.width - 230, self.height - 230, 190, 190)

        for sx, sy, parallax, size in self.stars:
            sxs = self.w2s(sx * parallax) % (self.width + 40) - 20
            Color(1, 1, 1, 0.4)
            Ellipse(pos=(sxs, sy if sy < self.height else self.height - 40), size=(size, size))

        if self.map_open:
            return

        bg_h = self.height * 0.8
        tile_w = bg_h * 2.0  # bg 1024x512
        for name, par in (("bg_far", 0.12), ("bg_near", 0.32)):
            u0 = (self.camera_x * par) / tile_w
            u1 = u0 + self.width / tile_w
            self._tile(name, 0, self.FLOOR_Y - 8, self.width, bg_h, u0, u1)

        u0 = self.camera_x / 64.0
        u1 = u0 + self.width / 64.0
        self._tile("floor", 0, 0, self.width, self.FLOOR_Y, u0, u1, 1 - self.FLOOR_Y / 128.0, 1)

    def _draw_platforms(self, room):
        if not self._has("platform"):
            return self._vec_platforms(room)
        for p in room["platforms"]:
            x = self.w2s(p["x"])
            if -220 < x < self.width + 220:
                self._tile("platform", x, p["y"] - 8, p["w"], p["h"] + 8, 0, p["w"] / 64.0)

    def _draw_spikes(self, room):
        if not self._has("spikes"):
            return self._vec_spikes(room)
        for s in room["spikes"]:
            x = self.w2s(s["x"])
            n = max(1, round(s["w"] / 32.0))
            self._tile("spikes", x, s["y"] - 2, s["w"], 34, 0, n)

    def _draw_doors(self, room):
        if not self._has("door"):
            return self._vec_doors(room)
        pulse = 0.85 + 0.15 * math.sin(self.anim_timer * 3)
        for d in room["doors"]:
            x = self.w2s(d["x"])
            if -100 < x < self.width + 100:
                self._blit("door", x - 5, d["y"] - 2, d["w"] + 10, d["h"] + 26,
                           color=(1, 1, 1, pulse))

    def _draw_bench(self, room):
        bench = room.get("bench")
        if not bench or not self._has("bench"):
            return self._vec_bench(room)
        x = self.w2s(bench["x"])
        flick = 0.14 + 0.05 * math.sin(self.anim_timer * 7)
        Color(1, 0.8, 0.45, flick)
        Ellipse(pos=(x - 90, bench["y"] - 30), size=(180, 150))
        self._blit("bench", x - 50, bench["y"] - 2, 100, 70)

    # ---------------------------------------------------------
    # MUSUH & PELURU
    # ---------------------------------------------------------
    def _enemy_turn_view(self, e, default_dir=1):
        """Kembalikan (flip, skala_lebar) agar musuh terlihat balik badan dengan mulus."""
        d = e.get("dir", default_dir)
        turn = e.get("turn", 0.0)
        if turn > 0:
            q = 1.0 - turn / self.ENEMY_TURN_TIME      # 0 -> 1
            scale = max(0.08, abs(math.cos(q * math.pi)))
            face = e.get("prev_dir", d) if q < 0.5 else d
            return face < 0, scale
        return d < 0, 1.0

    def _draw_enemies(self, room):
        if not self._has("crawler_1", "crawler_2", "flyer_1", "flyer_2", "spitter"):
            return self._vec_enemies(room)
        for e in room["enemies"]:
            if not e["alive"]:
                continue
            x = self.w2s(e["x"])
            y = e["y"]
            if x < -80 or x > self.width + 80:
                continue
            if e["kind"] == "crawler":
                flip, sc = self._enemy_turn_view(e)
                frame = "crawler_1" if int(e.get("walk", 0) * 0.5) % 2 == 0 else "crawler_2"
                w = 48 * sc
                self._blit(frame, x - w / 2, y - 4, w, 36, flip)
            elif e["kind"] == "flyer":
                flip, sc = self._enemy_turn_view(e)
                frame = "flyer_1" if int(e["t"] * 9) % 2 == 0 else "flyer_2"
                w = 64 * sc
                self._blit(frame, x - w / 2, y - 14, w, 48, flip)
            elif e["kind"] == "spitter":
                pulse = 1 + 0.04 * math.sin(self.anim_timer * 4)
                flip = self.player_x < e["x"]   # penembak diam, menghadap pemain
                self._blit("spitter", x - 28 * pulse, y - 10, 56 * pulse, 56 * pulse, flip)

        self._draw_fx()

    def _draw_fx(self):
        """Percikan saat musuh mati, supaya jelas pukulannya kena."""
        for f in getattr(self, "fx", []):
            k = min(1.0, f["t"] / 0.3)
            fx = self.w2s(f["x"])
            Color(1, 0.95, 1, (1 - k) * 0.8)
            r = 14 + 40 * k
            Ellipse(pos=(fx - r, f["y"] - r), size=(2 * r, 2 * r))
            Color(0.8, 0.55, 1, 1 - k)
            for i in range(8):
                a = i * math.pi / 4 + 0.3
                d = 12 + 46 * k
                s = max(2.0, 9 * (1 - k))
                Ellipse(pos=(fx + math.cos(a) * d - s / 2, f["y"] + math.sin(a) * d - s / 2), size=(s, s))

    def _draw_enemy_bullets(self):
        if not self._has("enemy_bullet"):
            return self._vec_enemy_bullets()
        for b in self.enemy_bullets:
            x = self.w2s(b["x"])
            self._blit("enemy_bullet", x - 14, b["y"] - 14, 28, 28)

    def _draw_player_bullets(self):
        if not self._has("player_bullet"):
            return self._vec_player_bullets()
        for atk in self.player_bullets:
            x = self.w2s(atk["x"])
            self._blit("player_bullet", x - 12, atk["y"] - 12, 24, 24)

    # ---------------------------------------------------------
    # PEMAIN
    # ---------------------------------------------------------
    def _player_frame(self):
        if self.state == "run":
            return "player_run1" if int(self.anim_timer * 10) % 2 == 0 else "player_run2"
        if self.state in ("jump", "dash") and not self.is_grounded:
            return "player_jump"
        return "player_idle"

    def _draw_player_trail(self):
        if not self._has("player_idle"):
            return self._vec_player_trail()
        for x, y, facing, alpha in self.trail:
            xs = self.w2s(x)
            self._blit("player_idle", xs - 20, y - 4, 100, 130, facing < 0,
                       color=(0.5, 0.8, 1, alpha))

    _PLAYER_NEEDS = ("player_idle", "player_run1", "player_run2", "player_jump",
                     "player_crouch", "player_sit", "arm_down", "arm_gun",
                     "sword_held", "sword_back", "holster_full", "holster_empty")

    def _draw_held_sword(self, cx, by, facing, tint):
        """Pedang di tangan: diam miring ke depan, saat menebas diayun memutar di tangan."""
        hx = cx + 23.5 * facing
        hy = by + 36
        if self.melee_anim > 0:
            p = min(1.0, 1 - max(0.0, self.melee_anim) / 0.18)
            e = p * p * (3 - 2 * p)
            base = 55 + (-115 - 55) * e
        else:
            base = -35
        PushMatrix()
        Rotate(angle=base * facing, origin=(hx, hy))
        Color(*tint)
        Rectangle(texture=self.tex["sword_held"], pos=(hx - 20, hy - 24), size=(40, 130))
        PopMatrix()

    def _draw_player(self):
        if not self._has(*self._PLAYER_NEEDS):
            return self._vec_player()
        if self.invuln_timer > 0 and not self.is_dashing:
            if int(self.invuln_timer * 12) % 2 == 0:
                return

        x = self.w2s(self.player_x)
        y = self.player_y
        facing = self.facing
        flip = facing < 0
        cx = x + 30            # tengah badan
        ox = cx - 100          # sisi kiri kanvas overlay (lebar 200)
        rest = getattr(self, "rest_state", None)
        weapon = getattr(self, "weapon_in_hand", None)
        tint = (0.55, 0.9, 1.0, 0.95) if self.is_dashing else (1, 1, 1, 1)

        # --- duduk di bangku ---
        if rest is not None:
            by = y - 4
            self._blit("sword_back", ox, by, 200, 130, flip)
            self._blit("player_sit" if rest == "seated" else "player_crouch", x - 20, by, 100, 130, flip)
            if rest == "seated":
                pulse = 0.5 + 0.5 * math.sin(self.anim_timer * 4)
                Color(0.5, 0.85, 1, 0.10 + 0.10 * pulse)
                Ellipse(pos=(cx - 60, by - 6), size=(120, 150))
                Color(0.7, 0.95, 1, 0.5)
                for i in range(3):
                    t = (self.anim_timer * 0.7 + i / 3.0) % 1.0
                    px = cx - 18 + i * 20 + math.sin(self.anim_timer * 3 + i) * 5
                    Ellipse(pos=(px, by + 40 + t * 90), size=(5, 5))
            return

        bob = math.sin(self.anim_timer * 3) * 2 if self.state == "idle" else 0
        by = y - 4 + bob

        if weapon != "sword":
            self._blit("sword_back", ox, by, 200, 130, flip, tint)
        self._blit(self._player_frame(), x - 20, by, 100, 130, flip, tint)
        self._blit("holster_empty" if weapon == "gun" else "holster_full", ox, by, 200, 130, flip, tint)

        if weapon == "gun":
            self._blit("arm_gun", ox, by, 200, 130, flip, tint)
            if self.gun_flash > 0:
                fx = cx + 54 * facing
                fy = by + 58
                Color(1, 0.85, 0.3, 0.9)
                Triangle(points=[fx, fy, fx + 18 * facing, fy + 8, fx + 18 * facing, fy - 8])
        else:
            if weapon == "sword":
                self._draw_held_sword(cx, by, facing, tint)
            self._blit("arm_down", ox, by, 200, 130, flip, tint)

        if self.melee_anim > 0 and "slash" in self.tex:
            progress = 1 - (self.melee_anim / 0.18)
            alpha = max(0.0, 1 - progress * 0.8)
            sw, sh = 150, 120
            sx = x + 42 if facing > 0 else x + 18 - sw
            self._blit("slash", sx, y + 6, sw, sh, flip, (1, 1, 1, alpha))

    # ---------------------------------------------------------
    # BOSS
    # ---------------------------------------------------------
    def _draw_throne(self, room):
        if not self._has("throne"):
            return self._vec_throne(room)
        x = self.w2s(self.boss_home_x)
        self._blit("throne", x - 70, self.FLOOR_Y - 4, 240, 400)

    def _tex_stuck_sword(self):
        if not self._has("sword_stuck"):
            return False
        sx = self.w2s(self.sword_stuck_x)
        wiggle = 4 * math.sin(self.anim_timer * 25) if self.boss_pulling else 0
        glow = 0.25 + 0.15 * math.sin(self.anim_timer * 3)
        Color(0.6, 0.85, 1, glow)
        Ellipse(pos=(sx - 40, self.FLOOR_Y - 14), size=(80, 40))
        self._blit("sword_stuck", sx - 30 + wiggle, self.FLOOR_Y - 20, 60, 170)
        return True

    def _draw_boss(self):
        if not self._has("boss_idle", "boss_vuln"):
            return self._vec_boss()
        if self.boss_hp <= 0:
            return

        x = self.w2s(self.boss_x)
        telegraphing = self.boss_state in ("laser_telegraph", "sword_telegraph")
        vulnerable = self.boss_state == "vulnerable"
        y = self.boss_y + (0 if vulnerable else 18)
        name = "boss_vuln" if vulnerable else "boss_idle"

        self._blit(name, x - 40, y - 4, 180, 230)
        if telegraphing:
            self._blit(name, x - 40, y - 4, 180, 230, color=(1, 0.3, 0.3, 0.55 * self.boss_flash))
        if vulnerable:
            self._blit(name, x - 40, y - 4, 180, 230, color=(1, 0.95, 0.5, 0.18 + 0.18 * self.boss_glow))

        # HP bar
        Color(0.15, 0.15, 0.15, 1)
        Rectangle(pos=(x - 30, y + 232), size=(160, 12))
        Color(0.8, 0.2, 0.85, 1)
        Rectangle(pos=(x - 30, y + 232), size=(160 * (self.boss_hp / self.boss_max_hp), 12))
        if vulnerable:
            Color(1, 0.9, 0.3, 1)
            frac = max(0, self.boss_timer) / self.VULNERABLE_DURATION
            Rectangle(pos=(x - 30, y + 248), size=(160 * frac, 6))

    # ---------------------------------------------------------
    # UI
    # ---------------------------------------------------------
    def _draw_ui(self):
        if not self._has("mask_full", "mask_empty"):
            return self._vec_ui()
        size, gap = 34, 6
        for i in range(self.MAX_MASKS):
            px = 20 + i * (size + gap)
            py = self.height - 50
            self._blit("mask_full" if i < self.masks else "mask_empty", px, py, size, size)

        bar_y = self.height - 76
        Color(0.2, 0.2, 0.2, 1)
        Rectangle(pos=(20, bar_y), size=(100, 8))
        dash_ready = 1 - max(0, self.dash_cooldown) / self.DASH_COOLDOWN
        Color(0.5, 0.85, 1, 1)
        Rectangle(pos=(20, bar_y), size=(100 * dash_ready, 8))
