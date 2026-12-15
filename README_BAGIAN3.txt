DARK KNIGHT V4 - TEKSTUR LENGKAP (Bagian 1 + 2 + 3)
===================================================
Zip ini mencakup SEMUA bagian. Cukup pakai yang ini.

Isi tekstur (430 gambar pixel art):
- 12 tema dunia unik (langit, latar jauh, latar dekat, lantai, platform)
- 11 hazard bertekstur (sebagian animasi)
- 12 boss unik x 7 pose
- Musuh khas tiap dunia: prajurit (sold_<dunia>), pemanah (arch_<dunia>),
  bayangan (shade_<tema>)
- Semua sprite lama (pemain, NPC, prop, efek, UI)

Perubahan kode (game.py TIDAK diubah):
- story.py   : tema tiap dunia + skin prajurit/pemanah per dunia
- render.py  : hazard bertekstur, sprite boss per gaya, skin musuh per dunia,
               bayangan per tema, dan pemuat tekstur "malas" (LazyTex)

Optimasi:
- LazyTex: PNG dimuat hanya saat dipakai -> game mulai lebih cepat, memori hemat.
- gen_textures.py otomatis membuang tema yang tak dipakai story.py
  (bridge, catacomb, gate, watchtower).
- PNG disimpan dengan optimize (tanpa mengubah gambar).
- Semua cadangan tetap ada: jika sebuah tekstur hilang, game memakai sprite/gambar lama.

Membuat ulang tekstur:  python gen_textures.py
