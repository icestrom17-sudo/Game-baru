"""
DATA CERITA: alur permainan, cutscene, dan ruangan.
Semua teks cerita ada di file ini, jadi mudah diubah tanpa menyentuh mesin game.
"""

# =================================================================
# ALUR LINEAR
# =================================================================
FLOW = [
    ("title", None),
    ("cs", "prolog"),
    ("cs", "ch1_betray"),
    ("room", "cell"),
    ("room", "corridor"),
    ("room", "sewer"),
    ("cs", "ch2_morwen"),
    ("room", "forest"),
    ("cs", "ch3_intro"),
    ("room", "village"),
    ("room", "gate"),
    ("room", "palace"),
    ("room", "arena"),
    ("cs", "ch4_throne"),
    ("room", "throne"),
    ("cs", "ending"),
    ("credits", None),
]

NAMES = {
    "ALDRIC": (0.55, 0.75, 1.0),
    "KAEL": (0.55, 0.65, 1.0),
    "RAJA": (1.0, 0.82, 0.35),
    "MORWEN": (0.55, 1.0, 0.8),
    "WARGA": (0.85, 0.75, 0.6),
    "PRAJURIT": (0.85, 0.5, 0.5),
    "JENDERAL": (0.9, 0.45, 0.45),
    "": (1, 1, 1),
}

# =================================================================
# CUTSCENE
#   bg      : ganti latar (tema)           actors : set semua aktor
#   act     : ubah/gerakkan aktor          say    : dialog
#   narr    : narasi                        title  : kartu judul bab
#   flash / shake / fade / wait / call / endtext
# aktor: (id, sprite, x_pecahan_layar, flip)   flip=True => menghadap kiri
# =================================================================
CUTSCENES = {
    "prolog": [
        {"op": "fade", "to": 1.0, "dur": 0.0},
        {"op": "bg", "theme": "hall"},
        {"op": "actors", "set": [
            ("king", "king_idle", 0.70, True),
            ("kael", "kael_idle", 0.26, False),
            ("aldric", "aldric_idle", 0.46, False),
        ]},
        {"op": "fade", "to": 0.0, "dur": 1.5},
        {"op": "narr", "text": "Di kerajaan Eldoria, kesatria terhebat adalah mereka yang setia...\nsampai pengkhianatan datang."},
        {"op": "say", "who": "RAJA", "text": "Sir Aldric, kau telah menumbangkan naga hitam dan menyelamatkan Eldoria."},
        {"op": "say", "who": "RAJA", "text": "Terimalah medali ini sebagai tanda kehormatan kerajaan."},
        {"op": "flash", "color": (1.0, 0.9, 0.5), "dur": 0.4},
        {"op": "say", "who": "ALDRIC", "text": "Hamba hanya menjalankan sumpah, Yang Mulia."},
        {"op": "say", "who": "KAEL", "text": "Kau selalu yang terbaik, kakak. Aku bangga padamu."},
        {"op": "fade", "to": 1.0, "dur": 1.0},
    ],
    "ch1_betray": [
        {"op": "bg", "theme": "dungeon"},
        {"op": "actors", "set": [
            ("king", "king_idle", 0.74, True),
            ("kael", "kael_idle", 0.28, False),
            ("aldric", "aldric_idle", 0.50, False),
        ]},
        {"op": "title", "text": "BAB 1", "sub": "PENGKHIANATAN"},
        {"op": "narr", "text": "Malam di benteng kerajaan.\nAldric dipanggil ke ruang rahasia."},
        {"op": "fade", "to": 0.0, "dur": 1.0},
        {"op": "say", "who": "RAJA", "text": "Aldric, mendekatlah. Ada hal rahasia yang harus kita bicarakan."},
        {"op": "say", "who": "ALDRIC", "text": "Hamba mendengarkan, Yang Mulia."},
        {"op": "act", "id": "kael", "x": 0.40, "dur": 0.8, "anim": ["kael_idle"]},
        {"op": "say", "who": "KAEL", "text": "Malam ini, semuanya berubah."},
        {"op": "act", "id": "kael", "spr": "kael_stab", "x": 0.43, "dur": 0.2},
        {"op": "act", "id": "aldric", "spr": "aldric_hurt"},
        {"op": "flash", "color": (1.0, 0.1, 0.1), "dur": 0.5},
        {"op": "shake", "dur": 0.5},
        {"op": "say", "who": "KAEL", "text": "Maaf, saudara... tapi tahta hanya untukku."},
        {"op": "say", "who": "ALDRIC", "text": "K-Kael...? Kenapa...?"},
        {"op": "act", "id": "aldric", "spr": "aldric_lie", "dur": 0.3},
        {"op": "wait", "dur": 0.8},
        {"op": "fade", "to": 1.0, "dur": 1.0},
        {"op": "narr", "text": "Aldric dibiarkan sekarat\ndi sel bawah tanah."},
    ],
    "ch2_morwen": [
        {"op": "bg", "theme": "forest"},
        {"op": "actors", "set": [("aldric", "aldric_lie", 0.40, False)]},
        {"op": "title", "text": "BAB 2", "sub": "KELAHIRAN DARK KNIGHT"},
        {"op": "narr", "text": "Hutan gelap di luar kerajaan.\nAldric nyaris tak bernapas."},
        {"op": "fade", "to": 0.0, "dur": 1.2},
        {"op": "actors", "add": [("morwen", "morwen_idle", 0.72, True)]},
        {"op": "say", "who": "MORWEN", "text": "Kesatria yang malang... mereka membuangmu seperti sampah."},
        {"op": "say", "who": "MORWEN", "text": "Dunia ini tidak adil. Ambil kekuatan ini... dan balas dendam."},
        {"op": "say", "who": "ALDRIC", "text": "Kekuatan... apa pun... asal Kael membayar semuanya."},
        {"op": "act", "id": "morwen", "spr": "morwen_cast"},
        {"op": "flash", "color": (0.7, 0.3, 1.0), "dur": 0.9},
        {"op": "shake", "dur": 0.9},
        {"op": "call", "fn": "transform"},
        {"op": "act", "id": "aldric", "spr": "dark_idle", "x": 0.42},
        {"op": "say", "who": "MORWEN", "text": "Bangkitlah... Dark Knight."},
        {"op": "narr", "text": "Dari abu pengkhianatan,\nDark Knight lahir."},
        {"op": "fade", "to": 1.0, "dur": 1.0},
    ],
    "ch3_intro": [
        {"op": "bg", "theme": "village"},
        {"op": "actors", "set": [("aldric", "dark_idle", 0.30, False)]},
        {"op": "title", "text": "BAB 3", "sub": "JALAN BALAS DENDAM"},
        {"op": "fade", "to": 0.0, "dur": 1.2},
        {"op": "say", "who": "ALDRIC", "text": "Kael... aku datang untukmu."},
        {"op": "say", "who": "ALDRIC", "text": "Tapi pertama, para pengikutmu akan jatuh. Satu per satu."},
        {"op": "fade", "to": 1.0, "dur": 0.8},
    ],
    "ch4_throne": [
        {"op": "bg", "theme": "throne"},
        {"op": "actors", "set": [
            ("throne", "throne", 0.72, False),
            ("kael", "kaelk_idle", 0.70, True),
            ("aldric", "dark_idle", 0.22, False),
        ]},
        {"op": "title", "text": "BAB 4", "sub": "KONFRONTASI TERAKHIR"},
        {"op": "fade", "to": 0.0, "dur": 1.2},
        {"op": "say", "who": "KAEL", "text": "Kau seharusnya sudah mati, saudara."},
        {"op": "say", "who": "ALDRIC", "text": "Aku sudah mati. Yang berdiri di sini... adalah bayanganmu."},
        {"op": "say", "who": "KAEL", "text": "Kalau begitu, kuantar kau kembali ke kuburmu!"},
        {"op": "act", "id": "kael", "spr": "kaelk_windup", "x": 0.58, "dur": 0.4},
        {"op": "flash", "color": (1, 1, 1), "dur": 0.3},
        {"op": "fade", "to": 1.0, "dur": 0.5},
    ],
    "ending": [
        {"op": "bg", "theme": "throne"},
        {"op": "actors", "set": [
            ("throne", "throne", 0.72, False),
            ("kael", "kaelk_kneel", 0.62, True),
            ("aldric", "dark_atk3", 0.46, False),
        ]},
        {"op": "fade", "to": 0.0, "dur": 0.3},
        {"op": "flash", "color": (1.0, 0.1, 0.1), "dur": 0.6},
        {"op": "shake", "dur": 0.6},
        {"op": "act", "id": "kael", "spr": "kaelk_lie", "dur": 0.3},
        {"op": "act", "id": "aldric", "spr": "dark_idle"},
        {"op": "narr", "text": "Aldric berdiri di atas tahta.\nDarah Kael menetes di lantai."},
        {"op": "actors", "add": [("morwen", "morwen_idle", 0.88, True)]},
        {"op": "say", "who": "MORWEN", "text": "Sekarang kau adalah raja... tapi apa yang tersisa darimu?"},
        {"op": "actors", "add": [("crown", "crown", 0.46, False)]},
        {"op": "act", "id": "crown", "dy": 150},
        {"op": "narr", "text": "Aldric menatap mahkota itu.\nLalu melemparkannya ke lantai."},
        {"op": "act", "id": "crown", "x": 0.54, "dy": 0, "dur": 0.5},
        {"op": "shake", "dur": 0.4},
        {"op": "wait", "dur": 0.8},
        {"op": "fade", "to": 1.0, "dur": 1.0},
        {"op": "bg", "theme": "burn"},
        {"op": "actors", "set": [("aldric", "dark_walk1", 0.10, False)]},
        {"op": "fade", "to": 0.0, "dur": 1.0},
        {"op": "act", "id": "aldric", "x": 1.15, "dur": 9.0, "anim": ["dark_walk1", "dark_walk2"]},
        {"op": "fade", "to": 1.0, "dur": 1.5},
        {"op": "endtext", "text": "Balas dendam sudah selesai.\nTapi cahaya di dalam dirinya...\ntelah padam selamanya.\n\nTHE END"},
    ],
}

# =================================================================
# RUANGAN
#  platforms : (x_kiri, y_atas, lebar)        walls : dinding solid
#  hides     : (x_kiri, lebar) bayangan tempat sembunyi
#  props     : (nama_sprite, x_tengah, y_bawah)   (y_bawah relatif lantai)
#  open_when : always | cleared | group_dead:G | flag:F | levers | wall_open:ID | choice_done
# =================================================================
SOLDIER_H = 88


def S(skin, x, a, b, **kw):
    d = {"kind": "soldier", "skin": skin, "x": x, "patrol": (a, b)}
    d.update(kw)
    return d


def A(x, y=0, **kw):
    d = {"kind": "archer", "skin": "archer", "x": x, "y": y}
    d.update(kw)
    return d


def G(x, a, b, **kw):
    d = {"kind": "guard", "skin": "guard", "x": x, "patrol": (a, b)}
    d.update(kw)
    return d


def SH(x, y, **kw):
    d = {"kind": "shade", "x": x, "y": y}
    d.update(kw)
    return d


def torches(xs, y=150):
    return [("torch", x, y) for x in xs]


ROOMS = {
    # ---------------------------------------------------------- BAB 1
    "cell": {
        "name": "Sel Bawah Tanah", "theme": "dungeon", "w": 1800, "start": 260, "chained": True,
        "title": "BAB 1: PENGKHIANATAN",
        "goals": [("flag:chain_broken", "Patahkan rantai yang membelenggumu"),
                  ("wall_open:bars", "Dobrak jeruji sel"),
                  ("always", "Keluar dari sel")],
        "walls": [{"id": "bars", "x": 880, "w": 40, "h": 230, "sprite": "bars"}],
        "props": [("chain_wall", 260, 100)] + torches([120, 600, 1150, 1500]) + [("crate", 1300, 0), ("crate", 1380, 0)],
        "interacts": [
            {"kind": "chain", "x": 260, "need": 10, "label": "PATAHKAN"},
            {"kind": "bars", "x": 810, "need": 6, "label": "DOBRAK", "req": "flag:chain_broken"},
        ],
        "enemies": [],
        "exit": {"x": 1740, "open_when": "wall_open:bars"},
        "talk_start": [("ALDRIC", "Ngh... rantai ini... aku harus keluar dari sini.")],
    },
    "corridor": {
        "name": "Lorong Penjara", "theme": "dungeon", "w": 3300, "start": 140,
        "goals": [("wall_open:g1", "Lewati penjaga: sembunyi di bayangan atau naik ke pijakan atas. Cari tuas gerbang"),
                  ("always", "Keluar lewat gerbang")],
        "walls": [{"id": "g1", "x": 3060, "w": 40, "h": 230, "sprite": "gate"}],
        "hides": [(560, 150), (1560, 150), (2460, 150)],
        "platforms": [(700, 125, 110), (820, 215, 610), (1430, 130, 120), (1580, 215, 640), (2250, 130, 120)],
        "props": torches([300, 1100, 1900, 2750]) + [("crate", 620, 0), ("crate", 1620, 0), ("crate", 2520, 0)],
        "interacts": [{"kind": "lever", "x": 2900, "id": "L1", "label": "TARIK TUAS", "opens": "g1"}],
        "enemies": [G(1050, 800, 1350), G(1950, 1750, 2300)],
        "exit": {"x": 3240, "open_when": "wall_open:g1"},
        "talk_start": [("ALDRIC", "Penjaga... aku tak punya senjata. Aku harus menyelinap."),
                       ("ALDRIC", "Mereka hanya melihat ke depan. Aku bisa bersembunyi di bayangan, atau memanjat pijakan di atas mereka.")],
    },
    "sewer": {
        "name": "Saluran Pembuangan", "theme": "dungeon", "w": 3100, "start": 140,
        "goals": [("wall_open:g2", "Tarik kedua tuas untuk membuka gerbang saluran"),
                  ("always", "Keluar ke hutan")],
        "walls": [{"id": "g2", "x": 2860, "w": 40, "h": 230, "sprite": "gate"}],
        "hides": [(480, 150), (1900, 150), (2500, 150)],
        "platforms": [(1250, 140, 110), (1400, 220, 360), (1790, 140, 110), (1930, 215, 560)],
        "props": torches([350, 1000, 1700, 2400]) + [("crate", 540, 0), ("crate", 1960, 0), ("crate", 2560, 0)],
        "interacts": [
            {"kind": "lever", "x": 560, "id": "A", "label": "TARIK TUAS A"},
            {"kind": "lever", "x": 2570, "id": "B", "label": "TARIK TUAS B"},
        ],
        "levers_open": {"wall": "g2", "need": ["A", "B"]},
        "enemies": [G(1550, 1150, 1850), G(2150, 1950, 2450)],
        "exit": {"x": 3040, "open_when": "wall_open:g2"},
    },
    # ---------------------------------------------------------- BAB 2
    "forest": {
        "name": "Hutan Gelap: Latihan", "theme": "forest", "w": 4500, "start": 200,
        "title": "BAB 2: KELAHIRAN DARK KNIGHT",
        "grant": ["sword"],
        "goals": [("group_dead:A", "Hancurkan 3 bayangan dengan PEDANG dan GELAP"),
                  ("flag:tele_ok", "Lewati duri gelap dengan TELEPORT"),
                  ("flag:aura_used", "Tekan AURA untuk menakuti bayangan"),
                  ("always", "Pergilah. Istana menunggu.")],
        "walls": [
            {"id": "b1", "x": 1900, "w": 50, "h": 330, "sprite": "gate", "open_when": "group_dead:A"},
            {"id": "b2", "x": 2500, "w": 50, "h": 330, "sprite": "gate"},
        ],
        "platforms": [(1100, 150, 150), (1500, 215, 150)],
        "props": [("campfire_1", 560, 0)] + torches([900, 2200, 3100, 3800], 120),
        "campfires": [560],
        "enemies": [SH(1100, 260, group="A"), SH(1450, 300, group="A"), SH(1750, 250, group="A")],
        "triggers": [
            {"x": 720, "once": True, "unlock": "wave",
             "notice": "Kemampuan baru: GELAP (serangan jarak jauh)",
             "lines": [("MORWEN", "Tekan PEDANG untuk menebas, dan GELAP untuk melepas serangan jarak jauh.")]},
            {"x": 2000, "once": True, "unlock": "tele", "notice": "Kemampuan baru: TELEPORT",
             "lines": [("MORWEN", "Duri gelap itu tak bisa ditembus. Tapi kau bisa berpindah menembusnya. Tekan TELEPORT.")]},
            {"x": 2650, "once": True, "flag": "tele_ok"},
            {"x": 3000, "once": True, "unlock": "aura", "notice": "Kemampuan baru: AURA KETAKUTAN",
             "spawn": [SH(3350, 330, group="C"), SH(3550, 280, group="C"), SH(3750, 340, group="C"), SH(3900, 260, group="C")],
             "lines": [("MORWEN", "Mereka akan datang. Tunjukkan aura ketakutanmu. Tekan AURA!")]},
        ],
        "exit": {"x": 4440, "open_when": "flag:aura_used"},
    },
    # ---------------------------------------------------------- BAB 3
    "village": {
        "name": "Desa Eldoria", "theme": "village", "w": 4800, "start": 160,
        "title": "BAB 3: JALAN BALAS DENDAM",
        "goals": [("cleared", "Habisi pengikut Kael"),
                  ("choice_done", "Temui prajurit yang gemetar di ujung desa"),
                  ("always", "Menuju istana")],
        "platforms": [(1900, 190, 220), (3250, 200, 220)],
        "props": ([("campfire_1", 440, 0), ("house1", 800, 0), ("house2", 1450, 0), ("house1", 2350, 0),
                   ("house2", 2900, 0), ("house1", 3700, 0), ("house2", 4250, 0)] + torches([600, 2100, 3500], 120)),
        "campfires": [440],
        "npcs": [
            {"skin": "villager1", "x": 1000, "lines": [("WARGA", "Sir Aldric...? Bukankah kau sudah mati?"),
                                                       ("WARGA", "Mata merah itu... Jangan mendekat!")]},
            {"skin": "villager2", "x": 1650, "lines": [("WARGA", "Pergi! Jangan sentuh anakku!")]},
            {"skin": "villager1", "x": 2600, "lines": [("WARGA", "Dulu kau pelindung kami. Sekarang kami takut padamu.")]},
            {"skin": "villager2", "x": 3350, "lines": [("WARGA", "Pengikut Kael merampok kami... tapi kau lebih menakutkan.")]},
        ],
        "enemies": [S("soldier_a", 1250, 1100, 1550), S("soldier_a", 2100, 1900, 2500), S("soldier_a", 2850, 2600, 3200),
                    S("soldier_a", 3500, 3300, 3900), A(2000, 190), A(3350, 200)],
        "beggar": {"x": 4350},
        "exit": {"x": 4740, "open_when": "choice_done"},
    },
    "gate": {
        "name": "Gerbang Istana", "theme": "gate", "w": 3700, "start": 160,
        "goals": [("cleared", "Bantai penjaga gerbang"), ("always", "Masuk ke istana")],
        "walls": [{"id": "cgate", "x": 3480, "w": 60, "h": 300, "sprite": "castle_gate", "open_when": "cleared"}],
        "platforms": [(1000, 200, 200), (2200, 200, 200)],
        "props": ([("campfire_1", 440, 0), ("banner", 1500, 160), ("banner", 2700, 160)] + torches([800, 1800, 2900], 120)),
        "campfires": [440],
        "enemies": [S("soldier_b", 1300, 1100, 1600), S("soldier_b", 1750, 1600, 2000), S("soldier_b", 2500, 2300, 2800),
                    S("soldier_b", 2950, 2800, 3300), S("soldier_b", 3250, 3100, 3400), A(1050, 200), A(2250, 200)],
        "triggers": [{"x": 900, "once": True, "lines": [("PRAJURIT", "Itu... Sir Aldric?! Bukannya kau sudah mati?!"),
                                                        ("ALDRIC", "Minggir. Aku tak ingin melukai rekan lamaku.")]}],
        "exit": {"x": 3650, "open_when": "wall_open:cgate"},
    },
    "palace": {
        "name": "Dalam Istana", "theme": "hall", "w": 4300, "start": 160,
        "goals": [("cleared", "Tumbangkan prajurit kerajaan"), ("always", "Menuju ruang latih")],
        "walls": [{"id": "pgate", "x": 4080, "w": 50, "h": 300, "sprite": "gate", "open_when": "cleared"}],
        "platforms": [(1200, 200, 200), (2400, 200, 200), (3300, 200, 200)],
        "props": ([("campfire_1", 440, 0), ("banner", 900, 160), ("banner", 1900, 160), ("banner", 2900, 160)]
                  + torches([700, 1700, 2700, 3700], 120)),
        "campfires": [440],
        "enemies": [S("soldier_b", 1100, 900, 1400), S("soldier_b", 1700, 1500, 1950), S("soldier_b", 2150, 1950, 2400),
                    S("soldier_b", 2800, 2600, 3050), S("soldier_b", 3150, 2950, 3400), S("soldier_b", 3700, 3500, 3950),
                    A(1250, 200), A(2450, 200), A(3350, 200)],
        "triggers": [{"x": 800, "once": True, "lines": [("PRAJURIT", "Kami dulu berlatih bersamamu, Aldric!"),
                                                        ("PRAJURIT", "Maafkan kami... perintah Raja Kael mutlak!")]}],
        "exit": {"x": 4250, "open_when": "wall_open:pgate"},
    },
    "arena": {
        "name": "Ruang Latih", "theme": "hall", "w": 2000, "start": 200,
        "goals": [("cleared", "Kalahkan Jenderal"), ("always", "Menuju ruang tahta")],
        "walls": [{"id": "agate", "x": 1900, "w": 50, "h": 300, "sprite": "gate", "open_when": "cleared"}],
        "props": [("banner", 500, 160), ("banner", 1500, 160)] + torches([300, 1000, 1700], 120),
        "enemies": [{"kind": "general", "skin": "general", "x": 1400}],
        "triggers": [{"x": 450, "once": True, "lines": [("JENDERAL", "Guru... kaulah yang melatihku memegang pedang."),
                                                        ("JENDERAL", "Tapi kini aku mengabdi pada Raja Kael. Maafkan aku!")]}],
        "exit": {"x": 1960, "open_when": "wall_open:agate"},
    },
    # ---------------------------------------------------------- BAB 4
    "throne": {
        "name": "Ruang Tahta", "theme": "throne", "w": 2100, "start": 200,
        "goals": [("flag:kael_down", "Kalahkan Sir Kael"), ("always", "Akhiri semuanya")],
        "props": [("throne", 1750, 0), ("banner", 600, 160), ("banner", 1200, 160)] + torches([400, 900, 1500], 120),
        "enemies": [{"kind": "kael", "skin": "kaelk", "x": 1300}],
        "interacts": [{"kind": "stab", "x": 1300, "label": "TUSUK", "hidden": True}],
        "exit": None,
    },
}

PLEA_LINES = [
    ("KAEL", "Cukup... cukup! Ampuni aku, saudaraku!"),
    ("KAEL", "Aku akan menyerahkan tahta ini. Kumohon... jangan bunuh aku."),
    ("ALDRIC", "Dulu aku juga memohon. Kau tak mendengar."),
]

BEGGAR_LINES = [
    ("PRAJURIT", "Ampun, Tuan Aldric! Aku hanya menuruti perintah!"),
    ("PRAJURIT", "Aku punya anak di rumah... kumohon, jangan bunuh aku!"),
]

CREDITS = (
    "DARK KNIGHT\n\n"
    "Cerita & Desain\nAlur Dark Knight\n\n"
    "Pembuatan Game & Pixel Art\nDibuat dengan Python + Kivy\n\n"
    "Terima kasih telah bermain."
)


# =================================================================
# KAMPANYE V4: DELAPAN KESATRIA, LIMA KUNCI, DAN TUJUH PENGKHIANAT
# =================================================================
# Setiap wilayah: 5 stage platforming -> safe zone -> boss.
# Mesin game lama tetap dipakai; ruangan dibangun dari komponen yang sudah didukung.
REGIONS = [
    ("skull", "Istana Tulang", "skull", "Raja Tengkorak", "KUNCI TULANG", ["shade","soldier","archer","soldier","shade"]),
    ("lava_dragon", "Gua Lava", "lava", "Naga Kepala Tiga", "KUNCI API", ["soldier","archer","shade","soldier","archer"]),
    ("crystal", "Labirin Kristal", "crystal", "Ular Kristal", "KUNCI KRISTAL", ["shade","archer","soldier","shade","archer"]),
    ("magma_golem", "Danau Magma", "magma", "Golem Batuan Magma", "KUNCI MAGMA", ["soldier","soldier","archer","shade","soldier"]),
    ("reaper", "Gerbang Terakhir", "reaper", "Malaikat Maut", "KUNCI JIWA", ["shade","archer","shade","soldier","archer"]),
    ("verdant", "Hutan Kerajaan", "verdant", "Sir Verdant", "SIGIL ALAM", ["soldier","shade","archer","soldier","shade"]),
    ("zephyr", "Menara Angin", "zephyr", "Sir Zephyr", "SIGIL ANGIN", ["archer","shade","archer","soldier","shade"]),
    ("volt", "Pembangkit Listrik Kuno", "volt", "Lady Volt", "SIGIL PETIR", ["shade","archer","soldier","archer","soldier"]),
    ("terra", "Tambang Bawah Tanah", "terra", "Sir Terra", "SIGIL TANAH", ["soldier","shade","soldier","archer","shade"]),
    ("aqua", "Kuil Air Suci", "aqua", "Lady Aqua", "SIGIL AIR", ["shade","archer","soldier","shade","archer"]),
    ("ignis", "Gunung Berapi", "ignis", "Sir Ignis", "SIGIL API", ["soldier","archer","shade","soldier","archer"]),
    ("lumen", "Kuil Cahaya Tertinggi", "lumen", "Lady Lumen", "SIGIL CAHAYA", ["archer","shade","soldier","archer","shade"]),
]
REGION_STAGE_NAMES = {
 "skull":["Lereng Tulang Menanjak","Jembatan Gantung Kerangka","Koridor Duri Tegak","Ruang Ayunan Tulang","Tangga Spiral Runtuh"],
 "lava_dragon":["Sungai Lava Mendatar","Dinding Panjat Panas","Jembatan Batu Runtuh","Ruang Loncatan Magma","Terowongan Angin Panas"],
 "crystal":["Lorong Cermin Menyesatkan","Platform Mengambang Bergeser","Ruang Cahaya Silau","Jalur Transparan","Labirin Pendek Berputar"],
 "magma_golem":["Pantai Magma Bergelombang","Jembatan Besi Panas","Dinding Loncat Ganda","Ruang Batu Jatuh","Jalan Sempit di Atas Jurang"],
 "reaper":["Jalan Jiwa Mengambang","Koridor Bayangan","Ayunan Rantai Besar","Ruang Tekanan Udara","Tangga Menuju Gerbang"],
 "verdant":["Jalan Setapak Hutan","Kanopi Pohon","Rawa Beracun","Jaring Laba-laba Raksasa","Lorong Akar Bergelombang"],
 "zephyr":["Lereng Berangin","Platform Terbang","Terowongan Angin Putar","Jembatan Tali Tinggi","Naik ke Puncak Menara"],
 "volt":["Lantai Bertegangan","Platform Magnet","Koridor Petir","Ruang Coil","Jalan Sempit Berarus"],
 "terra":["Terowongan Menurun","Ruang Runtuhan","Dinding Panjat Batu","Jembatan Kayu Rapuh","Lorong Gempa"],
 "aqua":["Saluran Air Dangkal","Platform Mengapung","Terowongan Bawah Air","Air Terjun Bertingkat","Kuil Tergenang"],
 "ignis":["Lereng Abu Panas","Jembatan Lava","Ruang Letusan Kecil","Dinding Panjat Berapi","Jalan Menuju Kawah"],
 "lumen":["Tangga Cahaya","Platform Suci Mengambang","Koridor Cermin Cahaya","Ruang Kolom Cahaya","Naik ke Puncak Kuil"],
}
HAZARD_HINTS = [
 "Platform runtuh dan musuh muncul dari bawah.",
 "Jalur sempit dengan pijakan bergerak dan serangan dari udara.",
 "Lorong vertikal, pijakan tinggi, serta jebakan berkala.",
 "Ayunan berbahaya dan platform yang berpindah.",
 "Jalur akhir dengan tekanan waktu dan satu musuh elite.",
]
FLOW = [("title", None), ("cs", "v4_prolog"), ("cs", "v4_betrayal"), ("cs", "v4_awakening")]
ROOMS = {}

def _platforms_for(key, si):
    """Layout platform unik per wilayah + index stage agar tidak boring."""
    # base horizontal progression
    layouts = {
        0: [  # lereng / entry
            [(520, 140, 160), (780, 210, 120), (1050, 160, 150), (1350, 240, 130), (1600, 180, 160)],
            [(480, 130, 140), (720, 250, 100), (980, 180, 140), (1280, 300, 110), (1520, 200, 150)],
            [(500, 150, 180), (850, 220, 90), (1100, 280, 120), (1400, 190, 160)],
            [(460, 120, 120), (700, 200, 140), (1000, 270, 100), (1250, 180, 150), (1550, 260, 120)],
            [(510, 160, 150), (800, 240, 110), (1080, 170, 160), (1380, 290, 100), (1620, 210, 140)],
        ],
        1: [  # tinggi / jembatan
            [(540, 180, 100), (750, 280, 90), (980, 200, 130), (1220, 320, 90), (1480, 240, 140)],
            [(500, 150, 120), (780, 300, 80), (1050, 220, 110), (1320, 340, 85), (1580, 250, 130)],
            [(560, 200, 110), (820, 270, 100), (1120, 190, 140), (1400, 310, 95), (1650, 220, 120)],
            [(480, 170, 130), (760, 290, 90), (1040, 210, 120), (1300, 330, 80), (1560, 240, 150)],
            [(530, 190, 100), (800, 260, 110), (1100, 300, 90), (1420, 200, 140), (1680, 270, 110)],
        ],
        2: [  # vertikal / multi-level
            [(500, 140, 120), (720, 230, 100), (720, 340, 90), (1050, 180, 140), (1300, 280, 110), (1550, 200, 130)],
            [(480, 160, 110), (750, 250, 90), (750, 360, 80), (1080, 200, 120), (1350, 300, 100), (1600, 220, 140)],
            [(520, 150, 130), (800, 240, 100), (800, 350, 85), (1120, 190, 130), (1400, 290, 95), (1650, 210, 120)],
            [(500, 170, 100), (780, 260, 110), (780, 370, 80), (1100, 210, 120), (1380, 310, 90), (1620, 230, 130)],
            [(540, 145, 120), (760, 235, 95), (760, 345, 85), (1060, 185, 140), (1320, 275, 105), (1580, 205, 125)],
        ],
        3: [  # ayunan / gap besar
            [(500, 150, 100), (820, 220, 80), (1150, 160, 100), (1480, 250, 90)],
            [(480, 180, 90), (850, 260, 75), (1200, 190, 95), (1520, 280, 85)],
            [(520, 140, 110), (880, 230, 70), (1180, 170, 100), (1500, 240, 90)],
            [(500, 160, 95), (860, 250, 80), (1220, 180, 90), (1550, 270, 80)],
            [(540, 155, 100), (900, 240, 75), (1250, 200, 95), (1580, 260, 85)],
        ],
        4: [  # final pressure
            [(500, 150, 140), (780, 230, 100), (1050, 310, 90), (1320, 200, 120), (1580, 280, 110)],
            [(480, 170, 120), (800, 250, 90), (1100, 330, 80), (1380, 210, 110), (1620, 290, 100)],
            [(520, 140, 130), (820, 220, 100), (1120, 300, 85), (1400, 190, 130), (1650, 270, 95)],
            [(500, 160, 110), (790, 240, 95), (1080, 320, 80), (1360, 200, 120), (1600, 280, 105)],
            [(540, 150, 125), (810, 235, 90), (1090, 305, 85), (1370, 195, 115), (1630, 265, 100)],
        ],
    }
    # region-specific bias
    extra = []
    if key in ("skull", "reaper"):
        extra = [(640, 320, 70), (1480, 340, 70)] if si % 2 == 0 else [(900, 360, 60)]
    elif key in ("lava_dragon", "magma_golem", "ignis"):
        extra = [(950, 140, 80), (1300, 140, 80)]  # low platforms near "lava"
    elif key == "crystal":
        extra = [(1000, 380, 90), (1400, 360, 80)]
    elif key == "zephyr":
        extra = [(700, 380, 70), (1200, 400, 70), (1500, 360, 70)]
    elif key == "aqua":
        extra = [(900, 130, 160), (1300, 130, 140)]
    elif key == "volt":
        extra = [(860, 300, 60), (1240, 300, 60)]
    elif key == "terra":
        extra = [(680, 200, 100), (1100, 180, 100)]
    elif key == "verdant":
        extra = [(600, 280, 90), (1450, 300, 90)]
    elif key == "lumen":
        extra = [(900, 340, 80), (1400, 320, 80)]
    base = list(layouts[si][si % 5])
    # buat sedikit unik per wilayah
    offset = (abs(hash(key)) % 7) * 12 - 30
    plats = []
    for x, y, w in base:
        plats.append((x + offset, y + (abs(hash(key + str(si))) % 5) * 4, w))
    plats.extend(extra)
    return plats

def _hazards_for(key, si):
    """Hazard unik berdasarkan tema wilayah."""
    hz = []
    if key in ("lava_dragon", "magma_golem", "ignis"):
        hz = [{"x": 700 + si*40, "w": 120, "type": "lava"},
              {"x": 1200, "w": 100, "type": "lava"}]
        if si >= 2:
            hz.append({"x": 950, "w": 80, "type": "lava_burst"})
    elif key in ("skull", "reaper"):
        hz = [{"x": 850, "w": 90, "type": "spikes"},
              {"x": 1400, "w": 90, "type": "spikes"}]
        if si % 2 == 1:
            hz.append({"x": 1100, "w": 70, "type": "bone_trap"})
    elif key == "crystal":
        hz = [{"x": 900, "w": 100, "type": "crystal"},
              {"x": 1350, "w": 80, "type": "crystal"}]
    elif key == "zephyr":
        hz = [{"x": 800, "w": 110, "type": "wind"},
              {"x": 1300, "w": 110, "type": "wind"}]
    elif key == "volt":
        hz = [{"x": 880, "w": 90, "type": "shock"},
              {"x": 1320, "w": 90, "type": "shock"}]
    elif key == "aqua":
        hz = [{"x": 750, "w": 130, "type": "water"},
              {"x": 1250, "w": 120, "type": "water"}]
    elif key == "terra":
        hz = [{"x": 900, "w": 100, "type": "quake"},
              {"x": 1400, "w": 90, "type": "quake"}]
    elif key == "verdant":
        hz = [{"x": 820, "w": 100, "type": "poison"},
              {"x": 1380, "w": 90, "type": "poison"}]
    elif key == "lumen":
        hz = [{"x": 950, "w": 90, "type": "light"},
              {"x": 1400, "w": 90, "type": "light"}]
    else:
        hz = [{"x": 1000, "w": 100, "type": "spikes"}]
    if si == 4:  # stage terakhir lebih padat
        hz.append({"x": 1600, "w": 80, "type": hz[0]["type"] if hz else "spikes"})
    return hz

for ri, (key, region, theme, bossname, reward, enemy_cycle) in enumerate(REGIONS):
    for si in range(5):
        rid = f"v4_{key}_{si+1}"
        x0 = 420 + si * 160
        kind = enemy_cycle[si]
        if kind == "shade":
            enemies = [SH(x0 + 80, 240 + si * 10, group="A"), SH(x0 + 420, 290 + si * 8, group="A")]
            if si >= 3:
                enemies.append(SH(x0 + 250, 340, group="A"))
        elif kind == "archer":
            enemies = [A(x0 + 60, 160 + si * 15, skin="arch_" + key), S("sold_" + key, x0 + 400, x0 + 300, x0 + 520)]
            if si >= 2:
                enemies.append(A(x0 + 550, 220, skin="arch_" + key))
        else:
            enemies = [
                S("sold_" + key, x0, x0 - 80, x0 + 140),
                S("sold_" + key, x0 + 380, x0 + 280, x0 + 500),
            ]
            if si >= 3:
                enemies.append(S("sold_" + key, x0 + 200, x0 + 120, x0 + 280))

        platforms = _platforms_for(key, si)
        props = torches([280, 900, 1550], 120)
        if key in ("skull", "reaper", "terra"):
            props += [("skull_pile", 610, 0), ("coffin", 1320, 0)]
        if key in ("lava_dragon", "magma_golem", "ignis"):
            props += [("rubble", 620, 0), ("torch_2", 1350, 0)]
        if key == "verdant":
            props += [("dead_tree", 650, 0), ("house1", 1320, 0)]
        if key == "zephyr":
            props += [("banner", 680, 150), ("banner", 1360, 150)]
        if key == "aqua":
            props += [("candle_1", 650, 0), ("candle_2", 1330, 0)]
        if key == "lumen":
            props += [("crown", 1390, 0)]
        if key == "volt":
            props += [("banner", 700, 140), ("crate", 1400, 0)]
        if key == "crystal":
            props += [("candle_1", 700, 0), ("candle_2", 1450, 0)]

        ROOMS[rid] = {
            "name": f"{region} — Stage {si+1}: {REGION_STAGE_NAMES[key][si]}",
            "theme": theme, "w": 1950, "start": 140,
            "title": f"{region.upper()} | STAGE {si+1}/5",
            "goals": [("cleared", f"Atasi rintangan dan kalahkan penjaga: {HAZARD_HINTS[si]}"),
                      ("always", "Teruskan perjalanan")],
            "platforms": platforms,
            "props": props,
            "hazards": _hazards_for(key, si),
            "campfires": [],
            "enemies": enemies,
            "exit": {"x": 1880, "open_when": "cleared"},
        }
        FLOW.append(("room", rid))

    safe_id = f"v4_{key}_safe"
    FLOW.append(("room", safe_id))
    ROOMS[safe_id] = {
        "name": f"Perkemahan Aman — {region}", "theme": theme, "w": 1100, "start": 150,
        "title": "ZONA AMAN — Api unggun memulihkan seluruh HP",
        "goals": [("always", "Istirahat, pulihkan HP, dan kunjungi pedagang sebelum bos")],
        "props": [("campfire_1", 360, 0), ("crate", 730, 0)] + torches([180, 900], 120),
        "campfires": [360],
        "interacts": [{"kind": "shop", "x": 760, "label": "PEDAGANG"}],
        "npcs": [{"skin": "villager1", "x": 760, "lines": [("PEDAGANG", "Persediaanmu akan menentukan apakah kau keluar hidup-hidup. Beli senjata & ramuan!")]}],
        "exit": {"x": 1040, "open_when": "always"},
    }

    boss_id = f"v4_{key}_boss"
    FLOW.append(("room", boss_id))
    if ri == 4:
        FLOW.append(("cs", "v4_return"))
    boss_hp = 42 + ri * 3
    # arena boss sedikit lebih luas + platform pendukung sesuai gaya
    boss_plats = []
    if key in ("zephyr", "crystal", "lumen", "volt"):
        boss_plats = [(450, 200, 120), (900, 260, 100), (1350, 200, 120)]
    elif key in ("lava_dragon", "magma_golem", "ignis"):
        boss_plats = [(500, 180, 100), (1200, 180, 100)]
    elif key in ("skull", "reaper"):
        boss_plats = [(600, 220, 90), (1100, 220, 90)]

    ROOMS[boss_id] = {
        "name": f"Boss: {bossname}", "theme": theme, "w": 1800, "start": 140,
        "title": f"BOSS: {bossname}",
        "goals": [("cleared", f"Kalahkan {bossname} dan rebut {reward}"), ("always", "Lanjutkan perjalanan")],
        "props": [("banner", 480, 150), ("throne", 1400, 0)] + torches([260, 900, 1550], 120),
        "platforms": boss_plats,
        "enemies": [{"kind": "general", "skin": "general", "x": 1280, "hp": boss_hp,
                     "name": bossname, "boss_style": key}],
        "exit": {"x": 1720, "open_when": "cleared"},
        "boss_reward": reward,
    }

FLOW += [("cs", "v4_ending"), ("credits", None)]

CUTSCENES.update({
 "v4_prolog":[
  {"op":"fade","to":1.0,"dur":0.0},{"op":"bg","theme":"hall"},
  {"op":"actors","set":[("aldric","aldric_idle",0.42,False),("kael","kael_idle",0.22,False),("king","king_idle",0.76,True)]},
  {"op":"fade","to":0.0,"dur":1.0},{"op":"title","text":"PROLOG","sub":"DELAPAN KESATRIA"},
  {"op":"narr","text":"Delapan kesatria elemen berdiri bersama demi melindungi Eldoria."},
  {"op":"say","who":"ALDRIC","text":"Beast of the End telah tumbang. Eldoria akhirnya aman."},
  {"op":"say","who":"KAEL","text":"Kita berhasil, saudara. Tak ada yang bisa memisahkan kita."},
  {"op":"narr","text":"Namun kemenangan itu menyimpan awal dari pengkhianatan."},
  {"op":"fade","to":1.0,"dur":1.0}],
 "v4_betrayal":[
  {"op":"bg","theme":"throne"},{"op":"actors","set":[("aldric","aldric_idle",0.48,False),("kael","kaelk_idle",0.22,False)]},
  {"op":"title","text":"CHAPTER 1","sub":"PENGKHIANATAN TUJUH KESATRIA"},
  {"op":"fade","to":0.0,"dur":0.8},
  {"op":"say","who":"ALDRIC","text":"Kalian memanggilku? Di mana Raja dan para penjaga?"},
  {"op":"say","who":"KAEL","text":"Lihat sekelilingmu, Aldric. Mereka semua sudah memilih pihak."},
  {"op":"say","who":"ALDRIC","text":"Kita bersumpah melindungi Eldoria bersama!"},
  {"op":"say","who":"KAEL","text":"Sumpah itu berakhir saat kau menjadi pahlawan yang dipuja semua orang."},
  {"op":"flash","color":(0.8,0.2,0.2),"dur":0.6},{"op":"shake","dur":0.7},
  {"op":"say","who":"ALDRIC","text":"Tujuh lawan satu... jadi inilah akhir persaudaraan kita."},
  {"op":"narr","text":"Tujuh elemen menghantam Aldric. Tubuhnya runtuh, jiwanya terlempar ke Dunia Bawah."},
  {"op":"fade","to":1.0,"dur":1.0}],
 "v4_awakening":[
  {"op":"bg","theme":"dungeon"},{"op":"actors","set":[("aldric","aldric_lie",0.42,False),("morwen","morwen_idle",0.76,True)]},
  {"op":"title","text":"CHAPTER 2","sub":"KEBANGKITAN DI DUNIA BAWAH"},
  {"op":"fade","to":0.0,"dur":1.0},
  {"op":"narr","text":"Di tepi Sungai Jiwa, Aldric mendengar bisikan dari balik kabut."},
  {"op":"say","who":"MORWEN","text":"Untuk kembali ke permukaan, kau harus mengumpulkan lima kunci dari para penjaga."},
  {"op":"say","who":"ALDRIC","text":"Aku akan kembali. Mereka akan menjawab semua pengkhianatan ini."},
  {"op":"say","who":"MORWEN","text":"Kekuatan gelap akan membantumu. Namun setiap kekuatan meminta harga."},
  {"op":"call","fn":"transform"},{"op":"act","id":"aldric","spr":"dark_idle","x":0.42},
  {"op":"narr","text":"Dark Knight terlahir. Lima kunci akan membuka jalan pulang."},
  {"op":"fade","to":1.0,"dur":0.8}],
 "v4_return":[
  {"op":"bg","theme":"dungeon"},{"op":"actors","set":[("aldric","dark_idle",0.42,False),("morwen","morwen_idle",0.76,True)]},
  {"op":"title","text":"CHAPTER 4","sub":"KEMBALI KE PERMUKAAN"},
  {"op":"fade","to":0.0,"dur":0.8},
  {"op":"say","who":"MORWEN","text":"Lima kunci telah terkumpul. Gerbang jiwa terbuka. Jalanmu kembali ke Eldoria."},
  {"op":"say","who":"ALDRIC","text":"Aku akan menemui tujuh pengkhianat itu. Tak seorang pun akan lolos."},
  {"op":"narr","text":"Aldric melangkah kembali ke permukaan. Kini, perburuan dimulai."},
  {"op":"fade","to":1.0,"dur":0.8}],
 "v4_ending":[ 
  {"op":"bg","theme":"throne"},{"op":"actors","set":[("aldric","dark_idle",0.44,False)]},
  {"op":"title","text":"CHAPTER 5","sub":"LEGENDA DARK KNIGHT"},
  {"op":"fade","to":0.0,"dur":0.8},
  {"op":"narr","text":"Ketujuh kesatria telah tumbang. Delapan kursi elemen kini kosong."},
  {"op":"say","who":"ALDRIC","text":"Aku telah membalas semuanya... tetapi tak ada kemenangan yang tersisa."},
  {"op":"narr","text":"Aldric meninggalkan Eldoria. Kerajaan mengenangnya sebagai kesatria yang dikhianati dan tidak pernah memaafkan."},
  {"op":"fade","to":1.0,"dur":1.2}],
})
