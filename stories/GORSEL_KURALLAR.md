# Görsel gerçeklik kuralları

Bu depoda üretilen **bütün videolar** için geçerlidir. Tek soru şudur: *Bu an gerçek hayatta yaşansaydı karede ne olurdu, ne eksik kalırdı?*

## Sahneyi kurmadan önce

1. **Olayın gerçeğini yaz:** tarih, saat, mevsim, hava, mekân, kalabalık, kıyafet.
2. **Tek zaman, tek hava:** Olay gündüzse video baştan sona gündüzdür. Güneşin yönü, rengi ve yüksekliği bütün sahnelerde aynıdır. Akşam ya da gece ancak olayın kendisi öyleyse kullanılır. Renk ayarı da saati değiştirmez: gündüz sahnesinde köşeler karartılmaz, gökyüzü grileştirilmez.
3. **Tek mekân:** Stadyum, şehir ya da oda her açıdan aynı yerdir. Arka plan sahneden sahneye değişmez.

## Kadrajda bulunması gerekenler

- **Dolu mekân dolu görünür.** Tribünler saha kenarından çatıya kadar insanla doludur. Kameranın döndüğü her yönde boş koltuk, çıplak duvar ya da siyah boşluk kalmaz.
- **Yakın planın arkası da sahnedir.** Bulanık bile olsa arkada kalabalık görünür.
- **Olayın öteki kişileri de oradadır.** Maç sürerken saha boş kalmaz: iki takımın oyuncuları, hakem ve yan hakemler yerlerindedir. Santrada iki takım dizilidir, kontrada savunmacılar koşar, golden sonra biri sevinir, öteki yıkılır.
- **Mekânın küçük ayrıntıları vardır:** saha kenarında görevliler ve fotoğrafçılar, tribünde bayrak ve kumaşlar, döneme uygun kıyafet.
- **İnsanlar yaşar:** gol öncesi hareketli, gol sonrası sevinçli ya da donup kalmış.

## Hareket

- Top yerçekimi, sekme, sürtünme ve dönmeye uyar. Kaleci topun gittiği yöne atlar ve yere düşer. Kimse havada donmaz; yere düşen oyuncunun kolu bacağı da yere iner.
- **Oyuncular tahta gibi hareket etmez.** Koşu, şut, göğüs kontrolü, düşme ve sevinç, mümkün olduğunca gerçek insan hareket kayıtlarından alınır; kayıt yoksa gerçek görüntüye bakılarak kurulur.
  - **Bundan sonraki bütün bölümler bu hareket formatıyla yapılır** (kullanıcının isteği): koşu, yürüyüş, şut, top sürme ve kaleci hareketi `araclar/hareket/` içindeki ortak dosyadan gelir; elle kurulmuş koşu döngüsü kullanılmaz.
  - Koşu hızı, adım boyu ve bacak temposu birbirine uyar; ayak çimde kaymaz. Arka plandaki oyuncular da aynı kayıtlarla koşar ve yürür, kimse birebir aynı kolu sallamaz.
  - Top sürerken ayak topa adımla uyumlu dokunur; top önden gider, çimde yavaşlar, oyuncu ona yetişip yeniden dokunur.
  - Takımlar sahaya çıkarken hakem öndedir ve topu eliyle, kolunun altında taşır; top yerde ya da havada durmaz.
  - Kaleci şut çekilmeden atlamaz. Top gol oluyorsa gövdesinin içinden geçmez; kurtarıyorsa eli topa gerçekten değer.
  - Şutta destek ayağı topun yanına basar ve dizi esner, vuran bacağın dizi geride kırılır ve vuruşta açılır, gövde ile kollar dengeyi sağlar, vuruştan sonra adım tamamlanır.
  - Kısa pasta (kaleciye geri pas dahil) destek ayağı topun yanına basar, diz yumuşakça kırılır, vuran ayak dışa döner ve topa iç yüzüyle değer, bacak doğal uzanıp yere iner. **Ayak bileği baldıra sabit durmaz:** diz kırılınca ayak ucu aşağı bakıp kazma gibi kalmaz, yere basan taban düz basar.
  - Kaleci yerden gelen topu alırken iki ayağı yerdedir: dizlerini kırar, gövdesini eğer, topu iki eliyle alır, göğsüne çekerek doğrulur. Top gelirken eğilmeye başlar, topa bakar. Bu hareket gerçek insan kaydından alınır.
  - Göğüs kontrolünde dizler yumuşar, göğüs geri çekilir, top ayağa düşerken oyuncu ona göre yerleşir.
  - Kaleci her topa iki kolunu uzatmaz: uzak topa tek elle, yakın topa iki elle uzanır; önce adım atıp tek bacağından iter. Yere değince kolları bükülür, yan tarafına düşer, yuvarlanır ya da kalkmaya çalışır.
- Zemin dalgalanmaz, çim yamasının kenarı belli olmaz, ayaklar yere basar, nesneler birbirinin içinden geçmez.
- Gazete, tabela ve reklam panolarında gerçek yazı vardır; fotoğraflarındaki mekân da filmdekiyle aynıdır.
- Yüzlerde bozulma, kayma ya da boş bakış olmaz.
- Yüzde kopuk saç teli, leke ya da yazı durmaz; altyazı yüzü kapatıyorsa aşağı alınır.
- Elde tutulan şey (bayrak, kupa) gerçekten kavranır. Direk, tabela gibi nesneler yere oturur; kenardan görünen yarım parçalar havada kalmaz.
- Kamera döndüğünde açılan tribün de doludur; kamera hareketinin son karesine de bakılır.
- Vuruştan sonra oyuncu donup kalmaz, koşusunu sürdürür. Oyuncu topu gerçekte hangi ayağıyla sürüyorsa o ayakla sürer (Maradona: sol).
- Bitmiş kareler `araclar/hareket/tara.py` ile taranır; kameranın kendi etrafında döndüğü bulanık kare kalmaz.
- Golden sonra top kadrajda kalır. Oyuncular birbirinin içinden geçmez.
- Zemin tribüne kadar kesintisizdir: çim bitip düz renge dönmez, saha ile tribün arasında boşluk kalmaz.
- Gökyüzü düz gri değildir, bulutu vardır. Pano yazıları ters çıkmaz. Skor ve dakika, o andaki olayla uyuşur.

## Fizik ve akıcılık (kullanıcının isteği, 27 Aralık 2026, bütün bölümler)

- **Her sahne çizimden önce ölçülür:** `araclar/hareket/fizik.py` ayak kayması, çime gömülme, havada asılı kalma, yerçekiminden hızlı düşme, bir anda sıçrayan kol ve bacak, kendi kendine yön değiştiren top, iç içe geçen ve donup kalan oyuncu arar. Bulduğu kusur ya düzeltilir ya da karesine bakılıp gerçekten sorun olmadığı görülür. Ölçüm gözle kontrolün yerini tutmaz, ikisi de yapılır.
- **Temas gerçek olur:** Yumruk, tekme, kafa ve şut değdiği yere gerçekten değer ve değdiği an görünür. Darbeyi alan gövde darbenin yönünde tepki verir. Tek vuruş tek harekettir, bilek ve bacak tekrar tekrar sallanmaz.
- **Düşüş sırayla olur:** önce denge bozulur, sonra diz çözülür, gövde ağırlığıyla iner, yere önce hangi yer gelecekse o değer (diz, el, kalça, yan), gövde yaylanıp oturur. Yerdeki oyuncu anlamsız kol bacak hareketi yapmaz; canı yanan yerini tutar.
- **Ölçüler:** El ve ayak çimin içine girmez, üstünde asılı kalmaz. Basan ayak yerinde durur.
- **Arkadaki ve yandaki kişiler de işini yapar:** hakem, polis ve öteki oyuncular olaya uyan sade bir hareket içindedir.
- **Videolar saniyede 48 karedir.** Ara kareler `araclar/hareket/ara.py` ile üretilir; hızlı hareketlerin ara karelerine bakılır, bozulan varsa o kare gerçekten çizilir.
- **Kimse heykel gibi durmaz:** Bekleyen herkes nefes alır, ağırlık değiştirir, bakışını gezdirir ve göz kırpar.
- **Düşen oyuncu kadrajda kalır:** Kamera darbeyi alanı yere oturana kadar izler.
- **Çekim çeşitlenir:** aynı bölümde geniş plan, omuz arkası, yere yakın kamera, yandan takip ve yüz yakın planı birlikte kullanılır. Önemli anda kamera yavaşça yaklaşır. Kamera eylemi açıkça gösteren tarafta durur: yumruk ve tekme yandan görünür.
- **Hareket gerçek örneğe bakılarak kurulur:** Olayın görüntüsü ya da benzer hareketin görüntüsü bulunursa zamanlama, vücut duruşu, yer ve kamera açısı ondan alınır. Görüntünün kendisi ve başkasının çizimi videoya konmaz.

## Çizimden önce zorunlu kontrol

1. Her sahneden **tam kalabalık ve gerçek ışıkla** en az bir deneme karesi çizilir. Hareketli kamerada ilk ve son kareye de bakılır.
2. Bütün kareler yan yana konur ve şu sorular sorulur:
   - Hepsi aynı gün, aynı saat, aynı yer mi?
   - Boş tribün, çıplak duvar, siyah boşluk var mı?
   - Gerçek hayatta burada olup karede olmayan ne var?
3. Kusurlu sahne düzelmeden uzun çizim başlatılmaz.
4. Kullanıcıya yalnız gerçek görünümlü kare gösterilir. Kalabalığı azaltılmış hızlı denemeler gösterilmez.
5. Bitmiş video da aynı sorularla baştan sona kontrol edilir.

## Gerçeğe uygunluk (kullanıcının isteği, bütün bölümler)

- Videoya başlamadan önce olayın gerçek kaynakları toplanır: görüntü, fotoğraf, maç yazısı.
- Olayın görüntüsü varsa (yeni maçların hepsinde var, örneğin 2022 finali) sahne o görüntüye göre kurulur: pası veren, oyuncuların yeri, topun yolu ve gittiği köşe, kalecinin hareketi, kamera açısı, sevinç, skor, dakika, forma, stat, hava ve saat.
- Olay çok eskiyse ve görüntüsü bulunamıyorsa eldeki fotoğraf ve yazılara göre kurulur. Kaynakta olmayan ayrıntı kesin bilgi gibi anlatılmaz.
- Gerçek yayın görüntüsü yalnızca örnek alınır, videonun içine konmaz (telif). Erişilemiyorsa kullanıcıdan kısa kayıt istenir.
- Çizimden önce her sahne kaynakla yan yana konup karşılaştırılır.
- Uzun çizimden önce kullanıcıya **yan yana karşılaştırma** gönderilir: solda orijinal fotoğraf ya da görüntü, sağda yapılan sahne ve karakter. Kullanıcı 26 Aralık 2026'da "onay bekleme, sürekli devam et" dedi: karşılaştırma yine gönderilir, ama onay beklenmeden çizim başlatılır. Karakterler olabildiğince benzer, ama animasyon olduğu belli kalır.
- Çizimden önce kaynakla tek tek karşılaştırılır: gol pozisyonu ve oyuncuların yeri, **iki takımın da** forma, şort, çorap renkleri, taraftarın kıyafeti ve bayrakları, statın biçimi (çatı, tribün, pist, reklam panosu, skorbord), hava ve saat.
- Kaynağın söylemediği boşluk tahminle doldurulduysa kullanıcıya "burası tahmin" diye açıkça yazılır.

## Yüzler (kullanıcının isteği, bütün bölümler)

- Her oyuncunun kendi yüzü olur. Aynı yüz iki kişide kullanılmaz; arka plandaki oyuncular da buna dahildir, onlar da kadrodaki gerçek bir oyuncudur.
- Yüz gerçek fotoğrafa bakılarak yapılır: önce o yılın fotoğrafı, yoksa başka yıldan fotoğraf aranır. Saç biçimi ve rengi, kaş, sakal, yüz biçimi, ten rengi tek tek karşılaştırılır.
- Fotoğrafı bulunamayan oyuncu kullanıcıya adıyla "tahmin" diye yazılır.
- Benzerlik çizilmiş karakter düzeyinde kalır, gerçek insan görüntüsü gibi yapılmaz.
- Fotoğraf bulununca forma da yeniden denetlenir: kaleci forması, şort numarası, omuz ve yaka rengi.
