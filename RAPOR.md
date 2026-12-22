# Siirt Fıstığı Alım ve Üretici Ödeme Sistemi — Proje Raporu

| | |
| --- | --- |
| **Ders** | BMH-405 Yazılım Mühendisliği, Siirt Üniversitesi Bilgisayar Mühendisliği, 2026–2027 Güz |
| **Dersin sorumlusu** | Dr. Musa Ataş |
| **Hazırlayan** | Hazım Ablak (tek kişilik proje) |
| **Tarih** | 22 Aralık 2026 |
| **Canlı sistem** | https://fistik-alim.onrender.com (ücretsiz sunucu uykudaysa ilk açılış 50 saniye kadar sürebilir) |
| **Kaynak kod** | https://github.com/hazimablak/fistik-alim |

## İçindekiler

1. [Özet](#1-özet)
2. [Problem ve kapsam](#2-problem-ve-kapsam)
3. [Paydaşlar ve roller](#3-paydaşlar-ve-roller)
4. [Gereksinimler](#4-gereksinimler)
5. [Belirsizlikler](#5-belirsizlikler)
6. [Kararlar](#6-kararlar)
7. [Kurallar ve hesaplar](#7-kurallar-ve-hesaplar)
8. [Durum makineleri](#8-durum-makineleri)
9. [Mimari ve tasarım](#9-mimari-ve-tasarım)
10. [Veritabanı ve eşzamanlılık](#10-veritabanı-ve-eşzamanlılık)
11. [Güvenlik](#11-güvenlik)
12. [Doğrulama: testler ve kanıtlar](#12-doğrulama-testler-ve-kanıtlar)
13. [Hatalardan öğrenilenler](#13-hatalardan-öğrenilenler)
14. [Uçtan uca örnek](#14-uçtan-uca-örnek)
15. [Sınırlar ve açık konular](#15-sınırlar-ve-açık-konular)
16. [Çalıştırma ve dosya haritası](#16-çalıştırma-ve-dosya-haritası)

---

## 1. Özet

Sistem, üreticiden Siirt fıstığı alan bir firmanın işini kantardan bankaya kadar yürütür: üretici kaydı, tartım, kalite sınıflandırması, günlük fiyat, avans, kesintiler, ödeme, depo stoku ve raporlar.

Problem tanımı bir paragraftan kısadır ve bilerek eksiktir. Bu yüzden işin ağırlığı kod yazmakta değil, **neyin söylenmediğini bulmakta** ve **verilen kararların doğru uygulandığını göstermekte** oldu. İzlenen yol şudur: belirsizliği yaz → karar ver ve gerekçelendir → kararı ölçülebilir kabul kriterine çevir → kriteri teste çevir → kodu yaz → testi, bilerek bozulmuş kodla sına.

| Ne | Sayı |
| --- | --- |
| Kayda geçen belirsizlik | 31 (30'u karara bağlandı, 1'i müşteriye soru olarak açık) |
| Önerilen karar | 22 |
| Kabul kriteri | 51 |
| Mimari karar kaydı (ADR) | 9 |
| Otomatik test | 324; PostgreSQL ile 332. Tarayıcı çekirdeğinin ayrıca 63 testi var |
| Bilerek bozulmuş sürüm (mutant) | 21; testler 21'ini de yakalıyor |
| Model denetimi | 12 adıma kadar 31.424 farklı durum, kural ihlali yok |
| Lean 4 ile kanıtlanan ana teorem | 11 |
| REST uç noktası | 41 |

**Raporu okurken bilinmesi gereken en önemli nokta:** Müşteri cevabı alınamadığı için kararların hepsi "Önerildi" durumundadır. Oranlar ve eşikler de örnek değerlerdir. Müşteri farklı bir cevap verirse çoğu durumda yalnızca bir parametre değişir, kod değişmez.

---

## 2. Problem ve kapsam

### 2.1 Problem tanımı

Kaynak, dersin 3. haftasındaki sunumun 24. slaytıdır. Belirsizlik kaydı bu cümle numaralarına atıf yapar.

| No | Slayttaki ifade |
| --- | --- |
| P1 | Bir alım firması ya da kooperatif, üreticilerden fıstık teslim alıyor ve ödeme yapıyor. |
| P2 – P9 | Üretici kaydı · Kantar tartımı · Kalite sınıflandırması · Günlük fiyat · Avans ve kesintiler · Ödeme · Depo stoku · Raporlama |
| P10 | Örnek belirsizlik: Aynı üretici aynı gün iki kez teslimat yaparsa ne olur? Tartımdan sonra fiyat değişirse hangi fiyat geçerli? |

### 2.2 Söylenmeyen ama gerçekte var olan kurallar

Gerçek alım süreci araştırılınca problem tanımında geçmeyen dört temel konu çıktı:

- **Müstahsil makbuzu:** Defter tutmayan çiftçiden alımda fatura yerine müstahsil makbuzu düzenlenir. Bu yüzden üreticinin vergi durumu kayıtta tutulur.
- **Kesintiler:** Stopaj, borsa tescil ve Bağ-Kur kesintileri vardır ve brüt tutardan hesaplanır. Oranlar kaynaklar arasında farklı olduğu için parametre yapıldı.
- **Borsa tescili:** Alımların ertesi iş günü sonuna kadar tescili gerekir. Rapor her alımın son tescil gününü gösterir.
- **Analiz bekleyen ürün:** Ölçülmemiş fıstık sınıflı stoğa karıştırılmaz, ayrı gösterilir.

Kaynak bağlantıları [Aşama 1 belgesindedir](docs/spesifikasyon-asama-1.md#alan-bilgisi-gerçek-alım-süreci).

### 2.3 Kapsam diyagramı

Ortadaki kutu bizim yazdığımız sistemdir. Kesik çizgili kutular dış sistemlerdir: onlarla bilgi alışverişi vardır ama onları biz yazmayız. Diyagramda 9 dış varlık ve 17 bilgi akışı bulunur.

```mermaid
flowchart LR
    U[Üretici] -->|teslimat, kimlik, IBAN| S(("Fıstık Alım<br/>ve Ödeme<br/>Sistemi"))
    S -->|kantar fişi, makbuz, döküm| U
    E[Eksper] -->|çıtlak, nem| S
    S -->|bekleyen teslimatlar| E
    Y[Yönetici] -->|fiyat, avans, onay, oranlar| S
    S -->|günlük rapor| Y
    M[Muhasebe] -->|ödeme hazırlama| S
    S -->|ödenecekler listesi| M
    D[Depo sorumlusu] -->|stok çıkışı| S
    S -->|sınıf bazında stok| D
    K[Kantar cihazı] -->|ağırlık| S
    S -->|havale talimatı| B[Banka]
    B -->|havale sonucu| S
    S -->|tescil bilgisi| T[Ticaret borsası]
    T -->|tescil numarası| S
    S -->|makbuz, stopaj| V[Vergi dairesi]
    V -->|makbuz onayı| S
    classDef sistem fill:#DDEFC8,stroke:#437320,stroke-width:3px,color:#1f3310
    classDef dis fill:#F4EFE8,stroke:#8A7B70,stroke-dasharray:6 4,color:#2F2522
    class S sistem
    class K,B,T,V dis
```

**Bu sürümde dış sistemlerin durumu:** Kantar ağırlığı elle girilir. Banka sonucu arayüzdeki simülatörden gelir. Borsa listesi ve makbuz PDF olarak alınır. Borsaya ve vergi dairesine gerçek gönderim yoktur.

### 2.4 Kapsam dışı

Kooperatif ortaklığı, yaş ya da iç fıstık alımı, birden çok depo, depo kapasitesi, satışın tahsilatı, KDV ve satış faturası, internet kesintisinde çevrimdışı çalışma.

---

## 3. Paydaşlar ve roller

Üç katmanda 14 paydaş belirlendi.

| Katman | Paydaşlar | Öne çıkan çatışma |
| --- | --- | --- |
| Sistemi işletenler | Kantar görevlisi, eksper, muhasebe, depo sorumlusu, yönetici | Kantarcı hatalı tartımı düzeltmek ister, denetim düzeltmenin izini ister |
| Doğrudan etkilenenler | Üretici, vekil teslim eden, kooperatif ortağı, fıstık alıcısı | Üretici ile firma fiyat ve sınıf konusunda çatışır |
| Geniş çevre | Ticaret borsası, vergi dairesi, SGK, banka, Tarım İl Müdürlüğü | Kuralları sistem seçmez, uymak zorundadır |

Sistemde altı rol vardır. Kural **görevler ayrılığıdır**: parayı hazırlayan onaylayamaz, hesap açan para işlemi yapamaz.

| Rol | Yapabildiği | Yapamadığına örnek |
| --- | --- | --- |
| Kantarcı | Üretici kaydı, tartım, üretici adına itiraz | Ödeme ekranını göremez |
| Eksper | Çıtlak ve nem ölçümünü girmek | Fiyat giremez |
| Muhasebe | Ödeme hazırlamak, raporlar | Kendi hazırladığı ödemeyi onaylayamaz |
| Yönetici | Fiyat, avans, ödeme onayı, düzeltme, stok çıkışı, parametreler | Ödeme hazırlayamaz |
| Sistem yöneticisi | Her şeyi görmek, personel hesabı açıp kapatmak | Tartım, fiyat, avans ve ödeme işlemi yapamaz |
| Üretici | Yalnızca kendi dökümünü görmek ve belgelerini almak | Başkasının kaydını göremez |

---

## 4. Gereksinimler

### 4.1 İşlevsel gereksinimler

Her gereksinim bir kullanıcı hikâyesinden gelir, bir karara dayanır ve en az bir kabul kriteriyle sınanır.

| Hikâye | Sistem ne yapmalı? | Karar | Kabul kriteri |
| --- | --- | --- | --- |
| US-01 Tartım | Kayıtlı üreticinin brüt ağırlığını ve çuval sayısını almalı, dara ve neti hesaplamalı, fiş vermeli | K-03, K-04, K-12 | AC-01 … AC-08 |
| US-02 Sınıflandırma | Çıtlak ve nem oranından sınıfı, nem kesintisini, tutarı ve kesintileri hesaplamalı | K-06, K-07, K-08, K-14, K-15 | AC-10 … AC-15 |
| US-03 Fiyat | Sınıf başına, başlangıç saati olan fiyat almalı; tartım anının fiyatını uygulamalı | K-10, K-11 | AC-13, AC-16 … AC-18, AC-51, AC-52 |
| US-04 Avans | Açık hakedişin belirli bir oranına kadar avans vermeli, fazlasını reddetmeli | K-13 | AC-20 … AC-24 |
| US-05 Ödeme | Üreticinin bütün açık teslimatlarını tek ödemede toplamalı, avansı düşmeli, onay istemeli | K-16 | AC-30 … AC-36 |
| US-06 İtiraz | Ödemeden önce bir kez itiraz ve yeniden ölçüm sağlamalı | K-09 | AC-40 … AC-42 |
| US-07 Düzeltme | Hatalı tartımı gerekçeyle düzeltmeli, eski değeri saklamalı | K-05, K-17 | AC-43 … AC-46 |
| US-08 Stok çıkışı | Satış ve fireyi kaydetmeli, stoğu eksiye düşürmemeli | K-18, K-22 | AC-47, AC-48, AC-59 … AC-61 |
| US-09 Üretici dökümü | Üreticiye yalnızca kendi hesabını göstermeli | K-19 | AC-49 |
| US-10 Belgeler | Makbuz, fiş ve listeleri PDF ve CSV olarak vermeli | K-21 | AC-53 … AC-58 |

Bu sürümde depo sorumlusu ayrı bir rol değildir; stok çıkışını yönetici yapar. Senaryoların ana ve alternatif akışları [Aşama 2 belgesindedir](docs/spesifikasyon-asama-2.md#kullanıcı-hikâyeleri-ve-kullanım-senaryoları).

### 4.2 Kabul kriteri örnekleri

Kriterler "Verilen – Olduğunda – O zaman" biçiminde ve somut sayılarla yazıldı. Tam liste [Aşama 2 belgesindedir](docs/spesifikasyon-asama-2.md#kabul-kriterleri).

| No | Verilen | Olduğunda | O zaman |
| --- | --- | --- | --- |
| AC-10 | Net 990,0 kg teslimat, A fiyatı 400,00 | Çıtlak %88,00, nem %9,0 girilir | Sınıf A, değerlenen 970,2 kg, hakediş 375.661,44 TL |
| AC-18 | Pazartesi tartıldı (400,00), çarşamba fiyat 380,00 oldu | Çarşamba sınıflandırılır | Birim fiyat 400,00 |
| AC-21 | Açık hakediş 375.661,44, avans yok | 187.830,73 TL avans istenir | Reddedilir; izin verilen 187.830,72 |
| AC-33 | Üreticinin hazırlanmış ödemesi var | İkinci ödeme hazırlanır | 409 ile reddedilir |

### 4.3 Kalite gereksinimleri (işlevsel olmayan)

"Hızlı", "güvenli" gibi sözler ölçülebilir senaryolara çevrildi.

| No | Nitelik | Ölçüt | Bu sürümdeki durumu |
| --- | --- | --- | --- |
| QS-1 | Performans | Günde 500 teslimatta isteklerin %95'i 2 saniyeden kısa | Yük testiyle ölçülmedi |
| QS-2 | Doğruluk | 10.000 rastgele teslimatta 0 kuruş fark | Bağımsız referans hesaplayıcıyla özellik testi var; gece hattı kural başına 1.000 örnek dener |
| QS-3 | Denetlenebilirlik | Her değişiklikte kim, ne zaman, eski ve yeni değer | İşlem günlüğü ve teslimat geçmişi var |
| QS-4 | Güvenlik | Yetkisiz işlemin %100'ü 403 ile reddedilir | Yetki testleriyle sınanıyor |
| QS-5 | Değiştirilebilirlik | Oran ve eşik kod değişmeden değişir | Sürümlü parametre ekranı var |
| QS-6 | Kurtarılabilirlik | Her gece yedek, ayda bir geri dönüş denemesi | Kurulmadı; gerçek kullanımdan önce gerekir |
| QS-7 | Çevrimdışı çalışma | 60 dakika kesintide tartım sürer | Bu sürümde yok (öncelik: Could) |

---

## 5. Belirsizlikler

Kayıtta altı tür kullanıldı: sözcüksel, yapısal, kapsam, gönderim, muğlaklık, eksiklik. "Sessiz varsayım" sütunu, bu soru sorulmasaydı bir yapay zekâ aracının büyük olasılıkla kendi kendine seçeceği yorumdur. Karar sütunu bizim önerimizdir.

| No | Belirsizlik | Tür | Sessiz varsayım | Kararımız |
| --- | --- | --- | --- | --- |
| B-01 | Firma mı, kooperatif mi? | Sözcüksel | Tek tip firma | Tek alım firması, ortaklık yok (K-01) |
| B-02 | Fıstık yaş mı, kuru mu, iç mi? | Eksiklik | Kuru kabuklu | Yalnızca kurutulmuş kabuklu (K-02) |
| B-03 | Kayıtsız üretici tartılır mı? | Eksiklik | Ad ve telefon yeter | Hayır; TCKN, IBAN ve vergi durumu zorunlu (K-03) |
| B-04 | Fıstığı başkası getirirse kime ödenir? | Kapsam | Getirene | Getiren not edilir, ödeme üreticinin IBAN'ına (K-03) |
| B-05 | Tartılan ağırlık net mi, dara nasıl düşülür? | Eksiklik | Tartılan nettir | Net = brüt − çuval × 0,5 kg (K-04) |
| B-06 | Ağırlık ve para hangi hassasiyette? | Muğlaklık | Yuvarlama yok | 0,1 kg; her kalem kuruşa yarım yukarı (K-04, K-15) |
| B-07 | Yanlış tartım nasıl düzeltilir? | Eksiklik | Kayıt doğrudan değişir | Yalnız yönetici, gerekçeyle; eski değer kalır (K-05) |
| B-08 | Sınıfı ne belirler, sınır değer nereye girer? | Eksiklik | A/B/C, ölçüt yok | Çıtlak oranı; tam sınır üst sınıfa girer (K-06) |
| B-09 | Bir teslimat birden çok sınıfa bölünür mü? | Kapsam | Tek sınıf | Tek numune, tek sınıf (K-07) |
| B-10 | Nemli fıstıkta düşüş var mı? | Eksiklik | Yok | %7 üstü ağırlıktan düşülür, %15 üstü reddedilir (K-08) |
| B-11 | Üretici sınıfa itiraz edebilir mi? | Eksiklik | Sınıf kesindir | Ödemeden önce bir kez; yeniden ölçülür (K-09) |
| B-12 | "Günlük fiyat" gün içinde değişir mi? | Sözcüksel | Gün boyu sabit | Değişebilir; her fiyatın başlangıç anı var (K-10) |
| B-13 | Hangi anın fiyatı geçerli? | Gönderim | Ödeme anı | Tartım anı (K-11) |
| B-14 | Fiyat sınıf başına mı? Fiyat yoksa? | Kapsam | Tek fiyat × katsayı | Sınıf başına; fiyat yoksa sınıflandırma yapılamaz (K-10, K-11) |
| B-15 | Aynı gün iki teslimat: tek fiş mi? | Eksiklik | İki kayıt | İki ayrı fiş, her biri kendi fiyatıyla (K-12) |
| B-16 | Avansın sınırı ne? | Eksiklik | Sınırsız | Açık hakedişin en fazla %50'si (K-13) |
| B-17 | Avans hakedişi aşarsa ne olur? | Eksiklik | Borç taşınır | Aşamaz; sonradan doğan borç sonraki ödemeden düşülür (K-13, K-17) |
| B-18 | Hangi kesintiler, hangi oranda? | Kapsam | Tek yüzde | Stopaj, borsa, Bağ-Kur; oranlar parametre (K-14) |
| B-19 | Kesinti avanstan önce mi, sonra mı? | Yapısal | Önce avans | Kesintiler brütten, avans en son (K-14) |
| B-20 | Ödeme ne zaman, nasıl? | Eksiklik | Teslimatta anında | Muhasebe hazırlar, yönetici onaylar, havale gider (K-16) |
| B-21 | Teslimat başına mı, toplu mu? | Kapsam | Teslimat başına | Üretici başına tek toplu ödeme (K-16) |
| B-22 | Ödemeden sonra hata bulunursa? | Eksiklik | Düzeltme yok | Teslimat değişmez, düzeltme kaydı bakiyeye yansır (K-17) |
| B-23 | Kaç depo var, stok nasıl izlenir? | Kapsam | Tek toplam | Tek depo, sınıf bazında (K-18) |
| B-24 | Depodan çıkan kaydedilir mi? | Eksiklik | Yalnız giriş | Satış ve fire kaydedilir (K-18, K-22) |
| B-25 | Stok hangi anda artar? | Eksiklik | Tartımda | Sınıflandırmada; öncesi "analiz bekleyen" (K-18) |
| B-26 | Kim hangi raporu ister? | Muğlaklık | Günlük toplam | Günlük alım, döküm, borsa listesi, stok (K-19, K-21) |
| B-27 | Üretici hesabını görebilir mi? | Eksiklik | Göremez | Yalnızca kendisininkini (K-19) |
| B-28 | Kim ne yapabilir? | Eksiklik | Herkes her şeyi | Altı rol, görevler ayrılığı (K-19) |
| B-29 | Sezon kapanınca ne olur? | Eksiklik | Sezon kavramı yok | Kapalı sezonda kayıt değişmez, bakiye devreder (K-20) |
| B-30 | Ödenen toplam hak edileni aşabilir mi? | Eksiklik | Kontrol yok | Yeni avans ya da havaleyle aşamaz (K-13, D-1) |
| **B-31** | Nemden reddedilen fıstığa itiraz edilebilir mi? | Eksiklik | — | **Açık.** Durum tablosu yazılırken bulundu. Cevap gelene kadar 409 döner |

Müşteriye sorulacak ilk üç soru, paraya en çok dokunanlardır: geçerli fiyat (B-13), sınıf ölçütü ve sınırı (B-08), kesinti sırası (B-19). Senaryolu soru metinleri [Aşama 1 belgesindedir](docs/spesifikasyon-asama-1.md#müşteriye-ilk-sorular).

---

## 6. Kararlar

### 6.1 Alan kararları

22 kararın tam metni [Aşama 2 belgesindedir](docs/spesifikasyon-asama-2.md#önerilen-kararlar). Gerekçesi en çok tartışılabilecek altısı şunlardır:

| Karar | Neden böyle? | Vazgeçilen seçenek | Kabul edilen bedel |
| --- | --- | --- | --- |
| Tartım anının fiyatı geçerlidir (K-11) | Üretici fiyatı kantarda öğrenir; eksperin ya da muhasebenin gecikmesi kazancını değiştirmemeli | Ödeme anının fiyatı | Arada fiyat düşerse fark firmanın riskidir |
| Sınır değer üst sınıfa girer (K-06) | Kural "≥" ile tek anlamlı olur, eşitlikte üretici lehine sonuç verir | Alt sınıf | Firma sınırda biraz fazla öder |
| Avans açık hakedişin %50'siyle sınırlıdır (K-13) | Ödenen toplam hak edileni aşamaz | Sınırsız avans ya da sabit tavan | Teslimat yapmamış üretici avans alamaz |
| Kesinti brütten, avans en son (K-14) | Avans bir kesinti değil, erken ödemedir; vergi matrahını değiştirmez | Önce avansı düşmek | — |
| Ödeme iki kişiyle yürür (K-16) | Tek kişi hem hazırlayıp hem onaylarsa hata ve suistimal fark edilmez | Tek adımda ödeme | Bir adım daha uzun sürer |
| Ödenmiş teslimat değişmez (K-17) | Para ve belge çıkmıştır; kayıt değişirse ödemeyle bağı kopar | Kaydı güncellemek | Bakiye düzeltmeleri de toplamalıdır |

### 6.2 Parametreler

Değerlerin hepsi örnektir ve kod değişmeden **Ayarlar** ekranından değişir. Yeni değer yalnızca sonraki tartımları etkiler.

| Parametre | Değer | Parametre | Değer |
| --- | --- | --- | --- |
| Çuval darası | 0,5 kg | Avans oranı | %50 |
| Kantar kapasitesi | 30.000,0 kg | Stopaj (yalnızca müstahsil) | %2 |
| A sınıfı eşiği | %85,00 çıtlak | Borsa tescil | %0,2 |
| B sınıfı eşiği | %75,00 çıtlak | Bağ-Kur (yalnızca müstahsil) | %1 |
| Nem kesinti eşiği | %7,0 | Nem red sınırı | %15,0 |

### 6.3 Mimari karar kayıtları

Her kayıtta bağlam, seçenekler, gerekçe ve olumsuz sonuçlar yazılıdır ([tam metin](docs/spesifikasyon-asama-2.md#karar-kayıtları)).

| No | Karar | Kısa gerekçe |
| --- | --- | --- |
| ADR-001 | İçi hexagonal düzenlenmiş modüler monolit | Tek kişilik projede mikroservis yalnızca ağ hatası ve işletim yükü getirir |
| ADR-002 | Geçerli fiyat tartım anının fiyatıdır | Üretici fiyatı kantarda öğrenir |
| ADR-003 | Fiyat ve oranlar başlangıç anlı sürümlerle tutulur | Eski teslimat yeniden hesaplanınca o günün değeriyle çıkmalı |
| ADR-004 | Para kuruş cinsinden tam sayıdır | Kayan nokta kuruş kaydırır |
| ADR-005 | Ödenmiş teslimat değişmez, düzeltme kaydı yazılır | Ödenen her kuruşun izi kalır |
| ADR-006 | Teslimat durumu tek alandır | "Hem reddedildi hem ödendi" kaydı yazılamaz |
| ADR-007 | Avans yalnızca açık hakedişe karşı verilir | D-1 değişmezini korur |
| ADR-008 | Kalıcı veri SQLite ya da PostgreSQL'de, her yazma tek işlem | Veri kalıcı olur, eşzamanlı yazmalar sıraya girer |
| ADR-009 | PDF'i sunucu üretir, içerik ile çizim ayrıdır | Yetki tek yerde kalır, belgenin içeriği test edilebilir |

---

## 7. Kurallar ve hesaplar

### 7.1 Hesap sırası

1. Net = brüt − çuval sayısı × 0,5 kg
2. Nem kesintisi = net × (nem − 7) / 100 (nem %7'nin üstündeyse)
3. Değerlenen = net − nem kesintisi
4. Brüt tutar = değerlenen × tartım anındaki sınıf fiyatı
5. Stopaj, borsa ve Bağ-Kur, brüt tutardan ayrı ayrı hesaplanıp kuruşa yuvarlanır
6. Hakediş = brüt tutar − kesintiler
7. Avans, ödeme sırasında hakedişten düşülür

### 7.2 Karar tabloları

**Teslimatın sonucu**

| Nem > %15? | Çıtlak oranı | Sonuç |
| --- | --- | --- |
| Evet | herhangi | Reddedildi |
| Hayır | ≥ %85,00 | A |
| Hayır | %75,00 – %84,99 | B |
| Hayır | < %75,00 | C |

**Kesintiler** (brüt tutar 388.080,00 TL örneğiyle)

| Vergi durumu | Stopaj %2 | Borsa %0,2 | Bağ-Kur %1 | Hakediş |
| --- | --- | --- | --- | --- |
| Müstahsil | 7.761,60 | 776,16 | 3.880,80 | **375.661,44** |
| Faturalı | 0,00 | 776,16 | 0,00 | **387.303,84** |

### 7.3 Değişmezler

Sistemde ne yapılırsa yapılsın doğru kalması gereken sekiz kural:

| No | Kural |
| --- | --- |
| D-1 | Yeni bir avans ya da havaleden sonra üreticiye ödenen toplam, hakediş toplamını aşmaz |
| D-2 | Stok eksiye düşmez; stok = giren − çıkan |
| D-3 | Analiz bekleyen miktar, tartılmış teslimatların net toplamıdır |
| D-4 | Değerlenen ≤ net < brüt (çuval varsa) |
| D-5 | 0 ≤ hakediş ≤ brüt tutar |
| D-6 | Bir üreticinin en fazla bir süren ödemesi vardır |
| D-7 | Ödenmiş teslimatın hiçbir alanı değişmez |
| D-8 | Durum yalnızca izinli geçişlerle değişir |

---

## 8. Durum makineleri

### 8.1 Teslimat

Yedi durum vardır; Ödendi, Reddedildi ve İptal son duraktır.

```mermaid
stateDiagram-v2
    [*] --> Tartildi: kantarcı tartar
    Tartildi --> Siniflandirildi: eksper ölçer, nem ≤ %15
    Tartildi --> Reddedildi: nem > %15
    Tartildi --> Iptal: yönetici, gerekçeyle
    Siniflandirildi --> Itirazda: itiraz (1 kez)
    Itirazda --> Siniflandirildi: yeniden ölçüm
    Itirazda --> Reddedildi: nem > %15
    Siniflandirildi --> OdemeBekliyor: muhasebe ödemeye alır
    OdemeBekliyor --> Odendi: banka başarılı
    OdemeBekliyor --> Siniflandirildi: banka hatası ya da ödeme iptali
    Odendi --> [*]
    Reddedildi --> [*]
    Iptal --> [*]
    Tartildi: Tartıldı
    Siniflandirildi: Sınıflandırıldı
    Itirazda: İtirazda
    OdemeBekliyor: Ödeme bekliyor
    Odendi: Ödendi
    Iptal: İptal
```

Diyagram yalnızca düşünülen geçişleri gösterir. Düşünülmeyenleri bulmak için 7 durum × 8 olay = 56 hücrelik tablo yazıldı. Boş (—) hücreler yasaktır: sistem **409** döner ve hiçbir şey değişmez.

| Durum \ Olay | Sınıflandır | İtiraz | Düzelt | İptal | Ödemeye al | Ödeme iptal | Banka ✓ | Banka ✗ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Tartıldı** | Sınıflandırıldı / Reddedildi | — | Tartıldı | İptal | — | — | — | — |
| **Sınıflandırıldı** | — | İtirazda | Sınıflandırıldı | — | Ödeme bekliyor | — | — | — |
| **İtirazda** | Sınıflandırıldı / Reddedildi | — | — | — | — | — | — | — |
| **Ödeme bekliyor** | — | — | — | — | — | Sınıflandırıldı | Ödendi | Sınıflandırıldı |
| **Ödendi** | — | — | Ödendi + düzeltme kaydı | — | — | — | — | — |
| **Reddedildi** | — | ? (B-31) | — | — | — | — | — | — |
| **İptal** | — | — | — | — | — | — | — | — |

B-31 belirsizliği bu tabloyu doldururken ortaya çıktı. Tablonun her hücresi test edildi (58 test).

### 8.2 Ödeme ve avans

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Hazirlandi: muhasebe hazırlar
    Hazirlandi --> Onaylandi: yönetici onaylar
    Hazirlandi --> OIptal: yönetici iptal eder
    Hazirlandi --> Tamamlandi: ödenecek ≤ 0, havale yok
    Onaylandi --> Tamamlandi: banka başarılı
    Onaylandi --> Basarisiz: banka hatası
    Tamamlandi --> [*]
    Basarisiz --> [*]
    OIptal --> [*]
    Hazirlandi: Hazırlandı
    Onaylandi: Onaylandı
    Tamamlandi: Tamamlandı
    Basarisiz: Başarısız
    OIptal: İptal
```

- Onaylanmış ödeme iptal edilemez, çünkü talimat bankaya gitmiştir.
- Başarısız ya da iptal edilen ödemede teslimatlar Sınıflandırıldı durumuna döner ve yeniden ödenebilir.
- Avans iki durumludur: Verildi → Mahsup edildi. Geçiş, ödeme tamamlanınca olur.

---

## 9. Mimari ve tasarım

### 9.1 Genel yapı

İş kuralları ortadadır ve dış dünyayı tanımaz. Veriye ve saate yalnızca arayüzler (port) üzerinden ulaşır.

```mermaid
flowchart LR
    WEB[Web arayüzü] --> API[REST API<br/>FastAPI]
    TEST[Kara kutu testler] --> API
    API --> C
    subgraph C[Çekirdek: fistik/alan]
        direction TB
        M1[Üretici · Tartım · Kalite · Fiyat · Kesinti]
        M2[Avans · Ödeme · Stok · Rapor · Yetki]
    end
    C -. Depo portu .-> P1[Bellek]
    C -. Depo portu .-> P2[SQLite]
    C -. Depo portu .-> P3[PostgreSQL / Neon]
    C -. Saat portu .-> S[Sistem saati / test saati]
    API --> K[Kimlik]
    API --> Y[PDF ve CSV yazıcı]
```

Bu yapının üç somut yararı görüldü:

- Bellekten SQLite'a, sonra PostgreSQL'e geçerken iş kuralları değişmedi.
- Test saati sabitlenebildiği için "tam 10:00:00'da fiyat değişirse" gibi sınırlar denenebildi.
- "Çekirdek bağdaştırıcıları import etmez" kuralı otomatik testle korunuyor.

### 9.2 Modüller

Modüller işin adımlarına göre değil, **değişebilecek kararlara göre** ayrıldı (Parnas).

| Modül | Gizlediği karar |
| --- | --- |
| Üretici | TCKN ve IBAN doğrulama kuralları |
| Tartım | Daranın hesabı, düzeltme geçmişinin tutuluşu |
| Kalite | Sınıf eşikleri ve nem formülü |
| Fiyat | Fiyatın sürümlenmesi, hangi anın geçerli olduğu |
| Kesinti | Hangi kesinti, hangi oran, hangi taban |
| Avans | Limit formülü ve mahsup |
| Ödeme | Ödemenin toplanması ve durum geçişleri |
| Stok | Stoğun hangi anda ve hangi sınıfta güncellendiği |
| Rapor | Rapor biçimleri |
| Yetki | Hangi rolün hangi işlemi yapabildiği |

**Değişiklik gelirse:** "Avans hakedişin %40'ını geçmesin" yalnızca bir parametredir. "Aynı gün en fazla iki teslimat" yalnızca Tartım modülünü, "yeni bir kesinti türü" yalnızca Kesinti modülünü değiştirir.

### 9.3 Teknolojiler

| Katman | Seçim | Neden |
| --- | --- | --- |
| Sunucu | Python 3.12, FastAPI | Gelen veriyi denetler, API belgesini kendisi üretir |
| Arayüz | Çerçevesiz HTML, CSS, JavaScript | Tek dosya; kurulum gerektirmez |
| Veritabanı | PostgreSQL (canlıda Neon), SQLite (yerelde) | Aynı kod, farklı bağdaştırıcı |
| Belgeler | fpdf2 | Sunucuda PDF; Türkçe yazı tipi gömülü |
| Test | pytest, Hypothesis, Lean 4 | Örnek, rastgele ve matematiksel doğrulama birlikte |
| Yayın | GitHub Actions, Render | Her değişiklik önce kontrol edilir |

### 9.4 Arayüz sözleşmesi

API 41 uç noktalıdır. Para ve ağırlık, ondalık kayması olmasın diye JSON'da metin olarak taşınır. Hatalar kodludur:

| Kod | Anlamı | Örnek |
| --- | --- | --- |
| 400 | Eksik ya da yanlış biçimli istek | `GECERSIZ_ISTEK` |
| 401 / 403 | Kimlik yok / yetki yok | `YETKI_YOK` |
| 404 | Kayıt yok | `URETICI_YOK` |
| 409 | Bu durumda yapılamaz | `GECERSIZ_DURUM`, `ODEME_ZATEN_VAR` |
| 422 | Değer kurala uymuyor | `AVANS_LIMIT_ASIMI`, `YETERSIZ_STOK` |

Canlı API belgesi: https://fistik-alim.onrender.com/docs

---

## 10. Veritabanı ve eşzamanlılık

Sistemde 11 tablo vardır. Aşağıda ana ilişkiler görülür; ayrıca `parametre`, `islem_gunlugu`, `sayac` ve `sezon` tabloları bulunur.

```mermaid
erDiagram
    uretici ||--o{ teslimat : getirir
    uretici ||--o{ avans : "alır"
    uretici ||--o{ odeme : "adına hazırlanır"
    uretici ||--o{ duzeltme : "bakiyesine yansır"
    odeme ||--|{ teslimat : kapsar
    fiyat {
        string sinif
        int kurus_kg
        string baslangic
    }
    stok_cikisi {
        string sinif
        int kg
        string alici
        int tutar
    }
```

- **Para tam sayıdır:** para kuruş, ağırlık 0,1 kg, oran baz puan olarak saklanır.
- **Stok tabloda tutulmaz:** teslimatlardan ve çıkışlardan her seferinde hesaplanır, bu yüzden kayıtlarla çelişemez.
- **Yabancı anahtar:** kayıtsız üreticiye teslimat yazılamaz.

**Aynı anda iki istek gelirse?** Her yazma tek bir veritabanı işlemidir (transaction) ve kilitle başlar: PostgreSQL'de `pg_advisory_xact_lock`, SQLite'ta `BEGIN IMMEDIATE`. İkinci istek birincinin bitmesini bekler, sonra güncel durumu görür. Testte altı ayrı sunucu aynı üreticiye aynı anda ödeme hazırladı: biri kabul edildi, beşi 409 aldı.

---

## 11. Güvenlik

- Parolalar düz yazılmaz; tuzlanmış PBKDF2-SHA256 özeti saklanır.
- Art arda 5 hatalı denemede hesap 5 dakika kilitlenir.
- Oturum imzalıdır, 12 saat geçerlidir; değiştirilirse reddedilir. Silinen hesabın açık oturumu hemen kapanır.
- Yetki her istekte sunucuda denetlenir; menünün gizlenmesi tek başına güvenlik sayılmaz.
- Listelerde TCKN maskelidir. Tam numara yalnızca makbuz ve ödeme belgesinde yazar.
- CSV çıktısında formül gibi başlayan metinler etkisizleştirilir.
- Veritabanı adresi depoda değil, yalnızca sunucu panelinde durur.
- Bağımlılıklar her değişiklikte taranır. Tek istisna Pillow'daki CVE-2026-137940'tır: kütüphane PDF aracıyla gelir, sistem resim işlemediği için açık tetiklenmez. Düzeltilmiş sürüm çıkınca istisna kaldırılacaktır.

> **Not:** Canlı site bir gösterimdir. Test modu ve deneme hesapları açıktır, veriler uydurmadır. Gerçek kullanımda test modu kapatılmalıdır.

---

## 12. Doğrulama: testler ve kanıtlar

### 12.1 Yaklaşım

Testler sisteme yalnızca REST API'den dokunur ve kodun içine bakmaz (model denetimi, mimari kural ve veritabanı testleri dışında). Beklenen değerler koddan değil **spesifikasyondan** gelir. Bir test başarısız olunca önce "yanlış olan spesifikasyon mu, test mi, ürün mü?" sorusu sorulur.

### 12.2 Test paketi

| Teknik | Neyi sınar? | Test |
| --- | --- | --- |
| Kabul testleri | AC-01 … AC-52 | 42 |
| Sınır değer analizi | Tam %85,00 · tam %15,0 · tam limit | 16 |
| Karar tabloları | Her satır bir test | 9 |
| Durum geçişleri | Teslimat 58 + ödeme 21; yasak hücreler dahil | 79 |
| Denklik sınıfları, yuvarlama, yetki | Bozuk girdiler, kuruş yuvarlaması, roller | 43 |
| Özellik tabanlı testler | Rastgele işlem dizilerinde değişmezler | 7 |
| Mimari, eşzamanlılık, gerileme | Bulunan hatalar geri gelmesin | 23 |
| Model denetimi | Küçük dünyada bütün sıralar | 2 |
| Güvenlik ve kullanıcı yönetimi | Parola, kilit, oturum, son yönetici | 31 |
| Lean bağlantısı | Kanıttaki tablo ile sistem aynı mı? | 7 |
| Örnek veri ve site kapısı | Gösterim sunucusunun açılışı | 10 |
| Veritabanı | Kalıcılık, yabancı anahtar, eşzamanlı ödeme | 8 |
| PDF, CSV ve depo satışı | Belgedeki rakam ve yetki | 47 |
| **Toplam** | | **324** |

### 12.3 Testlerin kendisi iyi mi?

Yeşil test tek başına kanıt değildir; test hiçbir şeyi yakalamıyor da olabilir. Bu yüzden koda bilerek **21 hata** kondu. Testler 21'ini de yakaladı. Örnekler:

| Bilerek konan hata | Yakalayan |
| --- | --- |
| Sınıf sınırı "≥ 85" yerine "> 85" | Sınır testi, %85,00 |
| Fiyat tartım anı yerine en son fiyattan alınıyor | AC-18 |
| Kuruş aşağı yuvarlanıyor | Yuvarlama testi |
| Aynı üreticiye ikinci ödeme hazırlanabiliyor | AC-33 ve özellik testi |
| Silinen hesabın oturumu açık kalıyor | Kullanıcı yönetimi testi |

### 12.4 Testin ötesi: model denetimi ve Lean

| Yöntem | Ne yapar? | Sonuç |
| --- | --- | --- |
| Örnek testi | Seçilen birkaç durumu dener | 324 test geçiyor |
| Model denetimi | Bir üretici ve iki teslimatlık dünyada **bütün** işlem sıralarını dener | 12 adıma kadar 31.424 durum, ihlal yok |
| Lean 4 kanıtı | Bir formülü **bütün** girdiler için matematiksel olarak kanıtlar | 11 ana teorem; örneğin "ödenmiş teslimat geri dönmez", "avans hakedişi aşmaz" |

Lean, Python kodunun kendisini değil spesifikasyondaki formülleri kanıtlar. Kodun bu formüllere uyduğunu testler gösterir.

### 12.5 Sürekli doğrulama

Her değişiklikte GitHub Actions biçim denetimini, bütün testleri (gerçek bir PostgreSQL ile birlikte), Lean kanıtlarını ve bağımlılık taramasını çalıştırır. Gece hattı uzun özellik testlerini, model denetimini ve 21 mutantı çalıştırır.

### 12.6 İzlenebilirlik

Bir karar değişirse hangi testin ve modülün etkileneceği baştan bellidir. Zincirin bir örneği:

> **B-13** (hangi anın fiyatı?) → **K-11** (tartım anı) → **ADR-002** → **AC-16, AC-17, AC-18** → `fistik/alan/fiyat.py` → mutant **M-07**, **M-08**

Bütün kararların tablosu [Aşama 2 belgesindedir](docs/spesifikasyon-asama-2.md#izlenebilirlik).

---

## 13. Hatalardan öğrenilenler

Geliştirme sırasında sekiz hata analiz edildi. **Yedisi koddan değil, spesifikasyondan ya da testten geldi.**

| Sınıf | Sayı | Kayıtlar |
| --- | --- | --- |
| Spesifikasyon hatası | 5 | HKA-01, 02, 07, 08, 09 |
| Test paketinin eksikliği | 2 | HKA-03, 04 |
| Ürün hatası | 1 | HKA-06 |

(HKA-05 bir hata değil, hiçbir testin ayırt edemeyeceği eşdeğer bir mutanttı.)

**En öğretici üçü:**

- **HKA-01, borçlu üreticiye avans.** Bütün testler yeşilken bulundu. "Avans açık hakedişin yarısıdır" ve "ödenmiş teslimattaki hata borç yazılır" kuralları tek tek doğruydu, birlikte düşünülmemişti. Ders: yeni bir kayıt türü eklenince bütün değişmezler yeniden sınanmalı.
- **HKA-07, süren ödeme varken avans.** Dokuz adımlık bir sıra gerektiği için rastgele testler bulamadı, model denetleyicisi buldu.
- **HKA-09, sınırsız oranlar.** Lean kanıtı "avans oranı ≤ %100" varsayımı olmadan tamamlanmadı; sistemin bu sınırı denetlemediği böyle anlaşıldı. Ders: kanıtın varsayımı, sistemin kuralı olmalıdır.

Ayrıntılar: [Hata kaynağı analizi](docs/hata-kaynagi-analizi.md)

---

## 14. Uçtan uca örnek

Ali Yılmaz sabah 1.000 kg getirmiş (hakediş 375.661,44 TL) ve 100.000 TL avans almıştır. Saat 13.00'te ikinci kez gelir.

| Ana sayfa | 1 · Kantarcı tartar: 500 kg, 10 çuval → net 495,0 kg |
| --- | --- |
| ![Ana sayfa](docs/gorseller/01-anasayfa.jpg) | ![Kantar ekranı](docs/gorseller/02-kantar.jpg) |

| 2 · Eksper ölçer: çıtlak %85,00, nem %7,0 → A sınıfı, hakediş 191.664,00 TL | 3 · Yönetici 250.000 TL avans dener → limit 183.662,72 TL, reddedilir |
| --- | --- |
| ![Eksper ekranı](docs/gorseller/03-eksper.jpg) | ![Avans reddi](docs/gorseller/04-avans-reddi.jpg) |

| 4 · Muhasebe ödemeyi hazırlar: 567.325,44 − 100.000,00 = 467.325,44 TL | 5 · Yönetici onaylar, banka öder, makbuz çıkar |
| --- | --- |
| ![Ödeme hazırlama](docs/gorseller/05-odeme-hazir.jpg) | ![Müstahsil makbuzu](docs/gorseller/07-makbuz.jpg) |

| 6 · Fıstık A stoğundadır; depodan toptancıya satılabilir | Her işlem, yapan kişinin adıyla günlüktedir |
| --- | --- |
| ![Depo ve satış](docs/gorseller/06-depo-satis.jpg) | ![İşlem günlüğü](docs/gorseller/08-islem-gunlugu.jpg) |

Örnekteki kişiler, kimlik ve hesap numaraları uydurmadır.

---

## 15. Sınırlar ve açık konular

**Müşteriye sorulacaklar**

- 22 kararın onayı; öncelikle fiyat anı, sınıf ölçütü ve kesinti sırası.
- Stopaj, borsa ve Bağ-Kur'un kesin oranları.
- B-31: Reddedilen fıstığa itiraz edilebilir mi?
- Deponun kapasitesi var mı, dolunca ne olmalı? (Bu sürümde üst sınır yoktur.)

**Teknik sınırlar**

- Banka, borsa ve vergi dairesine gerçek bağlantı yoktur. PDF makbuz resmî belge yerine geçmez.
- Yük testi yapılmadı, otomatik yedekleme kurulmadı, çevrimdışı çalışma yoktur.
- Sonradan eklenen personel hesapları veritabanına yazılmaz; sunucu yeniden açılınca silinir.
- Her yazma ilgili tabloları baştan karşılaştırır. Bir sezonluk birkaç bin teslimat için uygundur, çok büyük veride satır bazlı yazmaya geçilmelidir.

**Yapay zekâ kullanımı:** Kodun, testlerin ve belgelerin yazımında yapay zekâ desteği kullanıldı. Bu yüzden doğrulama yapay zekânın sözüne değil, spesifikasyondan türetilen beklenen değerlere, bilerek bozulmuş sürümlere, model denetimine ve Lean kanıtlarına dayandırıldı.

---

## 16. Çalıştırma ve dosya haritası

```bash
pip install -e ".[test]"
FISTIK_TEST_MODU=1 FISTIK_ORNEK_VERI=1 uvicorn fistik.api.uygulama:app --port 8000   # http://localhost:8000
pytest                                  # 324 test
python mutantlar/calistir.py            # 21 bilerek bozulmuş sürüm
python scripts/model_denetle.py 12      # model denetimi
cd lean && lake build                   # Lean kanıtları
```

**Deneme hesapları:** `hasan / kantar2026` (kantarcı) · `zeynep / kalite2026` (eksper) · `murat / muhasebe2026` (muhasebe) · `fatma / yonetim2026` (yönetici) · `elif / admin2026` (sistem yöneticisi). Üretici girişi: TCKN `12345678901`, telefon son 4 hane `2030`.

| Yol | İçerik |
| --- | --- |
| [`docs/spesifikasyon-asama-1.md`](docs/spesifikasyon-asama-1.md) | Alan bilgisi, paydaşlar, belirsizlik kaydının tamamı |
| [`docs/spesifikasyon-asama-2.md`](docs/spesifikasyon-asama-2.md) | Kararlar, senaryolar, kabul kriterleri, tablolar, API, ADR'ler |
| [`docs/hata-kaynagi-analizi.md`](docs/hata-kaynagi-analizi.md) | HKA-01 … HKA-09 |
| [`fistik/alan/`](fistik/alan) | İş kuralları; her modül bir dosya |
| [`fistik/api/`](fistik/api) | REST API ve belgelerin içeriği |
| [`fistik/baglastiricilar/`](fistik/baglastiricilar) | Veritabanı, saat, kimlik, PDF ve CSV |
| [`web/`](web) | Web arayüzü |
| [`tests/`](tests) · [`mutantlar/`](mutantlar) · [`lean/`](lean) | Testler, bozuk sürümler, kanıtlar |
