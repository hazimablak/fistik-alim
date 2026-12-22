# Fıstık Alım Sistemi — Spesifikasyon Paketi (Aşama 2)

15 Aralık 2026 · Hazım Ablak · son güncelleme 22 Aralık 2026

Bu paket, BMH-405 ara tesliminin (Hafta 9) bütün parçalarını içerir ve Aşama 1 belgesindeki belirsizlik kaydına (B-01…B-30) dayanır. Müşteriden henüz cevap gelmeyen her konu açıkça "önerilen karar" olarak işaretlidir; hiçbiri gizli varsayım değildir.

## Önerilen kararlar

Spesifikasyonun geri kalanı bu 22 karara dayanır. Hepsi "Önerildi" durumundadır: müşteri (hoca) onaylarsa "Kabul edildi" olur, farklı cevap verirse yalnızca ilgili satır ve ona bağlı parametre değişir. Sayısal değerlerin hepsi aşağıdaki parametre tablosundadır ve kodda sabit yazılmaz.

| No | Belirsizlik | Önerilen karar | Durum |
| --- | --- | --- | --- |
| K-01 | B-01 | Sistemi tek bir alım firması kullanır; kooperatif ortaklığı yoktur. | Önerildi |
| K-02 | B-02 | Yalnızca kurutulmuş kabuklu Siirt fıstığı alınır; tek ürün tipi vardır. | Önerildi |
| K-03 | B-03, B-04 | Kayıtsız üreticiden teslimat alınmaz. Zorunlu alanlar: ad, soyad, TCKN (11 hane), telefon, IBAN (TR + 24 rakam), vergi durumu (MÜSTAHSİL veya FATURALI). Getiren kişi farklıysa adı not edilir; ödeme yalnızca üreticinin IBAN'ına yapılır. | Önerildi |
| K-04 | B-05, B-06 | Kantarcı brüt ağırlığı ve çuval sayısını girer. Dara = çuval sayısı × DARA\_KG. Net = brüt − dara. Ağırlıklar 0,1 kg hassasiyettedir. | Önerildi |
| K-05 | B-07 | Ödenmemiş bir teslimatın tartımını yalnızca yönetici, gerekçe yazarak düzeltebilir; eski değer geçmişte görünür kalır. | Önerildi |
| K-06 | B-08 | Kalite sınıfı çıtlak oranıyla belirlenir: ≥ A\_ESIK → A, ≥ B\_ESIK → B, altı → C. Sınır değeri üst sınıfa girer. | Önerildi |
| K-07 | B-09 | Her teslimattan bir numune alınır; teslimatın tamamı tek sınıftır. | Önerildi |
| K-08 | B-10 | Nem ≤ NEM\_ESIK ise kesinti yoktur. Üstündeyse nem kesintisi (kg) = net × (nem − NEM\_ESIK) / 100. Nem > NEM\_RED ise teslimat reddedilir. | Önerildi |
| K-09 | B-11 | Üretici, ödeme hazırlanmadan önce sınıflandırmaya bir kez itiraz edebilir; teslimat yeniden ölçülür, bu sürede ödemeye girmez. | Önerildi |
| K-10 | B-12, B-14 | Yönetici her sınıf için ayrı fiyat (TL/kg) girer. Fiyat gün içinde değişebilir; her fiyatın bir geçerlilik başlangıç anı vardır. | Önerildi |
| K-11 | B-13 | Geçerli fiyat, tartım anında geçerli olan fiyattır (başlangıç anı dahil). O an için fiyat yoksa sınıflandırma yapılamaz. | Önerildi |
| K-12 | B-15 | Aynı üretici aynı gün birden çok teslimat yapabilir; her biri ayrı teslimat ve ayrı fiştir, her biri kendi tartım anının fiyatını alır. | Önerildi |
| K-13 | B-16, B-17, B-30 | Avans yalnızca sınıflandırılmış ama ödenmemiş hakedişe karşı verilir, en fazla bunun AVANS\_ORANI kadarı; üreticinin açık borcu (ödenmiş teslimattaki düzeltmeden doğan) bu limitten düşülür. Süren (hazırlanmış ya da onaylanmış) ödemesi olan üreticiye avans verilmez. Böylece ödenen toplam hakedişi aşamaz. | Önerildi |
| K-14 | B-18, B-19 | Kesintiler brüt tutardan ayrı ayrı hesaplanır: stopaj (yalnızca MÜSTAHSİL), borsa tescil, Bağ-Kur (yalnızca MÜSTAHSİL). Avans en son, kesintilerden sonra mahsup edilir. | Önerildi |
| K-15 | B-06 | Para kuruş cinsinden tutulur. Brüt tutar ve her kesinti ayrı ayrı kuruşa yuvarlanır (yarım yukarı). | Önerildi |
| K-16 | B-20, B-21 | Ödeme üretici bazında toplu yapılır: ödenmemiş bütün sınıflandırılmış teslimatlar tek ödemede toplanır. Muhasebe hazırlar, yönetici onaylar, banka havalesiyle gönderilir. | Önerildi |
| K-17 | B-22 | Ödenmiş teslimat değiştirilemez. Sonradan bulunan hata bir düzeltme kaydıyla üreticinin bakiyesine yansır; eksi bakiye sonraki ödemeden düşülür. | Önerildi |
| K-18 | B-23, B-24, B-25 | Tek depo vardır; stok sınıf ve sezon bazında tutulur. Fıstık sınıflandırma anında stoğa girer; tartılmış ama sınıflandırılmamış miktar "analiz bekleyen" olarak ayrı gösterilir. Stok çıkışı (satış, fire) kaydedilir; stok eksiye düşemez. | Önerildi |
| K-19 | B-26, B-27, B-28 | Roller: KANTARCI, EKSPER, MUHASEBE, YÖNETİCİ, SİSTEM YÖNETİCİSİ (ADMIN), ÜRETİCİ. Her rol yalnızca kendi ekranlarını görür; üretici yalnızca kendi hesap dökümünü görür. Sistem yöneticisi her şeyi görür ve personel hesabı açar/kapatır, ama tartım, sınıflandırma, fiyat, avans ve ödeme onayı yapamaz (görevler ayrılığı); kendini ve son sistem yöneticisini silemez. Raporlar: günlük alım, üretici dökümü, borsa tescil listesi, stok. | Önerildi |
| K-20 | B-29 | Teslimatlar açık sezona yazılır. Kapalı sezonda kayıt değiştirilemez; üretici bakiyesi yeni sezona devreder. | Önerildi |
| K-21 | B-26, B-27 | Belgeler ve listeler PDF ve CSV olarak dışa aktarılır. Müstahsilden alımda makbuz, faturalı üreticide ödeme belgesi verilir; ikisi de yalnızca tamamlanmış ödeme için alınır. Herkes yalnızca görmeye yetkili olduğu belgeyi alır; listelerde TCKN maskelidir. Çıktı resmî e-Müstahsil makbuzu yerine geçmez. | Önerildi |
| K-22 | B-24 | Satış çıkışında alıcı adı ve satış fiyatı (TL/kg) birlikte yazılır; tutar = miktar × fiyat, kuruşa yarım yukarı. Firede alıcı ve fiyat olmaz. API, alıcısız sade satış çıkışını da kabul eder (önceki sözleşme bozulmasın); ekran alıcıyı ve fiyatı zorunlu tutar. Tahsilat, KDV ve satış faturası kapsam dışıdır. | Önerildi |

**Parametreler.** Değerler örnek olarak seçildi ve müşteriyle doğrulanacak; değişiklik yalnızca bu tabloyu değiştirir.

| Parametre | Değer | Kullanıldığı karar |
| --- | --- | --- |
| DARA\_KG | 0,5 kg / çuval | K-04 |
| KANTAR\_KAPASITE | 30.000,0 kg | K-04 |
| A\_ESIK | %85,00 çıtlak | K-06 |
| B\_ESIK | %75,00 çıtlak | K-06 |
| NEM\_ESIK | %7,0 | K-08 |
| NEM\_RED | %15,0 | K-08 |
| AVANS\_ORANI | %50 | K-13 |
| STOPAJ\_ORANI | %2 (yalnızca MÜSTAHSİL) | K-14 |
| BORSA\_ORANI | %0,2 | K-14 |
| BAGKUR\_ORANI | %1 (yalnızca MÜSTAHSİL) | K-14 |

**Geçerli aralıklar.** Çıtlak eşikleri ve nem red sınırı en fazla %100, avans oranı en fazla %100, stopaj + borsa + Bağ-Kur oranlarının toplamı en fazla %50, kantar kapasitesi sıfırdan büyük olmalıdır; aksi 422 GECERSIZ\_PARAMETRE döner. Bu sınırlar `lean/` içindeki teoremlerin varsayımlarıdır: onlar olmadan hakediş eksiye düşebilir ya da avans hak edileni aşabilir (HKA-09).

## Ortak dil

Belgedeki, testlerdeki ve koddaki her terim tam olarak bu anlamdadır. Bir terim burada yoksa kullanılmaz.

| Terim | Tanım | Birim |
| --- | --- | --- |
| Üretici | Sisteme kayıtlı, fıstık satan ve ödeme alan kişi | — |
| Teslimat | Bir üreticinin tek bir kantar tartımıyla getirdiği fıstık; bir fiş = bir teslimat | — |
| Tartım anı | Kantarcının tartımı kaydettiği tarih ve saat; geçerli fiyatı belirler | tarih-saat |
| Brüt ağırlık | Kantarda okunan, çuvallar dahil ağırlık | kg (0,1) |
| Dara | Çuval sayısı × DARA\_KG | kg (0,1) |
| Net ağırlık | Brüt − dara | kg (0,1) |
| Çıtlak oranı | Numunedeki ağzı açık tanelerin yüzdesi | % (0,01) |
| Nem oranı | Numunenin nem yüzdesi | % (0,1) |
| Nem kesintisi | Net × (nem − NEM\_ESIK) / 100; nem ≤ NEM\_ESIK ise 0 | kg (0,1) |
| Değerlenen ağırlık | Net − nem kesintisi; paraya çevrilen miktar | kg (0,1) |
| Sınıf | A, B veya C; çıtlak oranından belirlenir | — |
| Birim fiyat | Sınıfın tartım anındaki fiyatı | TL/kg |
| Brüt tutar | Değerlenen ağırlık × birim fiyat, kuruşa yuvarlanmış | TL |
| Kesinti | Stopaj, borsa tescil ya da Bağ-Kur; her biri brüt tutar × oran | TL |
| Hakediş | Brüt tutar − kesintilerin toplamı; üreticinin o teslimattan alacağı | TL |
| Açık hakediş | Üreticinin sınıflandırılmış ve henüz ödenmemiş teslimatlarının hakediş toplamı | TL |
| Avans | Açık hakedişe karşı ödeme öncesi verilen para | TL |
| Mahsup | Avansın ödeme sırasında hakedişten düşülmesi | TL |
| Ödeme | Bir üreticinin açık hakedişinin, avans mahsup edilerek tek havaleyle ödenmesi | TL |
| Düzeltme kaydı | Ödenmiş bir teslimatta bulunan hatanın farkını bakiyeye yazan kayıt | TL |
| Bakiye | Üreticinin alacağı (+) ya da borcu (−): açık hakediş − mahsup edilmemiş avans ± düzeltmeler | TL |
| Sezon | Bir hasat yılı; kayıtlar açık sezona yazılır | yıl |

## Kullanıcı hikâyeleri ve kullanım senaryoları

On hikâye sistemin bütün işlerini kapsar. Senaryolarda alternatif akışlar ana akışın adım numarasıyla adlandırılır (Cockburn: "3a", 3. adımdaki ilk alternatiftir).

| No | Kullanıcı hikâyesi |
| --- | --- |
| US-01 | Bir kantarcı olarak, getirilen fıstığı tartıp kaydetmek istiyorum, böylece üretici fişini hemen alır. |
| US-02 | Bir eksper olarak, numunenin çıtlak ve nem oranını girmek istiyorum, böylece sınıf ve tutar elle hesaplanmadan çıkar. |
| US-03 | Bir yönetici olarak, sınıf başına günlük fiyat girmek istiyorum, böylece piyasa değişince alım fiyatı da değişir. |
| US-04 | Bir yönetici olarak, üreticiye avans vermek istiyorum, böylece ödeme gününü beklemeden ihtiyacını karşılar. |
| US-05 | Bir muhasebeci olarak, üreticinin ödenmemiş bütün teslimatlarını tek ödemede toplamak istiyorum, böylece kesintiler ve avans doğru düşülür. |
| US-06 | Bir üretici olarak, sınıflandırmaya itiraz etmek istiyorum, böylece yanlış ölçüm yüzünden para kaybetmem. |
| US-07 | Bir yönetici olarak, hatalı tartımı gerekçesiyle düzeltmek istiyorum, böylece kayıt doğru olur ama eski değer kaybolmaz. |
| US-08 | Bir depo sorumlusu olarak, stoktan çıkan fıstığı kaydetmek istiyorum, böylece stok gerçekle uyuşur. |
| US-09 | Bir üretici olarak, teslimatlarımı, avansımı ve kalan alacağımı görmek istiyorum, böylece hesabımı takip ederim. |
| US-10 | Bir muhasebeci olarak, tamamlanan ödemenin makbuzunu ve listeleri indirmek istiyorum, böylece üreticiye belge verir, kayıtları Excel'de kullanırım. |

### UC-01 Teslimatı tart ve kaydet

Birincil aktör: Kantarcı. Ön koşul: Sezon açık, kantarcı giriş yapmış.

1. Kantarcı üreticiyi TCKN ile bulur.
2. Kantarcı brüt ağırlığı ve çuval sayısını girer; getiren kişi farklıysa adını yazar.
3. Sistem dara ve net ağırlığı hesaplar, tartım anını kaydeder.
4. Sistem teslimatı TARTILDI durumunda oluşturur ve fiş numarasını gösterir.

Son koşul: Teslimat kayıtlı, "analiz bekleyen" miktar net ağırlık kadar artmış.

Alternatif akışlar:

- 1a. Üretici kayıtlı değil: sistem tartımı engeller, önce kayıt ister (K-03).
- 2a. Brüt ağırlık ≤ 0, KANTAR\_KAPASITE üstü ya da 0,1 kg'dan hassas: sistem reddeder.
- 2b. Dara ≥ brüt: sistem reddeder.
- 3a. Sezon kapalı: sistem reddeder.
- 3b. Aynı üretici aynı gün daha önce teslimat yapmış: yeni ve ayrı bir teslimat oluşturulur (K-12).

### UC-02 Teslimatı sınıflandır

Birincil aktör: Eksper. Ön koşul: Teslimat TARTILDI ya da İTİRAZDA durumunda.

1. Eksper çıtlak oranını ve nem oranını girer.
2. Sistem nem kesintisini ve değerlenen ağırlığı hesaplar.
3. Sistem sınıfı belirler ve tartım anındaki birim fiyatı bulur.
4. Sistem brüt tutarı, kesintileri ve hakedişi hesaplar.
5. Sistem teslimatı SINIFLANDIRILDI yapar; değerlenen ağırlık sınıfın stoğuna girer.

Son koşul: Teslimat değerlenmiş, stok ve üreticinin açık hakedişi güncel.

Alternatif akışlar:

- 1a. Oranlar 0–100 aralığı dışında: sistem reddeder.
- 2a. Nem > NEM\_RED: teslimat REDDEDİLDİ olur, stoka girmez, hakediş oluşmaz.
- 3a. Tartım anında o sınıf için fiyat yok: sistem reddeder, teslimat TARTILDI kalır.
- 4a. Üretici FATURALI: stopaj ve Bağ-Kur sıfırdır, yalnızca borsa kesintisi yapılır.

### UC-04 Avans ver

Birincil aktör: Yönetici. Ön koşul: Üreticinin açık hakedişi var.

1. Yönetici üreticiyi ve tutarı girer.
2. Sistem avans limitini hesaplar: açık hakediş × AVANS\_ORANI − mahsup edilmemiş avanslar − açık borç; üreticinin süren ödemesi varsa limit 0’dır.
3. Sistem avansı kaydeder ve bankaya havale talimatı gönderir.

Son koşul: Avans kayıtlı, üreticinin bakiyesi tutar kadar azalmış.

Alternatif akışlar:

- 2a. Tutar limiti aşıyor: sistem reddeder ve izin verilen en yüksek tutarı gösterir.
- 2b. Tutar ≤ 0: sistem reddeder.

### UC-05 Ödemeyi hazırla, onayla, gönder

Birincil aktör: Muhasebe; onaylayan Yönetici. Ön koşul: Üreticinin en az bir SINIFLANDIRILDI teslimatı var.

1. Muhasebe üretici için ödeme hazırlar.
2. Sistem bütün SINIFLANDIRILDI teslimatları ödemeye bağlar ve ÖDEME\_BEKLİYOR yapar.
3. Sistem ödenecek tutarı hesaplar: hakediş toplamı − mahsup edilmemiş avans ± düzeltmeler.
4. Yönetici ödemeyi onaylar; sistem bankaya havale talimatı gönderir.
5. Banka başarılı sonuç döner; ödeme TAMAMLANDI, teslimatlar ÖDENDİ olur, avanslar mahsup edilir.

Alternatif akışlar:

- 2a. Üreticinin zaten hazırlanmış ya da onaylanmış bir ödemesi var (iki muhasebeci aynı anda basıyor): ikinci istek reddedilir; bir teslimat iki ödemeye giremez.
- 3a. Ödenecek tutar ≤ 0 (avans hakedişe eşit ya da düzeltme sonrası borç): havale gönderilmez; teslimatlar ÖDENDİ, kalan borç bakiyede kalır.
- 4a. Yönetici ödemeyi iptal eder: teslimatlar SINIFLANDIRILDI durumuna döner.
- 5a. Banka hata döner: ödeme BAŞARISIZ, teslimatlar SINIFLANDIRILDI durumuna döner, avans mahsup edilmez.

### Kısa senaryolar

- **UC-03 Fiyat gir (Yönetici):** sınıf, TL/kg ve geçerlilik başlangıcı girilir; geçmişe dönük fiyat (başlangıç şu andan önce) reddedilir, çünkü tartılmış teslimatların değerini değiştirirdi. Fiyat > 0 olmalı.
- **UC-06 İtiraz et (Üretici adına Kantarcı):** yalnızca SINIFLANDIRILDI teslimatta, bir kez; teslimat İTİRAZDA olur ve UC-02 yeniden çalışır. İkinci itiraz reddedilir.
- **UC-07 Tartımı düzelt (Yönetici):** TARTILDI ya da SINIFLANDIRILDI teslimatta, gerekçe zorunlu; SINIFLANDIRILDI ise tutarlar yeniden hesaplanır. ÖDENDİ teslimatta düzeltme kaydı oluşur (K-17).
- **UC-08 Stok çıkışı (Yönetici; bu sürümde depo sorumlusu ayrı bir rol değildir):** sınıf, kg ve neden (SATIŞ, FİRE) girilir; mevcut stoktan fazlası reddedilir.
- **UC-09 Hesap dökümü (Üretici):** teslimatlar, kesintiler, avanslar, ödemeler ve bakiye listelenir; başka üreticinin dökümü istenirse reddedilir.

## Kabul kriterleri

51 kriter, sistemin dışarıdan görülen davranışını somut değerlerle sabitler. Her kriter tek bir olayı sınar ve doğrudan bir teste dönüşür. Hata kodları Arayüz sözleşmesi bölümündeki kodlardır.

**Ortak başlangıç durumu (aksi yazılmadıkça):** Sezon 2026 açık. Üretici Ali Yılmaz kayıtlı, vergi durumu MÜSTAHSİL. 15.09.2026 08:00'den geçerli fiyatlar: A = 400,00, B = 350,00, C = 280,00 TL/kg. Parametreler Önerilen kararlar bölümündeki değerlerdir.

### Tartım

| No | Verilen | Olduğunda | O zaman |
| --- | --- | --- | --- |
| AC-01 | Saat 15.09.2026 10:00 | Kantarcı Ali için brüt 1.000,0 kg, 20 çuval girer | Teslimat TARTILDI oluşur; dara 10,0 kg, net 990,0 kg; analiz bekleyen miktar 990,0 kg artar |
| AC-02 | — | Brüt 0,0 kg girilir | 422 GECERSIZ\_AGIRLIK; teslimat oluşmaz |
| AC-03 | — | Brüt 30.000,1 kg girilir | 422 GECERSIZ\_AGIRLIK |
| AC-04 | — | Brüt 1.000,05 kg girilir | 422 GECERSIZ\_AGIRLIK (0,1 kg'dan hassas) |
| AC-05 | — | Brüt 10,0 kg, 20 çuval girilir | 422 DARA\_FAZLA (dara 10,0 ≥ brüt) |
| AC-06 | TCKN 11111111110 kayıtlı değil | Bu TCKN ile tartım istenir | 404 URETICI\_YOK |
| AC-07 | Sezon 2026 kapalı | Tartım istenir | 409 SEZON\_KAPALI |
| AC-08 | Ali 09:00'da teslimat yapmış; 12:00'den geçerli yeni A fiyatı 420,00 | 14:00'te brüt 500,0 kg, 10 çuval girilir; ikisi de çıtlak %88, nem %7,0 ile sınıflandırılır | İki ayrı teslimat ve iki fiş vardır; birincinin birim fiyatı 400,00, ikincininki 420,00 TL/kg |

### Sınıflandırma ve tutar

| No | Verilen | Olduğunda | O zaman |
| --- | --- | --- | --- |
| AC-10 | AC-01'deki teslimat TARTILDI | Eksper çıtlak %88,00, nem %9,0 girer | Sınıf A; nem kesintisi 19,8 kg; değerlenen 970,2 kg; birim fiyat 400,00; brüt tutar 388.080,00; stopaj 7.761,60; borsa 776,16; Bağ-Kur 3.880,80; hakediş 375.661,44 TL; durum SINIFLANDIRILDI; A stoğu 970,2 kg artar, analiz bekleyen 990,0 kg azalır |
| AC-11 | AC-10 ile aynı, ama üretici FATURALI | Aynı ölçümler girilir | Stopaj 0,00; Bağ-Kur 0,00; borsa 776,16; hakediş 387.303,84 TL |
| AC-12 | AC-01'deki teslimat TARTILDI | Nem %15,1 girilir | Durum REDDEDİLDİ; stok artmaz; hakediş oluşmaz; analiz bekleyen 990,0 kg azalır |
| AC-13 | B sınıfı için tartım anında geçerli fiyat yok | Çıtlak %80,00 girilir | 422 FIYAT\_TANIMSIZ; durum TARTILDI kalır |
| AC-14 | — | Çıtlak %100,01 girilir | 422 GECERSIZ\_OLCUM |
| AC-15 | Teslimat SINIFLANDIRILDI | Yeniden sınıflandırma istenir (itiraz olmadan) | 409 GECERSIZ\_DURUM; hiçbir tutar değişmez |
| AC-16 | 10:00:00'dan geçerli yeni A fiyatı 410,00; teslimatın tartım anı 10:00:00 | Çıtlak %88 ile sınıflandırılır | Birim fiyat 410,00 (başlangıç anı dahil) |
| AC-17 | Aynı, tartım anı 09:59:59 | Aynı | Birim fiyat 400,00 |
| AC-18 | Teslimat pazartesi 10:00'da tartıldı; çarşamba A fiyatı 380,00 | Çarşamba çıtlak %88 ile sınıflandırılır | Birim fiyat 400,00 (tartım anının fiyatı) |

### Avans

| No | Verilen | Olduğunda | O zaman |
| --- | --- | --- | --- |
| AC-20 | Ali'nin açık hakedişi 375.661,44; avansı yok | Yönetici 187.830,72 TL avans girer | Avans kabul edilir; bakiye 187.830,72 TL olur |
| AC-21 | Aynı | 187.830,73 TL avans girilir | 422 AVANS\_LIMIT\_ASIMI; izinVerilen = 187.830,72 |
| AC-22 | Aynı hakediş; mahsup edilmemiş avans 100.000,00 | 87.830,73 TL avans girilir | 422 AVANS\_LIMIT\_ASIMI; izinVerilen = 87.830,72 |
| AC-23 | Ali'nin açık hakedişi 0,00 | 1,00 TL avans girilir | 422 AVANS\_LIMIT\_ASIMI; izinVerilen = 0,00 |
| AC-24 | — | 0,00 TL avans girilir | 422 GECERSIZ\_TUTAR |

### Ödeme

| No | Verilen | Olduğunda | O zaman |
| --- | --- | --- | --- |
| AC-30 | AC-10 teslimatı SINIFLANDIRILDI; mahsup edilmemiş avans 100.000,00 | Muhasebe ödeme hazırlar | Ödeme HAZIRLANDI; ödenecek 275.661,44 TL; teslimat ÖDEME\_BEKLİYOR |
| AC-31 | AC-30'daki ödeme yönetici tarafından onaylanmış | Banka başarılı sonuç döner | Ödeme TAMAMLANDI; teslimat ÖDENDİ; avans MAHSUP\_EDİLDİ; bakiye 0,00 |
| AC-32 | Aynı | Banka hata döner | Ödeme BAŞARISIZ; teslimat SINIFLANDIRILDI; avans mahsup edilmez; bakiye 275.661,44 |
| AC-33 | Ali için HAZIRLANDI bir ödeme var | İkinci ödeme hazırlanır | 409 ODEME\_ZATEN\_VAR |
| AC-34 | Ali'nin SINIFLANDIRILDI teslimatı yok | Ödeme hazırlanır | 422 ODENECEK\_YOK |
| AC-35 | AC-30'daki ödeme HAZIRLANDI | Yönetici iptal eder | Ödeme İPTAL; teslimat SINIFLANDIRILDI |
| AC-36 | Ali'nin AC-10 teslimatı (hakediş 375.661,44) ile 100,0 kg, çuvalsız, %88 çıtlak, %7,0 nemli ikinci teslimatı (hakediş 38.720,00) SINIFLANDIRILDI; avansı yok | Ödeme hazırlanır | Tek ödeme; ödenecek 414.381,44 TL; iki teslimat da ÖDEME\_BEKLİYOR |

### İtiraz, düzeltme, stok, yetki

| No | Verilen | Olduğunda | O zaman |
| --- | --- | --- | --- |
| AC-40 | AC-10 teslimatı SINIFLANDIRILDI (A) | İtiraz edilir | Durum İTİRAZDA; teslimat ödemeye girmez |
| AC-41 | Teslimat İTİRAZDA | Eksper çıtlak %80,00, nem %9,0 girer | Sınıf B; birim fiyat 350,00; brüt tutar 339.570,00; A stoğu 970,2 kg azalır, B stoğu 970,2 kg artar; durum SINIFLANDIRILDI |
| AC-42 | AC-41'den sonra | İkinci kez itiraz edilir | 409 ITIRAZ\_HAKKI\_YOK |
| AC-43 | AC-01 teslimatı TARTILDI | Yönetici brütü 1.010,0 kg yapar, gerekçe "kantar okuma hatası" | Net 1.000,0 kg; teslimat geçmişinde eski brüt 1.000,0 kg görünür |
| AC-44 | Aynı | Gerekçesiz düzeltme istenir | 422 GEREKCE\_ZORUNLU |
| AC-45 | Aynı | Kantarcı düzeltme ister | 403 YETKI\_YOK |
| AC-46 | Teslimat ÖDENDİ | Yönetici düzeltme yapar | Teslimat değişmez; tutarı (yeni hakediş − eski hakediş) olan bir düzeltme kaydı oluşur ve bakiyeye yansır |
| AC-47 | A stoğu 970,2 kg | 970,2 kg SATIŞ çıkışı girilir | A stoğu 0,0 kg |
| AC-48 | Aynı | 970,3 kg çıkış girilir | 422 YETERSIZ\_STOK; stok değişmez |
| AC-49 | Üretici Ali giriş yapmış | Başka bir üreticinin dökümünü ister | 403 YETKI\_YOK |
| AC-50 | Kantarcı giriş yapmış | Fiyat girmeye çalışır | 403 YETKI\_YOK |
| AC-51 | Saat 15.09.2026 10:00 | Yönetici 15.09.2026 09:00'dan geçerli fiyat girer | 422 GECMIS\_FIYAT |
| AC-52 | — | Yönetici 0,00 TL/kg fiyat girer | 422 GECERSIZ\_FIYAT |
| AC-53 | Ali'nin 375.661,44 TL hakedişi ve 100.000,00 TL avansı var, ödemesi TAMAMLANDI | Muhasebe makbuzu PDF ister | PDF'te brüt 388.080,00, stopaj 7.761,60, borsa 776,16, Bağ-Kur 3.880,80, avans −100.000,00 ve ödenen 275.661,44 yazar |
| AC-54 | Ödeme HAZIRLANDI ya da ONAYLANDI | Makbuz istenir | 409 GECERSIZ\_DURUM |
| AC-55 | Veli giriş yapmış | Ali'nin fişini, makbuzunu ya da dökümünü ister | 403 YETKI\_YOK |
| AC-56 | Beş personel hesabı var | Kullanıcı listesi istenir | ADMIN listeyi parolasız alır; diğer roller 403 YETKI\_YOK |
| AC-57 | Ali'nin TCKN'si 12345678901 | Üretici listesi, döküm ya da fiş indirilir | TCKN 123\*\*\*\*\*901 görünür, tam numara belgede yoktur |
| AC-58 | Ali'nin sınıflandırılmış teslimatı var | Teslimat listesi CSV istenir | Noktalı virgülle ayrılmış, UTF-8 BOM'lu dosya; hakediş 375661,44 |
| AC-59 | A stoğu 970,2 kg | Toptancı Kemal Aydın'a 100,5 kg, 525,25 TL/kg satış girilir | A stoğu 869,7 kg; satış tutarı 52.787,63 TL |
| AC-60 | Aynı | Alıcı ya da fiyat eksik, firede alıcı var, fiyat 0,00 ya da 1,005, alıcı 81 karakter, miktar 970,3 kg | 400 GECERSIZ\_ISTEK ya da 422 (GECERSIZ\_FIYAT, GECERSIZ\_ALICI, YETERSIZ\_STOK); stok değişmez |
| AC-61 | Bir satış ve bir fire kaydı var | Satış fişi PDF istenir | Satışta alıcı, miktar, fiyat ve tutar yazar; firede 409 GECERSIZ\_DURUM |

### Sınır örnekleri

Sınır değerleri her kuralın tam kenarını sabitler. Ağırlıklar 0,1 kg'a, tutarlar kuruşa yarım yukarı yuvarlanır.

| Kural | Değer | Sonuç |
| --- | --- | --- |
| Sınıf | Çıtlak %74,99 | C |
| Sınıf | Çıtlak %75,00 | B |
| Sınıf | Çıtlak %84,99 | B |
| Sınıf | Çıtlak %85,00 | A |
| Nem (net 990,0 kg) | %7,0 | Kesinti 0,0 kg |
| Nem (net 990,0 kg) | %7,1 | Kesinti 1,0 kg (0,99 → 1,0) |
| Nem (net 990,0 kg) | %15,0 | Kabul; kesinti 79,2 kg |
| Nem (net 990,0 kg) | %15,1 | REDDEDİLDİ |
| Brüt ağırlık | 0,0 kg | Red |
| Brüt ağırlık (0 çuval) | 0,1 kg | Kabul |
| Brüt ağırlık | 30.000,0 kg | Kabul |
| Brüt ağırlık | 30.000,1 kg | Red |
| Geçerli fiyat (yeni fiyat 10:00:00) | Tartım 09:59:59 | Eski fiyat |
| Geçerli fiyat (yeni fiyat 10:00:00) | Tartım 10:00:00 | Yeni fiyat |
| Avans (limit 187.830,72) | 187.830,72 | Kabul |
| Avans (limit 187.830,72) | 187.830,73 | Red |

## Karar tabloları

Birden çok koşula bağlı üç kural tabloyla yazıldı (Hafta 10). Her satır bir testtir; boş satır kalmadı.

### KT-1 Teslimatın sonucu

| Satır | Nem > NEM\_RED? | Çıtlak oranı | Sonuç |
| --- | --- | --- | --- |
| 1 | Evet | herhangi | REDDEDİLDİ |
| 2 | Hayır | ≥ 85,00 | Sınıf A |
| 3 | Hayır | 75,00–84,99 | Sınıf B |
| 4 | Hayır | < 75,00 | Sınıf C |

### KT-2 Kesintiler

| Satır | Vergi durumu | Stopaj | Borsa tescil | Bağ-Kur | AC-10 örneğinde hakediş |
| --- | --- | --- | --- | --- | --- |
| 1 | MÜSTAHSİL | brüt × %2 | brüt × %0,2 | brüt × %1 | 375.661,44 TL |
| 2 | FATURALI | 0 | brüt × %0,2 | 0 | 387.303,84 TL |

Hesap sırası: (1) değerlenen kg × birim fiyat → brüt tutar, kuruşa yuvarla; (2) her kesinti brüt tutardan ayrı hesaplanıp kuruşa yuvarlanır; (3) hakediş = brüt − kesintiler; (4) avans, ödeme sırasında hakedişten düşülür.

### KT-3 Geçerli fiyat

| Satır | Tartım anında bu sınıfın fiyatı var mı? | Tartımdan sonra fiyat değişti mi? | Kullanılan fiyat |
| --- | --- | --- | --- |
| 1 | Evet | Hayır | Tartım anının fiyatı |
| 2 | Evet | Evet | Tartım anının fiyatı (sonraki değişiklik etkilemez) |
| 3 | Hayır | — | Yok: sınıflandırma 422 FIYAT\_TANIMSIZ ile reddedilir |

"Tartım anının fiyatı" = geçerlilik başlangıcı tartım anından küçük ya da ona eşit olanların en sonuncusu.

## Durum makineleri

Teslimat yedi durumdan geçer; üçü son durumdur (ÖDENDİ, REDDEDİLDİ, İPTAL). Diyagram düşündüğümüz geçişleri, tablolar ise düşünmediklerimizi de gösterir (Hafta 6): her hücre "bu durumdayken bu olay olursa ne olur?" sorusunun cevabıdır.

**Teslimat durum makinesi.** Ödenmiş teslimat geri dönmez; banka hatası onu yeniden ödemeye hazır yapar (7 durum, 13 geçiş).

```mermaid
stateDiagram-v2
    [*] --> TARTILDI: tartım
    TARTILDI --> SINIFLANDIRILDI: sınıflandır [nem ≤ %15, fiyat var]
    TARTILDI --> REDDEDILDI: sınıflandır [nem > %15]
    TARTILDI --> IPTAL: iptal [yönetici, gerekçe]
    SINIFLANDIRILDI --> ITIRAZDA: itiraz [hak kullanılmamış]
    ITIRAZDA --> SINIFLANDIRILDI: yeniden sınıflandır [nem ≤ %15]
    ITIRAZDA --> REDDEDILDI: yeniden sınıflandır [nem > %15]
    SINIFLANDIRILDI --> ODEME_BEKLIYOR: ödemeye al
    ODEME_BEKLIYOR --> SINIFLANDIRILDI: ödeme iptal
    ODEME_BEKLIYOR --> SINIFLANDIRILDI: banka hatası
    ODEME_BEKLIYOR --> ODENDI: banka başarılı
    ODENDI --> [*]
    REDDEDILDI --> [*]
    IPTAL --> [*]
```

Ok başlıkları olayı, köşeli parantez koşulu gösterir. "Düzelt" olayı TARTILDI, SINIFLANDIRILDI ve ÖDENDİ durumlarında durumu değiştirmediği için çizilmedi; tabloda yer alır.

### Teslimat geçiş tablosu

Hücre türleri: durum adı = izinli geçiş · — = yasak, 409 GECERSIZ\_DURUM döner ve hiçbir şey değişmez · ? = müşteriye sorulacak. Sistemin hiçbir hücresi kararsız bırakılmadı; tek "?" hücre şimdilik yasak gibi davranır.

| Durum \\ Olay | Sınıflandır | İtiraz | Düzelt | İptal | Ödemeye al | Ödeme iptal | Banka başarılı | Banka hatası |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TARTILDI | SINIFLANDIRILDI \[nem ≤ %15, fiyat var\] / REDDEDİLDİ \[nem > %15\] | — | TARTILDI (net yeniden hesaplanır) | İPTAL \[yönetici, gerekçe\] | — | — | — | — |
| SINIFLANDIRILDI | — | İTİRAZDA \[itiraz hakkı kullanılmamış\] | SINIFLANDIRILDI (tutarlar yeniden hesaplanır) | — | ÖDEME BEKLİYOR | — | — | — |
| İTİRAZDA | SINIFLANDIRILDI \[nem ≤ %15\] / REDDEDİLDİ \[nem > %15\] | — | — | — | — | — | — | — |
| ÖDEME BEKLİYOR | — | — | — | — | — | SINIFLANDIRILDI | ÖDENDİ | SINIFLANDIRILDI |
| ÖDENDİ | — | — | ÖDENDİ + düzeltme kaydı | — | — | — | — | — |
| REDDEDİLDİ | — | ? (B-31) | — | — | — | — | — | — |
| İPTAL | — | — | — | — | — | — | — | — |

**Yeni belirsizlik B-31:** Nemi yüzde 15'in üstünde çıktığı için reddedilen fıstığa üretici itiraz edebilir mi? Müşteriye sorulacak; cevaba kadar 409 döner.

### Ödeme geçiş tablosu

| Durum \\ Olay | Onayla | İptal et | Banka başarılı | Banka hatası |
| --- | --- | --- | --- | --- |
| HAZIRLANDI | ONAYLANDI \[ödenecek > 0\] / TAMAMLANDI \[ödenecek ≤ 0, havale yok\] | İPTAL | — | — |
| ONAYLANDI | — | — (havale bankaya gitti) | TAMAMLANDI | BAŞARISIZ |
| TAMAMLANDI | — | — | — | — |
| BAŞARISIZ | — | — | — | — |
| İPTAL | — | — | — | — |

BAŞARISIZ bir ödemeden sonra muhasebe yeni bir ödeme hazırlar; eski ödeme kayıt olarak kalır.

### Avans geçiş tablosu

| Durum \\ Olay | Ödeme tamamlandı | Ödeme başarısız ya da iptal |
| --- | --- | --- |
| VERİLDİ | MAHSUP\_EDİLDİ | VERİLDİ (değişmez) |
| MAHSUP\_EDİLDİ | — | — |

Avans her zaman açık hakedişin AVANS\_ORANI kadarını aşamadığı için kısmi mahsup olmaz; bir ödeme tamamlanınca o üreticinin bütün VERİLDİ avansları mahsup edilir.

## Sözleşmeler ve değişmezler

Sekiz değişmez her işlemden sonra doğrudur; altı işlemin sözleşmesi hangi koşulda başlayıp neyi garanti ettiğini ve neye dokunmadığını yazar (Hafta 6). Ön koşul sağlanmazsa işlem hiçbir şeyi değiştirmeden hata koduyla döner.

### Değişmezler

| No | Kural |
| --- | --- |
| D-1 | Yeni bir avans ya da havaleden sonra, bir üreticiye ödenen toplam (avans + havale) onun hakediş toplamını aşmaz. |
| D-2 | Her sınıf ve sezon için stok ≥ 0 ve stok = sınıfa giren değerlenen kg toplamı − çıkışlar − itirazla başka sınıfa geçenler. |
| D-3 | Analiz bekleyen miktar = TARTILDI durumundaki teslimatların net ağırlık toplamı. |
| D-4 | Değerlenen ağırlık ≤ net ağırlık < brüt ağırlık (çuval varsa); hepsi > 0. |
| D-5 | Hakediş = brüt tutar − kesintiler toplamı ve 0 ≤ hakediş ≤ brüt tutar. |
| D-6 | Bir teslimat aynı anda en fazla bir aktif (HAZIRLANDI ya da ONAYLANDI) ödemeye bağlıdır; bir üreticinin en fazla bir aktif ödemesi vardır. |
| D-7 | ÖDENDİ durumundaki bir teslimatın hiçbir alanı değişmez. |
| D-8 | Her teslimatın tek bir durumu vardır ve durum yalnızca Durum makineleri bölümündeki geçişlerle değişir. |

### İşlem sözleşmeleri

| İşlem | Ön koşul | Son koşul | Dokunulmayanlar |
| --- | --- | --- | --- |
| Tartımı kaydet | Üretici kayıtlı; sezon açık; 0 < brüt ≤ KANTAR\_KAPASITE; dara < brüt; kişi KANTARCI | Yeni teslimat TARTILDI; net = brüt − dara; tartım anı = sunucu saati; analiz bekleyen + net | Üreticinin diğer teslimatları; stok; bakiyeler |
| Sınıflandır | Teslimat TARTILDI ya da İTİRAZDA; 0 ≤ oranlar ≤ 100; sınıfın tartım anında fiyatı var (nem ≤ NEM\_RED ise); kişi EKSPER | Durum SINIFLANDIRILDI (ya da REDDEDİLDİ); tutarlar KT-1 ve KT-2'ye göre; stok ve analiz bekleyen D-2 ve D-3'e göre güncel | Fiyat tablosu; başka teslimatlar; avanslar |
| Avans ver | 0 < tutar ≤ açık hakediş × AVANS\_ORANI − mahsup edilmemiş avans − açık borç; üreticinin süren ödemesi yok; kişi YÖNETİCİ | Avans kayıtlı; bakiye = önceki bakiye − tutar; D-1 korunur | Teslimatlar; stok; başka üreticiler |
| Ödeme hazırla | Üreticinin aktif ödemesi yok; en az bir SINIFLANDIRILDI teslimatı var; kişi MUHASEBE | Ödeme HAZIRLANDI; bütün SINIFLANDIRILDI teslimatlar ÖDEME\_BEKLİYOR; ödenecek = hakediş toplamı − mahsup edilmemiş avans ± düzeltmeler | İTİRAZDA ve TARTILDI teslimatlar; başka üreticiler |
| Ödeme sonucunu işle | Ödeme ONAYLANDI | Başarılı: ödeme TAMAMLANDI, teslimatlar ÖDENDİ, avanslar MAHSUP\_EDİLDİ. Başarısız: ödeme BAŞARISIZ, teslimatlar SINIFLANDIRILDI, avanslar değişmez | Stok; başka ödemeler |
| Stok çıkışı | 0 < kg ≤ mevcut stok (sınıf, sezon); neden SATIŞ ya da FİRE | Stok = önceki stok − kg | Diğer sınıfların stoğu; teslimatlar; bakiyeler |

## Kalite senaryoları

Yedi işlevsel olmayan gereksinim dört soruyla ölçülebilir hale getirildi (Hafta 5). Sayılar önerilen değerlerdir; hasat dönemindeki günlük teslimat sayısı ve internet kesintisi beklentisi müşteriye sorulacak.

| No | Nitelik | Ne zaman? | Ne olunca? | Sistem ne yapmalı? | Ne kadar iyi? |
| --- | --- | --- | --- | --- | --- |
| QS-1 | Performans | Hasat zirvesinde, günde 500 teslimat | Kantarcı tartımı kaydeder | Teslimatı oluşturur, fiş numarasını gösterir | İsteklerin %95'i 2 saniyeden kısa |
| QS-2 | Doğruluk | Her sınıflandırma ve ödemede | Tutarlar hesaplanır | KT-2'ye göre kuruşu kuruşuna hesaplar | 10.000 rastgele teslimatta 0 kuruş fark (özellik testi) |
| QS-3 | Denetlenebilirlik | Tartım, fiyat, avans ya da ödeme değiştiğinde | Kayıt yazılır | Kim, ne zaman, eski ve yeni değer saklanır | Değişikliklerin %100'ü izli; kayıtlar 5 yıl saklanır |
| QS-4 | Güvenlik | Her zaman | Yetkisi olmayan bir rol para ya da fiyat işlemi dener | İşlemi reddeder, denemeyi kaydeder | Denemelerin %100'ü 403 ile reddedilir |
| QS-5 | Değiştirilebilirlik | Sezon içinde | Bir kesinti oranı ya da sınıf eşiği değişir | Yönetici parametreyi günceller | Kod değişmeden; yalnızca değişiklikten sonra tartılan teslimatlar etkilenir |
| QS-6 | Kurtarılabilirlik | Her gece | Yedekleme zamanı gelir | Tam yedek alır | Her gece 02:00'de yedek; ayda bir geri dönüş denemesi |
| QS-7 | Kullanılabilirlik (çevrimdışı) | İnternet kesildiğinde | Kantarcı tartım girer | Tartımı kantar ekranında saklar, bağlantı gelince gönderir | 60 dakika kesintide tartım sürer; bağlantıdan sonra 1 dakikada eşitlenir. Öncelik: Could (bu sürümde yok, müşteri isterse ADR yazılır) |

## Arayüz sözleşmesi

Sunucu 41 uç noktalı bir REST API sunar (hesap yönetimi için `/yonetim/kullanicilar` dahil); web ekranları ve kara kutu testleri yalnızca bu sözleşme üzerinden konuşur. Hoca kendi sözleşmesini verirse uç noktalar ona göre yeniden adlandırılır; davranış ve hata kodları aynı kalır.

**Genel kurallar.** Taban adres `/api/v1`. Her istek `Authorization: Bearer <token>` taşır; token kullanıcıyı ve rolünü belirler. Ondalık sayılar JSON'da metin olarak gider ("1000.0", "388080.00") ki kayan nokta hatası olmasın. Zamanlar ISO 8601, Türkiye saati (+03:00). Tartım anını istemci değil sunucu belirler. Listeler aksi yazılmadıkça en yeniden eskiye sıralanır; bu sıra sözleşmenin parçasıdır (Hyrum yasası, Hafta 9). İstemciler hata mesajının metnine değil, hata koduna bakar; metin değişebilir.

### Uç noktalar

| Yöntem ve yol | Rol | İstek alanları | Başarılı cevap | Hatalar |
| --- | --- | --- | --- | --- |
| POST /ureticiler | KANTARCI | ad, soyad, tckn, telefon, iban, vergiDurumu | 201 {ureticiId} | 409 TCKN\_KAYITLI, 422 GECERSIZ\_TCKN, 422 GECERSIZ\_IBAN |
| GET /ureticiler?tckn= | KANTARCI | — | 200 {ureticiId, ad, soyad, vergiDurumu} | 404 URETICI\_YOK |
| GET /ureticiler/{id}/dokum | YÖNETİCİ, MUHASEBE, kendi için ÜRETİCİ | — | 200 {teslimatlar\[\], avanslar\[\], odemeler\[\], duzeltmeler\[\], bakiye} | 403 YETKI\_YOK, 404 URETICI\_YOK |
| POST /fiyatlar | YÖNETİCİ | sinif, tlKg, gecerlilikBaslangic | 201 {fiyatId} | 422 GECERSIZ\_FIYAT, 422 GECMIS\_FIYAT |
| GET /fiyatlar/gecerli?an= | tüm roller | — | 200 {A, B, C} (tanımsızsa null) | — |
| POST /teslimatlar | KANTARCI | ureticiId, brutKg, cuvalSayisi, getirenKisi? | 201 {teslimatId, fisNo, tartimAni, daraKg, netKg, durum: TARTILDI} | 404 URETICI\_YOK, 409 SEZON\_KAPALI, 422 GECERSIZ\_AGIRLIK, 422 DARA\_FAZLA |
| GET /teslimatlar?ureticiId=&durum=&tarih= | tüm personel | — | 200 \[teslimat\] | — |
| GET /teslimatlar/{id} | tüm personel | — | 200 {teslimat, gecmis\[\]} | 404 TESLIMAT\_YOK |
| POST /teslimatlar/{id}/siniflandirma | EKSPER | citlakOrani, nemOrani | 200 {sinif, nemKesintisiKg, degerlenenKg, birimFiyat, brutTutar, kesintiler{stopaj, borsa, bagkur}, hakedis, durum} | 409 GECERSIZ\_DURUM, 422 GECERSIZ\_OLCUM, 422 FIYAT\_TANIMSIZ |
| POST /teslimatlar/{id}/itiraz | KANTARCI | — | 200 {durum: ITIRAZDA} | 409 GECERSIZ\_DURUM, 409 ITIRAZ\_HAKKI\_YOK |
| POST /teslimatlar/{id}/duzeltme | YÖNETİCİ | brutKg?, cuvalSayisi?, gerekce | 200 {teslimat} ya da 201 {duzeltmeKaydi} (ÖDENDİ ise) | 422 GEREKCE\_ZORUNLU, 422 GECERSIZ\_AGIRLIK, 409 ACIK\_ODEME\_VAR (ÖDENDİ teslimat, süren ödeme varken) |
| POST /teslimatlar/{id}/iptal | YÖNETİCİ | gerekce | 200 {durum: IPTAL} | 409 GECERSIZ\_DURUM, 422 GEREKCE\_ZORUNLU |
| POST /avanslar | YÖNETİCİ | ureticiId, tutar | 201 {avansId, bakiye} | 422 GECERSIZ\_TUTAR, 422 AVANS\_LIMIT\_ASIMI {izinVerilen}, 409 ACIK\_ODEME\_VAR |
| POST /odemeler | MUHASEBE | ureticiId | 201 {odemeId, teslimatIdleri\[\], hakedisToplami, avansMahsup, duzeltmeToplami, odenecek, durum: HAZIRLANDI} | 409 ODEME\_ZATEN\_VAR, 422 ODENECEK\_YOK |
| POST /odemeler/{id}/onay | YÖNETİCİ | — | 200 {durum: ONAYLANDI} | 409 GECERSIZ\_DURUM |
| POST /odemeler/{id}/iptal | YÖNETİCİ | — | 200 {durum: IPTAL} | 409 GECERSIZ\_DURUM |
| POST /odemeler/{id}/banka-sonucu | banka bağdaştırıcısı | basarili, referans | 200 {durum: TAMAMLANDI ya da BASARISIZ} | 409 GECERSIZ\_DURUM |
| GET /stok | tüm personel | — | 200 {sezon, analizBekleyenKg, siniflar{A, B, C}} | — |
| POST /stok/cikislar | YÖNETİCİ | sinif, kg, neden, alici?, satisTlKg? | 201 {stok} | 400 GECERSIZ\_ISTEK, 422 YETERSIZ\_STOK, 422 GECERSIZ\_FIYAT, 422 GECERSIZ\_ALICI |
| GET /stok/cikislar | tüm personel | — | 200 \[çıkış: alıcı, fiyat, tutar\], yeniden eskiye | — |
| GET /raporlar/gunluk-alim?tarih= ve /raporlar/borsa-tescil?tarih= | YÖNETİCİ, MUHASEBE | — | 200 {sinif bazında kg ve TL} / 200 \[tescil edilecek alımlar\] | — |

**Okuma ve yönetim uçları.** Ekranların listeleri, ayarlar ve sezon yönetimi için on iki uç daha vardır.

| Yöntem ve yol | Rol | Başarılı cevap | Hatalar |
| --- | --- | --- | --- |
| GET /fiyatlar | tüm roller | 200 \[fiyat\], yeniden eskiye | — |
| GET /parametreler | tüm roller | 200 {DARA\_KG, KAPASITE\_KG, eşikler, oranlar} | — |
| POST /parametreler | YÖNETİCİ | 201 {yeni parametre sürümü} | 400 GECERSIZ\_ISTEK, 422 GECERSIZ\_PARAMETRE |
| GET /avanslar/limit?ureticiId= | YÖNETİCİ | 200 {izinVerilen, acikHakedis} | 404 URETICI\_YOK |
| GET /odemeler | tüm personel | 200 \[ödeme\], yeniden eskiye | — |
| POST /sezon/kapat ve /sezon/ac | YÖNETİCİ | 200 {sezon, sezonKapali} | — |
| GET /kayitlar | tüm personel | 200 \[işlem kaydı\], son 500 | — |
| GET /arayuz/ozet | tüm personel | 200 {bütün kayıtlar}; yalnızca web arayüzü için | — |
| GET /ciktilar/{tur}?bicim=pdf\|csv&kimlik=&tarih= | belgeye göre: fiş, makbuz ve döküm için personel ya da kendi için ÜRETİCİ; günlük, rapor ve borsa için YÖNETİCİ, MUHASEBE, ADMIN; kullanicilar için ADMIN; diğer listeler tüm personel | 200 dosya. tur: kantar-fisi, makbuz, dokum, gunluk-alim, borsa-tescil, ureticiler, teslimatlar, odemeler, avanslar, stok, satis-fisi, fiyatlar, islem-gunlugu, kullanicilar | 403 YETKI\_YOK, 404 CIKTI\_YOK, 409 GECERSIZ\_DURUM (tamamlanmamış ödemenin makbuzu) |
| GET /saat | herkes | 200 {an, testModu} | — |

Test modunda (FISTIK\_TEST\_MODU=1) iki uç daha açılır: POST /\_test/saat saati ayarlar, POST /\_test/sifirla bütün kayıtları siler. Üretim modunda ikisi de yoktur (404). Kimlik doğrulama: personel POST /oturum {kullaniciAdi, parola} ile, üretici POST /oturum/uretici {tckn, telefonSon4} ile girer ve imzalı bir oturum tokenı alır (Bearer S.\<veri>.\<imza>, 12 saat). Parolalar tuzlanmış PBKDF2-SHA256 özetiyle saklanır; art arda 5 hatalı denemede 423 HESAP\_KILITLI, yanlış bilgide 401 HATALI\_GIRIS, değiştirilmiş ya da süresi dolmuş tokenda 401 OTURUM\_GECERSIZ döner. GET /vitrin herkese açıktır (fiyatlar, oranlar, sezon özeti; kişisel veri yok). Yalnızca test modunda basit tokenlar da geçerlidir: KANTARCI, EKSPER, MUHASEBE, YONETICI, BANKA, URETICI:\<id>, KISI:\<kullanici-id>. Rol yetkisi olmayan her uç 403 YETKI\_YOK verir.

### Örnek: sınıflandırma (AC-10)

```json
POST /api/v1/teslimatlar/T-2026-000123/siniflandirma
{ "citlakOrani": "88.00", "nemOrani": "9.0" }

200 OK
{
  "teslimatId": "T-2026-000123",
  "durum": "SINIFLANDIRILDI",
  "sinif": "A",
  "netKg": "990.0",
  "nemKesintisiKg": "19.8",
  "degerlenenKg": "970.2",
  "birimFiyat": "400.00",
  "brutTutar": "388080.00",
  "kesintiler": { "stopaj": "7761.60", "borsa": "776.16", "bagkur": "3880.80" },
  "hakedis": "375661.44"
}
```

### Hata cevabı biçimi

```json
422 Unprocessable Entity
{ "hata": "AVANS_LIMIT_ASIMI", "mesaj": "Avans limiti aşıldı", "ayrinti": { "izinVerilen": "187830.72" } }
```

Genel hatalar: 400 GECERSIZ\_ISTEK (eksik ya da yanlış biçimli alan), 401 KIMLIK\_YOK (token yok ya da geçersiz), 403 YETKI\_YOK (rol yetmiyor), 404 TESLIMAT\_YOK ve ODEME\_YOK.

## Mimari

Sistem içi hexagonal düzenlenmiş bir modüler monolittir (ADR-001): on modül iş kurallarını taşır, beş bağdaştırıcı dış dünyayla konuşur. Modüller işin adımlarına göre değil, değişebilecek kararlara göre ayrıldı (Parnas, Hafta 7).

**Mimari.** İş kuralları dış dünyayı bilmez; banka değişirse yalnızca bir bağdaştırıcı değişir (10 çekirdek modül, 5 bağdaştırıcı).

```mermaid
flowchart LR
    WEB[Web arayüzü] --> API
    TEST[Kara kutu testler] --> API
    subgraph Bagdastiricilar[Bağdaştırıcılar]
        API[REST API]
        DEPO[Depo: bellek / PostgreSQL]
        SAAT[Saat: sistem / test]
        BANKA[Banka]
        KIMLIK[Kimlik: gösterim kullanıcıları]
    end
    subgraph Cekirdek[Çekirdek: fistik/alan]
        URETICI[Üretici] --- TARTIM[Tartım] --- KALITE[Kalite] --- FIYAT[Fiyat] --- KESINTI[Kesinti]
        AVANS[Avans] --- ODEME[Ödeme] --- STOK[Stok] --- RAPOR[Raporlama] --- YETKI[Yetki]
    end
    API --> Cekirdek
    Cekirdek -. port .-> DEPO
    Cekirdek -. port .-> SAAT
    ODEME -. olay .-> BANKA
    API --> KIMLIK
```

Web arayüzü ve testler sisteme yalnızca REST API'den girer; çekirdek hiçbir bağdaştırıcıyı import etmez ve bu kural T-ARC testiyle denetlenir.

### Modüller ve gizledikleri kararlar

| Modül | Gizlediği karar (tek cümle) | Dışa açtığı işlem |
| --- | --- | --- |
| Üretici Kayıt | TCKN ve IBAN doğrulama kuralları ve üretici bilgisinin nasıl saklandığı | uretici\_kaydet, uretici\_bul |
| Tartım | Daranın nasıl hesaplandığı ve tartım düzeltmelerinin geçmişinin nasıl tutulduğu | tartim\_kaydet, tartim\_duzelt |
| Kalite | Sınıf eşikleri ve nem kesintisi formülü | siniflandir(citlak, nem, net) → sinif, degerlenen\_kg |
| Fiyat | Fiyatın nasıl sürümlendiği ve hangi anın geçerli sayıldığı | fiyat\_gir, gecerli\_fiyat(sinif, an) |
| Kesinti | Hangi kesintinin, hangi oranla, hangi tabandan alındığı (her kesinti bir strateji) | kesintileri\_hesapla(brut, vergi\_durumu, an) |
| Avans | Avans limiti formülü ve mahsup sırası | avans\_limiti, avans\_ver |
| Ödeme | Ödemenin nasıl toplandığı ve durum geçişleri | odeme\_hazirla, onayla, iptal, banka\_sonucu |
| Stok | Stokun hangi anahtarla (sınıf, sezon) ve hangi anda güncellendiği | stok, stok\_cikis |
| Raporlama | Rapor biçimleri; veriyi kendisi hesaplamaz, diğer modüllere sorar | gunluk\_alim, borsa\_tescil, dokum |
| Yetki | Hangi rolün hangi işlemi yapabildiği | izin\_var\_mi(rol, islem) |

### Değişiklik gelince kaç modül etkilenir?

Hafta 11'deki değişiklik talebi için yapının hazır olduğunu bu tablo gösterir. Hoca notlarındaki örnek talep ilk satırdır.

| Olası değişiklik | Etkilenen modül |
| --- | --- |
| Kalite sınıfına göre farklı avans oranı | Avans (oran parametresi sınıfa bağlanır) |
| Aynı üretici aynı gün en fazla iki teslimat | Tartım |
| Avans teslimat değerinin %40'ını geçemez | Avans (yalnızca parametre) |
| Yeni bir kesinti türü (ör. nakliye) | Kesinti (yeni strateji) |
| Sınıf sayısı üçten dörde çıkar | Kalite, Fiyat |
| Banka değişir | Banka bağdaştırıcısı |
| Kantar elle değil cihazdan okunur | Kantar bağdaştırıcısı |

### Teknoloji seçimleri

Sunucu Python 3.12 ve FastAPI; veritabanı PostgreSQL; kalıcı veri için ayrıca SQLite (ADR-008); testler pytest, httpx ve Hypothesis; mutasyon testi kendi betiğimiz (`mutantlar/calistir.py`); CI GitHub Actions; web arayüzü çerçevesiz HTML, CSS ve JavaScript. Agent'ın eklediği her yeni paket, kurulmadan önce gerçek olduğu doğrulanır (Hafta 15: uydurulmuş paket adları).

## Karar kayıtları

Dokuz karar kaydı, koddan hiçbir zaman çıkarılamayacak iki şeyi saklar: reddedilen seçenekler ve bilerek kabul edilen olumsuz sonuçlar (Hafta 9). Bir karar değişirse kayıt silinmez; "yerini ADR-0xx aldı" diye işaretlenir.

### ADR-001 İçi hexagonal düzenlenmiş modüler monolit

- **Durum:** Kabul edildi
- **Bağlam:** Sistemi tek kişi geliştiriyor ve test ediyor. Banka, vergi dairesi, borsa ve kantar dış sistemlerdir ve değişebilir. İş kuralları gizli testlerle dışarıdan sınanacak.
- **Seçenekler:** (a) Mikroservisler (b) Katmanlı monolit (c) İçi hexagonal modüler monolit
- **Karar:** (c). İş kuralları merkezde; dış sistemler portların arkasında bağdaştırıcılarla.
- **Gerekçe:** (a) bağımsız ekipler için anlamlıdır, tek kişide yalnızca ağ hatası ve işletim yükü getirir (Conway, Hafta 7–8). (b)'de iş kuralları veritabanına ve bankaya bağımlı kalır, sahte bağdaştırıcıyla test zorlaşır.
- **Sonuçlar:** Olumlu: Banka değişirse yalnızca banka bağdaştırıcısı değişir; iş kuralları sahte bağdaştırıcılarla test edilir. Olumsuz: Modül sınırları kendiliğinden korunmaz; "merkez dış dünyayı import etmez" kuralı bir mimari testle denetlenir.

### ADR-002 Geçerli fiyat tartım anının fiyatıdır

- **Durum:** Önerildi (B-13 müşteri onayı bekliyor)
- **Bağlam:** Fiyat gün içinde değişebiliyor; tartım, sınıflandırma ve ödeme farklı anlarda oluyor.
- **Seçenekler:** (a) Tartım anı (b) Sınıflandırma anı (c) Ödeme anı
- **Karar:** (a)
- **Gerekçe:** Üretici fiyatı kantarda öğrenir. Eksperin ne zaman ölçtüğü ya da ödemenin hangi gün yapıldığı üreticinin kazancını değiştirmemeli; (b) ve (c) bunu yapar.
- **Sonuçlar:** Olumlu: Fiş kesildiği anda birim fiyat bellidir. Olumsuz: Tartım ile sınıflandırma arasında fiyat düşerse fark firmanın riskidir; tartım anında fiyatı olmayan bir sınıf sınıflandırılamaz (FIYAT\_TANIMSIZ).

### ADR-003 Fiyatlar ve oranlar geçerlilik başlangıçlı sürümlerle tutulur

- **Durum:** Kabul edildi
- **Bağlam:** Fiyat her gün, oranlar ve eşikler sezon içinde değişebilir; Hafta 11'de habersiz bir değişiklik talebi gelecek.
- **Seçenekler:** (a) Kodda sabit (b) Yapılandırma dosyası (c) Veritabanında geçerlilik başlangıçlı sürümler
- **Karar:** (c). Her hesap, tartım anında geçerli olan sürümü kullanır.
- **Gerekçe:** (a) her değişiklikte kod ve dağıtım ister. (b) geçmişte hangi değerin geçerli olduğunu saklamaz; eski bir teslimat yeniden hesaplanınca yanlış çıkar.
- **Sonuçlar:** Olumlu: Oran değişikliği kod değişmeden yapılır (QS-5). Olumsuz: Geçmişe dönük değer girilemez (GECMIS\_FIYAT); her hesap doğru sürümü bulmak zorundadır.

### ADR-004 Para kuruş cinsinden tam sayı tutulur, her kalem ayrı yuvarlanır

- **Durum:** Kabul edildi
- **Bağlam:** Kayan nokta (float) 0,1 + 0,2 gibi işlemlerde kuruş hatası üretir; müstahsil makbuzunda her kesinti ayrı satırdır.
- **Seçenekler:** (a) float (b) Ondalık tip (Decimal) (c) Kuruş cinsinden tam sayı
- **Karar:** (c). Para kuruş, ağırlık 0,1 kg, oran baz puan olarak tam sayıdır. Brüt tutar ve her kesinti ayrı ayrı kuruşa, yarım yukarı yuvarlanır; API'de değerler metin olarak gider. (İlk taslakta (b) seçilmişti; kodlamada (c)'ye geçildi ve bu kayıt 22 Aralık 2026'da koda göre düzeltildi.)
- **Gerekçe:** (a) hatalıdır. (b) doğrudur ama veritabanında, JSON'da ve tarayıcıda ayrı ayrı tip dönüşümü ister. (c) her katmanda aynı tam sayıdır; yuvarlama tek bir fonksiyonda (`yuvarla`) durur ve Lean'de doğal sayılarla kanıtlanabilir.
- **Sonuçlar:** Olumlu: Hesap belgedeki satırlarla birebir aynıdır. Olumsuz: Ekranda ve API'de biçimlendirme gerekir; Kesinti toplamı, toplam oranın brüte uygulanmasından 1 kuruş farklı olabilir; bu bilerek kabul edildi.

### ADR-005 Ödenmiş teslimat değişmez; hata düzeltme kaydıyla yansır

- **Durum:** Kabul edildi
- **Bağlam:** Havale geri alınamaz; ödeme için vergi belgesi düzenlenmiştir; her değişiklik izlenebilir olmalı (QS-3).
- **Seçenekler:** (a) Teslimatı doğrudan güncellemek (b) İptal edip yeniden oluşturmak (c) Teslimatı değiştirmeden fark kadar düzeltme kaydı yazmak
- **Karar:** (c)
- **Gerekçe:** (a) ödenen tutarla kayıt arasındaki bağı koparır. (b) belge numaralarını ve ödeme bağlantısını bozar.
- **Sonuçlar:** Olumlu: Ödenen her kuruşun izi kalır. Olumsuz: Bakiye düzeltmeleri de toplamalıdır ve eksiye düşebilir; eksi bakiye bir sonraki ödemeden düşülür.

### ADR-006 Teslimat durumu tek bir alandır

- **Durum:** Kabul edildi
- **Bağlam:** Ödendi mi, itirazda mı, reddedildi mi gibi ayrı evet/hayır alanları 2⁴ = 16 birleşim üretir ve çoğu anlamsızdır (Hafta 6).
- **Seçenekler:** (a) Ayrı bayraklar (b) Tek durum alanı (enum) ve tek yerde tanımlı geçişler
- **Karar:** (b). Değerler durum makinesindeki kutularla birebir aynıdır.
- **Gerekçe:** "Hem reddedildi hem ödendi" gibi bir kayıt yazılamaz hale gelir; geçiş tablosu doğrudan teste dönüşür.
- **Sonuçlar:** Olumlu: Geçersiz durumlar temsil edilemez. Olumsuz: Yeni bir durum eklemek geçiş tablosunun ve testlerin tamamını güncellemeyi gerektirir.

### ADR-007 Avans yalnızca açık hakedişe karşı verilir

- **Durum:** Önerildi (B-16 ve B-17 müşteri onayı bekliyor)
- **Bağlam:** Avans fazla verilirse üretici borçlu kalır; problem tanımı üst sınır söylemiyor.
- **Seçenekler:** (a) Sınırsız avans (b) Sabit tavan (ör. 20.000 TL) (c) Açık hakedişin AVANS\_ORANI kadarı, açık borç düşülerek
- **Karar:** (c)
- **Gerekçe:** D-1 değişmezini kendiliğinden korur; oran parametre olduğu için "sınıfa göre farklı avans oranı" gibi bir talep yalnızca Avans modülünü değiştirir.
- **Sonuçlar:** Olumlu: Firma alacağını aşan para ödemez. Olumsuz: Henüz teslimat yapmamış üretici avans alamaz; gerçek hayatta hasat öncesi avans isteniyorsa bu kayıt değişir.

### ADR-008 Kalıcı veri SQLite'ta, her yazma tek bir veritabanı işlemi

- **Durum:** Kabul edildi
- **Bağlam:** Bellekteki veri sunucu kapanınca kaybolur. Aynı anda gelen iki müşteri (ya da iki sunucu süreci) aynı kaydı değiştirmeye çalışabilir; süreç içi kilit yalnız tek süreci korur.
- **Seçenekler:** (a) Yalnız bellek (b) SQLite, Depo arayüzünün yeni bir bağdaştırıcısı (c) PostgreSQL sunucusu
- **Karar:** (b) ve (c) birlikte: `FISTIK_VERITABANI` bir dosya yolu ise SQLite, `postgresql://` adresi ise PostgreSQL (canlıda Neon); boşsa bellek (testler hızlı ve temiz başlar). Ortak mantık tek sınıfta (SqlDepo); iki bağdaştırıcı yalnız bağlantı, kilit ve SQL yazımında ayrılır. PostgreSQL’de kilit `pg_advisory_xact_lock`.
- **Gerekçe:** Python'la birlikte gelir, ayrı sunucu istemez. Her yazma `BEGIN IMMEDIATE … COMMIT` içinde yürür: güncel kayıtlar okunur, kural uygulanır, değişiklik yazılır. İkinci istek birincinin COMMIT'ini bekler ve güncel durumu görür; D-6 süreçler arasında da korunur (T-VT). Çekirdek (fistik/alan) değişmedi; PostgreSQL'e geçiş aynı yolla, yeni bir bağdaştırıcıdır.
- **Sonuçlar:** Olumlu: veri kalıcı; eşzamanlı yazmalar sıraya girer; tablolarda yabancı anahtar ve tam sayı para sütunları var. Olumsuz: her yazma ilgili tabloları baştan karşılaştırarak yazar, bu ölçekte (bir sezonda birkaç bin teslimat) yeterli, çok büyük veride satır bazlı yazma gerekir. Okumalar sürecin son yazdığı kopyadan yapılır. Ücretsiz sunucuda disk kalıcı değildir; gerçek kullanımda kalıcı disk ve QS-6 yedeği gerekir.

### ADR-009 PDF'i sunucu üretir, içerik ile çizim ayrıdır

- **Durum:** Kabul edildi
- **Bağlam:** Üreticiye makbuz, muhasebeye liste verilmeli. Belgedeki rakam ekrandakiyle aynı olmalı ve yetki kuralları belgede de geçerli olmalı.
- **Seçenekler:** (a) Tarayıcının yazdırma penceresi (b) Tarayıcıda PDF kütüphanesi (c) Sunucuda PDF
- **Karar:** (c), fpdf2 ile. `fistik/api/ciktilar.py` belgede ne yazacağını ve kimin alabileceğini, `fistik/baglastiricilar/belge_yazici.py` PDF ve CSV çizimini bilir.
- **Gerekçe:** Yetki kontrolü tek yerde, sunucuda kalır; belgenin içeriği otomatik testle okunabilir. PDF kütüphanesi değişirse yalnızca yazıcı dosyası değişir. Çekirdek (fistik/alan) PDF'i bilmez.
- **Sonuçlar:** Olumlu: her belge aynı görünür, Türkçe harfler gömülü yazı tipiyle çıkar. Olumsuz: yeni bir bağımlılık; tek dosya (sunucusuz) sürümde yalnızca tarayıcının yazdırması vardır.

## Kara kutu doğrulama paketi

Paket 324 testten oluşur; hepsi yazıldı ve geçiyor (hem süreç içinde hem ayrı çalışan bir sunucuya karşı), 21 kendi hatalı sürümümüzün 21’i yakalanıyor. Ayrıca \`lean/\` klasöründe Lean 4 ile 11 teorem kanıtlandı (para hesapları, avans ve D-1, durum makinesi); CI her değişiklikte kanıtları yeniden denetler. Buna ek olarak bir model denetleyicisi (Hafta 6), bir üretici ve iki teslimatlık küçük bir dünyada 12 adıma kadar bütün işlem sıralarını dener ve her adımdan sonra değişmezleri kontrol eder; rastgele testlerin kaçırdığı HKA-07 ve HKA-08 bu yolla bulundu. Paket sisteme yalnızca Arayüz sözleşmesi üzerinden dokunur; kodun içine hiç bakmaz. Beklenen değerlerin tek kaynağı bu belgedir (test kâhini, Hafta 10). Test kodunu bir agent yazabilir; beklenen değerleri asla agent belirlemez ve bir test başarısız olunca önce "spesifikasyon mu, test mi, ürün mü yanlış?" sorulur.

### Testlerin dağılımı

| Grup | Teknik | Kaynak | Test sayısı |
| --- | --- | --- | --- |
| T-AC | Kabul testleri | AC-01 … AC-52, her kriter bir test | 42 |
| T-SB | Sınır değer analizi | Sınır örnekleri tablosu | 16 |
| T-KT | Karar tablosu | KT-1 (4), KT-2 (2), KT-3 (3) | 9 |
| T-SM-T | Durum geçişi, teslimat | 13 izinli geçiş + 45 yasak hücre (olumsuz test) | 58 |
| T-SM-Ö | Durum geçişi, ödeme | 5 izinli geçiş + 16 yasak hücre | 21 |
| T-DS | Denklik sınıfları | TCKN, IBAN, oran ve tutar alanlarının geçersiz sınıfları (boş, harf, eksi, eksik hane) | 24 |
| T-YUV | Yuvarlama | Aşağıdaki yuvarlama örneği ve 3 benzeri | 4 |
| T-YET | Yetki | Her rol × para ve fiyat işlemleri | 15 |
| T-ÖZ | Özellik tabanlı | P-1 … P-7, her biri 1.000 rastgele işlem dizisi | 7 |
| T-ARC | Mimari kural | "İş kuralları bağdaştırıcıları import etmez" | 1 |
| T-ÇK | Çıktılar: belgeyi indirip okuyan testler | AC-53 … AC-61, boş ve dolu sistem, yetki, çok sayfa, depo satışı | 47 |
| Ek | Aynı anda iki ödeme isteği, aynı anda iki sınıflandırma; sözleşme biçimi; giriş ve günlükte kişi adı; gerileme testleri; model denetimi (T-MD, 2 test) | D-1…D-8, QS-3, HKA-01, HKA-06, HKA-07, HKA-08 | 21 + 2 |

Durum makinelerinde hedef, hocanın önerdiği en güçlü düzeydir: her izinli geçiş ve her yasak hücre için birer test (Hafta 10, slayt 24).

**Yuvarlama örneği (T-YUV-1).** A fiyatı 333,33 TL/kg; brüt 0,1 kg, 0 çuval, çıtlak %88, nem %7,0 → değerlenen 0,1 kg; brüt tutar 33,33 (33,333'ten); stopaj 0,67 (0,6666'dan, yarım yukarı); borsa 0,07; Bağ-Kur 0,33; hakediş 32,26 TL. Kesme (aşağı yuvarlama) kullanan bir ürün stopajı 0,66 bulur ve test başarısız olur.

### Özellik testleri

Bu testler tek bir beklenen değer yerine her zaman geçerli olan kuralları kontrol eder (Hafta 11). Araç: Hypothesis.

| No | Kalıp | Kural |
| --- | --- | --- |
| P-1 | Değişmez | Rastgele tartım, sınıflandırma, avans ve ödeme dizilerinden sonra D-1 hep doğrudur. |
| P-2 | Değişmez | Her adımdan sonra stok ≥ 0 ve stok, D-2 formülüyle ayrıca hesaplanan değere eşittir. |
| P-3 | Değişmez | Her adımdan sonra analiz bekleyen miktar D-3'e eşittir. |
| P-4 | Gidiş-dönüş | Ödeme hazırla, sonra iptal et: teslimat durumları, bakiye ve avanslar baştaki gibidir. |
| P-5 | Karşılaştırma | Rastgele ölçüm ve fiyatlarda sistemin hakedişi, KT-2'den bağımsız yazılmış küçük bir referans hesaplayıcının sonucuna kuruşu kuruşuna eşittir (diferansiyel test). |
| P-6 | Sınır | Her sınıflandırmada 0 ≤ hakediş ≤ brüt tutar ve değerlenen ≤ net. |
| P-7 | Değişmez | Aynı üretici için aynı anda gönderilen 2–10 ödeme isteğinden yalnızca biri başarılı olur (D-6). |

### Kendi hatalı sürümlerimiz

Hoca final haftasında bilerek bozduğu sürümler getirecek (proje notunun %20'si). Aynı türde 21 hatayı kendimiz ürettik ve paketimiz 21'ini de yakaladı. İlk 15'i aşağıda, sonradan eklenen altısı tablonun altındadır.

| No | Bilerek eklenen hata | Yakalayan test |
| --- | --- | --- |
| M-01 | Sınıf sınırı "≥ 85" yerine "> 85" | T-SB çıtlak %85,00 |
| M-02 | Nem kesintisi eşik düşülmeden hesaplanıyor (ilk aday "≤ 7" yerine "< 7" eşdeğer mutanttı; değiştirildi) | T-SB nem %7,1 ve AC-10 |
| M-03 | Nem %15,0 de reddediliyor | T-SB nem %15,0 |
| M-04 | FATURALI üreticiden stopaj kesiliyor | AC-11, T-KT KT-2 satır 2 |
| M-05 | Stopaj brüt yerine hakedişten hesaplanıyor | AC-10 |
| M-06 | Avans kesintilerden önce düşülüyor | AC-30 |
| M-07 | Fiyat tartım anı yerine ödeme anından alınıyor | AC-18 |
| M-08 | Fiyatın başlangıç anı dahil edilmiyor | AC-16 |
| M-09 | Dara düşülmüyor | AC-01 |
| M-10 | Avans limitine tam eşit tutar reddediliyor | AC-20 |
| M-11 | Banka hatasında teslimat ÖDENDİ kalıyor | AC-32 |
| M-12 | Aynı üretici için ikinci ödeme hazırlanabiliyor | AC-33, P-7 |
| M-13 | İtirazdan sonra eski sınıfın stoğu düşülmüyor | AC-41, P-2 |
| M-14 | Tutarlar aşağı yuvarlanıyor (kesme) | T-YUV-1 |
| M-15 | Kantarcı fiyat girebiliyor | AC-50 |

Model denetiminin bulduğu iki hata için iki mutant daha eklendi: **M-16** süren ödemesi olan üreticiye avans verilebiliyor (HKA-07 geri gelir), **M-17** süren ödeme varken ödenmiş teslimat düzeltilebiliyor (HKA-08 geri gelir). Sonradan **M-18** (oran üst sınırı, HKA-09), **M-19**, **M-20** ve **M-21** (sistem yöneticisi kuralları) eklendi. Mutasyon skoru 21/21.

### Doğrulama hattı (CI)

Her değişiklikte GitHub Actions bu adımları sırayla çalıştırır; her adım bir kalite kapısıdır ve geçilmezse değişiklik birleştirilmez (Hafta 12).

1. Biçim ve tip denetimi
2. Birim testleri
3. Kara kutu kabul testleri (T-AC, T-SB, T-KT, T-SM, T-DS, T-YUV, T-YET)
4. Özellik testleri, kısa sürüm (her biri 100 dizi)
5. Test dosyası değiştiyse insan onayı olmadan birleştirme yok
6. Bağımlılık taraması: agent'ın eklediği her paket gerçek ve bilinen açığı olmayan bir paket olmalı (Hafta 15)
7. Gece: mutasyon testi ve 1.000 dizilik özellik testleri

### İzlenebilirlik

Her önerilen karar en az bir kabul kriterine ve bir modüle bağlanır; müşteri bir kararı değiştirirse etkilenen testler ve modül bu tablodan okunur.

| Karar | Kabul kriterleri | Kural | Modül |
| --- | --- | --- | --- |
| K-03 | AC-06 | — | Üretici Kayıt |
| K-04 | AC-01 … AC-05 | D-4 | Tartım |
| K-05 | AC-43 … AC-45 | D-7 | Tartım |
| K-06, K-07 | AC-10, AC-41 | KT-1 | Kalite |
| K-08 | AC-10, AC-12 | KT-1, D-4 | Kalite |
| K-09 | AC-40 … AC-42 | D-8 | Teslimat yaşam döngüsü |
| K-10, K-11 | AC-13, AC-16 … AC-18, AC-51, AC-52 | KT-3 | Fiyat |
| K-12 | AC-08 | KT-3 | Tartım, Fiyat |
| K-13 | AC-20 … AC-24 | D-1 | Avans |
| K-14, K-15 | AC-10, AC-11, T-YUV-1 | KT-2, D-5 | Kesinti |
| K-16 | AC-30 … AC-36 | D-1, D-6 | Ödeme |
| K-17 | AC-46 | D-7 | Ödeme |
| K-18 | AC-47, AC-48 | D-2, D-3 | Stok |
| K-19 | AC-49, AC-50 | — | Yetki |
| K-20 | AC-07 | — | Tartım |
| K-21 | AC-53, AC-54, AC-55, AC-56, AC-57, AC-58 | — | Çıktılar, Yetki |
| K-22 | AC-59, AC-60, AC-61 | D-2 | Stok, Çıktılar |
