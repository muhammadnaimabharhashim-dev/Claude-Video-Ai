# minimal — video ayat gaya minimalis (1080x1920)

Gaya: latar gelap (#111) / krim berselang, teks Playfair Display keluar satu-satu perkataan dengan
SATU perkataan kunci warna merah, header kecil `SURAH X · ayat` kiri atas, figura lidi putih/hitam
dengan prop ringkas atas garisan tanah, kotak petikan ayat (latar kelabu, bar merah kiri), dan kad
penutup (ayat italik di tengah + garis merah + header). Senyap (trek audio kosong) — Naim tambah
suara sendiri / bunyi dalam TikTok. Contoh lengkap: `examples/az_zumar.json`.

## Setup (sekali, ~1 min)
    bash setup.sh          # pycairo + font Playfair Display; mesti cetak "setup ok"

## Render
    python3 minimal.py story.json --stills   # out/<file>/stills.jpg — satu frame setiap babak
    python3 minimal.py story.json            # out/<file>/<file>.mp4 (render ~15 s)
    python3 minimal.py story.json --audio suara.m4a   # campur suara (masa video tak berubah)

## Format story.json
    {"file": "Video_AdDuha_93-3",               # nama fail, tiada ruang
     "header": "SURAH AD-DUHA · 93:3",          # ambil tepat dari ayat.json
     "scenes": [ {babak}, ... ]}

Babak biasa:
- `bg`: "dark" | "cream"  — selang-seli supaya ada ritma (jangan 3 babak sama berturut).
- `text`: ayat pendek (≤ 10 perkataan, max 3 baris). Tanda perkataan kunci dengan `*kata*`
  (boleh beberapa perkataan: `*dosa-dosa semuanya.*`). Satu kunci sahaja setiap babak.
- `small`: true → teks kecil (untuk "Tapi dengar apa Allah firman dalam Surah X.") — guna bersama `quote`.
- `quote`: terjemahan ayat (TEPAT dari ayat.json, boleh tanda satu `*kata*` merah). Keluar dalam kotak.
- `dur`: saat minimum (biasanya tak perlu; masa dikira automatik ikut bilangan perkataan).
- `figure`: satu figura, atau `figures`: [..] untuk 2–3 orang.
  - `pose`: stand | tunduk | doa | sit | duduk | sujud | fall
  - `x`: kedudukan relatif tengah (default -110; julat selamat -300..300)
  - `to` + `at` (+`dur`): tukar pose dalam babak, cth `{"pose":"tunduk","to":"stand","at":3}`
  - `walk`: `{"from":-260,"to":-60,"dur":2}` — berjalan
  - `red`: true (figura merah — cth orang lain/anak), `flip`: true (menghadap kiri), `scale`: 0.7 (budak)
- `props`: senarai di belakang figura; `front`: di depan figura. Setiap prop `{"type":..., "x":...}`:
  - stones `n` 1–8, `mode` grow|full|vanish (+`at`)  — beban / dosa
  - mat `glow` 0/1 — sejadah
  - door `mode` closed|open|lit|close (+`at`) — pintu (taubat, rumah, peluang)
  - heart `h`, `size`, `broken`, `beat`
  - hourglass `run` true/false, `level` — masa / umur
  - phone `h` (tinggi dari tanah, 150 = di tangan) — telefon bercahaya
  - book `open`, `dust` — Al-Quran (merah); `open` buka dengan cahaya
  - moon / sun (`rise`) `h`=tinggi — malam / pagi
  - clock `speed`, `h` — masa berlalu
  - rain `h` — awan hujan (sedih/ujian)
  - plant `grow`, `flower` — benih tumbuh (sedekah, sabar)
  - house `lit` — rumah
  - grave — dua batu nisan (lembut, untuk tema mati)
  - coins `n`, `drop` — duit / sedekah
  - bed, zzz — tidur
  - bubble `red` — belon cakap (bercakap/mengumpat)
  - tear — air mata (letak `x` sama dengan figura)
  - light `h`, `r` — cahaya merah lembut
  - stairs `n` — tangga naik (usaha)
  - tree `fruit` — pokok
  - bowl `full` 0..1 — pinggan makanan

Babak penutup (wajib, terakhir): `{"bg":"cream","end":"Jangan berputus asa dari rahmat *Allah.*"}`

## Struktur cerita (45–55 s, 8–10 babak)
1. Babak 1–3: masalah yang orang rasa (soalan "Kau rasa...?", "Pernah tak...?").
2. Babak 4: `small` "Tapi dengar apa Allah firman dalam Surah X." + `quote` terjemahan.
3. Babak 5–8: maksud & harapan, figura berubah (tunduk → berdiri, pintu buka, batu hilang, sujud bercahaya).
4. Babak terakhir: `end` — satu ayat pendek ringkasan.
Bahasa santai ("kau", "tak", "nak"), ayat pendek, lembut, tak berceramah.

## Semak (`--stills`)
- Teks tak lebih 3 baris; kotak quote tak bertindih dengan figura (quote ≤ 30 perkataan).
- Prop tak bertindih dengan figura (laraskan `x`), tiada benda keluar skrin.
- Perkataan merah betul dan hanya satu kumpulan setiap babak.
