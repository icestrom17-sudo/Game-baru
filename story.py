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
    ("room", "watchtower"),
    ("room", "village"),
    ("cs", "ch3_revelation"),
    ("room", "catacomb"),
    ("cs", "ch3_resolve"),
    ("room", "bridge"),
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
    "ch3_revelation": [
        {"op": "bg", "theme": "village"},
        {"op": "actors", "set": [
            ("aldric", "dark_idle", 0.22, False),
            ("morwen", "morwen_idle", 0.82, True),
        ]},
        {"op": "title", "text": "BAB 3", "sub": "RAHASIA DI BALIK MAHKOTA"},
        {"op": "fade", "to": 0.0, "dur": 1.0},
        {"op": "say", "who": "WARGA", "text": "Kael bukan hanya merebut tahta. Ia memerintahkan pasukannya membungkam siapa pun yang mengetahui rencananya."},
        {"op": "say", "who": "ALDRIC", "text": "Jadi semua ini lebih besar dari sekadar ambisi seorang pangeran."},
        {"op": "say", "who": "MORWEN", "text": "Di bawah kapel tua ada lorong menuju sisi dalam istana. Tapi tempat itu menyimpan sesuatu yang bahkan para raja tak berani sentuh."},
        {"op": "say", "who": "ALDRIC", "text": "Aku tidak membutuhkan peringatan. Tunjukkan jalannya."},
        {"op": "say", "who": "MORWEN", "text": "Ingat, Aldric. Kekuatan yang kau terima selalu meminta balasan."},
        {"op": "say", "who": "ALDRIC", "text": "Aku sudah kehilangan segalanya."},
        {"op": "narr", "text": "Namun jauh di dalam dirinya,\nAldric mulai merasakan bahwa kekuatan itu\ntidak pernah benar-benar gratis."},
        {"op": "fade", "to": 1.0, "dur": 0.9},
    ],
    "ch3_resolve": [
        {"op": "bg", "theme": "catacomb"},
        {"op": "actors", "set": [
            ("aldric", "dark_idle", 0.30, False),
            ("morwen", "morwen_idle", 0.78, True),
        ]},
        {"op": "fade", "to": 0.0, "dur": 0.8},
        {"op": "say", "who": "MORWEN", "text": "Lorong ini akan membawamu ke halaman belakang istana."},
        {"op": "say", "who": "ALDRIC", "text": "Setelah semua yang kulalui, tak ada gerbang yang bisa menghentikanku."},
        {"op": "say", "who": "MORWEN", "text": "Jangan salah mengira dendam sebagai keadilan. Kau masih bisa berhenti."},
        {"op": "say", "who": "ALDRIC", "text": "Berhenti sekarang berarti membiarkan pengkhianatan itu menang."},
        {"op": "narr", "text": "Aldric melangkah menuju istana.\nDi belakangnya, bayangan Morwen menghilang."},
        {"op": "fade", "to": 1.0, "dur": 0.9},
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
    # ---------------------------------------------------------- BAB 3: JEJAK PENGKHIANATAN
    "watchtower": {
        "name": "Menara Pengawas Tua", "theme": "watchtower", "w": 3900, "start": 160,
        "title": "BAB 3: JEJAK PENGKHIANATAN",
        "goals": [("cleared", "Kalahkan pasukan pengintai Kael"),
                  ("always", "Capai jalan menuju desa")],
        "platforms": [(850, 170, 180), (1750, 210, 220), (2750, 170, 180)],
        "props": [("campfire_1", 420, 0), ("crate", 1250, 0), ("crate", 2500, 0),
                   ("dead_tree", 230, 0), ("tower_ruin", 1000, 0), ("barrel", 1330, 0), ("dead_tree", 1560, 0),
                   ("rubble", 700, 0), ("dead_tree", 2080, 0), ("rubble", 2780, 0), ("dead_tree", 3080, 0),
                   ("tower_ruin", 3480, 0)]
                 + torches([650, 1450, 2250, 3200], 120),
        "campfires": [420],
        "enemies": [
            S("soldier_a", 1050, 900, 1250), S("soldier_a", 1550, 1400, 1800),
            S("soldier_a", 2350, 2200, 2600), S("soldier_a", 3000, 2800, 3300),
            A(1800, 210), A(2850, 170),
        ],
        "triggers": [
            {"x": 700, "once": True, "lines": [
                ("ALDRIC", "Jejak mereka masih baru. Kael mengirim pengintai untuk memastikan tak ada yang lolos."),
                ("ALDRIC", "Kalau mereka menjaga jalan ini, berarti ada sesuatu yang ingin disembunyikan.")
            ]},
            {"x": 2600, "once": True, "lines": [
                ("PRAJURIT", "Kami diperintahkan membakar catatan lama! Jangan biarkan dia mendekat!"),
                ("ALDRIC", "Catatan apa? Apa yang sebenarnya Kael sembunyikan?")
            ]},
        ],
        "exit": {"x": 3820, "open_when": "cleared"},
    },
    # ---------------------------------------------------------- BAB 3: JALAN BAWAH TANAH
    "catacomb": {
        "name": "Katakomba Kapel Tua", "theme": "catacomb", "w": 3900, "start": 150,
        "title": "KATAKOMBA KAPEL TUA",
        "goals": [("wall_open:cat_gate", "Temukan dan aktifkan dua tuas kuno"),
                  ("cleared", "Kalahkan penjaga lorong"),
                  ("always", "Keluar melalui lorong rahasia")],
        "walls": [{"id": "cat_gate", "x": 3500, "w": 55, "h": 260, "sprite": "gate"}],
        "platforms": [(950, 145, 160), (1450, 215, 280), (2250, 150, 170), (2750, 215, 250)],
        "props": [("campfire_1", 500, 0), ("crate", 600, 0), ("crate", 1850, 0), ("crate", 3100, 0),
                   ("tombstone", 280, 0), ("skull_pile", 780, 0), ("candle_1", 880, 0), ("coffin", 1250, 0),
                   ("candle_1", 1500, 0), ("skull_pile", 1700, 0), ("coffin", 2050, 0), ("candle_1", 2400, 0),
                   ("skull_pile", 2500, 0), ("tombstone", 2900, 0), ("candle_1", 3000, 0), ("coffin", 3700, 0)]
                 + torches([350, 1100, 2050, 2600, 3300]),
        "interacts": [
            {"kind": "lever", "x": 800, "id": "C1", "label": "AKTIFKAN TUAS 1"},
            {"kind": "lever", "x": 3200, "id": "C2", "label": "AKTIFKAN TUAS 2"},
        ],
        "levers_open": {"wall": "cat_gate", "need": ["C1", "C2"]},
        "campfires": [500],
        "enemies": [
            S("soldier_b", 1300, 1100, 1550), S("soldier_b", 2450, 2250, 2700),
            S("soldier_b", 2950, 2800, 3200),
        ],
        "triggers": [
            {"x": 1750, "once": True, "lines": [
                ("ALDRIC", "Lambang kerajaan... lorong ini dibangun jauh sebelum Eldoria berdiri."),
                ("ALDRIC", "Apa yang disembunyikan para raja di bawah kapel?")
            ]},
        ],
        "exit": {"x": 3780, "open_when": "wall_open:cat_gate"},
    },
    # ---------------------------------------------------------- BAB 3: JALAN MENUJU ISTANA
    "bridge": {
        "name": "Jembatan Menuju Istana", "theme": "bridge", "w": 4100, "start": 150,
        "title": "JEMBATAN TERAKHIR",
        "goals": [("cleared", "Kalahkan pasukan terakhir Kael"),
                  ("always", "Seberangi jembatan menuju istana")],
        "walls": [{"id": "bridge_gate", "x": 3900, "w": 50, "h": 280, "sprite": "gate", "open_when": "cleared"}],
        "platforms": [(900, 180, 190), (1900, 220, 190), (2900, 180, 190)],
        "props": [("campfire_1", 350, 0), ("banner", 700, 150), ("banner", 1600, 150), ("banner", 2600, 150),
                   ("lamp_post_1", 480, 0), ("lamp_post_1", 1250, 0), ("lamp_post_1", 2200, 0),
                   ("lamp_post_1", 3200, 0), ("rubble", 1450, 0), ("barrel", 2700, 0), ("barrel", 2760, 0)],
        "campfires": [350],
        "enemies": [
            S("soldier_b", 1100, 900, 1350), S("soldier_b", 1700, 1500, 1950),
            S("soldier_b", 2450, 2250, 2700), S("soldier_b", 3150, 2950, 3400),
            A(1900, 220), A(3000, 180),
        ],
        "triggers": [
            {"x": 500, "once": True, "lines": [
                ("PRAJURIT", "Aldric! Kael memerintahkan kami menghentikanmu!"),
                ("ALDRIC", "Kalian masih punya kesempatan untuk menyingkir."),
                ("PRAJURIT", "Kami tak bisa melawan perintah raja!")
            ]},
        ],
        "exit": {"x": 4000, "open_when": "wall_open:bridge_gate"},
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
