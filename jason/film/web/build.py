"""Builds the posting page (episodes + cast) into out/film/web/site. The videos are cut into pieces under the
32 MiB file limit; the page joins them again for the download."""
import json, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.join(HERE, ".."); ROOT = os.path.join(FILM, "..", "..")
W = os.path.join(ROOT, "out", "film", "web"); S = os.path.join(W, "site"); CUT = 31_000_000
BLOBS = json.load(open(os.path.join(HERE, "blobs.json")))
A, B = "Ana", "Yan"
CAST = [
# id, name, kind, parts, role, look, wear, nature, story, line
("jason","Jason Hale",A,[1,2,3,4],"Baş karakter, muhasebeci","29 yaşında; yana taranmış kahverengi saç, iri kahverengi gözler","Takım elbisesi hikâyeyle birlikte renk değiştirir: kırık beyaz, gri, mavi, lacivert ve siyah","Dürüst, titiz, her satırı okur; yalan söylemeyi öğrendikçe soğur ve hesapçı olur. Yalan söylerken eli kulağına gider","Bindiği takside bulduğu 5.000 sterlini sahibine yetiştiren adamdır. Düğün günü nişanlısını sağdıcıyla yakalar, 8 milyon sterlinlik bir vurgunun suçlusu gibi gösterilir ve adını geri almak için onu kandıranların yöntemini öğrenir.","It's all there, I counted it twice."),
("elena","Elena Ward",A,[1,2,4],"Jason'ın nişanlısı","28 yaşında; uzun, dalgalı kahverengi saç, koyu gözler","Gelinlik, sonra pembe bluz; ince altın kolye","Zarif ve kapalı; herkese ayrı bir yüz gösterir, bazen kendine bile","Düğün gecesi yaşananların göründüğü gibi olmadığını en sonda kendisi anlatır. Elinde sakladığı son kayıt vardır ve asıl sır, kaydın tarihidir.","What'll really scare you is the date."),
("mark","Mark Doyle",A,[1,2,4],"Sağdıç ve en yakın arkadaş","31 yaşında; geriye taranmış sarı saç, mavi gözler","Koyu takım elbise, bordo kravat; düğün günü Jason'ın kravatı","Çekici, hızlı konuşan, korkunca saldıran biri","Jason'a okumadan imzalaması için kâğıt uzatan adamdır. Gece yarısı gelen tek bir telefonla Elena'dan şüphelenmeye başlar ve kendi sözleriyle açığa çıkar.","Last page just says you received it. Sign and go, mate."),
("victor","Victor Vale",A,[1,3,4],"Vale Holding'in patronu","58 yaşında; geriye taranmış kır saç, gri gözler","Koyu lacivert takım, altın rengi kravat","Sesini hiç yükseltmez; gerek duymaz","Jason'ı tek bir cümleyle basının önüne atar. Sonra batık marinasını bir sterline satarken sözleşmeyi okumadığı için tersaneyi de elinden kaçırır.","Just one question."),
("nina","Nina Shah",A,[1,3,4],"Şirketin avukatı","36 yaşında; kısa, düz siyah saç, koyu gözler","Mor ceket, beyaz gömlek","Kendinden emin ve güven veren; kim öderse onu korur","Jason'a her şeyi düzelteceğine söz verir ve annesinin dükkân dosyasını alır. Dosya o günden sonra ortadan kaybolur.","I'm going to fix it. I promise."),
("ben","Ben Hale",A,[1,3,4],"Jason'ın ağabeyi","34 yaşında; geriye çekilmiş kahverengi saç","Koyu yeşil ceket","Sıcak ve rahat görünür; her şeyi kaydeder, her şeyin bir fiyatı olduğunu düşünür","Jason'ı aklayacak kaydı para karşılığı siler. Aldığı parayla annesinin hastane faturasını öder ve kardeşine tek bir soru sorar.","Could you have paid it?"),
("ruth","Ruth Hale",A,[1,2,3,4],"Jason'ın annesi, terzi","61 yaşında; kır saç, altın çerçeveli gözlük","Hardal rengi hırka, inci kolye","Sevecen, gururlu, gözünden hiçbir şey kaçmaz","26 yıllık terzi dükkânı önce sahte şirketin adresi olur, sonra yakılır. Oğlunu kurtaracak kaydı da, onu ele verecek kaydı da masaya kendisi koyar.","I raised an honest boy, Inspector. I'd like him back."),
("leo","Leo Brandt",A,[1,3],"Kameraman, eski dost","32 yaşında; kızıl sakal, yeşil gözler","Kırmızı bere, mavi kapüşonlu","Rahat, şakacı; parasını kim verirse onu çeker","Jason'ı iskelede tuzağa düşürür ve ödül konuşmasından iki saniye keserek onu hırsız gibi gösterir. Sonunda tek kare kesmeden çekeceğine söz verir.","Not one frame, mate. Promise."),
("frank","Frank Osei",A,[2,3,4],"37 işçinin ustabaşısı","63 yaşında; kır sakal, ince çerçeveli gözlük","Turuncu kasket ve iş ceketi","Ağırbaşlı; hikâyede çizgisi hiç kaymayan tek kişi","Bir yıldır maaş alamayan 37 ailenin sözcüsüdür. Jason'a güvenir, Jason onu da kandırmaya çalışınca mahkemede sadece doğruyu söyler.","I only told them the truth, son. You used to do that too."),
("arthur","Arthur Ward",A,[3],"Elena'nın babası","62 yaşında; seyrek kır saç ve sakal","Tütün rengi palto","Kurnaz, eğlenen bir sokak adamı","Herkes onu öldü bilir. Gece yarısına saniyeler kala 37. işçi olarak karanlıktan çıkar ve tersaneyi kendi ailesi için ister.","Let me tell you why my daughter needed a dead father."),
("ellis","D.I. Ellis",A,[4],"Mali suçlar dedektifi","46 yaşında; kazınmış saç, gözlük","Gri takım, turkuaz kravat","Sakin, kuru, her satırı iki kez okur","Jason'ı iki farklı kayıttan dinler: birinde kurban, ötekinde fail. Emekli olunca bu dava üzerine yedi roman yazar.","They told me I'd be questioning the most honest man in London."),
("celeste","Celeste Marlow",A,[4],"Taksideki kadın","55 yaşında; topuz yapılmış sarı saç","Krem rengi elbise, zümrüt yüzük ve küpeler","Zarif, sabırlı; en uzun oyunu o oynar","Hikâye onun takside unuttuğu zarfla başlar. Tersaneyi 20 milyon sterline alır ve Jason'ın masasına oturur. Zümrüt yalnızca onda görülür.","This man has never told a lie in his life."),
("planner","Düğün organizatörü",B,[1],"Kötü haberi veren kişi","40 yaşında; kısa kızıl saç","Pembe ceket","Telaşlı ve iyi niyetli","Jason'a sağdıcın gelinin odasından çıkmadığını söyler.","It's your best man."),
("guard","Tony",B,[1],"Vale Holding güvenliği","50 yaşında; iri yapılı, kazınmış saç","Koyu takım, siyah kravat","Emir neyse onu yapar","Sahte listeyi Jason'ın cebinden geri aldırır.","That paper stays in the building."),
("reporter","Muhabir",B,[1,3],"Channel Six muhabiri","33 yaşında; kısa kahverengi saç","Kırmızı ceket","Keskin ve hızlı","Önce Ruth'un kapısını çalar, sonra Jason'ın zafer gecesini tek soruyla bitirir.","Quick question. Is this your address?"),
("clerk","Banka görevlisi",B,[1],"Kiralık kasa görevlisi","30 yaşında; toplanmış koyu saç","Mavi bluz","Nazik, eli kolu bağlı","Jason'a kasaya erişiminin o sabah kaldırıldığını söyler.","Access to this box was removed this morning."),
("officer","Polis memuru",B,[1,2],"Jason'ı gözaltına alan polis","41 yaşında; şapkalı","Lacivert üniforma","Sert, sabırsız","Yangın gecesi Jason'ı kelepçeler ve ona kesilmiş kaydı dinletir.","Yeah. They all say that."),
("auditor","Denetçi",B,[3],"Tersane belge denetçisi","38 yaşında; siyah saç, gözlük","Sarı iş montu","Canı sıkkın bir memur","Gece yarısından önce 37 işçinin kartını tek tek okutur.","Valid. Thirty-seven. You're in, sir."),
("malta","Yat görevlisi",B,[4],"Malta'daki görevli","44 yaşında; koyu sakal","Beyaz üniforma","Kibar","Valletta'da Jason'a Londra'dan gelen telefonu getirir.","London's on the phone for you."),
("cabbie","Genç taksici",B,[4],"Son sahnedeki şoför","24 yaşında; açık kahverengi saç","Hardal rengi mont ve atkı","Hevesli, nefes nefese","Yirmi yıl sonra bir zarfla Jason'ın peşinden koşar. Jason onda kendi gençliğini, bir de küçük bir yalanı görür.","Your envelope! It's all there, I counted it twice!"),
]
LINK = {1: "The Most Honest Man in London", 2: "The First Lie", 3: "The One Pound Man", 4: "The Wedding Tie"}


def whole(f):
    """finished encoding: the index is written last"""
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True)
    return r.stdout.strip().startswith("510")


def main():
    for d in ("v", "p", "c"):
        os.makedirs(os.path.join(S, d), exist_ok=True)
    out = []
    for d in json.load(open(os.path.join(FILM, "posts.json"), encoding="utf8")):
        n = d["n"]
        shutil.copy(os.path.join(ROOT, "out/film/covers", f"JASON_Part_{n}_cover.jpg"), f"{S}/p/{n}.jpg")
        shutil.copy(f"{W}/part{n}.mp4", f"{S}/v/part{n}.mp4")
        full, parts = f"{W}/full/part{n}.mp4", []
        if whole(full):
            raw = open(full, "rb").read()
            for k in range(0, len(raw), CUT):
                f = f"v/part{n}-hd-{k // CUT + 1}.mp4"
                open(f"{S}/{f}", "wb").write(raw[k:k + CUT]); parts.append(f)
        size = os.path.getsize(full) if parts else 0
        if len(BLOBS.get(f"part{n}", [])) == len(parts):            # the pieces are stored as assets of the artifact
            parts = ["/_blob/" + b for b in BLOBS[f"part{n}"]]
        out.append(dict(n=n, name=LINK[n], file=f"JASON_Part_{n}.mp4", src=f"v/part{n}.mp4", full=parts, size=size, mb=round(size / 1e6), len="8 dk 30 sn",
                        title=d["title"], alts=d["alt"], desc=d["desc"], tags=d["tags"], pin=d["pin"], ch=d["chapters"]))
    json.dump(out, open(f"{S}/bolumler.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
    K = "id name kind parts role look wear nature story line".split()
    json.dump([dict(zip(K, c)) for c in CAST], open(f"{S}/karakterler.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
    for c in CAST:
        shutil.copy(f"{W}/cast/{c[0]}.jpg", f"{S}/c/{c[0]}.jpg")
    shutil.copy(os.path.join(HERE, "index.html"), f"{S}/index.html")
    shutil.copy(f"{W}/thumb.jpg", f"{S}/thumb.jpg")
    print([(e["n"], e["mb"], len(e["full"])) for e in out], len(CAST))


main()
