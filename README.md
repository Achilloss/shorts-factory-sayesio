# Shorts Factory — Football Top 10 countdowns

Dikey (1080×1920, 30 fps) İngilizce "Top 10" geri sayım videoları üretir. Videolar
~61 sn, 10'dan 1'e ilerler; YouTube Shorts / Instagram Reels / TikTok için hazırdır.

```
python make_video.py topics/wc_top_scorers.json
```

Çıktılar `out/<slug>/` altına yazılır:

| Dosya | İçerik |
|---|---|
| `video.mp4` | Altyazılar videoya gömülü, H.264 + AAC, -14 LUFS (sosyal medya standardı) |
| `captions.srt` | Ayrı altyazı dosyası (platform altyazısı için) |
| `description.txt` | Paylaşım metni, hashtag'ler ve **zorunlu fotoğraf kredileri** |
| `credits.json` | Her fotoğrafın yazarı, lisansı ve kaynak linki |

## Parçalar

| Modül | Ne yapar | Ücretsiz mi? |
|---|---|---|
| `engine/tts.py` | Microsoft Edge neural ses (`en-US-GuyNeural`) + kelime zamanlamaları | Evet, API anahtarı gerekmez |
| `engine/images.py` | Wikimedia Commons'tan yalnızca **CC BY / CC BY-SA / CC0 / PD** gerçek fotoğraflar; NC/ND lisanslar elenir | Evet |
| `engine/sfx.py` | Tüm ses tasarımı numpy ile sentezlenir: stadyum uğultusu, drone, whoosh geçişleri, sub-boom vuruşlar, stat "ding", #1 öncesi riser + kalabalık kükremesi, sesin altında otomatik ducking | Sample yok |
| `engine/render.py` | Ken Burns hareketi, darbe zoom'u, rank rozeti, isim/stat kartı, kelime kelime sarı vurgulu karaoke altyazı, ilerleme çubuğu | — |

## Yeni konu ekleme

`topics/wc_top_scorers.json` dosyasını kopyalayın. Her sıra için şunları doldurun:

- `rank`, `name`, `country`, `stat`
- `say`: seslendirmenin okuyacağı metin. Virgül kullanın, nokta uzun duraklama yapar.
- `show`: ekranda görünecek altyazı. Rakam ve aksanlı harf kullanılabilir.
- `image_queries`: Commons arama sorguları
- `must`: dosya adında geçmesi gereken kelime. Yanlış kişinin fotoğrafını engeller.

`target_seconds` (varsayılan 61.5) videonun toplam süresini belirler. Fazla kalan süre geri
sayımdaki sıralara, en çok #1'e dağıtılır.

Konu fikirleri: `topics/IDEAS.md`.

## Kurulum (başka bir makinede)

```
pip install edge-tts requests numpy scipy pillow
```

Ayrıca `ffmpeg` gerekir. Gereken ağ adresleri: `commons.wikimedia.org`, `thumb.wikimedia.org`,
`speech.platform.bing.com`.

Not: Wikimedia orijinal dosyaları botlara 429 ile kısıtlar. Kod bu yüzden standart boyutlu
küçük resimleri (1280/1920/3840 px) ister ve istekleri aralıklı gönderir.

## Çubuk adam hikâyeleri (Türkçe)

```
python make_story.py stories/cekmece.py          # tam video → out/<slug>/video.mp4
python make_story.py stories/cekmece.py --stills # yalnızca kontrol kareleri (PNG)
```

Hikâye dosyası (`stories/*.py`) seslendirme parçalarını (`n` anlatıcı, `d` baba sesi), sahne
çizim fonksiyonlarını ve ses efektlerini tanımlar. Çizim araçları `engine/stick.py` içindedir
(titreşen el çizimi çizgiler, çubuk adam pozları, eşyalar). Müzik ve efektler numpy ile sentezlenir.
