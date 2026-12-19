# Hata kaynağı analizi raporu

BMH-405 · Siirt fıstığı alım ve üretici ödeme sistemi · Şablon: Hafta 14, Ders 2

Rapor iki bölümden oluşur. Birinci bölüm geliştirme sırasında kendi testlerimizin yakaladığı hatalardır ve dolu. İkinci bölüm hocanın gizli testlerinden başarısız olanlar içindir; testler 13. haftada (üçte biri) ve final haftasında açıldıkça doldurulur. Kişi adı kök neden olarak yazılmaz; "agent yaptı" tek başına bir sınıf değildir (suçlamasız analiz, Hafta 12).

Sınıflar: (1) Sorulmamış soru · (2) Spesifikasyon hatası · (3) Test paketimizin eksikliği · (4) Ürün hatası · (5) Agent davranışı ve neden yakalanmadığı

## Bölüm 1 · Geliştirme sırasında yakalanan hatalar

### HKA-01 · Borçlu üreticiye avans verilebiliyordu

| Alan | İçerik |
| --- | --- |
| Test | `test_EK_HKA01_borclu_ureticiye_avans_verilmez` (gerileme testi) |
| Beklenen ve gözlenen | D-1'e göre yeni bir avanstan sonra ödenen toplam hakedişi aşmamalı. Ödenmiş bir teslimatın değeri düzeltmeyle düşünce üretici 189.728,00 TL borçlandı; buna rağmen yeni teslimatı için 19.360,00 TL avans verilebiliyordu. |
| Sınıf | (2) Spesifikasyon hatası |
| Kanıt | K-13 ve ADR-007 avans limitini "sınıflandırılmış hakediş × oran − mahsup edilmemiş avans" diye tanımlıyordu; açık düzeltme kayıtlarını (borcu) hesaba katmıyordu. K-17 ve ADR-005 ise ödenmiş teslimattaki hatanın borç olarak bakiyeye yazılmasını söylüyordu. İki karar birlikte düşünülmemişti. |
| Ders | Yeni bir kayıt türü (düzeltme kaydı) eklendiğinde bütün değişmezler o kayıt türüyle yeniden sınanmalı. Rastgele özellik testi (P-1) bu dar senaryoya 300 örnekte bile denk gelmedi; hedefli bir gerileme testi gerekti (Hafta 11). Düzeltme: limitten açık borç düşülür (`fistik/alan/avans.py`, tarayıcı çekirdeği de aynı). |

### HKA-02 · Kabul kriterindeki örnek değer gerçek bir ölçümle üretilemiyordu

| Alan | İçerik |
| --- | --- |
| Test | `test_AC36_iki_teslimat_tek_odeme` |
| Beklenen ve gözlenen | AC-36 ikinci teslimatın hakedişini "100.000,00 TL" olarak veriyordu. Bu tutarı veren bir ağırlık, çıtlak ve nem birleşimi kuruş yuvarlaması yüzünden bulunamadı; test yazılamadı. |
| Sınıf | (2) Spesifikasyon hatası |
| Kanıt | Spesifikasyon Paketi, Kabul kriterleri, AC-36 |
| Ders | Kabul kriterindeki sayılar hesaplanarak yazılmalı, yuvarlak bir sayı seçilerek değil. AC-36 güncellendi: ikinci teslimat 100,0 kg, %88 çıtlak, %7 nem → hakediş 38.720,00; tek ödeme 414.381,44 TL. |

### HKA-03 · Testte eski değerin biçimi yanlış beklenmişti

| Alan | İçerik |
| --- | --- |
| Test | `test_AC43_duzeltme_gecmis` |
| Beklenen ve gözlenen | Test, düzeltme geçmişinde eski değeri Türkçe biçimde ("1.000,0") arıyordu; sunucu geçmişi sözleşmedeki biçimle ("1000.0") yazıyor. Ürün doğruydu, test başarısız oldu. |
| Sınıf | (3) Test paketimizin eksikliği |
| Kanıt | AC-43 "eski değer görünür" diyor ama biçim söylemiyor; Arayüz sözleşmesi ondalıkları "1000.0" biçiminde metin olarak tanımlıyor. |
| Ders | Beklenen değerin biçimi sözleşmeden alınır, ekrandaki görünüşten değil. Test düzeltilirken ürüne dokunulmadı ve testin beklentisi gevşetilmedi; yalnızca biçim sözleşmeye uyduruldu. |

### HKA-04 · Değişmez spesifikasyondan daha güçlü sınanmıştı

| Alan | İçerik |
| --- | --- |
| Test | Tarayıcı çekirdeğinin 40.000 işlemlik rastgele testi |
| Beklenen ve gözlenen | Test, D-1'i her işlemden sonra kontrol ediyordu ve 606 kez bozuldu. Hepsi, avans verilmiş ama ödenmemiş bir teslimatın tartımı düzeltilip değeri düşürüldüğünde ortaya çıktı. |
| Sınıf | (3) Test paketimizin eksikliği |
| Kanıt | D-1 "yeni bir avans ya da havaleden sonra" der; düzeltme üreticiyi borçlu bırakabilir ve borç sonraki ödemeden düşülür (K-17). Avans ve havale anında hiç ihlal yoktu. |
| Ders | Bir değişmezin hangi anlarda geçerli olduğu metinde yazılı olmalı ve test o anlarda kontrol etmeli. P-1 bu yüzden yalnızca başarılı avans ve havaleden sonra kontrol eder. |

### HKA-05 · Eşdeğer mutant

| Alan | İçerik |
| --- | --- |
| Test | `mutantlar/calistir.py`, M-02'nin ilk hali |
| Beklenen ve gözlenen | Nem eşiği kontrolünü "≤ 7" yerine "< 7" yapan mutant hiçbir testle öldürülemedi. |
| Sınıf | Hata değil: eşdeğer mutant |
| Kanıt | Nem tam %7,0 iken kesinti formülü (7,0 − 7,0) × net = 0 verir; iki sürüm hiçbir girdide farklı davranmaz. |
| Ders | Mutasyon skoru eşdeğer mutantlar çıkarılarak hesaplanır (Hafta 11). M-02, gerçekten farklı davranan bir hatayla değiştirildi; skor 15/15. |

### HKA-06 · Üretici bütün kayıtları okuyabiliyordu

| Alan | İçerik |
| --- | --- |
| Test | `test_EK_uretici_toplu_kayitlari_okuyamaz` (gerileme testi) |
| Beklenen ve gözlenen | K-19'a göre üretici yalnızca kendi dökümünü görür. Web arayüzü için eklenen özet ucu (`GET /arayuz/ozet`) yalnızca giriş yapılmış olmayı kontrol ediyordu; `URETICI:<id>` tokenıyla bütün üreticilerin teslimat, avans ve ödemeleri okunabiliyordu. |
| Sınıf | (4) Ürün hatası; (5) agent davranışı |
| Kanıt | Uç, sözleşmeye sonradan ve arayüz kolaylığı için eklendi; yetki testleri (T-YET) yalnızca sözleşmedeki uçları sayıyordu, yeni uç listeye girmedi. Hata, belgeleri güncellerken uç listesi gözden geçirilince fark edildi. |
| Ders | Yeni bir uç eklemek, yetki tablosuna bir satır eklemek demektir. Düzeltme: özet ucu personel rolü ister; test üretici tokenıyla dört toplu okuma ucunu dener ve düzeltme olmadan başarısız olur. Agent'ın eklediği "küçük kolaylık" kodu da aynı incelemeden geçer. |

## Bölüm 2 · Gizli testlerden başarısız olanlar

Hafta 13'te açılan testler ve final haftası sonuçları buraya işlenir. Her başarısız testte önce spesifikasyona dönülür: hangi soruyu sormadık, hangi sınırı kaçırdık? Açılan testlere özel durum yazılmaz (Goodhart).

| Test | Beklenen ve gözlenen | Sınıf | Kanıt | Ders |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

## Dağılım

| Sınıf | Bölüm 1 | Bölüm 2 |
| --- | --- | --- |
| (1) Sorulmamış soru | 0 |  |
| (2) Spesifikasyon hatası | 2 (HKA-01, HKA-02) |  |
| (3) Test paketimizin eksikliği | 2 (HKA-03, HKA-04) |  |
| (4) Ürün hatası | 1 (HKA-06) |  |
| (5) Agent davranışı | 0 |  |

Beş hatanın dördü spesifikasyondan ya da test paketinden geldi; tek ürün hatası (HKA-06), sözleşmeye sonradan eklenen bir uçta çıktı. Bu, dersin tezine uyar: kod yazmak ucuzladı, pahalı olan ne istediğini doğru yazmak ve olduğunu kanıtlamak.
