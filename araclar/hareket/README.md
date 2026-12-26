# Doğal hareket araçları

Bütün bölümlerin oyuncu hareketleri buradan gelir. Blender (`bpy`) sahne dosyaları `kosu.py` dosyasını kendi hareket fonksiyonlarından sonra çalıştırır.

| Dosya | İş |
|---|---|
| `kosu.py` | koşu, yürüyüş, şut, top sürme (`dribble`), topu elde taşıma (`carry`), kaleci (`goalkeep`) |
| `kaleci.py` | kaleci dalışının adımları: adım, itiş, uçuş, yan düşüş, doğrulma |
| `mpose.py` | kaydı doğrudan karaktere aktarır |
| `bvh.py`, `glb.py` | kayıt okuyucular |
| `indir.py`, `dongu.py` | kayıtları indirir, kesintisiz koşu ve yürüyüş döngüsü çıkarır (`dongu.pkl`) |
| `yuzler.py` | her oyuncuya ayrı yüz: yüz biçimi, kaş, göz, ten, sakal ve beş saç biçimi (kıvırcık, kâküllü, yana ayrık, uzun, kısa) |
| `yuz_ornek_bolum7.py` | 7. bölümün 23 yüz tanımı, örnek kullanım |
| `tara.py` | bitmiş karelerde aniden bulanıklaşan kareyi bulur |
| `tur.py` | sahne dosyasına açı atlaması düzeltmesini ekler (180° geçişinde kamera tam tur dönmesin) |
| `yama.py` | 5. ve 6. bölümün eski sahne dosyalarını yeni harekete geçirdi |

Kayıtlar: CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu). Ürünlerde kullanılabilir, kayıtların kendisi satılamaz; bu yüzden ham kayıtlar depoya konmadı. Yollar çalışma klasörüne göredir, yeni ortamda güncellenmesi gerekir.
