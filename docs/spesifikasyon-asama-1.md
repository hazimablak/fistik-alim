# Fıstık Alım Sistemi — Spesifikasyon (Aşama 1)

15 Aralık 2026 · Hazım Ablak

## Bu belge nedir

Bu belge, BMH-405 dönem projesinin ara teslim paketinin ilk parçasıdır: belirsizlik kaydı, paydaş haritası ve kapsam diyagramı (Hafta 4–5). Kabul kriterleri, durum makineleri ve testler bu belgedeki kararların üzerine kurulacak.

Okuma kuralı: Kayıttaki "Karar" sütunu yalnızca müşteriden (hocadan) gelen cevapla doldurulur. Cevap gelene kadar karar **AÇIK** kalır ve hiçbir zaman gizli bir varsayıma dönüşmez (Hafta 4, slayt 24). "LLM'in sessiz varsayımı" sütunu, Hafta 3 ödevinin istediği şeydir: Bu soruyu sormazsak bir agent'ın kendi kafasına göre ne seçeceği.

## Problem tanımı

Elimizdeki tek kaynak Hafta 3 sunumunun 24. slaytı. Her cümleye bir numara verdik; belirsizlik kaydı bu numaralara atıf yapar.

| No | Cümle (slayttaki hâliyle) |
| --- | --- |
| P1 | Bir alım firması ya da kooperatif, üreticilerden fıstık teslim alıyor ve ödeme yapıyor. |
| P2 | Üretici kaydı |
| P3 | Kantar tartımı |
| P4 | Kalite sınıflandırması |
| P5 | Günlük fiyat |
| P6 | Avans ve kesintiler |
| P7 | Ödeme |
| P8 | Depo stoku |
| P9 | Raporlama |
| P10 | Örnek belirsizlik: Aynı üretici aynı gün iki kez teslimat yaparsa ne olur? Tartımdan sonra fiyat değişirse hangi fiyat geçerli? |

Hoca sunumda belgenin "bilerek eksik ve yer yer belirsiz" yazıldığını söylüyor. Bu yüzden her başlık en az bir müşteri sorusu doğurur.

## Alan bilgisi: gerçek alım süreci

Gerçek bir alımda fıstık tartılır, kalitesi ölçülür, yasal kesintiler düşülür ve belgelenir. Problem tanımı bunların hiçbirini söylemiyor; gizli testlerin ölçtüğü "söylenmeyen temel gereksinimler" (Kano) büyük olasılıkla bunlardır.

| Konu | Gerçekte ne oluyor | Sisteme etkisi | Kaynak |
| --- | --- | --- | --- |
| Kalite ölçütü | Siirt fıstığının coğrafi işaret belgesi çıtlama oranını %75–95, 100 tane ağırlığını 125–155 g olarak tanımlıyor. Piyasada "ana çatlak" ayrı bir sınıf olarak satılıyor. | Kalite sınıfı büyük olasılıkla çıtlak oranı ve tane iriğine göre belirlenir; fiyatı sınıf belirler. | [TÜRKPATENT](https://ci.turkpatent.gov.tr/Files/GeographicalSigns/9cf109e9-ac65-4d9e-8a08-d1d40d31ff31.pdf), [NTV](https://www.ntv.com.tr/ekonomi/galeri-siirt-fistiginda-rekolte-artti-fiyat-dustu,Lg2y9ApjW0Kq919ECYeC-w) |
| Müstahsil makbuzu | Defter tutmayan çiftçiden alımda fatura yerine müstahsil makbuzu düzenlenir (VUK 235); zirai ürün alımında KDV yoktur. | Ödeme bir belgeyle çıkmalı; üreticinin vergi durumu kayıtta tutulmalı. | [GIB rehberi](https://gib.gov.tr/fileadmin/beyannamerehberi/2025/2025_zirai_kazanc.pdf), [FaturaPort](https://faturaport.com/blog/e-donusum/e-mustahsil-makbuzu-nedir-2026-duzenleme-kurallari) |
| Avanslı alım | Avans üzerine yapılan alımlarda makbuz malın teslimi sırasında verilir. | Avans ödemesi ile teslimat ayrı olaylardır; avans sonraki ödemeden mahsup edilir. | [Alomaliye](https://www.alomaliye.com/2008/03/07/mustahsillerden-yapilan-zirai-urun-alimlarinin-vergisel-boyutu-ve-belge-duzeni-h-hakan-kivanc-smmm-ogretim-gorevlisi/) |
| Stopaj | Bir kaynakta borsada tescilli alımlar için %2, borsa dışı için %4 deniyor; 2026 tarihli bir kaynak oranın ürüne göre %1–%4 arasında değiştiğini söylüyor. | Oran sabit kodlanmamalı, yapılandırılabilir olmalı. Kesin oran müşteriye sorulacak. | [Muhasebenews](https://www.muhasebenews.com/?p=39371), [FaturaPort](https://faturaport.com/blog/e-donusum/e-mustahsil-makbuzu-nedir-2026-duzenleme-kurallari) |
| Borsa kesintisi | Borsa kesintisi stopaj düşüldükten sonraki tutardan değil, brüt tutardan hesaplanır. | Kesintilerin hangi tabandan hesaplandığı bir sıra/taban sorusudur; testle sabitlenmeli. | [Muhasebenews](https://www.muhasebenews.com/mustahsil-makbuzunda-brut-tutardan-1-stopaj-kesintisi-yapildiktan-sonrami-1-borsa-tutari-kesintisi-yapilir-yoksa-borsa-kesintisi-tutari-da-brut-tutar-uzerinden-mi-hesaplanir/) |
| Borsa tescili | Borsa dışında yapılan işlemler ertesi iş günü akşamına kadar tescil ettirilir; süresinde yapılmazsa ücret %50 fazlasıyla alınır. | Raporlamada "tescil bekleyen alımlar" listesi temel bir beklenti olabilir. | [TOBB](https://www.tobb.org.tr/HukukMusavirligi/Documents/Mevzuat/Borsalar/alimsatimtescil.pdf), [Ticaret Bakanlığı](https://ticaret.gov.tr/ic-ticaret/odalar-ve-borsalar/borsalar/borsa-islemlerinin-tescili) |
| Depolama | Lisanslı depolarda farklı yıl, grup ve sınıf ürünün karışması önlenir; tartım ve analiz bitene kadar ürün ayrı bölümde tutulur. | Stok sınıf ve sezon bazlı tutulmalı; "analiz bekliyor" ayrı bir durumdur. | [Ticaret Bakanlığı rehberi](https://ticaret.gov.tr/data/6148975f13b87689cc1df761/Antep%20F%C4%B1st%C4%B1%C4%9F%C4%B1%20Lisansl%C4%B1%20Depolar%C4%B1%20%C4%B0nceleme%20Rehberi.pdf), [Milliyet](https://www.milliyet.com.tr/haber/7503745/) |

Oranlar arama sonuçlarından alındı ve kaynaklar arasında fark var. Bunlar spesifikasyona müşteri onayı olmadan girmez; yalnızca daha iyi soru sormak için burada.

## Paydaş haritası

On dört paydaş üç katmanda toplanıyor (Alexander'ın katmanlı görünümü, Hafta 4). En kolay unutulanlar dış katmandakiler: borsa ve vergi dairesinin kuralları sistemin seçmediği, uymak zorunda olduğu kurallardır (Brooks'un "uyum" zorluğu).

| Katman | Paydaş | Bu sistemden beklentisi | Çatışma riski |
| --- | --- | --- | --- |
| İşletenler | Kantar görevlisi | Hızlı tartım, hatalı tartımı düzeltebilmek | Denetçi düzeltmenin izini ister |
| İşletenler | Sınıflandırıcı (eksper) | Ölçümü girip sınıfı sistemin belirlemesi | Üretici itiraz eder |
| İşletenler | Muhasebe / veznedar | Kesintilerin doğru, belgenin eksiksiz çıkması | Üretici hızlı ödeme ister |
| İşletenler | Depo sorumlusu | Sınıf ve sezon bazlı doğru stok | — |
| İşletenler | Yönetici / kooperatif müdürü | Günlük fiyatı girmek, avans onaylamak, rapor | Fiyat değişikliği üreticiyi kızdırır |
| Doğrudan etkilenenler | Üretici (çiftçi) | Adil tartım ve sınıf, hızlı ve doğru ödeme, hesap dökümü | Firma ile fiyat ve sınıf çatışması |
| Doğrudan etkilenenler | Vekil teslim eden (aile üyesi, şoför) | Üretici adına teslim edebilmek | Ödemenin kime gideceği |
| Doğrudan etkilenenler | Kooperatif ortağı | Ortaklık hakkına göre fiyat veya pay | Ortak olmayan üretici |
| Doğrudan etkilenenler | Fıstık alıcısı / işleme tesisi | Stoktan sınıfa göre ürün çıkışı | — |
| Geniş çevre | Ticaret borsası | Alımların süresinde tescili | Geç tescil cezası |
| Geniş çevre | Vergi dairesi (GİB) | Müstahsil makbuzu, stopaj | Oran değişiklikleri |
| Geniş çevre | SGK (Bağ-Kur) | Prim kesintisinin yapılması | — |
| Geniş çevre | Banka | Havale ile ödeme | Sistem dışı, kesinti olabilir |
| Geniş çevre | Tarım İl Müdürlüğü | Coğrafi işaret ve üretici kayıtları (ÇKS) | — |

## Kapsam diyagramı

**Banka, borsa ve vergi dairesiyle konuşuruz; onları biz yazmayız** (9 dış varlık, 17 bilgi akışı; kesik çizgili kutular dış sistemdir).

```mermaid
flowchart LR
    U[Üretici] -- teslimat, kimlik, IBAN --> S((Fıstık Alım ve Ödeme Sistemi))
    S -- kantar fişi, döküm --> U
    K[/Kantar cihazı/] -- ağırlık okuması --> S
    E[Sınıflandırıcı] -- çıtlak, nem, kusur --> S
    S -- bekleyen teslimatlar --> E
    Y[Yönetici] -- fiyat, avans, oranlar --> S
    S -- günlük rapor --> Y
    S -- ödenecekler listesi --> M[Muhasebe]
    M -- ödeme onayı --> S
    S -- havale talimatı --> B[/Banka/]
    B -- havale sonucu --> S
    S -- tescil bilgisi --> T[/Ticaret borsası/]
    T -- tescil numarası --> S
    S -- e-müstahsil, stopaj --> V[/Vergi dairesi/]
    V -- makbuz onayı --> S
    S -- stok: sınıf, sezon --> D[Depo sorumlusu]
    D -- stok çıkışı --> S
```

Ortadaki kutu bizim yazacağımız sistem; kesikli kenarlı kutular yalnızca konuştuğumuz dış sistemlerdir (Hafta 5: sistem sınırı). Kantar cihazı dışarıda: sistem ağırlığı cihazdan mı okuyor, elle mi giriliyor, bu da bir müşteri sorusu.

## Belirsizlik kaydı

Kayıtta 30 belirsizlik var; hepsi şu an AÇIK. Türler Hafta 4'teki altı türdür: sözcüksel, yapısal, kapsam, gönderim, muğlaklık, eksiklik. Her müşteri cevabından sonra Karar ve Kaynak sütunları güncellenir.

| No | Cümle | Tür | Olası yorumlar | LLM'in sessiz varsayımı | Soru | Karar | Kaynak |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B-01 | P1 "alım firması ya da kooperatif" | Sözcüksel | (a) ticari firma (b) kooperatif: ortak/ortak olmayan ayrımı var | Tek tip firma, üyelik kavramı yok | Sistemi kullanan bir kooperatif mi, firma mı? Kooperatifse ortak olmayan üreticiden alım yapılıyor mu, fiyatı farklı mı? | AÇIK | — |
| B-02 | P1 "fıstık teslim alıyor" | Eksiklik | (a) yaş kırmızı kabuklu (b) kurutulmuş kabuklu (c) iç fıstık | Tek ürün tipi: kuru kabuklu | Üretici fıstığı hangi hâlde getiriyor? Yaş ve kuru aynı gün gelirse ikisi de alınıyor mu? | AÇIK | — |
| B-03 | P2 "Üretici kaydı" | Eksiklik | (a) ad-telefon yeterli (b) TC, IBAN, vergi durumu, ÇKS kaydı zorunlu | Ad, soyad, telefon | Kayıtlı olmayan bir üretici kantara gelirse tartım yapılır mı, yoksa önce kayıt mı zorunlu? | AÇIK | — |
| B-04 | P2 "üretici" | Kapsam | (a) teslim eden = ödeme alan (b) vekil getirebilir, ödeme hak sahibine | Getiren kişiye ödenir | Babasının fıstığını oğlu getirirse kayıt kimin adına açılır, ödeme kime yapılır? | AÇIK | — |
| B-05 | P3 "Kantar tartımı" | Eksiklik | (a) tartılan = net (b) araç dolu-boş farkı (c) çuval darası düşülür | Tartılan değer net ağırlıktır | Kantarda araçla mı tartılıyor? Çuval darası nasıl düşülüyor; çuval başına sabit mi? | AÇIK | — |
| B-06 | P3 tartım değeri | Muğlaklık | (a) tam kg (b) 0,1 kg (c) gram | Ondalıklı kg serbest; tutar yuvarlanmaz | Kantar fişinde ağırlık hangi hassasiyette yazılıyor? Tutar kuruşa nasıl yuvarlanıyor? | AÇIK | — |
| B-07 | P3 tartım kaydı | Eksiklik | (a) kayıt düzeltilebilir (b) düzeltme yeni kayıtla, eskisi görünür | Tartım kaydı doğrudan değiştirilebilir | Yanlış girilen bir tartım fark edilirse kim düzeltir? Eski değer kayıtta görünür kalmalı mı? | AÇIK | — |
| B-08 | P4 "Kalite sınıflandırması" | Eksiklik | (a) çıtlak oranına göre (b) tane iriğine göre (c) göz kararı | A/B/C üç sınıf, ölçüt yok | Kaç sınıf var ve hangi ölçüme göre? Tam sınırdaki bir parti (örneğin tam %80 çıtlak) hangi sınıfa girer? | AÇIK | — |
| B-09 | P4 sınıf | Kapsam | (a) teslimat başına tek sınıf (b) bir teslimat birden çok sınıfa bölünür | Teslimat başına tek sınıf | Bir teslimatın bir kısmı 1. sınıf, bir kısmı 2. sınıfsa nasıl ödenir? | AÇIK | — |
| B-10 | P4 kalite | Eksiklik | (a) nem kesintisi yok (b) eşik üstü nemde ağırlıktan düşülür | Nem ve fire kesintisi yok | Nemli fıstıkta ağırlıktan düşüş yapılıyor mu? Hangi nem oranından sonra, ne kadar? | AÇIK | — |
| B-11 | P4 sınıflandırma sonucu | Eksiklik | (a) sınıf kesin (b) üretici itiraz edebilir, ödeme bekler | Sınıf kesindir | Üretici sınıflandırmaya itiraz ederse ne olur? Bu sürede ödeme bekletilir mi? | AÇIK | — |
| B-12 | P5 "Günlük fiyat" | Sözcüksel | (a) gün içinde sabit (b) gün içinde değişebilir (c) yalnız iş günleri | Fiyat 00:00'da değişir, gün içinde sabittir | Sabah 08:00'de tartılan ile 16:00'da tartılan fıstık aynı fiyatı mı alır? Pazar günü fiyat var mı? | AÇIK | — |
| B-13 | P10 "tartımdan sonra fiyat değişirse" | Gönderim | Geçerli fiyat (a) tartım anının (b) sınıflandırma anının (c) ödeme anının | Ödeme anındaki fiyat | Pazartesi tartılıp çarşamba ödenen fıstığa hangi günün fiyatı uygulanır? Fiyat arada düşerse ya da yükselirse? | AÇIK | — |
| B-14 | P5 fiyat | Kapsam | (a) tek fiyat (b) sınıf başına ayrı fiyat (c) taban fiyat × sınıf katsayısı | Tek fiyat × sınıf katsayısı | Fiyatı kim giriyor ve sınıf başına ayrı mı? Bugünün fiyatı girilmeden tartım yapılırsa ne olur? | AÇIK | — |
| B-15 | P10 "aynı üretici aynı gün iki kez" | Eksiklik | (a) tek fişte birleştirilir (b) iki ayrı teslimat (c) ikincisi reddedilir | İki ayrı kayıt, iki ayrı fiş | Aynı üretici aynı gün iki kez gelirse tek fiş mi kesilir, iki fiş mi? İkisi arasında fiyat değiştiyse ne olur? | AÇIK | — |
| B-16 | P6 "Avans" | Eksiklik | (a) teslimattan önce verilebilir (b) yalnız teslimattan sonra (c) üst sınır var | Sınırsız ve faizsiz avans | Hiç fıstık teslim etmemiş üreticiye avans verilebilir mi? En fazla ne kadar: sabit tutar mı, teslim değerinin yüzdesi mi? | AÇIK | — |
| B-17 | P6 avans mahsubu | Eksiklik | (a) sonraki teslimattan düşülür (b) sezon sonu borç olur (c) nakit iade istenir | Kalan negatif bakiye olarak taşınır | Avans 50.000 TL, teslim değeri 30.000 TL ise kalan 20.000 TL ne olur? | AÇIK | — |
| B-18 | P6 "kesintiler" | Kapsam | (a) stopaj (b) borsa tescil (c) Bağ-Kur (d) nakliye, çuval (e) kooperatif aidatı | Tek bir yüzde kesinti | Hangi kesintiler yapılıyor ve her biri hangi oranda? Oranlar sezon içinde değişebilir mi? | AÇIK | — |
| B-19 | P6 kesinti sırası | Yapısal | Stopaj (a) brüt tutardan (b) avans düşüldükten sonra (c) diğer kesintilerden sonra | Önce avans, sonra yüzde kesinti | 100.000 TL'lik teslimatta 20.000 TL avans varsa stopaj 100.000 üzerinden mi, 80.000 üzerinden mi hesaplanır? | AÇIK | — |
| B-20 | P7 "Ödeme" | Eksiklik | (a) teslimatta anında (b) haftalık (c) sezon sonu | Teslimatta anında havale | Ödeme teslimattan kaç gün sonra yapılıyor? Nakit mi, havale mi? Kısmi ödeme var mı? | AÇIK | — |
| B-21 | P7 ödeme birimi | Kapsam | (a) teslimat başına ödeme (b) üreticinin toplam alacağına tek ödeme | Teslimat başına ödeme | Üç teslimatı olan üreticiye üç ayrı ödeme mi, tek toplu ödeme mi yapılır? | AÇIK | — |
| B-22 | P7 ödeme sonrası | Eksiklik | (a) ödeme geri alınamaz (b) düzeltme kaydıyla fark sonraki ödemeye yansır | Ödeme kesindir, düzeltme yok | Ödendikten sonra tartım ya da sınıfta hata bulunursa ne yapılır? | AÇIK | — |
| B-23 | P8 "Depo stoku" | Kapsam | (a) tek depo, tek toplam (b) çok depo (c) sınıf ve sezon bazlı | Tek depo, toplam kg | Kaç depo var? Stok sınıfa ve sezona göre ayrı mı izleniyor? | AÇIK | — |
| B-24 | P8 stok çıkışı | Eksiklik | (a) yalnız giriş izlenir (b) satış, işleme ve kuruma firesi de kaydedilir | Yalnız giriş izlenir | Depodan çıkan (satılan, işlenen, kuruyan) fıstık sistemde kaydediliyor mu? | AÇIK | — |
| B-25 | P8 stok anı | Eksiklik | Stok (a) tartımda (b) sınıflandırmada (c) ödemede artar | Tartımda artar | Tartılmış ama henüz sınıflandırılmamış fıstık stokta görünmeli mi? | AÇIK | — |
| B-26 | P9 "Raporlama" | Muğlaklık | (a) günlük toplam (b) üretici dökümü (c) borsa ve vergi raporu | Günlük toplam kg ve TL | Kim hangi raporu ne sıklıkta görmek istiyor: müdür, muhasebe, üretici, borsa? | AÇIK | — |
| B-27 | P2/P7 üretici bilgisi | Eksiklik | (a) üretici sisteme erişemez (b) kendi dökümünü görür | Üretici erişimi yok | Üretici kendi teslimatlarını, avansını ve kalan alacağını görebilmeli mi? | AÇIK | — |
| B-28 | Genel: kullanıcılar | Eksiklik | (a) tek kullanıcı (b) kantarcı, sınıflandırıcı, muhasebe, yönetici rolleri | Herkes her işlemi yapabilir | Fiyatı kim değiştirebilir, avansı kim onaylar? Kantarcı ödeme yapabilir mi? | AÇIK | — |
| B-29 | Genel: zaman | Eksiklik | (a) sezon kavramı yok (b) sezon açılır-kapanır, bakiyeler devreder | Sezon kavramı yok | Geçen sezondan kalan avans borcu yeni sezona devreder mi? Sezon kapanınca kayıtlar değiştirilebilir mi? | AÇIK | — |
| B-30 | Genel: değişmez | Eksiklik | Üreticiye toplam ödeme (a) teslim değerini aşabilir (b) aşamaz | Kontrol yok | Üreticiye ödenen toplam, avans dahil, hiçbir an teslim ettiği fıstığın değerini aşabilir mi? | AÇIK | — |

## Müşteriye ilk sorular

En riskli yedi belirsizlik paraya dokunanlardır; hepsinde bir agent sessizce karar verir ve test yine de geçer. Sorular hocanın istediği biçimde: somut senaryo, açık seçenekler, nedeni sorma (Hafta 4, slayt 25).

1. **Geçerli fiyat (B-13, B-12).** "Üretici pazartesi 10:00'da 500 kg getirdi, o gün fiyat 300 TL. Çarşamba ödeme yapılacak ve fiyat 280 TL'ye düştü. Hangi fiyat uygulanır: tartım anının mı, ödeme anının mı? Neden?"
2. **Aynı gün iki teslimat (B-15).** "Ali Bey sabah 300 kg, öğleden sonra 200 kg getirdi; araya fiyat güncellemesi girdi. Tek fiş mi kesilir, iki fiş mi? İki fişse her biri kendi saatindeki fiyatı mı alır?"
3. **Sınıf ölçütü ve sınır (B-08).** "Kaç kalite sınıfı var ve sınıfı hangi ölçüm belirliyor? Çıtlak oranı tam sınır değerindeyse üst sınıfa mı girer, alt sınıfa mı?"
4. **Kesinti sırası (B-18, B-19).** "100.000 TL'lik teslimatta üreticinin 20.000 TL avansı var. Stopaj ve borsa kesintisi 100.000 üzerinden mi, 80.000 üzerinden mi hesaplanır? Başka hangi kesintiler var?"
5. **Avans sınırı ve fazlası (B-16, B-17).** "Hiç teslimat yapmamış bir üretici 50.000 TL avans istiyor. Verilebilir mi, üst sınırı nedir? Sezon sonunda teslim değeri 30.000 TL'de kalırsa kalan 20.000 TL ne olur?"
6. **Nem ve fire (B-10).** "Nemli getirilen fıstıkta tartılan ağırlıktan düşüş yapılıyor mu? Hangi nem oranından sonra ve ne kadar?"
7. **Toplam ödeme sınırı (B-30).** "Bir üreticiye avans dahil ödenen toplam, teslim ettiği fıstığın değerini herhangi bir anda aşabilir mi?"

Son müşteri saati geçtiyse hoca notunda sonraki soruların "yalnızca yazılı ve sınırlı sayıda" kabul edilebileceği yazıyor (Hafta 8, slayt 27). Bu yüzden sıra önemli: yalnızca üç soru hakkımız varsa 1, 3 ve 4 gider.

## Sonraki adımlar

- [ ] Soruları hocaya yazılı gönder; müşteri saati ortak cevap belgesini iste
- [ ] Ortak belgedeki cevaplarla Karar ve Kaynak sütunlarını doldur
- [ ] Aşama 2: kullanım senaryoları ve Given-When-Then kabul kriterleri (Hafta 5)
- [ ] Aşama 2: teslimat, ödeme ve avans durum makineleri + geçiş tabloları (Hafta 6)
- [ ] Aşama 2: sözleşmeler, değişmezler, modül listesi, C4, en az 3 karar kaydı (Hafta 6–9)
- [ ] Aşama 2: kara kutu doğrulama paketi (Hafta 9–10)
