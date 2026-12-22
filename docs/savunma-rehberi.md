# BMH-405 savunma rehberi: dersi ve projeyi sıfırdan anlamak

19 Aralık 2026 · Hazım Ablak

Bu rehber, Siirt fıstığı alım sistemi projesini hocaya kendi ağzınla savunabilmen için yazıldı. Sırayla oku: önce ödevin ne olduğu, sonra dersin fikri, sonra projemizin her parçası. Her bölümün sonunda “Hoca sorarsa” cevabı var.

## Sıfır noktası: fıstık nasıl satılır

Program, bir fıstık firmasının kağıt kalemle yaptığı işi bilgisayara taşıyor. Önce gerçek hayattaki kelimeleri bilmek gerekiyor:

| Kelime | Anlamı | Gündelik hayattan benzeri |
| --- | --- | --- |
| Üretici (müstahsil) | Fıstığı yetiştirip satan çiftçi | Pazara domates getiren köylü |
| Firma | Fıstığı satın alan tüccar; bizim program onun | Manav |
| Kooperatif | Çiftçilerin birleşip toplu satış yaptığı ortak şirket; bizim firma kooperatif değil ama alım işi aynı | Apartman sakinlerinin toplu doğalgaz alması |
| Kantar, kantarcı | Çuvalları tartan büyük terazi ve başındaki kişi | Manavın tartısı |
| Dara | Çuvalın kendi ağırlığı; bizde çuval başı 0,5 kg | Domates kasasının ağırlığı |
| Brüt / net | Brüt: çuvalla birlikte; net: yalnız fıstık. 30 çuval, 1.500 kg brüt → 15 kg dara → 1.485 kg net | Kasayla ve kasasız domates |
| Eksper | Fıstığın kalitesini ölçen uzman | Kuyumcunun altın ayarına bakması |
| Çıtlak oranı | Kabuğu kendiliğinden açılmış fıstıkların yüzdesi; yüksekse daha değerli | Açılmış ceviz kolay yenir |
| Nem | Fıstıktaki su; ağırlık yapar ve fıstık çabuk bozulur, fazlası düşülür, çok fazlaysa alınmaz | Islak odun |
| Sınıf (A, B, C) | Kaliteye göre grup; her sınıfın kilo fiyatı farklı | Yumurta boyları |
| Günlük fiyat | Firmanın her gün açıkladığı kilo fiyatı | Benzin fiyatı |
| Stopaj | Çiftçinin vergisi; firma keser, devlete öder | Maaştan kesilen vergi |
| Ticaret borsası, tescil | Alım satımların kaydedildiği kurum; kayıt için küçük pay alır | Tapu dairesine satış kaydı |
| Bağ-Kur | Çiftçinin emeklilik ve sağlık primi | SGK primi |
| Hakediş | Kesintilerden sonra çiftçinin hak ettiği para | Net maaş |
| Müstahsil makbuzu | Firmanın çiftçiden mal aldığını gösteren resmî belge | Fiş |
| Avans | Paranın bir kısmının önden verilmesi; sonraki ödemeden düşülür | Ayın başında yarım maaş, ay sonunda kalanı |

Aklında kalacak sıra: getirir → tartılır → dara düşülür → sınıflanır → fiyatla çarpılır → kesintiler düşülür → avans düşülür → muhasebe hazırlar, patron onaylar, banka yatırır.

## Ödev ne

Ödev, Siirt’te fıstık alan bir firma için yazılım yapmak: üretici fıstığı getirir, kantarda tartılır, kalitesine bakılır, fiyatı hesaplanır, avans ve ödeme yapılır. Hoca bunu Hafta 3’ün 24. slaytında tek paragrafla verdi; başka belge vermeyeceğini de söyledi.

**Bir benzetme.** Bir müşteri sana “bana ev yap” diyor ama kaç oda, kaç kat, bütçe ne söylemiyor. Ustanın işi önce doğru soruları sormak, cevap gelmezse makul bir karar verip bunu yazmak, sonra evi yapmak ve bir müfettişle her odayı kontrol etmektir. Bu derste ev = program, plan = spesifikasyon belgeleri, müfettiş = testler.

**Hoca neyi puanlıyor.** Kodun kendisini değil, kodun etrafındaki aklı. Çünkü kodu artık yapay zekâ da yazabiliyor; yazamadığı şey doğru soruyu sormak, kararı gerekçelendirmek ve sistemin doğru çalıştığını kanıtlamak.

| Bileşen | Pay | Hoca ne yapacak | Bizde karşılığı |
| --- | --- | --- | --- |
| Gizli kabul testleri | %30 | Kendi testlerini sistemimize gönderecek, cevaplar doğru mu bakacak | 32 uç noktalı REST API, 42 kabul kriteri |
| Hatalı sürümleri yakalama | %20 | Bize bozuk programlar verecek; testlerimiz bozukluğu yakalıyor mu bakacak | 220 test; kendi 17 bozuk sürümümüzün 17’si yakalanıyor; model denetimi |
| Sözlü savunma | %20 | 3 dk sunum, 4 dk soru, 3 dk canlı değişiklik | Bu rehber |
| Değişiklik talebi | %15 | 11. haftada “şu kural değişti” diyecek; ne kadar kolay uyarlıyoruz bakacak | Modüller, ADR’ler, parametreler |
| Spesifikasyon ve karar kayıtları | %15 | Belgeleri okuyacak | Aşama 1 ve Aşama 2 belgeleri, ADR-001…007 |

Proje finalin yarısı; diğer yarısı yazılı sınav. Sözlü savunmada “bunu arkadaşım yaptı” ya da “yapay zekâ yaptı” cevabı kabul edilmiyor: her parçayı kendin açıklayabilmelisin.

**Hoca sorarsa: “Projeniz ne yapıyor?”** “Siirt fıstığı alan bir firmanın kantardan bankaya kadar bütün işini yapan bir web sistemi. Tartım, kalite sınıfı, fiyat, kesintiler, avans, ödeme, stok ve raporlar var. Hepsi spesifikasyondan türetilmiş 220 otomatik testle kontrol ediliyor.”

## Dersin tek fikri

Dersin tezi tek cümle: **kod yazmak ucuzladı; ne istediğini bilmek ve olduğunu kanıtlamak pahalılaştı.** Yapay zekâ birkaç dakikada bin satır kod yazıyor ama yanlış şeyi de aynı hızla yazıyor. Bu yüzden mühendisin işi kodun öncesine (ne isteniyor?) ve sonrasına (doğru mu?) kaydı.

15 hafta beş adımlı bir yol gibi düşünülebilir. Proje de bu sırayla yapıldı: önce Aşama 1 belgesi (anla), sonra Aşama 2 belgesi (yaz ve tasarla), sonra program ve 220 test (kanıtla), en son bu rehber (savun).

```mermaid
flowchart TD
    A["1 · Anla: müşteri ne istiyor?<br/>Belirsizlik kaydı, müşteriye sorular, Kano, kapsam diyagramı"] --> B["2 · Yaz: tam olarak ne olacak?<br/>Kabul kriterleri, sınır örnekleri, durum makinesi, sözleşme"]
    B --> C["3 · Tasarla: nasıl bölünecek?<br/>Modüller (Parnas), hexagonal mimari, C4, karar kayıtları"]
    C --> D["4 · Kanıtla: gerçekten öyle mi?<br/>Kara kutu test, özellik testi, mutasyon testi, model denetimi, CI"]
    D --> E["5 · Savun: teori kafanda mı?<br/>Hata kaynağı analizi, değişiklik talebi, sözlü savunma"]
    D -. "Test başarısız olursa önce spesifikasyona dön" .-> B
```

En önemli ok, alttan yukarı dönen ok. Bir test başarısız olunca hemen kodu ya da testi değiştirmeyiz; önce “spesifikasyon mu yanlış, test mi, ürün mü?” diye sorarız. Bizim projede bulunan en ciddi hata (borçlu üreticiye avans) böyle bulundu: hata kodda değil, planda çıktı.

**Hoca sorarsa: “Bu dersin ana fikri ne?”** “Kodu yapay zekâ da yazabiliyor; mühendisin değeri ne istendiğini doğru belirlemek, kararı gerekçelendirmek ve sistemin doğru olduğunu testle kanıtlamak.”

## Kavramlar

Dersin bütün kavramları bu tabloda. Her satırda kavramın sade anlamı, bir benzetme, projemizde nerede olduğu ve hoca sorarsa söyleyeceğin cümle var. Ezberleme; benzetmeyi anla, cümle kendiliğinden gelir.

### 1 · Anla: müşteri ne istiyor?

| Kavram | Sade anlamı | Benzetme | Projemizde | Hoca sorarsa |
| --- | --- | --- | --- | --- |
| Problem tanımı | Müşterinin kendi cümleleriyle anlattığı ihtiyaç | Ev isteyenin “bana güzel bir ev” demesi | Hafta 3 slayt 24 | “Tek paragraftı; eksik ve muğlak yerlerini belirsizlik kaydına yazdık.” |
| Belirsizlik kaydı | Problem tanımında iki türlü anlaşılabilecek her cümlenin listesi | “Büyük oda” kaç metrekare? | Aşama 1’de B-01…B-30, sonra B-31 | “Her belirsizliğe tür, olası yorumlar, müşteriye soru ve karar yazdık.” |
| Belirsizlik türleri | Sözcüksel, yapısal, kapsam, gönderim, muğlaklık, eksiklik | “Banka” oturulan mı, para yatırılan mı (sözcüksel) | Kayıtta her satırın türü var | “En çok eksiklik türü çıktı: avans sınırı, nem kesintisi hiç söylenmemişti.” |
| Paydaş | Sistemden etkilenen herkes | Evde oturan, komşu, belediye | 14 paydaş: üretici, kantarcı, eksper, muhasebe, banka, vergi dairesi… | “Yalnızca kullananlar değil, vergi dairesi ve borsa gibi etkilenenler de var.” |
| Kapsam diyagramı | Ortada sistem, etrafında dış dünya, aralarında oklar | Evin tapu krokisi: sınır nerede biter | Aşama 1’deki diyagram | “Eksik kutu eksik gereksinim demek; banka ve borsa kutuları sayesinde ödeme ve tescil eklendi.” |
| Kano modeli | Gereksinimleri üçe ayırır: olmazsa olmaz, ne kadar çok o kadar iyi, şaşırtan | Evde çatı (olmazsa olmaz), oda sayısı, akıllı ev | Fiş yazdırma olmazsa olmaz; banka sonucu takibi şaşırtan | “Müşteri olmazsa olmazları söylemez, çünkü açık sanır; biz kendimiz ekledik.” |
| MoSCoW | Önceliklendirme: Must, Should, Could, Won’t | Önce temel, sonra boya, en son süs | Hikâyelerde öncelik sütunu | “Önce tartım ve ödeme (Must), raporlar sonra.” |
| Önerilen karar | Müşteri cevap vermeyince bizim verdiğimiz, gerekçeli ve geri alınabilir karar | Usta “pencereyi güneye koydum, istemezsen değiştiririz” der | K-01…K-20 | “Hoca belge vermedi; her boşluğu kararla doldurduk, hepsi parametre olduğu için değişebilir.” |

### 2 · Yaz: tam olarak ne olacak?

| Kavram | Sade anlamı | Benzetme | Projemizde | Hoca sorarsa |
| --- | --- | --- | --- | --- |
| Ortak dil | Herkesin aynı kelimeye aynı anlamı verdiği sözlük | Ustayla “kiriş” kelimesinde anlaşmak | Aşama 2 “Ortak dil” tablosu: net, değerlenen, hakediş… | “Kodda da aynı kelimeler var; tablodaki “hakediş” kodda `hakedis`.” |
| Kullanıcı hikâyesi | “Bir ... olarak ... istiyorum, böylece ...” cümlesi | Müşterinin dileği | US-01…US-09 | “Kimin, neyi, neden istediğini tek cümlede söyler.” |
| Kullanım senaryosu | Bir işin adım adım akışı ve ters giden durumlar (3a, 3b) | Evin kullanım kılavuzu | UC-01 tartım, UC-02 sınıflandırma, UC-04 avans, UC-05 ödeme | “Ana akış ve alternatif akışlar var; mesela 3a: dara ağırlıktan fazla.” |
| Kabul kriteri | Given-When-Then biçiminde, somut sayılı tek örnek | “Şu dolaba şu tencere sığmalı” | 42 kriter: AC-01…AC-52 | “Her kriter bir test oldu; beklenen sayı belgeden geliyor.” |
| Sınır örneği | Kuralın tam kenarındaki değer | Asansör 8 kişilik: 8’de çalışır mı, 9’da? | %85 çıtlak A mı B mi; nem tam %7,0 | “Hatalar en çok sınırda olur; A eşiği 85 dahil, 84,99 B.” |
| Karar tablosu | Birden çok koşulun her birleşimi için sonuç | Elektrik sigortası tablosu | KT-1 teslimat sınıfı, KT-2 kesintiler, KT-3 geçerli fiyat | “Koşulları satır satır yazınca unutulan birleşim kalmaz.” |
| Durum makinesi | Bir şeyin hangi durumlardan geçtiği ve neyin geçişi tetiklediği | Trafik lambası: kırmızıdan direkt yeşile geçemez | Teslimat 7 durum: TARTILDI → SINIFLANDIRILDI → ÖDEME\_BEKLİYOR → ÖDENDİ… | “Ödenmiş bir teslimat yeniden sınıflandırılamaz; tabloda o hücre yasak.” |
| Geçiş tablosu | Durum makinesinin tablo hâli; her hücre: yeni durum, “—” (yasak) ya da “?” (bilinmiyor) | Lambada hangi düğme hangi renkte çalışır | 3 tablo; “?” hücresi B-31 oldu | “Yasak hücrelerin hepsini olumsuz testle denedik: 45 + 16 test.” |
| Ön koşul / son koşul | İşlemden önce doğru olması gereken / sonra doğru olan | Pişirmeden önce fırın açık olmalı; sonra yemek pişmiş olur | 6 işlem sözleşmesi | “Ödeme hazırlanmadan önce sınıflandırılmış teslimat olmalı; sonra hepsi ÖDEME\_BEKLİYOR olur.” |
| Değişmez | Her zaman doğru kalması gereken kural | Banka hesabı eksiye düşmez | D-1…D-8; D-1: ödenen para teslim edilen değeri aşmaz | “Hiçbir işlem sırası bunu bozamaz; özellik testleri binlerce rastgele sırayla dener.” |
| Dokunulmayanlar | Bir işlemin değiştirmediği şeyler | Tamirci musluğu onarırken duvara dokunmaz | Sözleşmelerde “değişmeyenler” | “Ödeme iptali teslimatların tartımını değiştirmez.” |
| Kalite senaryosu | Hız, güvenilirlik gibi özelliklerin ölçülebilir hâli | “Kapı 3 saniyede açılmalı” | QS-1…QS-7 | “Aynı anda iki ödeme isteği gelirse yalnızca biri geçer; test var.” |
| Geçersiz durumu yazılamaz kılmak | Yanlış değeri baştan imkânsız yapmak | Prize ters takılamayan fiş | Para kuruş cinsinden tam sayı; ondalıklı sayı yok | “Kayan nokta yuvarlama hatası yapamasın diye bütün para kuruş, ağırlık 0,1 kg biriminde.” |

### 3 · Tasarla: nasıl bölünecek?

| Kavram | Sade anlamı | Benzetme | Projemizde | Hoca sorarsa |
| --- | --- | --- | --- | --- |
| Bilgi gizleme (Parnas) | Değişebilecek her kararı bir modülün içine sakla | Prizin arkasındaki kablo: priz aynı kalır, kablo değişir | Her dosyanın ilk satırı gizlediği kararı söyler | “Kesinti oranları değişirse yalnızca kesinti modülü değişir.” |
| Derin modül | Basit dışarıdan görünüş, çok iş içeride | Basit bir düğme, arkasında karmaşık makine | `odeme.hazirla` tek çağrı, içinde avans, borç, kesinti | “Arayüzü küçük, işi büyük.” |
| SOLID | Beş tasarım ilkesi; en önemlisi tek sorumluluk ve genişlemeye açık olmak | Her aletin tek işi | Kesintiler bir kural listesi: yeni kesinti = listeye bir satır | “Yeni bir kesinti eklemek için mevcut kodu değiştirmiyoruz.” |
| Hexagonal mimari | İş kuralları ortada, dış dünya (web, veritabanı, saat) kenardaki adaptörlerde | Evin iskeleti ile tesisatı ayrı | `fistik/alan` çekirdek, `portlar`, `baglastiricilar`, `api` | “Çekirdek web’i bilmez; bunu bir mimari test kontrol ediyor.” |
| Modüler monolit | Tek program, içi düzgün bölmeli | Tek ev, içinde ayrı odalar | 10 çekirdek modül, tek sunucu | “Mikroservis gereksiz; bir firma, günde birkaç yüz teslimat.” |
| Port / adaptör | Çekirdeğin “bana saat lazım” demesi (port) ve bunu sağlayan parça (adaptör) | Priz (port), fiş (adaptör) | `Saat` portu: gerçek saat ya da testte ayarlanabilen saat | “Testte saati elle ayarlayabiliyoruz, çünkü saat bir port.” |
| C4 | Mimariyi dört yakınlıkta çizmek: bağlam, kapsayıcı, bileşen, kod | Harita: ülke, şehir, mahalle, sokak | Aşama 2 mimari diyagramı | “Bağlam ve kapsayıcı düzeyini çizdik.” |
| Conway yasası | Sistem, onu yapan ekibin iletişim yapısına benzer | Dört ekip dört parçalı sistem yapar | Tek kişilik ekip, tek monolit | “Tek başıma yaptığım için modüler monolit doğal seçimdi.” |
| ADR (karar kaydı) | Önemli kararın bağlamı, seçenekleri, kararı, gerekçesi, sonuçları | Evin tadilat defteri: neden duvarı yıktık | ADR-001…007 | “Altı ay sonra biri ‘neden böyle?’ diye sorarsa cevap yazılı.” |
| Arayüz sözleşmesi | Sistemin dışarıya söz verdiği istek ve cevaplar | Restoran menüsü: mutfağı görmezsin, menüye güvenirsin | 32 uç noktalı REST API | “Gizli testler bu sözleşmeden konuşur; kodun içine bakmaz.” |
| Hyrum yasası | Yeterince kullanıcı varsa, sistemin her gözlenen davranışına biri güvenir | Hep 5 dakika geç gelen otobüse göre ev saatini ayarlayan | Hata kodları ve sayı biçimi sabit | “Sözleşmede yazmayanı da değiştirirken dikkatli oluruz.” |

### 4 · Kanıtla: gerçekten öyle mi?

| Kavram | Sade anlamı | Benzetme | Projemizde | Hoca sorarsa |
| --- | --- | --- | --- | --- |
| Test kâhini | Doğru cevabı söyleyen kaynak | Sınavın cevap anahtarı | Beklenen sayılar spesifikasyondan | “Beklenen değeri asla koda bakarak yazmadık; koda bakarsak hatayı da doğru sanırız.” |
| Kara kutu test | İçine bakmadan, sadece giriş ve çıkışla test | Arabayı motorunu açmadan sürerek denemek | 220 testin hepsi REST API’den | “Testler başka bir bilgisayardaki sunucuya karşı da çalışıyor.” |
| Denklik sınıfları | Aynı davranan girdileri gruplayıp her gruptan bir tane denemek | Her yaş grubundan bir kişiyle bilet makinesini denemek | T-DS 24 test: boş, harf, eksi, eksik hane | “Binlerce TCKN denemek yerine her geçersiz türden birini denedik.” |
| Sınır değer analizi | Sınıfların kenarlarını denemek | 18 yaş: 17, 18, 19 | T-SB 16 test | “Kapasite 30.000 kg: 30.000 geçer, 30.000,1 reddedilir.” |
| Özellik tabanlı test | Örnek değil kural yazarsın; bilgisayar binlerce rastgele örnek üretir | “Hangi sırayla yerleştirirsen yerleştir dolap devrilmemeli” | P-1…P-7 (Hypothesis kütüphanesi) | “Rastgele işlem dizileriyle değişmezlerin bozulmadığını deniyor.” |
| Diferansiyel test | Aynı işi yapan iki programı karşılaştırmak | İki hesap makinesinde aynı işlem | Tarayıcı çekirdeği ve Python sunucusu aynı kuralları uygular | “İki ayrı uygulama aynı sonucu vermeli.” |
| Mutasyon testi | Programı bilerek bozup testlerin yakalayıp yakalamadığına bakmak | Müfettişi sınamak için bilerek kusurlu oda bırakmak | 17 mutant, 17’si yakalandı (%100) | “Hocanın %20’lik bölümü tam olarak bu; kendimiz önceden prova ettik.” |
| Eşdeğer mutant | Değiştirilen ama davranışı hiç değişmeyen mutant | Kusur diye bırakılan ama aslında kusur olmayan şey | M-02’nin ilk hâli | “Nem tam 7’de kesinti zaten 0, bu yüzden ≤ ile < farkı yok; onu değiştirdik.” |
| Goodhart yasası | Ölçü hedef olunca iyi ölçü olmaktan çıkar | Sadece sınav sorularını ezberleyen öğrenci | Açılan gizli testlere özel kod yazmak yasak | “Test geçsin diye kod yazmayız; önce spesifikasyona döneriz.” |
| CI (sürekli entegrasyon) | Her değişiklikte testleri otomatik çalıştıran hat | Fabrikada her ürünün banttan geçerken kontrol edilmesi | GitHub Actions: `dogrulama.yml`, `gece.yml` | “Test dosyası değişirse insan onayı gerekiyor; testi gevşetip geçirmek engelleniyor.” |
| Regresyon testi | Düzeltilen hata geri gelmesin diye yazılan test | Tamir edilen musluğa “bir daha akmasın” kontrolü | HKA-01 ve HKA-06 testleri | “Testi önce düzeltmesiz kodda çalıştırdık, kırmızı olduğunu gördük.” |

### 5 · Savun ve agent ile çalış

| Kavram | Sade anlamı | Benzetme | Projemizde | Hoca sorarsa |
| --- | --- | --- | --- | --- |
| Hata kaynağı analizi | Her hatanın nereden geldiğini 5 sınıftan birine koymak | Kaza raporu: yol mu, araba mı, sürücü mü | `docs/hata-kaynagi-analizi.md`, HKA-01…06 | “Hataların çoğu koddan değil, spesifikasyon ve testten çıktı.” |
| Suçlamasız analiz | Kişiyi değil süreci suçlamak | “Kim yaptı” değil “neden mümkündü” | Raporda kişi adı yok | “‘Agent yaptı’ tek başına sebep değil; neden yakalanmadığını yazdık.” |
| Değişiklik talebi | Müşterinin sonradan kural değiştirmesi | Ev bitmek üzereyken “bir oda daha” | Örnek: sınıfa göre farklı avans oranı | “Beş adım: etki analizi, ADR, önce spesifikasyon ve test, sonra kod, sonra regresyon.” |
| Bağlam mühendisliği | Yapay zekâya doğru belgeleri vererek çalışmak | Ustaya planı vermeden iş yaptırmamak | Kabul kriteri + sözleşme + ADR + “test dosyasına dokunma” | “Agent’a hep spesifikasyon parçasını verdik, beklenen değeri ona bırakmadık.” |
| Uydurulmuş paket adı | Yapay zekânın var olmayan bir kütüphane adı önermesi; saldırganlar o adla zararlı paket yükler | Sahte marka yedek parça | CI’da `pip-audit`; kullanılan paketler bilinen paketler | “Her paketi elle doğruladık: FastAPI, Hypothesis, pytest, httpx.” |
| Teori (Naur) | Programın asıl değeri, onu yapanın kafasındaki anlayıştır | Tarifi bilen aşçı ile tarifi okuyan | Sözlü savunma | “Bu yüzden her kararı kendim anlatabilmeliyim.” |

## Bir teslimatın hikâyesi

Ali Yılmaz 15 Eylül 2026’da 20 çuval fıstık getiriyor ve sonunda bankasına 275.661,44 TL yatıyor. Bu sayı, sistemdeki her kuralın sırayla uygulanmasıyla çıkıyor. Hocaya projeyi anlatmanın en kolay yolu bu hikâye: her adımda hangi kişi, hangi ekran, hangi kural ve teslimat hangi duruma geçiyor.

1. **Kayıt (kantarcı).** Ali ilk kez geliyor; kantarcı adını, TC kimlik numarasını, IBAN’ını ve vergi durumunu (müstahsil) girer. Sistem TCKN ve IBAN’ın geçerli olduğunu kontrol eder; aynı TCKN ikinci kez kaydedilemez (409 TCKN\_KAYITLI).
2. **Tartım (kantarcı).** Brüt 1.000,0 kg, 20 çuval. Her çuvalın darası 0,5 kg, yani 10,0 kg düşülür: **net 990,0 kg**. Fiş numarası verilir. Teslimat **TARTILDI** durumuna geçer.
3. **Sınıflandırma (eksper).** Numune ölçülür: çıtlak oranı %88, nem %9,0.
   1. Nem %7’nin üstünde, fazlası kadar ağırlık düşülür: (9,0 − 7,0) × 990,0 / 100 = **19,8 kg**. Değerlenen ağırlık **970,2 kg**.
   2. Çıtlak %88, A eşiği %85, yani **A sınıfı**. O anda geçerli A fiyatı 400,00 TL/kg.
   3. Brüt tutar: 970,2 × 400,00 = **388.080,00 TL**.
   4. Kesintiler: stopaj %2 = 7.761,60 · borsa %0,2 = 776,16 · Bağ-Kur %1 = 3.880,80.
   5. **Hakediş 375.661,44 TL.** Teslimat **SINIFLANDIRILDI** durumuna geçer ve stokta A sınıfına 970,2 kg eklenir.
4. **Avans (yönetici).** Ali para istiyor. Avans en fazla açık hakedişin %50’si olabilir: 187.830,72 TL. Yönetici 100.000,00 TL avans verir. 200.000 isteseydi sistem reddederdi (422 AVANS\_LIMIT\_ASIMI).
5. **Ödeme hazırlama (muhasebe).** Muhasebe ödemeyi hazırlar: 375.661,44 − 100.000,00 avans = **275.661,44 TL**. Ödeme **HAZIRLANDI**, teslimat **ÖDEME\_BEKLİYOR** olur.
6. **Onay (yönetici).** Parayı hazırlayan kişi onaylayamaz; bu yüzden onay yöneticide. Ödeme **ONAYLANDI** olur.
7. **Banka sonucu.** Banka havaleyi yapınca “başarılı” bildirir: ödeme **TAMAMLANDI**, teslimat **ÖDENDİ**. Banka “başarısız” derse (IBAN kapalı gibi) ödeme **BAŞARISIZ** olur ve yeniden hazırlanabilir; para kaybolmaz.
8. **Sonrası.** Ertesi iş günü borsa tescil raporunda bu alım görünür. Ali kendi tokenıyla yalnızca kendi dökümünü görür.

**Ya bir şey yanlış giderse?**

| Durum | Sistem ne yapar | Kural |
| --- | --- | --- |
| Ali sınıfa itiraz eder | Teslimat İTİRAZDA olur, ödeme hazırlanamaz; yeniden ölçülünce yeni sınıf geçerli | Sınıflandırmadan sonra, ödemeden önce |
| Kantar yanlış tartmış, ödeme yapılmamış | Yönetici gerekçe yazarak düzeltir; hakediş yeniden hesaplanır, geçmişte eski değer görünür | Gerekçe zorunlu |
| Kantar yanlış tartmış, ödeme yapılmış | Teslimat değişmez; fark bir düzeltme kaydı (borç ya da alacak) olarak sonraki ödemeye eklenir | K-17, ADR-005 |
| Ali borçlu kaldı, yeni avans istiyor | Borç avans limitinden düşülür | HKA-01’den sonra eklenen kural |
| Nem %15’in üstünde | Teslimat REDDEDİLDİ; fıstık alınmaz | NEM\_RED eşiği |
| Fiyat girilmemiş | Sınıflandırma yapılamaz (422 FIYAT\_TANIMSIZ) | Geçerli fiyat tartım anına göre |
| İki muhasebeci aynı anda ödeme hazırlar | Yalnızca biri geçer, diğeri 409 alır | D-6, kilit |

**Hoca sorarsa: “275.661,44 nasıl çıktı?”** “Net 990, nem kesintisi 19,8, değerlenen 970,2 kilo; A fiyatı 400’den 388.080 brüt. Stopaj, borsa, Bağ-Kur düşünce hakediş 375.661,44; 100.000 avans düşünce 275.661,44.” Bu cümleyi ezbere bil; savunmada en çok işe yarayacak cümle bu.

## Proje dosyaları

Proje dört katmandan oluşur: ortada iş kuralları (çekirdek), kenarlarda dış dünyayla konuşan parçalar, dışarıda testler. Çekirdek web’i, veritabanını ya da saati doğrudan tanımaz; bunları portlar aracılığıyla ister. Hoca “şu kural nerede?” diye sorarsa bu tablodan cevap verirsin.

| Yer | Ne iş yapar | Hoca “nerede?” diye sorarsa |
| --- | --- | --- |
| `fistik/alan/temel.py` | Ortak parçalar: durumlar (TARTILDI…), kayıt tipleri, yuvarlama, hata | “Yuvarlama tek yerde: `yuvarla`, yarım kuruş yukarı.” |
| `fistik/alan/uretici.py` | Üretici kaydı, TCKN ve IBAN kontrolü | “TCKN algoritması burada.” |
| `fistik/alan/tartim.py` | Tartım, dara, kapasite, düzeltme, iptal | “Dara ve düzeltme burada.” |
| `fistik/alan/kalite.py` | Sınıf bulma, nem kesintisi, itiraz | “A/B/C eşikleri burada.” |
| `fistik/alan/fiyat.py` | Günlük fiyat, sürümlü parametreler | “Oranların hepsi parametre; geçmiş teslimat eski parametreyle kalır.” |
| `fistik/alan/kesinti.py` | Stopaj, borsa, Bağ-Kur kuralları listesi | “Yeni kesinti = listeye bir kural.” |
| `fistik/alan/avans.py` | Avans limiti ve avans verme | “%50 kuralı ve borç düşümü burada.” |
| `fistik/alan/odeme.py` | Ödeme hazırlama, onay, iptal, banka sonucu, bakiye | “Avans mahsubu ve borç burada.” |
| `fistik/alan/stok.py` | Depodaki A/B/C miktarı, çıkış | “Stok kayıtlardan hesaplanır, ayrıca saklanmaz.” |
| `fistik/alan/rapor.py` | Günlük alım, borsa tescil, üretici dökümü | “Tescil ertesi iş günü, hafta sonu atlanır.” |
| `fistik/alan/yetki.py` | Hangi rol hangi işi yapar | “Rol tablosu tek yerde.” |
| `fistik/portlar.py` | Depo ve Saat portları | “Çekirdeğin dış dünyadan istedikleri.” |
| `fistik/baglastiricilar/bellek.py` | Bellekte depo, gerçek saat, testte ayarlanan saat | “Veritabanına geçmek = yeni bir bağlaştırıcı, çekirdek değişmez.” |
| `fistik/api/uygulama.py` | REST API (FastAPI), tokenlar, kilit | “Dış dünyaya açılan kapı.” |
| `web/` | Web arayüzü; `cekirdek.js` aynı kuralların tarayıcı kopyası | “Sunucu yoksa da çalışır; 58 testi var.” |
| `tests/` | 220 kara kutu testi | “Hepsi API üzerinden, kodu görmeden.” |
| `mutantlar/` | 15 bilerek bozulmuş sürüm ve çalıştırıcı | “Testlerimiz 15’ini de yakalıyor.” |
| `.github/workflows/` | CI: her gönderimde ve her gece testler | “GitHub Actions’ta yeşil.” |
| `docs/hata-kaynagi-analizi.md` | Hata raporu HKA-01…06 | “Hafta 14 şablonu.” |
| `render.yaml` | Canlı sunucu ayarları | “Render bunu okuyup kurar.” |

**Neden para kuruş, ağırlık 0,1 kg birimli tam sayı?** Bilgisayar 0,1 + 0,2 işlemini 0,30000000000000004 diye hesaplar. Parayı ondalıklı sayıyla tutarsak kuruş kaymaları olur. Bu yüzden 375.661,44 TL sistemde 37566144 kuruş olarak durur; yuvarlama tek bir fonksiyonda, yarım kuruş yukarı yapılır.

**Hoca sorarsa: “Mimariniz ne?”** “İçi hexagonal modüler monolit. İş kuralları `fistik/alan` içinde, dış dünyayı import etmiyor; bunu bir mimari test kontrol ediyor. Saat ve depo port; testte saati elle ayarlayabiliyoruz, ileride veritabanına geçmek yeni bir bağlaştırıcı yazmak demek.”

## 3 dakikalık sunum metni

Hoca sunumda iki şey istiyor: en önemli iki karar ve en öğretici hata. Aşağıdaki metin yüksek sesle yaklaşık 3 dakika sürer. Kelimesi kelimesine ezberleme; her paragrafın ilk cümlesini bil, gerisini kendi sözlerinle söyle.

**Giriş (20 saniye).** “Siirt fıstığı alım sistemini tek başıma yaptım. Elimde yalnızca bir paragraflık problem tanımı vardı. İlk iş, o paragraftaki 30 belirsizliği listelemek oldu; müşteri cevabı gelmediği için her biri için gerekçeli bir karar yazdım ve hepsini parametre yaptım, böylece müşteri farklı derse tek bir değer değişir.”

**Birinci karar: avansın sınırı (50 saniye).** “Problem tanımı avansın ne kadar olabileceğini söylemiyordu. Üç seçenek vardı: sınırsız, sabit tavan, ya da üreticinin ödenmemiş hakedişinin bir oranı. Üçüncüyü seçtim, çünkü ‘firma üreticiye teslim ettiği ürünün değerinden fazla para ödemez’ değişmezini kendiliğinden koruyor. Oran parametre olduğu için ‘kalite sınıfına göre farklı avans oranı’ gibi bir talep yalnızca avans modülünü değiştirir. Bu karar ADR-007’de yazılı; olumsuz sonucunu da yazdım: henüz teslimat yapmamış üretici avans alamıyor.”

**İkinci karar: parayı tam sayı kuruş olarak tutmak (40 saniye).** “Bilgisayarda ondalıklı sayılar kuruş kaydırır. 375.661,44 liralık bir hakedişte bir kuruş fark bile müstahsil makbuzunu bozar. Bu yüzden bütün para kuruş, ağırlık 0,1 kilo, oranlar baz puan cinsinden tam sayı. Yuvarlama tek bir fonksiyonda, yarım kuruş yukarı. Yanlış sayıyı yazılamaz yapmış oldum; dersteki ‘geçersiz durumu yazılamaz kıl’ ilkesi.”

**En öğretici hata (60 saniye).** “Testlerimin hepsi yeşilken bir hata buldum ve hata kodda değil plandaydı. Bir kuralım ‘avans, açık hakedişin yarısı kadar’ diyordu. Başka bir kuralım ‘ödenmiş teslimatta kantar hatası çıkarsa fark üreticiye borç yazılır’ diyordu. İkisini birlikte düşünmemişim: borçlu bir üretici yeni teslimatı için yine avans alabiliyordu ve firma alacağından fazla para ödüyordu. Rastgele testler bunu 300 denemede bile bulamadı, çünkü dört adımlı nadir bir sıra gerekiyor. Ders şu: yeni bir kayıt türü eklenince bütün değişmezler o kayıtla yeniden düşünülmeli. Kuralı düzelttim, belgeyi güncelledim ve önce eski kodda kırmızı yanan bir regresyon testi yazdım. Hata kaynağı raporunda HKA-01, sınıfı: spesifikasyon hatası.”

**Kapanış (10 saniye).** “Sonuç: 220 test, kendi bozduğum 17 sürümün 17’si yakalanıyor ve sistem canlıda çalışıyor.”

**Sunumda yapılmayacaklar.** Slayt okumak, “yapay zekâ yazdı” demek, ezber cümlelerde takılıp kalmak. Bir şeyi unutursan Ali Yılmaz örneğine dön; her şey oradan anlatılabilir.

## Hocanın sorabileceği sorular

Bireysel soru kısmı 4 dakika. Hoca genelde “neden?” ve “şu değişse ne olur?” diye sorar. Her cevabın kalıbı aynı: **kararı söyle, gerekçesini söyle, nerede yazılı olduğunu söyle.**

| Soru | Kısa cevap |
| --- | --- |
| Problem tanımında hangi belirsizlik en riskliydi? | Avansın sınırı ve nem kesintisi. İkisi de doğrudan parayı etkiliyor ve hiç söylenmemişti. B-16, B-17 ve K-13 ile kapattık. |
| Müşteri cevap vermeseydi ne yapardın? Verdiğin kararlar yanlışsa? | Her boşluğa “önerilen karar” yazdım, gerekçesiyle. Sayıların hepsi parametre; müşteri farklı derse Ayarlar’dan değişir, geçmiş teslimatlar eski değerle kalır. |
| Kabul kriteriyle test arasındaki fark ne? | Kabul kriteri belgede yazan beklenen davranış; test onu otomatik kontrol eden kod. Bizde her kriter bir test: AC-10 → `test_AC10`. |
| Beklenen değerleri kim belirledi? | Spesifikasyon. Testin beklenen sayısını asla koda bakarak yazmadım; koda bakarsam hatalı sonucu da doğru sanırım (test kâhini). |
| Neden mikroservis değil? | Tek firma, günde birkaç yüz teslimat, tek geliştirici. Mikroservis ağ, dağıtım ve tutarlılık yükü getirir; modüler monolit aynı ayrışmayı bu yük olmadan veriyor (Conway). |
| Çekirdeğin dış dünyayı bilmediğini nasıl kanıtlıyorsun? | Bir mimari test, `fistik/alan` içindeki dosyaların `api` ya da `baglastiricilar` import etmediğini kontrol ediyor; ederse test kırmızı. |
| Durum makinesinde “?” hücresi ne demek? | Ne olacağını bilmediğimiz geçiş. Bizde B-31: reddedilmiş teslimata itiraz edilebilir mi? Müşteriye sorulacak soru olarak kayda yazdık. |
| Yasak geçişleri nasıl test ettin? | Geçiş tablosundaki her “—” hücresi için bir olumsuz test: o durumdayken o işlem 409 GECERSIZ\_DURUM vermeli. Teslimatta 45, ödemede 16 tane. |
| Mutasyon skorunuz %100; bu testleriniz mükemmel mi demek? | Hayır. Yalnızca bizim düşündüğümüz 15 hatayı yakalıyor demek. Skoru hedef yaparsak Goodhart tuzağına düşeriz; HKA-01’i hiçbir mutant temsil etmiyordu. |
| Eşdeğer mutant nedir, sizde var mıydı? | Kodu değiştiren ama davranışı değiştirmeyen mutant. M-02’nin ilk hâli: nem tam %7’de kesinti zaten sıfır olduğu için “≤” ile “<” aynı sonucu veriyordu. Onu gerçek bir hatayla değiştirdik. |
| Özellik tabanlı test neyi buldu? | Tarayıcı çekirdeğinde 40.000 rastgele işlemde D-1’in avans anı dışında aşılabildiğini gösterdi; incelediklerimizde bu spesifikasyona uygundu ve değişmezin ne zaman geçerli olduğunu netleştirdik (HKA-04). |
| CI’da test dosyası değişirse neden insan onayı isteniyor? | Agent ya da ben, geçmeyen testi gevşetip “yeşil” yapabiliriz. Testi değiştirmek, beklenen davranışı değiştirmek demek; bunu bir insan onaylamalı. |
| Yapay zekâ kullandın mı? Nasıl denetledin? | Kullandım. Ona hep spesifikasyon parçasını verdim, beklenen değerleri ona bırakmadım, ürettiği kodu testlerle ve mutantlarla sınadım. HKA-06 bunun örneği: sonradan eklenen bir kolaylık ucu yetki kontrolü atlamıştı, belgeyi güncellerken yakaladım. |
| Kesinti oranları gerçek mi? | Örnek değerler. Stopaj için kaynaklar %2 ile %4 arası farklı rakam veriyor; Aşama 1’de bu çelişkiyi yazdım. Hepsi parametre, müşteri doğrular. |
| Sunucu çökerse veriler ne olur? | Kaybolmaz: kayıtlar PostgreSQL veritabanında (Neon), her yazma tek bir işlem (transaction). Önce bellekteydi; `Depo` bir port olduğu için veritabanına geçerken çekirdek değişmedi (ADR-008). |
| İki kişi aynı anda aynı üreticiye ödeme hazırlarsa? | Yalnızca biri geçer, diğeri 409 ODEME\_ZATEN\_VAR alır. Sunucudaki kilit bunu sağlıyor ve aynı anda iki istek gönderen bir test var (D-6). |
| Neden ödemeyi hazırlayan onaylayamıyor? | Görevler ayrılığı: parayı tek kişi hem hazırlayıp hem onaylarsa hata ya da suçistimal kimseye takılmaz. Hazırlama muhasebede, onay yöneticide. |

| Soru | Kısa cevap |
| --- | --- |
| Formal yöntem kullandınız mı? | Evet, küçük bir model denetleyicisi yazdım (Hafta 6). Bir üretici ve iki teslimatlık bir dünyada 12 adıma kadar bütün işlem sıralarını deniyor, 31.424 farklı durum, ve her adımdan sonra değişmezleri kontrol ediyor. TLA+ yerine çekirdeğin kendisini model olarak kullandım; bulunan karşı örnek doğrudan gerçek bir hata. |
| Model denetimi ne buldu? | Rastgele testlerin bulamadığı iki tasarım hatası. HKA-07: ödeme sürerken verilen avans, sonra itiraz gelince firmayı fazla ödemeye götürüyordu. HKA-08: ödenmiş teslimat düzeltilince doğan borç önceden hazırlanmış ödemeye girmiyordu. İkisinde de kural: süren ödeme varken bu işlemler 409 ACIK\_ODEME\_VAR ile reddedilir. |
| Kimin ne yaptığını nasıl biliyorsunuz? | Artık var: kullanıcı adı ve parolayla giriş yapılıyor (deneme hesapları giriş ekranında yazıyor). Sunucu rolü kişi listesinden buluyor ve işlem günlüğüne kişinin adını yazıyor (denetim izi, QS-3). Gerçek kullanımda yalnızca kimlik bağlaştırıcısı değişir; çekirdek yalnızca rolü görür. |
| TCKN neden yıldızlı? | Kişisel veri (KVKK). Listelerde maskeli görünür; tam numara yalnızca arama için kullanılır. |
| Lean nedir, projede ne yaptınız? | Lean 4 bir kanıt doğrulayıcısı: yazdığım matematiksel kanıtı bilgisayar adım adım denetliyor. 11 teorem kanıtladım: yuvarlama en fazla yarım kuruş kaydırır, nem kesintisi net ağırlığı geçemez, hakediş eksiye düşmez, limite sığan avans hak edileni aşmaz (D-1), ödenmiş teslimat geri dönmez, banka onayı olmadan hiçbir olay dizisi teslimatı ödenmiş yapamaz. Test birkaç sayıyı dener; kanıt bütün sayılar için geçerlidir. CI’da her değişiklikte \`lake build\` çalışır. |
| Kanıt yazarken bir şey buldunuz mu? | Evet, HKA-09. Kanıtlar ancak “avans oranı en fazla %100, kesinti oranları toplamı en fazla %50” varsayımıyla tamamlandı. Sistem bunları kontrol etmiyordu; yönetici avans oranını %150 yapabiliyordu. Lean, sınır olmadan hakedişin eksiye düştüğü bir karşı örnek de verdi. Sınırları kurala ekledim. Ders: bir kanıtın varsayımları, sistemin uyması gereken kurallardır. |
| Lean Python kodunu mu kanıtlıyor? | Hayır, spesifikasyondaki formülleri ve durum tablosunu kanıtlıyor. Kodun bu formüllere uyduğunu testler gösteriyor; ayrıca bir test, Lean’deki geçiş tablosunun API üzerinden denenen tabloyla birebir aynı olduğunu denetliyor. |
| Parolalar nasıl saklanıyor? | Düz metin değil: tuzlanmış PBKDF2-SHA256 özeti, 200.000 tur. Art arda 5 hatalı denemede hesap 5 dakika kilitlenir. Girişte imzalı bir oturum tokenı verilir; biri tokenı değiştirirse imza tutmaz ve istek reddedilir. Üretim modunda testlerin kullandığı basit rol tokenları kapalıdır. |

**Bilmediğin bir soru gelirse.** Uydurma. “Bunu düşünmemişim; belirsizlik kaydına yeni bir satır olarak eklerdim ve müşteriye şu soruyu sorardım…” demek, dersin tam istediği davranış.

## Canlı değişiklik provası

Savunmanın son 3 dakikasında hoca yeni bir kural söyler ve “ne yaparsın?” diye sorar. Kodu hemen yazmanı beklemez; nereye dokunacağını doğru sırayla söylemeni bekler. Kalıp her zaman bu beş adım:

1. **Soru sor.** Kuralda belirsizlik var mı? Varsa önce onu sor.
2. **Etki analizi.** Spesifikasyonun hangi parçası, hangi testler, hangi modül, hangi ADR etkilenir?
3. **Önce spesifikasyon ve test.** Yeni karar ve kabul kriteri yazılır, testi yazılır ve kırmızı yandığı görülür.
4. **Sonra kod.** Yalnızca ilgili modül değişir.
5. **Regresyon.** 220 testin hepsi ve mutantlar yeniden çalıştırılır.

### Örnek 1: “Aynı üretici aynı gün en fazla iki teslimat yapabilir”

**Soru sor.** “İptal edilen teslimat sayılır mı? Reddedilen (nem %15’in üstü) sayılır mı? ‘Gün’ gece yarısı mı biter?” Hoca cevap vermezse kendi kararını söyle: “İptaller sayılmaz, reddedilenler sayılır, gün İstanbul saatiyle gece yarısı biter.”

| Etkilenen | Ne değişir |
| --- | --- |
| Spesifikasyon | Yeni karar K-21 ve parametre GÜNLÜK\_TESLİMAT\_ÜST = 2; UC-01’e alternatif akış “2a: günlük sınır doldu”; yeni kabul kriteri ve sınır örnekleri (2. teslimat geçer, 3. reddedilir, iptalden sonra 3. geçer) |
| Sözleşme | POST /teslimatlar için yeni hata: 409 GUNLUK\_TESLIMAT\_SINIRI |
| Modül | Yalnızca `tartim.py` (tartımın ön koşulu) ve `fiyat.py` (yeni parametre) |
| Testler | 3 yeni test; mevcut testlerden aynı gün üç teslimat yapan var mı diye bakılır |
| ADR | Yeni ADR gerekmez; K-21 yeterli. Kural sık değişecekse parametre olması bu yüzden |

### Örnek 2: “Avans, teslimat değerinin %40’ını geçemez”

**Soru sor.** “Teslimat değeri brüt tutar mı (388.080,00), kesintiler düşülmüş hakediş mi (375.661,44)?” Bu soru tek başına puan getirir, çünkü hoca tam olarak bu belirsizliği fark edip etmediğine bakar.

**Etki analizi.** Bizde bu kural zaten var, oranı %50. Hakedişe göre ise değişiklik **tek bir parametre**: AVANS\_ORANI (API’deki adı AVANS\_BP) %50 → %40. Kod değişmez; Ayarlar ekranından ya da POST /parametreler ile yapılır. Değişen testler, %50’ye göre yazılmış sayılar: Ali örneğinde limit 187.830,72’den 150.264,57’ye iner (375.661,44 × 0,40 = 150.264,576, limit aşılmasın diye kuruş altı atılır). Brüt tutara göreyse `avans.py` içindeki hesap değişir ve ADR-007 güncellenir.

**Neden bu kadar kolay?** Çünkü ADR-007’de “oran parametre olsun” diye karar verdik; Parnas’ın bilgi gizleme fikri. Hocaya bunu söylemek, değişiklik talebi puanının (%15) tam karşılığı.

### Kendin dene

Aynı beş adımı şu kurallar için kendi kendine söyle: “B sınıfı eşiği %75’ten %78’e çıksın” (yalnızca parametre) · “Ödemeyi iki yönetici onaylasın” (ödeme durum makinesine yeni durum) · “Organik fıstığa %10 prim” (yeni alan, kesinti listesi gibi bir prim listesi). Her birinde önce soruyu, sonra etkilenen parçaları söyle; birlikte çalışırken bunları sana soracağım.

## Canlı site ve GitHub

Kodun tamamı GitHub’da, herkese açık depoda duruyor ve her gönderimde testler GitHub’ın kendi bilgisayarlarında otomatik çalışıyor. İlk çalışma yeşil geçti.

| Ne | Adres | Hocaya ne gösterirsin |
| --- | --- | --- |
| Kod | [github.com/hazimablak/fistik-alim](https://github.com/hazimablak/fistik-alim) | README, klasörler, `docs/hata-kaynagi-analizi.md` |
| Test hattı (CI) | [Actions sekmesi](https://github.com/hazimablak/fistik-alim/actions) | Yeşil tikler: her değişiklikte 220 test ve kod denetimi |
| Canlı site | [fistik-alim.onrender.com](https://fistik-alim.onrender.com) | Arayüz: tartım, sınıflandırma, ödeme |
| API belgesi | [fistik-alim.onrender.com/docs](https://fistik-alim.onrender.com/docs) | 32 uç noktanın otomatik belgesi; hoca buradan istek deneyebilir |
| Tarayıcı sürümü | [Fıstık alım sistemi](https://claude.ai/artifact/5xqqrLkHLC69z2SiMGFUGs) | Sunucusuz çalışan aynı arayüz; internet yavaşsa yedek |

**Canlı site hakkında bilmen gerekenler.**

- Ücretsiz sunucu 15 dakika kimse girmezse uyur. İlk açılış 30–60 saniye sürebilir; savunmadan 2 dakika önce sayfayı bir kez aç.
- Kayıtlar veritabanında kalır, sunucu uyuyunca silinmez. Gösterimden önce Ayarlar ekranındaki “Örnek veriyi yeniden yükle” düğmesini kullan.
- Canlı sürüm test modunda: saati elle ileri alabilirsin, böylece “ertesi iş günü borsa tescili” gibi kuralları anında gösterirsin.
- Kod GitHub’a her gönderildiğinde Render siteyi kendisi yeniden kurar.

**Bilgisayarında çalıştırmak istersen.** Python 3.12 kurulu olmalı. Depoyu indir, klasörde `pip install -e ".[test]"` yaz, sonra `uvicorn fistik.api.uygulama:app` ile sunucuyu aç ve tarayıcıda `localhost:8000` adresine git. Testler için `pytest`.

**Hoca sorarsa: “Bu GitHub’daki yeşil tikler ne?”** “CI hattı. Her değişiklikte kod denetimi, tarayıcı çekirdeğinin testleri, 220 kara kutu testi ve güvenlik taraması çalışıyor; biri test dosyasını değiştirirse insan onayı isteniyor. Her gece de uzun özellik testleri, 12 adımlık model denetimi ve mutantlar çalışıyor.”
