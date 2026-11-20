# Kisah3D — video kisah teladan 3D low-poly (9:16, ~45–55 s)

Pipeline: story JSON → neural voice (Malay text, Indonesian VITS voice) → auto-directed 3D shots (moderngl, software GL) → word captions → ambient sound → MP4 720x1280 @30fps.

## Workflow (fresh Linux session)
```bash
bash kisah3d/setup.sh                                   # 5–8 min, once per session
python3 kisah3d/make.py story.json --stills             # ~1 min -> out/<file>/stills.jpg  (LOOK at it, fix, repeat)
python3 kisah3d/make.py story.json                      # ~5 min -> out/<file>/<file>.mp4 + out/<file>/check.jpg
python3 kisah3d/make.py story.json --only 2,5           # re-render only shots 2 and 5 after editing them, then re-joins
```
Outputs land next to the story file in `out/<file>/`. A full render skips shots already rendered after the story file was last edited, so edit the JSON → re-run is cheap. See `examples/anak_telefon.json` for a complete, working story.

## Story JSON
```json
{
 "file": "Video_Nama_Tema",                       // output name
 "title": ["KISAH TELADAN", "BARIS 1", "BARIS 2"],   // shown 0–5.6 s; keep lines <= 12 chars
 "cast": {"ayah": "ayah", "adam": "budak"},          // actor id -> style (see list). Voice is automatic: narrator, man, woman, child
 "lines": [                                          // the voice-over, in order. Each line belongs to one shot
   {"shot": "s1", "text": "Setiap petang, Adam hanya *menghadap telefon."},          // narrator (spk omitted = "N")
   {"shot": "s2", "spk": "ayah", "text": "Adam, jom main bola dengan ayah!"}         // spoken by actor -> their mouth moves
 ],
 "shots": {
   "s1": {
     "look": "indoor_day",
     "cam": {"type": "two", "a": "ayah", "b": "adam"},          // OR "cams": [cam for line 1, cam for line 2, ...]
     "actors": [
       {"id": "adam", "at": "rumah_sofa2", "do": ["sit", "phone"], "mood": "happy"},
       {"id": "ayah", "at": "rumah_pintu", "walk": {"to": "rumah_tengah", "t0": 0.0, "t1": 0.5},
        "then": {"at": 0.55, "do": ["wave"], "mood": "happy", "face": "adam"}}
     ],
     "fx": {"rain": 0.6, "flash": [0.3]},
     "pause": 0.0, "hold": 0.0
   }
 }
}
```
Rules: `*kata*` = gold highlight (one per line). Text is spoken exactly as written, so write numbers as words, avoid symbols/emoji/abbreviations. Islamic words (Assalamualaikum, Alhamdulillah, Insya-Allah, Masya-Allah, Astaghfirullah, Subhanallah, Ya Allah) are pronounced correctly. 10–13 lines, 7–9 shots, each shot 1–2 lines → about 45–55 s.

### Actor fields
- `at`: spot name or `[x, y]` / `[x, y, z]`; `off`: `[dx, dy]` metres from the spot. Keep actors **≥ 1.0 m apart** (closer only for `hug`/`handshake`/`give`).
- `face`: other actor id, spot name, `"cam"`, or degrees (0 = towards camera side / -y). Default = the spot's direction.
- `do`: list of actions applied in order (body actions like `sit`, then arm/head actions like `phone`). `sit` only on seat spots (`*_sofa*`, `*_meja*`, `warung_kerusi*`, `*_beranda_duduk`, `bilik_katil_duduk`, `wad_kerusi`, `kelas_murid*`); `lie`/`sleep` on `bilik_katil`/`wad_katil`; `kneel`, `sujud`, `dua`, `qiyam`, `rukuk`, `takbir` for prayer (on a sejadah or in `dalamsurau`).
- `mood`: face expression. `prop`: object held in right hand. `give`: `{"prop": "gift", "to": "anak", "at": 0.5}` hands an object over at that fraction of the shot.
- `walk`: `{"to": spot|[x,y], "from": optional, "off": [dx,dy], "t0": 0.0, "t1": 0.8}` (fractions of the shot). Walker faces where they go.
- `then`: `{"at": 0.5, "do": [...], "mood": "...", "face": "..."}` — replaces do/mood/face from that fraction on.
- Speaking actors automatically lip-sync and gesture.

### Cameras (`cam`, or `cams` = one per line of that shot)
- `{"type":"wide","preset":"kampung"}` or `{"type":"wide"}` (auto-fits all actors)
- `{"type":"cu","who":"ayah"}` close-up · `"med"` waist-up · `"low"` heroic low angle · `"top"` from above
- `{"type":"two","a":"ayah","b":"adam"}` two-shot · `{"type":"ots","from":"adam","to":"ayah"}` over-the-shoulder · `{"type":"group","who":[...]}`
- `{"type":"free","eye":[x,y,z],"tgt":[x,y,z],"eye2":[...],"tgt2":[...],"fov":45}` exact control (eye→eye2 over the shot)
- options: `"side": 1|-1` (which side), `"zoom": 1.2` (farther) / `0.8` (closer), `"move": "push"|"pull"|"orbit"|"rise"|"tilt_up"|"none"`, `"fixed": true` (skip auto-unblocking)
- Cameras auto-rotate to avoid other actors blocking the subject and stay inside room walls. Still check stills.

### fx
`rain` 0–1 · `flash`: list of fractions for lightning + thunder · `lamps`: street lamps on (auto at night/storm) · `trash` / `trash_to` 0–1 (rubbish in the kampung drain) · `drain` / `drain_to` 0–1 (drain water level) · `flood` / `flood_to` metres · `dust` (dusty Quran on the rumah shelf) · `tv` (TV on) · `timelapse` (days passing) · `fade_in`.

### Checking (must do)
After `--stills`, Read `stills.jpg`. Look for: camera inside a wall or someone's head, subject cut off or tiny, actor floating (sit on a non-seat), actors overlapping, wrong person in frame, too dark. Fix with `side`, `zoom`, another `type`, or `free`, then re-run `--stills`. After the full render, Read `check.jpg`.
### Cast styles (`cast` values)

- `pakleh`: Lelaki 50an, berisi, singlet putih, kain pelikat biru, songkok, misai kelabu
- `din`: Lelaki muda 20an, t-shirt biru, seluar gelap, rambut hitam
- `ayah`: Lelaki 40an, baju kemeja hijau zaitun lengan panjang, kopiah putih, janggut pendek
- `atuk`: Lelaki tua 70an, baju Melayu putih, kain sarung coklat, kopiah putih, janggut putih
- `ustaz`: Lelaki 30an, jubah hijau lembut, kopiah putih, janggut
- `kaya`: Lelaki kaya, jubah merah marun bersulam emas, serban
- `kawan`: Lelaki 30an, t-shirt oren, topi kelabu
- `remaja`: Remaja lelaki 15 tahun, hoodie merah, rambut hitam
- `budak`: Budak lelaki 8 tahun, baju kuning, seluar pendek biru
- `mak`: Wanita 50an, baju kurung ungu, tudung krim
- `isteri`: Wanita 30an, baju kurung biru laut, tudung merah jambu lembut
- `nenek`: Wanita tua 70an, baju kurung coklat, tudung putih
- `gadis`: Remaja perempuan 16 tahun, baju kurung hijau pudina, tudung hitam
- `cikgu`: Wanita 40an guru, baju kurung kuning air, tudung biru, cermin mata
- `budakpr`: Budak perempuan 7 tahun, baju kurung merah jambu, tudung putih

### Spots (`at`, `walk.to`, `face`)

- **Luar (kampung street, surau, kubur, warung — one connected outdoor area)**: `rumah1_laman`, `rumah1_pagar`, `rumah1_beranda`, `rumah1_beranda_duduk`, `rumah1_tangga`, `rumah2_laman`, `rumah2_pagar`, `rumah2_beranda`, `rumah2_beranda_duduk`, `rumah2_tangga`, `rumah3_laman`, `rumah3_pagar`, `rumah3_beranda`, `rumah3_beranda_duduk`, `rumah3_tangga`, `rumah4_laman`, `rumah4_pagar`, `rumah4_beranda`, `rumah4_beranda_duduk`, `rumah4_tangga`, `jalan_kiri`, `jalan_tengah`, `jalan_kanan`, `tepi_jalan`, `tong_sampah`, `surau_pintu`, `surau_laman`, `surau_tangga`, `kubur_1`, `kubur_2`, `kubur_nisan`, `warung_kerusi1`, `warung_kerusi2`, `warung_kerusi3`, `warung_kerusi4`, `warung_kaunter`, `warung_depan`
- **Rumah (ruang tamu + dapur, open side faces camera)**: `rumah_sofa1`, `rumah_sofa2`, `rumah_sofa3`, `rumah_tengah`, `rumah_pintu`, `rumah_meja1`, `rumah_meja2`, `rumah_meja3`, `rumah_meja4`, `rumah_dapur`, `rumah_rak`, `rumah_tv`, `rumah_sejadah`
- **Bilik tidur**: `bilik_katil`, `bilik_katil_duduk`, `bilik_tepi`, `bilik_sejadah`, `bilik_tingkap`, `bilik_pintu`
- **Wad hospital**: `wad_katil`, `wad_kerusi`, `wad_tepi`, `wad_kaki_katil`, `wad_pintu`
- **Dalam surau**: `surau_imam`, `surau_saf1`, `surau_saf2`, `surau_saf3`, `surau_saf4`, `surau_tengah`, `surau_rehal`, `surau_dalam_pintu`
- **Bilik darjah**: `kelas_cikgu`, `kelas_papan`, `kelas_murid1`, `kelas_murid2`, `kelas_murid3`, `kelas_murid4`, `kelas_pintu`

### Wide camera presets (`{"type":"wide","preset":...}`)

`kampung`, `kampung_tinggi`, `longkang`, `surau`, `kubur`, `warung`, `rumah`, `bilik`, `wad`, `dalamsurau`, `kelas`

### Actions (`do`)

`idle`, `hips`, `boast`, `wave`, `point`, `pointup`, `pointdown`, `explain`, `open`, `dismiss`, `dua`, `wring`, `headhand`, `facepalm`, `cry`, `phone`, `read`, `give`, `receive`, `hold`, `carry`, `thumb`, `bend`, `bow`, `handshake`, `chest`, `shrug`, `armscross`, `sweep`, `sit`, `kneel`, `lie`, `sujud`, `rukuk`, `qiyam`, `takbir`, `hug`, `sleep`, `laugh`, `shock`, `lookdown`, `lookup`

### Moods (`mood`)

`neutral`, `happy`, `calm`, `sad`, `angry`, `smug`, `shock`, `worried`, `tired`, `cry`

### Hand props (`prop`, `give.prop`)

`phone`, `quran`, `plate`, `gift`, `money`, `bag`, `cup`, `book`, `flower`, `broom`, `tasbih`, `umbrella`, `envelope`, `food`

### Looks (`look`)

`golden`, `overcast`, `storm`, `dawn`, `morning`, `noon`, `night`, `indoor_day`, `indoor_night` — use `indoor_day`/`indoor_night` inside rooms.