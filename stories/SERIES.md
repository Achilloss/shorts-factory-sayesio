# İnsanlık Deneyi — seri kimliği

Felsefi bilim kurgu ve düşünce deneyleri. Her bölüm insanlığın tek bir kavramını
(dürüstlük, öfke, zaman, ölüm, eşitlik, yalnızlık, hafıza, varoluş) alışılmadık bir
koşulda dener. Polisiye ya da "suçlu sonda çıkar" ters köşesi yok. Amaç, izleyicinin
video bittikten sonra kendine **"Ben olsaydım ne yapardım?"** diye sorması.

## Ortak format

| Parça | Kural |
|---|---|
| Hook (0–4 sn) | Tek cümle, merak boşluğu açar. Ekranda büyük yazıyla da görünür. |
| Gövde | Sahneler, her biri tek bir görüntü/aksiyon. Dış ses yavaş ve tok. |
| Final sorusu | Hikâyenin felsefi sorusu, ardından izleyiciye doğrudan "Sen olsaydın…?" |
| Kapanış | Siyah ekran, beyaz yazı: **İNSANLIK DENEYİ #N — <kavram>** |
| Yorum çağrısı | Final sorusu açıklamaya ve sabit yoruma da yazılır. |

## Görsel ve ses kimliği

- **Görüntü:** Gerçekçi, sinematik, 9:16 dikey. 35 mm film dokusu, yumuşak doğal ışık,
  sığ alan derinliği, soğuk-sıcak renk ayrımı (geçmiş/anı sahneleri sıcak, yalnızlık
  sahneleri soğuk). Ekranda yazı, logo ya da filigran yok.
- **Dış ses:** Derin, sakin, Türkçe erkek anlatıcı. Diyaloglar da anlatıcının ağzından,
  hafif ton değişimiyle. Ücretsiz seçenek: `tr-TR-AhmetNeural` (Edge TTS, motorda zaten var).
- **Müzik:** Tek piyano veya yaylı ambient, düşük ses. Finalden önce 1 sn sessizlik.
- **Altyazı:** Kelime kelime, alt bantta. Final sorusu ekranın ortasında, tek başına.

## Süreler

Kullanıcı notuna göre: zaman yolculuğu ve uzak gelecek hikâyeleri (#3, #4, #10) 2–3 dk,
diğerleri 60–90 sn. `est_seconds` değerleri dakikada ~135 kelimelik sakin anlatıma göre
`stories/check.py` ile hesaplanır.

## Bölümler

| # | Dosya | Başlık | Deney konusu | Baskın duygu | Hedef |
|---|---|---|---|---|---|
| 1 | `01_durust_adam.json` | Dünyanın En Dürüst Adamı | Dürüstlük | Empati | 60–90 sn |
| 2 | `02_sinirlenmeyen_adam.json` | Hayatında Hiç Sinirlenmemiş Adam | Öfke ve vicdan | Farkındalık | 60–90 sn |
| 3 | `03_1026_yilindan_gelen.json` | 1026 Yılından Gelen Adam | Zaman ve aidiyet | Özlem | 2–3 dk |
| 4 | `04_bin_isik_yili.json` | Dünya'dan 1000 Işık Yılı Uzağa Giden Adam | Görelilik ve gelecek | Yalnızlık | 2–3 dk |
| 5 | `05_kimsenin_olmedigi_dunya.json` | Kimsenin Ölmediği Dünya | Ölümsüzlük | Anlamsızlık | 60–90 sn |
| 6 | `06_herkesin_zengin_oldugu_dunya.json` | Herkesin Eşit Derecede Zengin Olduğu Dünya | Eşitlik ve statü | Sorgulama | 60–90 sn |
| 7 | `07_olecegi_gunu_bilenler.json` | Öleceği Günü Bilen İnsanlar | Zamanın değeri | Hüzün | 60–90 sn |
| 8 | `08_kimsenin_yalniz_kalamadigi_dunya.json` | Hiç Kimsenin Yalnız Kalamadığı Dünya | Yapay mutluluk | Yabancılaşma | 60–90 sn |
| 9 | `09_hafizasini_satan_adam.json` | Hafızasını Satan Adam | İnsan kimliği | Pişmanlık | 60–90 sn |
| 10 | `10_evrendeki_son_insan.json` | Evrendeki Son İnsan | Varoluş | Kozmik yalnızlık | 2–3 dk |

## Dosya yapısı

Her `NN_*.json`:

- `hook`, `scenes[]`, `final`, `outro`: dış ses metni (`say`) ve ekran yazısı (`on_screen`).
- `scenes[].visual`: o sahnenin İngilizce görüntü prompt'u (video/görsel modelleri İngilizceyi
  daha iyi anlar). Ortak stil `look` alanındadır, her prompt'a eklenir.
- `scenes[].hold_seconds`: uzun bölümlerde, cümleden sonra sessiz kalan (yalnızca görüntü ve
  müzik) saniye. 2–3 dakikalık bölümlerin duygusu aceleye gelmesin diye.
- `characters`: her sahnede aynı tarifle geçen karakterler (görsel tutarlılık için).
- `caption` ve `hashtags`: paylaşım metni.

Kontrol: `python stories/check.py` her bölümün kelime sayısını ve tahmini süresini yazar.

## Blocky 3D render (no paid image service)

`stories/blocky/` is a tiny 3D renderer (PIL + numpy) for blocky toy-figure characters:
`engine.py` (camera, boxes, light, shadows), `actors.py` (characters, faces, props),
`shots_ep1.py` (the animated shots of episode 1). Shots are wide or medium, the camera drifts slowly.

```
python stories/render_story.py stories/en/01_honest_man.json none --parts 1 --blocky shots_ep1
```

About 7 minutes on 4 cores. Output: `out/story_honest_man/video.mp4` (karaoke captions, extras, traffic, birds).
