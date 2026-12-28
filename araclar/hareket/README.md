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

## Fizik denetimi ve akıcılık

- `fizik.py`, `fizik.sh`: çizimden önce sahneyi ölçer (ayak kayması, gömülme, asılı kalma, hızlı düşme, kendi kendine dönen top, iç içe geçme, donma). `fizik.sh BÖLÜM scene.py SAHNE...`
- `kayit.py`: gerçek hareket kaydını oyuncuya uygular.
- `canli.py`: bekleyen oyuncular nefes alır, basan ayak yerinde kalır (`BAS`), eller çimin üstünde durur (`yer_el`).
- `ara.py`: 24 kareden 48 kareye ara kare üretir (RIFE modeli, onnxruntime). `akici.py`: birleştirme adımını 48 kareye çevirir.
- Dosyalardaki `/tmp/...` yolları çalışma klasörüne aittir, yeni ortamda değiştirilir.
- `ara_ciz.sh`: çok hızlı anlarda (tekme, yumruk) ara kareyi yapay üretmek yerine gerçekten çizer.
- `canli.py` ayrıca göz kırpma ve gövde salınımı ekler; sahne dosyasında `CANLI_TAK(Fig);KIRP_TAK(Fig)` çağrılır.
