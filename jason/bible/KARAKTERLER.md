# JASON — Karakter Kitabı

Görsel stil: düz vektör, noir "motion comic". Roblox/3D/AI üretimi yok; her karakter
`engine/draw.py` içinde parametrelerle çiziliyor. Bu yüzden karakter 30 bölümün her karesinde
aynı görünüyor ve el/yüz bozulması gibi fiziksel hatalar oluşmuyor.

- `cast_sheet.png`: 12 ana karakter
- `jason_arc.png`: Jason'ın 30 bölümlük renk evrimi ve renk kataloğu
- `voice_audition.mp3`: her karakterden birer replik, sırasıyla aşağıdaki tablodaki gibi
- `characters.json`: tek kaynak (renk, ses, görünüş, bölüm bölüm iyilik puanı)

## Renk kataloğu (iyilik oranı → kıyafet rengi)

| İyilik | Ton | | İyilik | Ton |
|---|---|---|---|---|
| 91+ | Ivory (fildişi) | | 41+ | Steel Blue (çelik mavi) |
| 81+ | Linen (keten) | | 31+ | Cobalt (kobalt) |
| 71+ | Mist (sis grisi) | | 21+ | Navy (lacivert) |
| 61+ | Ash (kül) | | 11+ | Midnight (gece) |
| 51+ | Slate (arduvaz) | | 1+ | Ink (mürekkep siyahı) |

Kurallar:
1. Kıyafetin ana rengi o bölümdeki iyilik puanından gelir. Bir karakter kötüleşirse rengi de koyulaşır.
2. Aksan rengi (kravat, atkı, şerit) kimlik rengidir ve hiç değişmez.
3. **Zümrüt yeşili rezervedir.** Sadece zarfın sahibinin yüzüğü ve turnikenin yeşil ışığı bu rengi kullanır.
   Final sahnesinde yüzük Jason'ın nabzına bastığında yeşil turnike sesi bu bağı kapatıyor.

## Kadın karakterler
Ruth, Elena, Nina ve Celeste kravat takmıyor. Nina blazerin altına mürdüm ipek bluz giyiyor. Elena ve
Celeste'te açık yakalı bluz ve ince altın kolye var. Ruth'ta terzi metresi ve inci kolye var. Hepsinde
eyeliner, kirpik, ruj ve küpe var. Tam boy plan gereken sahnelerde etek giyiyorlar.

## Jason'ın arkı
- **01–10 · Çöküş:** Ivory %98'den Ash %66'ya iner, hayatı griye döner. Sesi biraz hızlı ve tiz, heyecanlı.
- **11–14:** Slate (arduvaz grisi). İlk yalanlar.
- **15 · MAVİ (tek bölüm):** Kobalt %38. Yüzde kırk komisyon pazarlığıyla gelen sert dönüş.
- **16–24 · LACİVERT:** Navy %30'dan %22'ye iner. 21. bölümden itibaren saçı geriye yatar, sakal gölgesi çıkar
  ve gömleği siyahlaşır. Sesi yavaşlar ve pesleşir.
- **25–30 · SİYAH (6 bölüm):** Ink %10'dan %3'e iner. Müfettişin karşısına oturduğu andan finale kadar.
- Düğün kravatı (şampanya rengi) her bölümde boynunda kalıyor. Bölüm 1'de aynı kravatı Mark'ın boynunda görüyoruz.
- Yalan söylerken sol eli sol kulağına gider. Bu, Ruth'un 17. bölümde ve kadının 30. bölümde yakaladığı işaret.

## Kadro ve sesler

| Karakter | İyilik / renk | Aksan | Ses (Microsoft Neural) | Neden |
|---|---|---|---|---|
| Jason Hale | 98→8 | şampanya | en-GB Oliver (bölüme göre hız/perde değişir) | Londralı, samimi İngiliz. Ark boyunca soğuyor |
| Ruth Hale (anne) | Ivory 95 | hardal (terzi metresi) | en-IE Emily, yavaş/pes | İrlanda doğumlu, yaşlı terzi |
| Ben Hale (ağabey) | Mist 72 → 30 → 45 | zeytin | en-IE Connor | Cork'ta büyüdü, annesinin aksanı onda kaldı |
| Mark Doyle (sağdıç) | Midnight 12 | bordo | en-US Brian, hızlı | Rahat, sempatik, kaygan |
| Elena Ward | Navy 30 (14. bölümde 50) | gül kurusu | en-GB Hollie | Londralı, kontrollü |
| Victor Vale (patron) | Ink 4 | pirinç altın | en-US Christopher, çok yavaş/pes | Hiç sesini yükseltmeyen otorite |
| Nina Shah (avukat) | Midnight 15 | mürdüm | en-US Aria | Keskin, hızlı, ikna edici |
| Leo Brandt (kameraman) | Cobalt 35 (18'de 48) | kayıt ışığı kırmızısı | en-AU William | Rahat, eski dost |
| Frank Osei (ustabaşı) | Ivory 92 | pas turuncusu | en-NG Abeo, yavaş/pes | Sıcak, ağır, hiç kıpırdamayan adam |
| Arthur Ward | Navy 25 | tütün kahvesi | en-ZA Luke, pes | Yaşlı dolandırıcı, kızından farklı tını |
| DI Ellis (müfettiş) | Linen 85 | soğuk camgöbeği | en-NZ Mitchell | Ölçülü, İngiliz'e yakın |
| Celeste Marlow (zarfın sahibi) | Steel Blue 45 | **ZÜMRÜT** | en-ZA Leah | Sarışın, zarif, ağır. Bölüm 1'de sadece eli görünür |

Yan sesler: düğün organizatörü (Michelle), güvenlik amiri (KE Chilemba), muhabir (Emma), spiker
(Jenny), banka görevlisi (IN Neerja), polis (CA Liam), 999 operatörü (NZ Molly), lisans denetçisi
(SG Wayne), Maltalı polis (PH James). Hiçbir yan ses ana karakterlerle aynı değil.

## Senaryo bütünlüğü için verdiğim kararlar (onayına sunuyorum)
1. **Ben, Jason'ın ağabeyi.** 8, 18, 19 ve 30. bölümler ancak böyle tutarlı oluyor.
2. **Zarfın sahibi = Celeste Marlow.** Bölüm 1'de sadece zümrüt yüzüklü eli görünüyor. 28. bölümde satın alma
   teklifini uzatan el ve 20. bölümde satış dosyasındaki imza yine onun. Finale kadar yüzü yok.
3. **15. bölümdeki yaşlı işçi = Frank.** Böylece 16. bölümde tanıştırma gerekmiyor.
4. **10. bölüm sonu:** Jason 999'u arar, hat bağlanır. Tam o anda bellekteki kayıtta Mark'ın açık kalan
   mikrofonu konuşur. Jason polisi değil intikamı seçer, telefonu kapatıp gülümser.
5. **17. bölüm "Bozuk anne":** Jason SD kartı cebine koyarken "It's broken, Mum" der ve sol kulağına dokunur.
   Ruth bu yüzden "Yalan söylerken baban gibi kulağına dokunuyorsun" der.
6. **Anlatım:** Sahne aralarındaki açıklamaları ("Sabahı görürüz", "Aylar geçer") Jason'ın birinci ağızdan
   iç sesi taşıyor. Bu ses de bölümler ilerledikçe soğuyor.
