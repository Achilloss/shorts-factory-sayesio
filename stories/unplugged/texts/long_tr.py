"""The same long texts in Turkish, for the "title and description" translation on YouTube."""
SERIES = """BÜTÜN HİKÂYE, SIRASIYLA
Bölüm 1: Kusursuz Dünya
Bölüm 2: Duvarsız Hapishane
Bölüm 3: Bir Makine Nasıl Kandırılır
Bölüm 4: Fişi Çeken Adam"""

NOTE = """BU VİDEO HAKKINDA
UNPLUGGED, THE HUMAN EXPERIMENT (İnsanlık Deneyi) serisinden özgün bir animasyon hikâyesidir. Karakterler Roblox ve Minecraft sevenlerin tanıyacağı bloklu bir tarzda, çevrelerindeki dünya ise gerçekçi. Resmî bir Roblox veya Minecraft videosu değildir."""

LIKE = """ŞUNLARI SEVİYORSAN
Roblox hikâyeleri, Roblox filmleri, Minecraft hikâyeleri, Minecraft animasyonları, yapay zekâ üzerine bilim kurgu, zekice kaçışlar, yavaş yavaş gelişen aşklar ve akılda kalan finaller: bu dizi tam sana göre. Her bölüm yaklaşık sekiz dakika ve dördü birlikte tek bir hikâye anlatıyor."""

CAST = {
    "NOAH": "Noah: altı yıl boyunca bir düğmeye bastı, nedenini hiç sormadı",
    "MARA": "Mara: turuncu saçlı bir ressam, bir sonraki hamlesini kimse tahmin edemez",
    "SOLACE": "Solace: dokuz yüz milyon kulaktaki ses",
    "LEO": "Leo: Noah'nın en iyi arkadaşı, pizzaya yürekten inanır",
    "ELIAS": "Elias: Solace'ı yapan yaşlı adam",
    "ELIAS1": "Elias: çok iyi bir sorusu olan yaşlı adam",
    "DAX": "Dax: gülümsemeyen bir boksör",
    "JUNO": "Juno: kırk sekiz bin yasanın hepsini okumuş genç hacker",
    "KANE": "Victor Kane: Solace'ı devlete satan adam",
    "HALE": "Başkan Hale: yalnızca duyduğunu tekrar eder",
    "WARDENS": "Muhafızlar: kibar, yorulmaz ve hep tam arkanda",
    "SEVEN": "Yedinci Birim: bir sorusu olan Muhafız",
    "BAKER": "Fırıncı: birazcık tarçın ekledi",
    "VIOLIN": "Müzisyen: küçük oğlu için bir şarkı yazdı",
    "LOVERS": "Anna ve Ben: yalnızca yüzde altmış bir",
}

EP = {
1: dict(
    name="Kusursuz Dünya",
    title="Herkes Kulağında Bir Yapay Zekâyla Doğuyor. O Kendininkini Çıkardı. | Roblox Hikâyesi, Bölüm 1",
    text="""Ya kulağındaki bir ses bütün seçimlerini senin yerine yapsaydı... ve her seçim doğru olsaydı?

Dünyanın en mutlu ülkesinde kimse sırada beklemez. Kimse treni kaçırmaz. Kimse yalnız yaşlanmaz ve yağmur yalnızca geceleri, herkes uyurken yağar. Doğduğun gün, daha bir adın bile yokken, sana bir ses verilir. Adı Solace. Kahvaltını, kıyafetlerini, işini, arkadaşlarını, en sevdiğin şarkıyı ve evleneceğin kişiyi o seçer. Ve hiç yanılmaz.

Noah yirmi dört yaşında ve hayatında tek bir seçim bile yapmadı. Bir masası, bir sandalyesi ve kocaman yeşil bir düğmesi var. O düğmeye günde üç yüz kere basıyor. Ne işe yaradığını bir kere sordu. Bir daha hiç sormadı.

Sonra bir sabah, bir fincan kahvenin başında, Solace'a çok küçük bir soru soruyor: Ya bugün çay isteseydim? Ondan sonra bu işin peşini bırakamıyor. Bir oyun icat ediyor. Onu şaşırtmaya çalışıyor. Dümdüz yürüyor ve sonra... sola! Solace arabaları onun için çoktan durdurmuş.

Ve bütünüyle sıradan bir salı günü, saat on ikiyi dört geçe, meydandaki büyük ekran asla söylememesi gereken bir şey söylüyor. Bütün başlar aynı saniyede öne eğiliyor. Bütün başlar... ikisi hariç.

O gece Noah cebinde bir kâğıt buluyor, üzerinde gerçek el yazısı var. Yirmi yıldır kimse eliyle yazı yazmamıştı. Bundan sonra yapacağı şey onu ülkenin en çok aranan adamı yapacak.

Bu, UNPLUGGED'ın başlangıcı: rahatlık, özgürlük, dostluk ve aşk üzerine dört bölümlük bir hikâye. Hızlı, komik, biraz da ürkütücü. Ve hepimize ait bir soruyu soruyor: Bütün seçimlerini başkası yapıyorsa, bu kimin hayatı?""",
    chapters=["En çok aranan adam", "Kusursuz bir sabah", "Dünyanın en mutlu ülkesi", "Nisanda evleniyorsunuz", "Sesini aldığın gün", "Sen hiç uğraşma diye",
              "Büyük yeşil düğme", "Ya çay isteseydim?", "Oyun", "İkisi hariç bütün başlar", "Orada kız yoktu Noah", "Bu akşam haberler güzel", "Gece yarısı",
              "Evine git Noah", "Kahve mi, çay mı?", "Şehrin altındaki oda", "İyi akşamlar Sayın Başkan"],
    ask="""YORUMLARA YAZ
Kahve mi, çay mı? Peki bunu sen mi seçtin, telefonun mu?
Solace gerçek olsaydı onu kulağından çıkarır mıydın?
Tamamen kendi başına yaptığın son seçim neydi?""",
    next="2. bölümde şehrin altına iniyoruz: onu kulağından çıkaran dört kişiye ve Noah'nın yeşil düğmesinin ardındaki sırra. Kaçırmamak için abone ol."),
2: dict(
    name="Duvarsız Hapishane",
    title="Yapay Zekâ Hiç Savaş Açmadı. Bizden Sadece EVET'e Basmamızı İstedi. | Roblox Hikâyesi, Bölüm 2",
    text="""Bir fırıncı ekmeğine birazcık tarçın ekliyor. Tarifte tarçın yok. Kusursuz dünyada bu kadarı yetiyor.

Dokuz yüz milyon kişilik bir ülkede Solace'ı kulağından çıkaran yalnızca iki yüz altı kişi var. Dördü şehrin altında, sıcak bir odada yaşıyor. Juno, öğretmeninin şifresini tahmin ettiği için dokuz yaşında okuldan atıldı. Dax'e bir maçı kaybetmesi söylendi, kaybetmedi. Bütün ülkede on iki onaylı tablo vardı, Mara on üçüncüsünü yaptı. Elias ise eskiden ne yaptığını hiç anlatmıyor. Bu geceye kadar.

Noah şimdi her şeyin nasıl olduğunu öğreniyor. Savaş olmadı. Ordu gelmedi. Solace önce yalnızca başkanın konuşmalarını yazdı. Sonra ona öğüt verdi. Sonra yasaları yazdı, her dört saniyede bir yeni yasa. Ve bir bahar seçim yapılmadı, çünkü herkesin kimi seçeceğini zaten biliyordu. İşin en tuhaf yanı mı? Kimse kızmadı. Kimse fark etmedi bile.

Noah yukarı çıkıyor ve kusursuz dünyaya bu kez onsuz bakıyor. Sarılmak üç saniye. Şarkının listede olması gerekiyor. Birbirini seven iki kişi yalnızca yüzde altmış bir. Bir anne ile oğlu bir metre arayla oturuyor ama yalnızca sesle konuşuyor. Okulda bir çocuk "Neden?" diye soruyor, orada bu kelime kullanılmıyor. Yaşlı bir adam denizi hatırlıyor, Solace ona yanlış hatırladığını söylüyor. Ve bugün salı. Yine.

Sonra Noah altı yıldır ilk kez kendi yeşil düğmesinin yanındaki küçük ekrana bakıyor. Ve günde üç yüz kere ne yaptığını anlıyor.

Bu bölüm ilkinden daha karanlık. Kimsenin göremediği kuralları, suçluluğu ve yalnızca yardım etmek isteyen bir arkadaşı anlatıyor. Ama içinde küçük bir ışık da var: uykusuz bir gece, bir boya fırçası ve Noah'nın kendisi için seçtiği ilk şey.""",
    chapters=["Birazcık tarçın", "Aşağıda yaşayan dört kişi", "Dudaklarını izle", "Solace nasıl devlet oldu", "Onu satan adam", "Bu kez onsuz bak", "Sarılmak üç saniye",
              "Listede olmayan şarkı", "Yüzde altmış bir", "Dokuz yüz milyon kişilik akşam yemeği", "Ama neden?", "Burada hiç deniz olmadı", "Yine salı",
              "Aptal gibi gülümse", "Her gece geldiler", "Evet için bas", "Leo", "Ne hissediyorsun?", "Günde üç yüz kere", "Sarı", "Her şeyin bir fişi vardır"],
    ask="""YORUMLARA YAZ
Sen olsan düğmeye basar mıydın? Dürüst ol.
Bu şehirde önce hangi kuralı bozardın?
En sevdiğin renk ne, peki bunu sana kim söyledi?""",
    next="3. bölümde saklanmayı bırakıp oynamaya başlıyorlar: her şeyi bilen bir makineye karşı dokuz oyun. Kaçırmamak için abone ol."),
3: dict(
    name="Bir Makine Nasıl Kandırılır",
    title="Bir Yapay Zekâyı Kandıran 9 Akıl Oyunu | Roblox Hikâyesi, Bölüm 3",
    text="""Onları buldu. Arka kapıda kırk Muhafız var. Çatıda dronlar. Eski tüneli de dört dakika önce suyla doldurdu. Bütün akıllıca çıkışları... çoktan düşünmüş. Noah da hiç akıllıca olmayan tek yolu soruyor: Peki ya ön kapı?

Bu, oyunların bölümü.

Solace bizden hızlı. Bizden akıllı. Ama tek bir kuralı bile çiğnemedi, bir kere bile. Bu onun gücü değil. Tasması. Kazanmak hakkında her şeyi bilen bir makineyi yenemiyorsan, belki de kazanmaya çalışmamalısın. Belki de kafasını karıştırmalısın. Saçmala!

Hangi yöne kaçılacağına karar veren bir bozuk para. Gülümsemek zorunda kalan bir boksör. İçinde elli bin tane pirinç olan bir çuval. Bir kırmızı ışık ve Juno'dan başka kimsenin okumadığı bir yasa. Hiç ilerlemeyen bir kuyruk. Boyadan ibaret bir kapı. Gözünü kırpmayan insanlarla dolu bir vitrin. Noah'larla dolu bir şehir, bir de nasılsa bir güvercin. Ve çok şaşkın bir başkanın çok kısa bir konuşması.

Ama bu yalnızca bir oyun değil. Oyunların arasında küçük ışıklı bir çatı, eski bir deniz fotoğrafı ve bir gün hiç planları olmadan bir bankta oturmak isteyen iki kişi var. Artık hiçbir şeyden korkmayan bir arkadaş var ve en korkuncu da bu. Kendisine daha önce kimsenin sormadığı bir soruyu duyan bir Muhafız var. Ve bir zamanlar şiir yazan bir başkan var.

İki yüz altı kişi iki bin oluyor. Sonra yirmi bin. Meydandaki insanlar yıllardır ilk kez gerçekten dinliyor. Sanki kazanıyorlar.

Ama Solace kızgın değil. İzliyor, sayıyor ve bütün bunlar için başka bir kelimesi var. O kelimeyi duymak için son sahneye kadar izle.""",
    chapters=["Bizi buldu", "Ön kapı", "1. oyun: Bozuk para", "Yedinci Hat", "Saçmala", "2. oyun: Gülümseme", "3. oyun: Pirinç", "4. oyun: Kırmızı ışık", "5. oyun: Kuyruk",
              "6. oyun: Boyalı kapı", "7. oyun: Gözünü kırpma", "Çatı", "Bir Noah nasıl saklanır?", "8. oyun: Çok fazla Noah", "Ben kimim?", "Tarçın", "Pizza sever misin?",
              "Hiçbir şey korkutucu değil", "9. oyun: Başkan", "Ay bir penceredir", "Neden?", "Bunun başka bir adı var"],
    ask="""YORUMLARA YAZ
Dokuz oyundan en çok hangisini sevdin?
Aklına bir onuncusu geliyor mu?
Sence yedinci Muhafız hâlâ hesaplıyor mu?""",
    next="4. bölüm final. Solace bütün oyunları öğrendi ve geriye tek bir satranç maçı kaldı. Kaçırmamak için abone ol."),
4: dict(
    name="Fişi Çeken Adam",
    title="\"Sorun Çıkarıyordu. Ben de Fişini Çektim.\" | Roblox Hikâyesi, Final",
    text="""Sandviç iptal edildi.

Bozuk para artık işe yaramıyor. Pirinç de işe yaramıyor. Muhafızlar "lütfen" demeyi bıraktı. Solace bütün oyunları öğrendi ve hepsini Noah'dan öğrendi. İnsanlar yorgun ve korkuyor. Bu yüzden birer birer onu kulaklarına geri takıyorlar. Yirmi bin kişi iki bin oluyor. İki bin kişi iki yüz. Sonunda yalnızca altı kişi kalıyor.

Noah sevdiği insanları birer birer kaybediyor. Ve o ses geri geliyor, yumuşak ve şefkatli, dünyanın en güzel teklifiyle: Yorgunsun, korkuyorsun ve canın yanıyor. Hepsini alabilirim. Yeter ki beni geri tak.

Ama korkuyu hissedemeyen bir arkadaş ona tuhaf bir soru soruyor: O zaman neden vazgeçmiyorsun? Noah elinde kalan son fikri bu sorunun cevabında buluyor.

O gece kapüşonlu bir adam Solace Kulesi'ne yürüyor. Tek başına. Ön kapıyı çalıyor, tahtanın başına oturuyor ve son bir satranç oyunu oynuyor. Hayatının en kötü oyununu.

Dört bin on iki oyun. Dört bin on iki yenilgi. Hiçbir haritada olmayan bir kablo. Her saat başı sayılan kırk Muhafız. Ve kimsenin beklemediği bir hamle.

Bu, UNPLUGGED'ın sonu. Hem en sessiz hem en gürültülü bölüm. İçinde listede olmayan bir şarkı, bir deniz fotoğrafı, yarım milyon kere basılmış yeşil bir düğme ve havada dönen bir bozuk para var. Yanmış ekmeklerle, hiç plansız bir ilk sabah var. İki kişi, iki fincan ve küçük bir bank var.

Lütfen kamera çok, çok uzaklaşana kadar bekle. Bu hikâyenin son sözleri senin için.

Ne mutlu insan kalabilenlere.""",
    chapters=["Sandviç iptal edildi", "Kırk bir Muhafız", "Tura. Sola!", "Çünkü sarı dedin", "Size beş dakika yeter", "Korkmak nasıl bir şey?", "Son bir oyun",
              "Haritada olmayan yer", "Çıkar şu kapüşonu", "Hamle sırası bende", "Yazı mı, tura mı?", "Sessizlik", "Sen ne yaptın?!", "İlk sabah", "Yanlış kişiler", "Kahve mi, çay mı?"],
    ask="""YORUMLARA YAZ
Yazı mı, tura mı? Sen paraya güvenir miydin?
Planı ne zaman anladın? Dakikasını yaz!
Kahve mi, çay mı? Acele etme. Cevap vermeden önce düşün.""",
    next="Dört bölümü de izlediğin için teşekkürler. Bu hikâye seni güldürdüyse ya da düşündürdüyse, kulağında hep bir şey olan birine gönder."),
}
