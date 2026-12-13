import copy
import math
import random

from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Line, RoundedRectangle
from kivy.uix.label import Label
from kivy.uix.widget import Widget

import story
from render import Renderer


# =================================================================
# TOMBOL PIL
# =================================================================
class PillButton(Widget):
    def __init__(self, text="", font_size=16, fill=(0.1, 0.11, 0.16, 0.82),
                 outline=(1, 1, 1, 0.22), text_color=(1, 1, 1, 0.95), **kwargs):
        super().__init__(**kwargs)
        self.fill_color = fill
        self.outline_color = outline
        self.pressed = False
        self.press_callbacks = []
        self.release_callbacks = []
        self.label = Label(text=text, font_size=font_size, bold=True, color=text_color)
        self.add_widget(self.label)
        self.bind(pos=self._sync, size=self._sync)
        self._sync()

    def set_text(self, text):
        if self.label.text != text:
            self.label.text = text

    def show(self, flag):
        self.opacity = 1 if flag else 0
        self.disabled = not flag

    def _sync(self, *args):
        self.label.pos = self.pos
        self.label.size = self.size
        self._redraw()

    def _redraw(self):
        self.canvas.before.clear()
        with self.canvas.before:
            if self.pressed:
                Color(self.fill_color[0] * 1.8 + 0.15, self.fill_color[1] * 1.8 + 0.15,
                      self.fill_color[2] * 1.8 + 0.15, self.fill_color[3])
            else:
                Color(*self.fill_color)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[self.height / 2])
            Color(*self.outline_color)
            Line(rounded_rectangle=(self.x, self.y, self.width, self.height, self.height / 2), width=1.4)

    def on_press(self, cb):
        self.press_callbacks.append(cb)

    def on_release_cb(self, cb):
        self.release_callbacks.append(cb)

    def on_touch_down(self, touch):
        if self.disabled or self.opacity == 0:
            return False
        if self.collide_point(*touch.pos):
            touch.grab(self)
            self.pressed = True
            self._redraw()
            for cb in self.press_callbacks:
                cb()
            return True
        return False

    def on_touch_up(self, touch):
        if touch.grab_current is self:
            touch.ungrab(self)
            self.pressed = False
            self._redraw()
            for cb in self.release_callbacks:
                cb()
            return True
        return False


# =================================================================
# GAME
# =================================================================
class DarkKnightGame(Renderer, Widget):
    FLOOR = 80
    GRAVITY = 1900
    SPEED = 280
    JUMP = 850
    PW, PH = 40, 88
    MAX_HP = 5

    SWORD_CD = 0.34
    SWORD_TIME = 0.27
    SWORD_REACH = 100
    WAVE_CD = 0.55
    TELE_CD = 1.4
    TELE_DIST = 230
    AURA_CD = 9.0
    AURA_RADIUS = 340

    DIMS = {  # w, h, hp
        "soldier": (40, 88, 3), "archer": (40, 88, 2), "guard": (40, 88, 999),
        "shade": (40, 40, 1), "general": (74, 132, 24), "kael": (40, 92, 40),
    }

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._init_render()

        self.t = 0.0
        self.mode = "title"
        self.flow_idx = 0
        self.skin = "aldric"
        self.story = {"spared": False, "kills": 0}
        self.unlocked = {"sword": False, "wave": False, "tele": False, "aura": False}

        self.move_left = False
        self.move_right = False
        self.dialog = None
        self.talk_queue = []
        self.narr = None
        self.choice = None
        self.cs = None
        self.game_over = None
        self.notice = ""
        self.notice_t = 0
        self.checkpoint = None
        self.room = None
        self.room_id = None
        self.cam_x = 0.0
        self.shake_t = 0.0
        self.flash_col = None
        self.flash_t = 0.0

        # nilai awal (dipakai UI sebelum ruangan pertama dimuat)
        self.px = self.py = 0.0
        self.pvx = self.pvy = self.kb = 0.0
        self.facing = 1
        self.grounded = True
        self.hp = self.MAX_HP
        self.invuln = self.hurt_t = self.hold_t = self.cast_t = self.atk_t = 0.0
        self.sword_cd = self.wave_cd = self.tele_cd = self.aura_cd = 0.0
        self.rest_state = None
        self.rest_t = self.rest_heal = self.walk_t = 0.0
        self.rest_lock = False
        self.chained = False
        self.flags = {}
        self.enemies = []
        self.npcs = []
        self.projs = []
        self.fx = []
        self.beggar = None
        self.atk_hit = set()
        self.credit_text = ""
        self.after_talk = None

        self._build_ui()
        Window.bind(on_key_down=self._on_key_down)
        Window.bind(on_key_up=self._on_key_up)
        Clock.schedule_interval(self.update, 1 / 60)

    # =============================================================
    # UI
    # =============================================================
    def _build_ui(self):
        B = PillButton
        mk = lambda t, fs, w, h, fill=(0.1, 0.11, 0.16, 0.82): B(text=t, font_size=fs, fill=fill, size_hint=(None, None), size=(w, h))
        self.btn = {
            "left": mk("<", 34, 110, 110), "right": mk(">", 34, 110, 110),
            "jump": mk("LOMPAT", 15, 118, 90),
            "tele": mk("TELEPORT", 13, 118, 90, (0.2, 0.1, 0.35, 0.82)),
            "aura": mk("AURA", 15, 118, 90, (0.3, 0.08, 0.2, 0.82)),
            "sword": mk("PEDANG", 16, 138, 92, (0.35, 0.1, 0.1, 0.82)),
            "wave": mk("GELAP", 16, 138, 92, (0.25, 0.1, 0.35, 0.82)),
            "act": mk("AKSI", 17, 230, 84, (0.15, 0.3, 0.2, 0.9)),
            "skip": mk("LEWATI", 13, 110, 50),
            "start": mk("MULAI", 24, 300, 90, (0.35, 0.1, 0.12, 0.9)),
            "retry": mk("COBA LAGI", 19, 240, 74, (0.3, 0.1, 0.1, 0.9)),
            "c1": mk("BUNUH", 20, 230, 84, (0.4, 0.08, 0.08, 0.92)),
            "c2": mk("AMPUNI", 20, 230, 84, (0.1, 0.25, 0.15, 0.92)),
            "again": mk("MAIN LAGI", 19, 240, 74),
        }
        for b in self.btn.values():
            self.add_widget(b)
        bt = self.btn
        bt["left"].on_press(lambda: self.set_move(-1, True))
        bt["left"].on_release_cb(lambda: self.set_move(-1, False))
        bt["right"].on_press(lambda: self.set_move(1, True))
        bt["right"].on_release_cb(lambda: self.set_move(1, False))
        bt["jump"].on_press(self.jump)
        bt["tele"].on_press(self.teleport)
        bt["aura"].on_press(self.aura)
        bt["sword"].on_press(self.sword)
        bt["wave"].on_press(self.wave)
        bt["act"].on_press(self.interact)
        bt["skip"].on_press(self.skip_cutscene)
        bt["start"].on_press(self.start_game)
        bt["retry"].on_press(self.retry)
        bt["c1"].on_press(lambda: self._choose("kill"))
        bt["c2"].on_press(lambda: self._choose("spare"))
        bt["again"].on_press(self.start_game)

        def lab(fs, w=900, h=40, bold=False, color=(1, 1, 1, 1), **kw):
            lb = Label(text="", font_size=fs, bold=bold, size_hint=(None, None), size=(w, h), color=color, **kw)
            self.add_widget(lb)
            return lb

        self.L = {
            "goal": lab("15sp", 900, 30, color=(1, 1, 1, 0.9)),
            "notice": lab("16sp", 900, 34, True, (1, 0.9, 0.5, 1)),
            "room": lab("14sp", 500, 26, color=(0.8, 0.8, 0.9, 0.8)),
            "dname": lab("19sp", 400, 34, True, halign="left", valign="middle"),
            "dtext": lab("19sp", 900, 130, halign="left", valign="top"),
            "dhint": lab("13sp", 200, 26, color=(1, 1, 1, 0.6), halign="right"),
            "narr": lab("23sp", 1000, 200, halign="center", valign="middle"),
            "title": lab("52sp", 1000, 90, True, (1, 0.85, 0.5, 1)),
            "sub": lab("26sp", 1000, 50, False, (0.9, 0.9, 1, 1)),
            "status": lab("44sp", 900, 80, True, (0.95, 0.2, 0.2, 1)),
            "credits": lab("22sp", 900, 420, halign="center", valign="middle"),
            "bossname": lab("15sp", 500, 26, True, (1, 0.8, 0.8, 1)),
        }
        for k in ("dtext", "narr", "credits"):
            self.L[k].text_size = self.L[k].size
        for k in ("dname",):
            self.L[k].text_size = self.L[k].size
        self.L["dhint"].text_size = self.L["dhint"].size

    def _layout_ui(self):
        W, H = self.width, self.height
        bt = self.btn
        bt["left"].pos = (20, 20)
        bt["right"].pos = (145, 20)
        x = W - 20
        bt["wave"].pos = (x - 138, 20)
        bt["sword"].pos = (bt["wave"].x - 14 - 138, 20)
        row2 = 20 + 92 + 12
        bt["aura"].pos = (x - 118, row2)
        bt["tele"].pos = (bt["aura"].x - 12 - 118, row2)
        bt["jump"].pos = (bt["tele"].x - 12 - 118, row2)
        bt["act"].pos = (W - 20 - 230, row2 + 90 + 14)
        bt["skip"].pos = (W - 130, H - 66)
        bt["start"].pos = (W / 2 - 150, H * 0.30)
        bt["retry"].pos = (W / 2 - 120, H / 2 - 70)
        bt["c1"].pos = (W / 2 - 250, H * 0.42)
        bt["c2"].pos = (W / 2 + 20, H * 0.42)
        bt["again"].pos = (W / 2 - 120, 60)

        L = self.L
        L["goal"].pos = (W / 2 - 450, H - 44)
        L["room"].pos = (W / 2 - 250, H - 70)
        L["notice"].pos = (W / 2 - 450, H - 110)
        boxh = 190
        L["dname"].pos = (80, boxh - 30 + 0)
        L["dtext"].pos = (80, 28)
        L["dhint"].pos = (W - 280, 26)
        L["narr"].pos = (W / 2 - 500, H / 2 - 100)
        L["title"].pos = (W / 2 - 500, H / 2 + 10)
        L["sub"].pos = (W / 2 - 500, H / 2 - 50)
        L["status"].pos = (W / 2 - 450, H / 2 + 10)
        L["credits"].pos = (W / 2 - 450, H / 2 - 190)
        L["bossname"].pos = (W / 2 - 250, H - 150)
        for k in ("dtext", "narr", "credits", "dname", "dhint"):
            L[k].text_size = L[k].size

    def on_size(self, *args):
        self._layout_ui()

    def _sync_ui(self):
        bt, L = self.btn, self.L
        play = self.mode == "play"
        free = play and not self.dialog and not self.choice and not self.game_over and self.rest_state is None \
            and not self.chained
        controls = play and not self.dialog and not self.choice and not self.game_over
        bt["left"].show(controls)
        bt["right"].show(controls)
        bt["jump"].show(free)
        bt["sword"].show(free and self.unlocked["sword"])
        bt["wave"].show(free and self.unlocked["wave"])
        bt["tele"].show(free and self.unlocked["tele"])
        bt["aura"].show(free and self.unlocked["aura"])
        for name, cd, mx in (("sword", self.sword_cd, self.SWORD_CD), ("wave", self.wave_cd, self.WAVE_CD),
                             ("tele", self.tele_cd, self.TELE_CD), ("aura", self.aura_cd, self.AURA_CD)):
            if bt[name].opacity > 0:
                bt[name].opacity = 0.45 if cd > 0 else 1.0
        near = self._near_interact() if controls else None
        if near and not self.rest_state:
            bt["act"].show(True)
            bt["act"].set_text(self._interact_label(near))
        else:
            bt["act"].show(False)
        bt["skip"].show(self.mode == "cutscene")
        bt["start"].show(self.mode == "title")
        bt["retry"].show(bool(self.game_over))
        bt["c1"].show(bool(self.choice))
        bt["c2"].show(bool(self.choice) and self.choice.get("two", True))
        if self.choice:
            bt["c1"].set_text(self.choice["opts"][0])
            if self.choice.get("two", True):
                bt["c2"].set_text(self.choice["opts"][1])
            bt["c1"].pos = (self.width / 2 - 250, self.height * 0.42) if self.choice.get("two", True) \
                else (self.width / 2 - 115, self.height * 0.42)
        bt["again"].show(self.mode == "credits")

        # label
        if play and self.room:
            L["goal"].text = "Tujuan: " + self._current_goal()
            L["room"].text = self.room["name"]
        else:
            L["goal"].text = ""
            L["room"].text = ""
        L["notice"].text = self.notice if self.notice_t > 0 else ""
        d = self.dialog
        if d:
            L["dname"].text = d["who"]
            L["dname"].color = story.NAMES.get(d["who"], (1, 1, 1)) + (1,)
            L["dtext"].text = d["text"][:int(d["shown"])]
            L["dhint"].text = "[ketuk]" if int(self.t * 2) % 2 == 0 and d["shown"] >= len(d["text"]) else ""
        else:
            L["dname"].text = L["dtext"].text = L["dhint"].text = ""
        L["narr"].text = self.narr["text"][:int(self.narr["shown"])] if self.narr else ""
        cs = self.cs
        if self.mode == "cutscene" and cs and cs.get("title"):
            L["title"].text, L["sub"].text = cs["title"][0], cs["title"][1]
        elif self.mode == "title":
            L["title"].text, L["sub"].text = "DARK KNIGHT", "Kesatria yang Dihianati"
        else:
            L["title"].text = L["sub"].text = ""
        L["status"].text = self.game_over or ""
        if self.mode == "credits":
            L["credits"].text = self.credit_text
        else:
            L["credits"].text = ""
        boss = self._boss()
        L["bossname"].text = boss["name"] if boss and boss["alive"] and not self.dialog else ""

    # =============================================================
    # INPUT
    # =============================================================
    def _on_key_down(self, keyboard, keycode, text, modifiers):
        k = keycode[1]
        if k in ("left", "a"):
            self.set_move(-1, True)
        elif k in ("right", "d"):
            self.set_move(1, True)
        elif k in ("spacebar", "up", "w"):
            if self.dialog or self.narr or self.mode == "cutscene":
                self._tap()
            else:
                self.jump()
        elif k in ("enter", "return"):
            if self.mode == "title":
                self.start_game()
            else:
                self._tap()
        elif k in ("x", "j"):
            self.sword()
        elif k in ("c", "v"):
            self.wave()
        elif k in ("z", "k"):
            self.teleport()
        elif k == "b":
            self.aura()
        elif k == "e":
            self.interact()
        return True

    def _on_key_up(self, keyboard, keycode):
        k = keycode[1]
        if k in ("left", "a"):
            self.set_move(-1, False)
        elif k in ("right", "d"):
            self.set_move(1, False)
        return True

    def set_move(self, d, v):
        if d < 0:
            self.move_left = v
        else:
            self.move_right = v
        if v and self.rest_state is None and not self.chained:
            self.facing = d

    def on_touch_down(self, touch):
        if self.mode == "cutscene" or self.dialog or self.narr:
            if super().on_touch_down(touch):
                return True
            self._tap()
            return True
        if self.mode == "credits" and super().on_touch_down(touch):
            return True
        return super().on_touch_down(touch)

    def _tap(self):
        """Ketuk layar: lanjutkan dialog / narasi."""
        if self.narr:
            if self.narr["shown"] < len(self.narr["text"]):
                self.narr["shown"] = len(self.narr["text"])
            else:
                self.narr = None
                if self.cs and self.cs.get("block") == "narr":
                    self.cs["block"] = None
            return
        if self.dialog:
            if self.dialog["shown"] < len(self.dialog["text"]):
                self.dialog["shown"] = len(self.dialog["text"])
            else:
                self.dialog = None
                if self.cs and self.cs.get("block") == "say":
                    self.cs["block"] = None
                elif self.talk_queue:
                    self._next_talk()
                else:
                    self._talk_finished()
            return
        if self.cs and self.cs.get("block") == "endtext":
            self.cs["block"] = None
        elif self.cs and self.cs.get("block") == "title":
            self.cs["timer"] = 0

    # =============================================================
    # ALUR CERITA
    # =============================================================
    def start_game(self):
        self.flow_idx = 1
        self.skin = "aldric"
        self.story = {"spared": False, "kills": 0}
        self.unlocked = {"sword": False, "wave": False, "tele": False, "aura": False}
        self.checkpoint = None
        self.game_over = None
        self.dialog = None
        self.narr = None
        self.choice = None
        self.talk_queue = []
        self._run_flow()

    def _run_flow(self):
        kind, arg = story.FLOW[self.flow_idx]
        if kind == "cs":
            self._start_cutscene(arg)
        elif kind == "room":
            self._load_room(arg)
        elif kind == "credits":
            self._start_credits()
        elif kind == "title":
            self.mode = "title"

    def next_flow(self):
        self.flow_idx = min(self.flow_idx + 1, len(story.FLOW) - 1)
        self._run_flow()

    def _start_credits(self):
        self.mode = "credits"
        got = not self.story["spared"]
        txt = story.CREDITS
        if got:
            txt += "\n\nPencapaian: TIDAK ADA AMPUN"
        self.credit_text = txt

    # =============================================================
    # RUANGAN
    # =============================================================
    def _load_room(self, rid, x=None):
        spec = story.ROOMS[rid]
        room = copy.deepcopy(spec)
        self.room_id = rid
        self.room = room
        self.mode = "play"
        room["flags"] = {}
        self.flags = room["flags"]
        room.setdefault("platforms", [])
        room.setdefault("walls", [])
        room.setdefault("hides", [])
        room.setdefault("props", [])
        room.setdefault("triggers", [])
        room.setdefault("interacts", [])
        room.setdefault("campfires", [])
        room.setdefault("npcs", [])
        for w in room["walls"]:
            w["open"] = False
        for t in room["triggers"]:
            t["done"] = False
        for i in room["interacts"]:
            i["count"] = 0
            i["done"] = False
        self.enemies = [self._make_enemy(d) for d in room.get("enemies", [])]
        self.npcs = []
        for n in room["npcs"]:
            self.npcs.append({"skin": n["skin"], "x": n["x"], "lines": n["lines"], "spoken": False, "cower": 0.0})
        self.beggar = None
        if room.get("beggar"):
            self.beggar = {"x": room["beggar"]["x"], "state": "kneel", "spoken": False, "vx": 0}
        self.projs = []
        self.fx = []
        for u in spec.get("grant", []):
            self.unlocked[u] = True

        self.px = x if x is not None else room["start"]
        self.py = self.FLOOR
        self.pvx = self.pvy = 0.0
        self.kb = 0.0
        self.facing = 1
        self.grounded = True
        self.hp = self.MAX_HP
        self.invuln = 0.0
        self.hurt_t = 0.0
        self.sword_cd = self.wave_cd = self.tele_cd = self.aura_cd = 0.0
        self.atk_t = 0.0
        self.atk_hit = set()
        self.cast_t = 0.0
        self.hold_t = 0.0
        self.rest_state = None
        self.rest_t = 0.0
        self.rest_heal = 0.0
        self.rest_lock = False
        self.chained = bool(room.get("chained"))
        self.move_left = self.move_right = False
        self.walk_t = 0.0
        self.game_over = None
        self.cam_x = max(0, min(self.px - self.width * 0.4, room["w"] - self.width))
        self.unlock_banner = None
        if room.get("title"):
            self._notice(room["title"], 3.0)
        if room.get("talk_start"):
            self._talk(room["talk_start"])
        for cf in room["campfires"]:
            pass

    def _make_enemy(self, d):
        w, h, hp = self.DIMS[d["kind"]]
        e = {"kind": d["kind"], "skin": d.get("skin", ""), "x": float(d["x"]), "y": float(d.get("y", 0) or self.FLOOR),
             "w": w, "h": h, "hp": hp, "maxhp": hp, "face": -1, "state": "patrol", "t": 0.0, "cd": random.uniform(0.3, 1.2),
             "fear": 0.0, "flash": 0.0, "alive": True, "walk": 0.0, "group": d.get("group"),
             "patrol": d.get("patrol", (d["x"] - 100, d["x"] + 100)), "hit": False, "home_x": float(d["x"]),
             "dir": 1, "death_t": 0.0, "name": "", "phase": 1, "vy": 0.0, "combo": 0}
        if e["kind"] == "shade":
            e["y"] = float(d["y"])
            e["base_y"] = e["y"]
        if e["kind"] == "general":
            e["name"] = "JENDERAL"
            e["state"] = "idle"
            e["cd"] = 1.2
        if e["kind"] == "kael":
            e["name"] = "SIR KAEL"
            e["state"] = "idle"
            e["cd"] = 1.5
            e["face"] = -1
        return e

    def _boss(self):
        for e in self.enemies if self.mode == "play" else []:
            if e["kind"] in ("general", "kael"):
                return e
        return None

    # ----------------------------------------------------------------
    def _cond(self, expr):
        if expr in (None, "always"):
            return True
        if expr == "cleared":
            return not any(e["alive"] and e["kind"] != "guard" for e in self.enemies)
        if expr == "choice_done":
            return bool(self.flags.get("choice_done"))
        k, _, v = expr.partition(":")
        if k == "group_dead":
            return not any(e["alive"] and e.get("group") == v for e in self.enemies)
        if k == "flag":
            return bool(self.flags.get(v))
        if k == "wall_open":
            return any(w["id"] == v and w["open"] for w in self.room["walls"])
        return False

    def _current_goal(self):
        goals = self.room.get("goals", [])
        for cond, text in goals:
            if not self._cond(cond):
                return text
        return goals[-1][1] if goals else ""

    def _notice(self, text, dur=2.5):
        self.notice = text
        self.notice_t = dur

    def _talk(self, lines):
        self.talk_queue = list(lines)
        self._next_talk()
        self.move_left = self.move_right = False

    def _next_talk(self):
        who, text = self.talk_queue.pop(0)
        self.dialog = {"who": who, "text": text, "shown": 0.0}

    def _talk_finished(self):
        if getattr(self, "after_talk", None):
            fn, self.after_talk = self.after_talk, None
            fn()

    # =============================================================
    # AKSI PEMAIN
    # =============================================================
    def _can_act(self):
        return (self.mode == "play" and not self.dialog and not self.choice and not self.game_over
                and not self.chained and self.rest_state is None)

    def _cancel_rest(self):
        if self.rest_state is None:
            return False
        if self.rest_state != "standing_up":
            self.rest_state = "standing_up"
            self.rest_t = 0
        self.rest_lock = True
        return True

    def jump(self):
        if self.mode != "play" or self.dialog or self.choice or self.game_over or self.chained:
            return
        if self._cancel_rest():
            return
        if self.rest_state is None and self.grounded:
            self.pvy = self.JUMP
            self.grounded = False

    def sword(self):
        if not self._can_act() or not self.unlocked["sword"] or self.sword_cd > 0:
            return
        self.sword_cd = self.SWORD_CD
        self.atk_t = self.SWORD_TIME
        self.atk_hit = set()
        self.hold_t = 2.2

    def wave(self):
        if not self._can_act() or not self.unlocked["wave"] or self.wave_cd > 0:
            return
        self.wave_cd = self.WAVE_CD
        self.cast_t = 0.28
        self.hold_t = 0.0
        self.projs.append({"kind": "dark_wave", "owner": "player", "x": self.px + 40 * self.facing,
                           "y": self.py + 40, "vx": 720 * self.facing, "vy": 0, "w": 56, "h": 56, "dmg": 1, "life": 1.4})

    def teleport(self):
        if not self._can_act() or not self.unlocked["tele"] or self.tele_cd > 0:
            return
        self.tele_cd = self.TELE_CD
        self.fx.append({"k": "tele", "x": self.px, "y": self.py + 44, "t": 0.0, "dur": 0.35})
        d = self.TELE_DIST
        while d > 20:
            nx = self.px + self.facing * d
            if self._free_spot(nx):
                break
            d -= 10
        nx = self.px + self.facing * d
        self.px = max(40, min(self.room["w"] - 40, nx))
        self.invuln = max(self.invuln, 0.35)
        self.fx.append({"k": "tele", "x": self.px, "y": self.py + 44, "t": 0.0, "dur": 0.35})
        self.flash_col, self.flash_t = (0.6, 0.3, 0.9), 0.12

    def _free_spot(self, nx):
        if nx < 40 or nx > self.room["w"] - 40:
            return False
        ex = self.room.get("exit")
        if ex and not self._cond(ex.get("open_when")) and nx > ex["x"] - 30:
            return False
        for w in self.room["walls"]:
            if not w["open"] and w["x"] - self.PW / 2 < nx < w["x"] + w["w"] + self.PW / 2:
                return False
        return True

    def aura(self):
        if not self._can_act() or not self.unlocked["aura"] or self.aura_cd > 0:
            return
        self.aura_cd = self.AURA_CD
        self.fx.append({"k": "aura", "x": self.px, "y": self.py + 44, "t": 0.0, "dur": 0.7})
        self.flags["aura_used"] = True
        for e in self.enemies:
            if e["alive"] and e["kind"] not in ("general", "kael") and abs(e["x"] - self.px) < self.AURA_RADIUS:
                e["fear"] = 4.5
                e["state"] = "patrol"
        for n in self.npcs:
            n["cower"] = 3.0
        self.flash_col, self.flash_t = (0.5, 0.1, 0.5), 0.15

    # ----- interaksi (rantai, tuas, pilihan) -----
    def _near_interact(self):
        best, bd = None, 1e9
        for i in self.room["interacts"]:
            if i.get("hidden") or i["done"]:
                continue
            if i.get("req") and not self._cond(i["req"]):
                continue
            d = abs(self.px - i["x"])
            if abs(self.py - self.FLOOR) > 70:      # benda di lantai: pemain harus berdiri di lantai
                continue
            if d < 95 and d < bd:
                best, bd = i, d
        return best

    def _interact_label(self, i):
        if i["kind"] in ("chain", "bars"):
            return "%s %d/%d" % (i["label"], i["count"], i["need"])
        return i["label"]

    def interact(self):
        if self.mode != "play" or self.dialog or self.choice or self.game_over or self.rest_state:
            return
        i = self._near_interact()
        if not i:
            return
        k = i["kind"]
        if k in ("chain", "bars"):
            i["count"] += 1
            self.shake_t = 0.18
            self.fx.append({"k": "burst", "x": i["x"], "y": self.FLOOR + 60, "t": 0.0, "dur": 0.3, "col": (0.8, 0.8, 0.85)})
            if i["count"] >= i["need"]:
                i["done"] = True
                if k == "chain":
                    self.flags["chain_broken"] = True
                    self.chained = False
                    self._notice("Rantai terputus!", 2.0)
                else:
                    for w in self.room["walls"]:
                        if w["id"] == "bars":
                            w["open"] = True
                    self._notice("Jeruji jebol!", 2.0)
        elif k == "lever":
            i["done"] = True
            i["pulled"] = True
            self.flags["lever_" + i["id"]] = True
            self._notice("Tuas ditarik", 1.8)
            if i.get("opens"):
                for w in self.room["walls"]:
                    if w["id"] == i["opens"]:
                        w["open"] = True
                self._notice("Gerbang terbuka!", 2.0)
        elif k == "stab":
            i["done"] = True
            self.cs_after = None
            self.next_flow()

    # =============================================================
    # UPDATE
    # =============================================================
    def update(self, dt):
        dt = min(dt, 1 / 20)
        self.t += dt
        if self.notice_t > 0:
            self.notice_t -= dt
        if self.shake_t > 0:
            self.shake_t -= dt
        if self.flash_t > 0:
            self.flash_t -= dt
        self._tick_text(dt)

        if self.mode == "play":
            self._update_play(dt)
        elif self.mode == "cutscene":
            self._update_cs(dt)

        if (self.width, self.height) != getattr(self, "_last_size", None):
            self._last_size = (self.width, self.height)
            self._layout_ui()
        self._sync_ui()
        self.draw_game()

    def _tick_text(self, dt):
        if self.dialog and self.dialog["shown"] < len(self.dialog["text"]):
            self.dialog["shown"] += dt * 44
        if self.narr and self.narr["shown"] < len(self.narr["text"]):
            self.narr["shown"] += dt * 30

    def _update_play(self, dt):
        room = self.room
        for fx in self.fx:
            fx["t"] += dt
        self.fx = [f for f in self.fx if f["t"] < f["dur"]]
        if self.dialog or self.choice:
            return
        if self.game_over:
            return

        # dinding & pintu otomatis terbuka
        for w in room["walls"]:
            if not w["open"] and w.get("open_when") and self._cond(w["open_when"]):
                w["open"] = True
                self._notice("Jalan terbuka", 1.8)
        lv = room.get("levers_open")
        if lv and all(self.flags.get("lever_" + k) for k in lv["need"]):
            for w in room["walls"]:
                if w["id"] == lv["wall"] and not w["open"]:
                    w["open"] = True
                    self._notice("Gerbang terbuka!", 2.0)

        self._update_player(dt)
        self._update_rest_logic(dt)
        self._update_enemies(dt)
        self._update_projs(dt)
        self._update_npcs(dt)
        self._update_triggers()
        self._update_camera(dt)

        # Kael tumbang -> tombol tusuk
        if self.flags.get("kael_down") and not self.flags.get("plea_done") and not self.dialog:
            self.flags["plea_done"] = True
            self.after_talk = self._show_stab
            self._talk(story.PLEA_LINES)

        # keluar ruangan
        ex = room.get("exit")
        if ex and self.px >= ex["x"] - 20 and self._cond(ex.get("open_when")) and not self.game_over:
            self.next_flow()

        if self.hp <= 0 and not self.game_over:
            self.game_over = "KAU GUGUR"

    def _show_stab(self):
        kael = next((e for e in self.enemies if e["kind"] == "kael"), None)
        for i in self.room["interacts"]:
            if i["kind"] == "stab":
                i["hidden"] = False
                if kael:
                    i["x"] = kael["x"]
        self._notice("Akhiri semuanya.", 3.0)

    # ----- pemain -----
    def _update_player(self, dt):
        room = self.room
        for name in ("sword_cd", "wave_cd", "tele_cd", "aura_cd", "invuln", "hurt_t", "hold_t", "cast_t"):
            v = getattr(self, name)
            if v > 0:
                setattr(self, name, max(0.0, v - dt))
        if self.atk_t > 0:
            self.atk_t -= dt
            self._sword_hits()
        if self.chained:
            self.pvx = 0
            return
        if self.rest_state is not None:
            self.pvx = self.pvy = 0
            self.py = self.FLOOR
            self.grounded = True
            return

        target = 0
        if self.move_left:
            target -= self.SPEED
        if self.move_right:
            target += self.SPEED
        self.pvx = target
        if self.kb != 0:
            self.pvx = self.kb
            self.kb *= max(0.0, 1 - dt * 7)
            if abs(self.kb) < 20:
                self.kb = 0
        if target != 0 and self.kb == 0:
            self.facing = 1 if target > 0 else -1
            self.walk_t += dt * 9

        prev_x, prev_y = self.px, self.py
        self.px += self.pvx * dt
        self.pvy -= self.GRAVITY * dt
        self.py += self.pvy * dt
        self.grounded = False
        if self.py <= self.FLOOR:
            self.py = self.FLOOR
            self.pvy = 0
            self.grounded = True
        if self.pvy <= 0:
            for (x, top, w) in room["platforms"]:
                if prev_y >= top - 2 and self.py <= top and abs(self.px - (x + w / 2)) < w / 2 + self.PW * 0.3:
                    self.py = top
                    self.pvy = 0
                    self.grounded = True
                    break

        for w in room["walls"]:
            if w["open"]:
                continue
            wl, wr = w["x"], w["x"] + w["w"]
            if self.py < self.FLOOR + w["h"] and self.px + self.PW / 2 > wl and self.px - self.PW / 2 < wr:
                if prev_x <= wl:
                    self.px = wl - self.PW / 2
                else:
                    self.px = wr + self.PW / 2
        ex = room.get("exit")
        right = room["w"] - 30
        if ex and not self._cond(ex.get("open_when")):
            right = min(right, ex["x"] - 40)
        self.px = max(40, min(right if not ex or self._cond(ex.get("open_when")) else right, self.px))

    def _sword_hits(self):
        p = 1 - max(0.0, self.atk_t) / self.SWORD_TIME
        if p < 0.2:
            return
        reach = 55 + (self.SWORD_REACH - 55) * min(1.0, (p - 0.2) * 3)
        x1, x2 = (self.px - 10, self.px + reach) if self.facing > 0 else (self.px - reach, self.px + 10)
        y1, y2 = self.py - 10, self.py + 120
        for e in self.enemies:
            if not e["alive"] or id(e) in self.atk_hit or e["kind"] == "guard":
                continue
            if e["x"] - e["w"] / 2 - 8 < x2 and e["x"] + e["w"] / 2 + 8 > x1 and e["y"] - 8 < y2 and e["y"] + e["h"] + 8 > y1:
                self.atk_hit.add(id(e))
                self._hit_enemy(e, 1, self.facing)

    def _hit_enemy(self, e, dmg, direction):
        if e["kind"] == "kael" and e["state"] in ("down", "intro"):
            return
        e["hp"] -= dmg
        e["flash"] = 0.14
        self.fx.append({"k": "burst", "x": e["x"], "y": e["y"] + e["h"] / 2, "t": 0.0, "dur": 0.28, "col": (1, 0.9, 0.9)})
        if e["kind"] not in ("general", "kael"):
            e["x"] += direction * 22
        if e["hp"] <= 0:
            self._kill_enemy(e)

    def _kill_enemy(self, e):
        e["alive"] = False
        e["hp"] = 0
        e["death_t"] = 0.0
        self.story["kills"] += 1
        col = (0.7, 0.4, 1.0) if e["kind"] == "shade" else (0.9, 0.2, 0.2)
        self.fx.append({"k": "burst", "x": e["x"], "y": e["y"] + e["h"] / 2, "t": 0.0, "dur": 0.45, "col": col, "big": True})
        if e["kind"] == "kael":
            e["alive"] = True          # Kael berlutut, belum mati
            e["hp"] = 1
            e["state"] = "down"
            self.projs = [p for p in self.projs if p["owner"] == "player"]
            self.flags["kael_down"] = True
        elif e["kind"] == "general":
            self.shake_t = 0.4
            self._notice("Jenderal tumbang", 2.0)

    def hurt(self, dmg, from_x):
        if self.invuln > 0 or self.game_over or self.mode != "play":
            return
        self.hp -= dmg
        self.invuln = 1.1
        self.hurt_t = 0.25
        self.kb = (-1 if from_x > self.px else 1) * 300
        self.pvy = 300
        self.grounded = False
        self.shake_t = 0.18
        self.flash_col, self.flash_t = (0.8, 0.1, 0.1), 0.12
        self._cancel_rest()
        self.fx.append({"k": "burst", "x": self.px, "y": self.py + 50, "t": 0.0, "dur": 0.3, "col": (1, 0.3, 0.3)})

    def _player_hidden(self):
        if not self.grounded or self.py > self.FLOOR + 2:
            return False
        for (x, w) in self.room["hides"]:
            if x < self.px < x + w:
                return True
        return False

    # ----- campfire / checkpoint -----
    def _update_rest_logic(self, dt):
        room = self.room
        for cx in room["campfires"]:
            seat = cx - 34
            if abs(self.px - seat) < 140:
                self.checkpoint = {"flow": self.flow_idx, "x": seat}
            if abs(self.px - seat) > 160 and cx - 34 == seat:
                pass
        if self.rest_state is None:
            if self.px is not None and not self.rest_lock and self.hp < self.MAX_HP and self.grounded and self.py <= self.FLOOR + 1:
                for cx in room["campfires"]:
                    seat = cx - 34
                    if abs(self.px - seat) < 70:
                        self.rest_state = "sitting_down"
                        self.rest_t = 0
                        self.rest_heal = 0
                        self.facing = 1
                        self.move_left = self.move_right = False
                        self._notice("Beristirahat... HP dipulihkan", 2.0)
                        break
            far = all(abs(self.px - (cx - 34)) > 170 for cx in room["campfires"]) if room["campfires"] else True
            if far:
                self.rest_lock = False
            return
        # sedang istirahat
        bench_x = None
        for cx in room["campfires"]:
            if abs(self.px - (cx - 34)) < 170:
                bench_x = cx - 34
        if bench_x is None:
            self.rest_state = None
            return
        self.rest_t += dt
        if self.rest_state == "sitting_down":
            self.px += (bench_x - self.px) * min(1.0, dt * 10)
            if self.rest_t >= 0.4:
                self.px = bench_x
                self.rest_state = "seated"
                self.rest_t = 0
        elif self.rest_state == "seated":
            self.px = bench_x
            self.rest_heal += dt
            if self.rest_heal >= 0.55 and self.hp < self.MAX_HP:
                self.rest_heal = 0
                self.hp += 1
            if self.move_left or self.move_right:
                self._cancel_rest()
            elif self.hp >= self.MAX_HP and self.rest_t >= 0.5:
                self.rest_state = "standing_up"
                self.rest_t = 0
                self.rest_lock = True
        elif self.rest_state == "standing_up":
            if self.rest_t >= 0.35:
                self.rest_state = None
                self.rest_lock = True

    # ----- musuh -----
    def _update_enemies(self, dt):
        hidden = self._player_hidden()
        for e in self.enemies:
            if e["flash"] > 0:
                e["flash"] -= dt
            if not e["alive"]:
                e["death_t"] += dt
                continue
            k = e["kind"]
            if k == "soldier":
                self._ai_soldier(e, dt)
            elif k == "archer":
                self._ai_archer(e, dt)
            elif k == "guard":
                self._ai_guard(e, dt, hidden)
            elif k == "shade":
                self._ai_shade(e, dt)
            elif k == "general":
                self._ai_general(e, dt)
            elif k == "kael":
                self._ai_kael(e, dt)

    def _face_to(self, e):
        e["face"] = 1 if self.px > e["x"] else -1

    def _ai_soldier(self, e, dt):
        dx = self.px - e["x"]
        adx = abs(dx)
        dy = abs(self.py - e["y"])
        e["cd"] -= dt
        if e["fear"] > 0:
            e["fear"] -= dt
            e["face"] = -1 if dx > 0 else 1
            e["x"] += e["face"] * 140 * dt
            e["x"] = max(60, min(self.room["w"] - 60, e["x"]))
            e["walk"] += dt * 10
            e["state"] = "patrol"
            return
        st = e["state"]
        if st in ("patrol", "chase"):
            if adx < 380 and dy < 90 and self.px > 0:
                st = e["state"] = "chase"
            else:
                st = e["state"] = "patrol"
            if st == "chase":
                e["face"] = 1 if dx > 0 else -1
                if adx > 70:
                    e["x"] += e["face"] * 115 * dt
                    e["walk"] += dt * 10
                elif e["cd"] <= 0:
                    e["state"] = "windup"
                    e["t"] = 0.5
            else:
                a, b = e["patrol"]
                e["x"] += e["dir"] * 55 * dt
                e["walk"] += dt * 6
                if e["x"] > b:
                    e["dir"] = -1
                elif e["x"] < a:
                    e["dir"] = 1
                e["face"] = e["dir"]
        elif st == "windup":
            e["t"] -= dt
            if e["t"] <= 0:
                e["state"] = "swing"
                e["t"] = 0.2
                e["hit"] = False
        elif st == "swing":
            e["t"] -= dt
            fx = e["x"] + e["face"] * 40
            if not e["hit"] and abs(self.px - fx) < 55 and dy < 70:
                e["hit"] = True
                self.hurt(1, e["x"])
            if e["t"] <= 0:
                e["state"] = "recover"
                e["t"] = 0.5
                e["cd"] = 0.8
        elif st == "recover":
            e["t"] -= dt
            if e["t"] <= 0:
                e["state"] = "chase"

    def _ai_archer(self, e, dt):
        e["cd"] -= dt
        if e["fear"] > 0:
            e["fear"] -= dt
            e["state"] = "patrol"
            return
        adx = abs(self.px - e["x"])
        dy = self.py - e["y"]
        if e["state"] == "patrol":
            if adx < 700 and -80 < dy < 320:
                self._face_to(e)
                if e["cd"] <= 0:
                    e["state"] = "aim"
                    e["t"] = 0.55
        elif e["state"] == "aim":
            e["t"] -= dt
            self._face_to(e)
            if e["t"] <= 0:
                e["state"] = "patrol"
                e["cd"] = 2.1
                self.projs.append({"kind": "arrow", "owner": "enemy", "x": e["x"] + e["face"] * 30, "y": e["y"] + 52,
                                   "vx": 470 * e["face"], "vy": 0, "w": 50, "h": 14, "dmg": 1, "life": 2.5,
                                   "flip": e["face"] < 0})

    def _guard_sees(self, e, hidden):
        """Penjaga hanya melihat ke arah depannya, dan tidak melihat yang berada
        jauh di atas/bawahnya (misalnya di pijakan tinggi) atau yang bersembunyi di bayangan."""
        dx = self.px - e["x"]
        if abs(self.py - e["y"]) >= 90:
            return False
        if abs(dx) < 55:
            return True
        return abs(dx) < 280 and (dx > 0) == (e["face"] > 0) and not hidden

    def _ai_guard(self, e, dt, hidden):
        if e["state"] == "alert":
            e["t"] -= dt
            if self._guard_sees(e, hidden):
                e["lost"] = 0.0
            else:
                e["lost"] = e.get("lost", 0.0) + dt
                if e["lost"] > 0.3:          # pemain lolos: masuk bayangan / naik / menjauh
                    e["state"] = "patrol"
                    self.fx.append({"k": "burst", "x": e["x"], "y": e["y"] + 110, "t": 0.0, "dur": 0.3, "col": (0.7, 0.7, 0.8)})
                    return
            if e["t"] <= 0 and not self.game_over:
                self.game_over = "TERTANGKAP!"
            return
        a, b = e["patrol"]
        e["x"] += e["dir"] * 60 * dt
        e["walk"] += dt * 6
        if e["x"] > b:
            e["dir"] = -1
        elif e["x"] < a:
            e["dir"] = 1
        e["face"] = e["dir"]
        if self.invuln <= 0 and self._guard_sees(e, hidden):
            e["state"] = "alert"
            e["t"] = 1.0
            e["lost"] = 0.0
            self.fx.append({"k": "burst", "x": e["x"], "y": e["y"] + 110, "t": 0.0, "dur": 0.4, "col": (1, 0.3, 0.3)})

    def _ai_shade(self, e, dt):
        e["t"] += dt
        dx = self.px - e["x"]
        dy = (self.py + 50) - e["y"]
        dist = math.hypot(dx, dy)
        if e["fear"] > 0:
            e["fear"] -= dt
            e["x"] -= dx / max(dist, 1) * 170 * dt
            e["y"] -= dy / max(dist, 1) * 120 * dt
            e["y"] = max(self.FLOOR + 10, e["y"])
            e["face"] = -1 if dx > 0 else 1
            return
        if dist < 520:
            e["x"] += dx / max(dist, 1) * 92 * dt
            e["y"] += dy / max(dist, 1) * 70 * dt
            e["face"] = 1 if dx > 0 else -1
        e["y"] = max(self.FLOOR + 6, e["y"] + math.sin(e["t"] * 3) * 20 * dt)
        if abs(self.px - e["x"]) < 40 and abs((self.py + 44) - (e["y"] + 20)) < 56:
            self.hurt(1, e["x"])

    # ----- Jenderal -----
    def _ai_general(self, e, dt):
        dx = self.px - e["x"]
        adx = abs(dx)
        e["cd"] -= dt
        st = e["state"]
        if st == "idle":
            e["face"] = 1 if dx > 0 else -1
            if adx > 95:
                e["x"] += e["face"] * 95 * dt
                e["walk"] += dt * 7
            if e["cd"] <= 0:
                if adx < 230 and random.random() < 0.6:
                    e["state"], e["t"] = "wind_slam", 0.7
                else:
                    e["state"], e["t"] = "wind_charge", 0.65
                    e["dir"] = e["face"]
        elif st == "wind_slam":
            e["t"] -= dt
            if e["t"] <= 0:
                e["state"], e["t"], e["hit"] = "slam", 0.28, False
                self.shake_t = 0.3
                d = e["face"]
                self.projs.append({"kind": "shock", "owner": "enemy", "x": e["x"] + d * 80, "y": self.FLOOR + 20,
                                   "vx": 380 * d, "vy": 0, "w": 60, "h": 40, "dmg": 1, "life": 2.2, "flip": d < 0})
        elif st == "slam":
            e["t"] -= dt
            if not e["hit"] and abs(self.px - (e["x"] + e["face"] * 70)) < 105 and self.py < self.FLOOR + 100:
                e["hit"] = True
                self.hurt(2, e["x"])
            if e["t"] <= 0:
                e["state"], e["t"] = "recover", 0.8
        elif st == "wind_charge":
            e["t"] -= dt
            if e["t"] <= 0:
                e["state"], e["t"], e["hit"] = "charge", 0.65, False
        elif st == "charge":
            e["t"] -= dt
            e["x"] += e["dir"] * 520 * dt
            e["walk"] += dt * 14
            if not e["hit"] and abs(self.px - e["x"]) < 62 and self.py < self.FLOOR + 110:
                e["hit"] = True
                self.hurt(2, e["x"])
            lo, hi = 900, self.room["w"] - 160
            if e["x"] < lo or e["x"] > hi:
                e["x"] = max(lo, min(hi, e["x"]))
                e["t"] = 0
            if e["t"] <= 0:
                e["state"], e["t"] = "recover", 0.9
        elif st == "recover":
            e["t"] -= dt
            if e["t"] <= 0:
                e["state"], e["cd"] = "idle", 0.45

    # ----- Kael -----
    def _ai_kael(self, e, dt):
        e["cd"] -= dt
        dx = self.px - e["x"]
        adx = abs(dx)
        enr = e["hp"] <= e["maxhp"] * 0.45 and e["state"] != "down"
        if enr and e["phase"] == 1:
            e["phase"] = 2
            self._notice("Kael mengamuk!", 2.0)
            self.flash_col, self.flash_t = (1, 0.3, 0.3), 0.2
        spd = 1.35 if e["phase"] == 2 else 1.0
        st = e["state"]
        # gravitasi untuk lompatan
        if e["y"] > self.FLOOR or e["vy"] != 0:
            e["vy"] -= self.GRAVITY * dt
            e["y"] += e["vy"] * dt
            if e["y"] <= self.FLOOR:
                e["y"], e["vy"] = self.FLOOR, 0
                if st == "jump":
                    self.shake_t = 0.3
                    for d in (-1, 1):
                        self.projs.append({"kind": "shock", "owner": "enemy", "x": e["x"] + d * 40, "y": self.FLOOR + 20,
                                           "vx": 430 * d, "vy": 0, "w": 56, "h": 40, "dmg": 1, "life": 1.6, "flip": d < 0})
                    e["state"], e["t"] = "recover", 0.7
                    st = "recover"
        if st == "jump":
            step = 340 * dt
            e["x"] += max(-step, min(step, dx))
            e["face"] = 1 if dx > 0 else -1
        if st == "down":
            return
        if st == "idle":
            e["face"] = 1 if dx > 0 else -1
            want = 230
            if adx > want + 30:
                e["x"] += e["face"] * 110 * spd * dt
                e["walk"] += dt * 8
            elif adx < want - 90:
                e["x"] -= e["face"] * 95 * spd * dt
                e["walk"] += dt * 8
            e["x"] = max(900, min(self.room["w"] - 200, e["x"]))
            if e["cd"] <= 0:
                if adx < 150:
                    e["state"], e["t"], e["combo"] = "combo_wind", 0.38 / spd, (3 if e["phase"] == 2 else 2)
                else:
                    r = random.random()
                    if r < 0.38:
                        e["state"], e["t"] = "wind_dash", 0.5 / spd
                    elif r < 0.72:
                        e["state"], e["t"] = "wind_wave", 0.5 / spd
                    else:
                        e["state"] = "jump"
                        e["vy"] = 900
                        e["dir"] = e["face"]
        elif st == "wind_dash":
            e["t"] -= dt
            e["face"] = 1 if dx > 0 else -1
            if e["t"] <= 0:
                e["state"], e["t"], e["hit"] = "dash", 0.42, False
                e["dir"] = e["face"]
        elif st == "dash":
            e["t"] -= dt
            e["x"] += e["dir"] * 820 * dt
            if not e["hit"] and abs(self.px - e["x"]) < 55 and self.py < self.FLOOR + 100:
                e["hit"] = True
                self.hurt(2, e["x"])
            if e["x"] < 900 or e["x"] > self.room["w"] - 200:
                e["x"] = max(900, min(self.room["w"] - 200, e["x"]))
                e["t"] = 0
            if e["t"] <= 0:
                e["state"], e["t"] = "recover", 0.7 / spd
        elif st == "wind_wave":
            e["t"] -= dt
            e["face"] = 1 if dx > 0 else -1
            if e["t"] <= 0:
                self._kael_wave(e, 0)
                if e["phase"] == 2:
                    e["state"], e["t"], e["combo"] = "wave2", 0.4, 1
                else:
                    e["state"], e["t"] = "recover", 0.7
        elif st == "wave2":
            e["t"] -= dt
            if e["t"] <= 0:
                self._kael_wave(e, 1)
                e["state"], e["t"] = "recover", 0.6
        elif st == "combo_wind":
            e["t"] -= dt
            e["face"] = 1 if dx > 0 else -1
            if e["t"] <= 0:
                e["state"], e["t"], e["hit"] = "combo_hit", 0.2, False
        elif st == "combo_hit":
            e["t"] -= dt
            e["x"] += e["face"] * 120 * dt
            if not e["hit"] and abs(self.px - (e["x"] + e["face"] * 40)) < 62 and self.py < self.FLOOR + 90:
                e["hit"] = True
                self.hurt(1, e["x"])
            if e["t"] <= 0:
                e["combo"] -= 1
                if e["combo"] > 0:
                    e["state"], e["t"] = "combo_wind", 0.3 / spd
                else:
                    e["state"], e["t"] = "recover", 1.0
        elif st == "recover":
            e["t"] -= dt
            if e["t"] <= 0:
                e["state"] = "idle"
                e["cd"] = 0.6 if e["phase"] == 2 else 1.1

    def _kael_wave(self, e, high):
        d = e["face"]
        self.projs.append({"kind": "light_wave", "owner": "enemy", "x": e["x"] + d * 50, "y": self.FLOOR + (35 if not high else 95),
                           "vx": 460 * d, "vy": 0, "w": 56, "h": 70, "dmg": 1, "life": 2.6, "flip": d < 0})

    # ----- proyektil -----
    def _update_projs(self, dt):
        keep = []
        for p in self.projs:
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["life"] -= dt
            dead = p["life"] <= 0 or p["x"] < -50 or p["x"] > self.room["w"] + 50
            if not dead and p["owner"] == "player":
                for e in self.enemies:
                    if e["alive"] and e["kind"] != "guard" and abs(e["x"] - p["x"]) < e["w"] / 2 + p["w"] / 2 \
                            and e["y"] - 10 < p["y"] + p["h"] / 2 and e["y"] + e["h"] + 10 > p["y"] - p["h"] / 2:
                        self._hit_enemy(e, p["dmg"], 1 if p["vx"] > 0 else -1)
                        dead = True
                        break
            elif not dead:
                if abs(self.px - p["x"]) < self.PW / 2 + p["w"] / 2 - 6 and \
                        self.py - 6 < p["y"] + p["h"] / 2 and self.py + self.PH + 6 > p["y"] - p["h"] / 2 and p["kind"] != "shock_off":
                    self.hurt(p["dmg"], p["x"])
                    if p["kind"] == "arrow":
                        dead = True
            if not dead:
                for w in self.room["walls"]:
                    if not w["open"] and w["x"] < p["x"] < w["x"] + w["w"] and p["kind"] in ("dark_wave", "arrow"):
                        dead = True
            if not dead:
                keep.append(p)
        self.projs = keep

    # ----- NPC, pemicu, kamera -----
    def _update_npcs(self, dt):
        for n in self.npcs:
            if n["cower"] > 0:
                n["cower"] -= dt
            elif abs(self.px - n["x"]) < 220:
                n["cower"] = 0.5
        b = self.beggar
        if b:
            if b["state"] == "kneel" and not b["spoken"] and abs(self.px - b["x"]) < 260 and \
                    self._cond("cleared"):
                b["spoken"] = True
                self.after_talk = self._ask_choice
                self._talk(story.BEGGAR_LINES)
            if b["state"] == "run":
                b["x"] += 360 * dt
                if b["x"] > self.room["w"] + 100:
                    b["state"] = "gone"

    def _ask_choice(self):
        self.choice = {"opts": ["BUNUH", "AMPUNI"], "two": True}

    def _choose(self, what):
        if not self.choice:
            return
        self.choice = None
        b = self.beggar
        if what == "kill":
            b["state"] = "dead"
            self.fx.append({"k": "burst", "x": b["x"], "y": self.FLOOR + 40, "t": 0.0, "dur": 0.45, "col": (0.9, 0.2, 0.2), "big": True})
            self.shake_t = 0.2
            self._notice("Tidak ada ampun.", 2.5)
        else:
            b["state"] = "run"
            self.story["spared"] = True
            self._notice("Kau membiarkannya pergi.", 2.5)
        self.flags["choice_done"] = True

    def _update_triggers(self):
        for t in self.room["triggers"]:
            if t["done"] or self.px < t["x"]:
                continue
            t["done"] = True
            if t.get("unlock"):
                self.unlocked[t["unlock"]] = True
            if t.get("flag"):
                self.flags[t["flag"]] = True
            if t.get("notice"):
                self._notice(t["notice"], 3.5)
            for d in t.get("spawn", []):
                self.enemies.append(self._make_enemy(d))
            if t.get("lines"):
                self._talk(t["lines"])
        for n in self.npcs:
            if not n["spoken"] and abs(self.px - n["x"]) < 170:
                n["spoken"] = True
                self._talk(n["lines"])
                break

    def _update_camera(self, dt):
        W = self.width
        target = self.px - W * 0.42
        target = max(0, min(target, self.room["w"] - W))
        self.cam_x += (target - self.cam_x) * min(1.0, dt * 6)

    # =============================================================
    # GAME OVER / ULANG
    # =============================================================
    def retry(self):
        if not self.game_over:
            return
        x = self.room["start"]
        if self.checkpoint and self.checkpoint.get("flow") == self.flow_idx:
            x = self.checkpoint["x"]
        self.game_over = None
        self.hp = self.MAX_HP
        self.px = x
        self.py = self.FLOOR
        self.pvx = self.pvy = self.kb = 0
        self.invuln = 1.5
        self.rest_state = None
        self.rest_lock = False
        self.projs = []
        self.move_left = self.move_right = False
        for e in self.enemies:
            if not e["alive"]:
                continue
            e["fear"] = 0
            if e["kind"] in ("guard",):
                e["state"] = "patrol"
                e["x"] = e["home_x"]
            elif e["kind"] in ("general", "kael"):
                e["hp"] = e["maxhp"]
                e["state"] = "idle"
                e["x"] = e["home_x"]
                e["y"] = self.FLOOR
                e["vy"] = 0
                e["cd"] = 1.5
                e["phase"] = 1
            elif e["state"] not in ("patrol",):
                e["state"] = "patrol"
        self.cam_x = max(0, min(self.px - self.width * 0.42, self.room["w"] - self.width))

    # =============================================================
    # CUTSCENE
    # =============================================================
    def _start_cutscene(self, cid):
        self.mode = "cutscene"
        self.room = None
        self.dialog = None
        self.narr = None
        self.cs = {"ops": story.CUTSCENES[cid], "i": 0, "block": None, "timer": 0.0, "theme": "hall",
                   "actors": {}, "fade": 1.0, "fade_to": 1.0, "fade_rate": 0, "title": None,
                   "endtext": None, "id": cid}
        self._cs_run(0.0)

    def skip_cutscene(self):
        if self.mode != "cutscene":
            return
        self.dialog = None
        self.narr = None
        cs = self.cs
        cs["skip"] = True
        for _ in range(2000):
            if self.mode != "cutscene":
                break
            cs["block"] = None
            cs["timer"] = 0
            self._cs_run(0.0)
            if cs["i"] >= len(cs["ops"]) and not cs["block"]:
                break
        cs["skip"] = False

    def _update_cs(self, dt):
        cs = self.cs
        if not cs:
            return
        # fade
        if cs["fade"] != cs["fade_to"]:
            step = cs["fade_rate"] * dt
            if abs(cs["fade_to"] - cs["fade"]) <= step:
                cs["fade"] = cs["fade_to"]
            else:
                cs["fade"] += step if cs["fade_to"] > cs["fade"] else -step
        # aktor
        for a in cs["actors"].values():
            if a.get("dur", 0) > 0:
                a["t"] += dt
                k = min(1.0, a["t"] / a["dur"])
                a["x"] = a["x0"] + (a["tx"] - a["x0"]) * k
                a["dy"] = a["dy0"] + (a["tdy"] - a["dy0"]) * k
                if a.get("anim"):
                    a["spr"] = a["anim"][int(a["t"] / 0.2) % len(a["anim"])]
                if k >= 1.0:
                    a["dur"] = 0
        self._cs_run(dt)

    def _cs_run(self, dt):
        cs = self.cs
        skip = cs.get("skip")
        # blokir yang punya timer
        b = cs["block"]
        if b in ("wait", "flash", "title", "act", "fade"):
            cs["timer"] -= dt
            if b == "fade" and cs["fade"] != cs["fade_to"] and not skip:
                return
            if b == "act" and any(a.get("dur", 0) > 0 for a in cs["actors"].values()) and not skip:
                return
            if cs["timer"] > 0 and b in ("wait", "flash", "title") and not skip:
                if b == "title":
                    cs["title"] = cs["title"]
                return
            cs["block"] = None
            if b == "title":
                cs["title"] = None
        if cs["block"]:
            return
        guard = 0
        while cs["i"] < len(cs["ops"]) and not cs["block"] and guard < 500:
            guard += 1
            op = cs["ops"][cs["i"]]
            cs["i"] += 1
            self._cs_op(op, skip)
            if self.mode != "cutscene":
                return
        if cs["i"] >= len(cs["ops"]) and not cs["block"]:
            self._end_cutscene()

    def _cs_op(self, op, skip):
        cs = self.cs
        o = op["op"]
        if o == "bg":
            cs["theme"] = op["theme"]
        elif o == "actors":
            if "set" in op:
                cs["actors"] = {}
            for (aid, spr, x, flip) in op.get("set", []) + op.get("add", []):
                cs["actors"][aid] = {"spr": spr, "x": x, "x0": x, "tx": x, "dy": 0, "dy0": 0, "tdy": 0,
                                     "flip": flip, "dur": 0, "t": 0}
        elif o == "act":
            a = cs["actors"].get(op["id"])
            if a:
                if "spr" in op:
                    a["spr"] = op["spr"]
                if "flip" in op:
                    a["flip"] = op["flip"]
                a["anim"] = op.get("anim")
                a["x0"], a["dy0"] = a["x"], a["dy"]
                a["tx"] = op.get("x", a["x"])
                a["tdy"] = op.get("dy", a["dy"])
                dur = op.get("dur", 0)
                if dur > 0 and not skip:
                    a["dur"], a["t"] = dur, 0
                    cs["block"] = "act"
                    cs["timer"] = dur
                else:
                    a["x"], a["dy"], a["dur"] = a["tx"], a["tdy"], 0
        elif o == "say":
            if skip:
                return
            self.dialog = {"who": op["who"], "text": op["text"], "shown": 0.0}
            cs["block"] = "say"
        elif o == "narr":
            if skip:
                return
            self.narr = {"text": op["text"], "shown": 0.0}
            cs["block"] = "narr"
        elif o == "title":
            cs["title"] = (op["text"], op["sub"])
            if not skip:
                cs["block"] = "title"
                cs["timer"] = 2.6
            else:
                cs["title"] = None
        elif o == "fade":
            dur = op.get("dur", 0)
            cs["fade_to"] = op["to"]
            if dur <= 0 or skip:
                cs["fade"] = op["to"]
            else:
                cs["fade_rate"] = abs(op["to"] - cs["fade"]) / dur
                cs["block"] = "fade"
        elif o == "wait":
            if not skip:
                cs["block"] = "wait"
                cs["timer"] = op["dur"]
        elif o == "flash":
            self.flash_col, self.flash_t = op["color"], op["dur"]
            if not skip:
                cs["block"] = "flash"
                cs["timer"] = op["dur"] * 0.8
        elif o == "shake":
            self.shake_t = op["dur"]
        elif o == "call":
            if op["fn"] == "transform":
                self.skin = "dark"
                self.unlocked["sword"] = True
        elif o == "endtext":
            cs["endtext"] = op["text"]
            self.narr = {"text": op["text"], "shown": 0.0}
            cs["block"] = "narr" if not skip else None

    def _end_cutscene(self):
        self.cs = None
        self.dialog = None
        self.narr = None
        self.next_flow()
