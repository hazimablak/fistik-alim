# Lean 4 kanıtları

Bu klasördeki teoremler, sistemin para hesaplarının ve durum makinesinin bazı özelliklerinin **bütün girdiler için** doğru olduğunu matematiksel olarak kanıtlar. Testler birkaç örneği dener; kanıt hiçbir örneği atlamaz.

```bash
cd lean
lake build      # bütün kanıtlar denetlenir; biri bozulursa hata verir
```

| Dosya | Teorem | Söylediği |
| --- | --- | --- |
| `Para.lean` | `yuvarla_yarim_birim` | Yuvarlama en fazla yarım kuruş kaydırır |
| `Para.lean` | `nem_kesintisi_neti_asmaz` | Nem kesintisi net ağırlığı geçemez (nem ≤ %100 ise) |
| `Para.lean` | `kesintiler_brutu_asmaz` | Kesinti oranları toplamı ≤ %50 ise hakediş eksiye düşmez |
| `Para.lean` | `ornek_sinir_olmadan` | Bu sınır olmadan hakediş eksiye düşebilir (karşı örnek) |
| `Para.lean` | `ac10_ornegi` | Spesifikasyondaki AC-10 rakamları formülle aynı |
| `Avans.lean` | `avans_hakedisi_asmaz` | D-1: avans oranı ≤ %100 ise limite sığan avans hak edileni aşmaz |
| `Avans.lean` | `borclu_ureticiye_avans_yok` | HKA-01: borç tavanı karşılıyorsa limit sıfır |
| `DurumMakinesi.lean` | `izinli_gecis_sayisi` | Geçiş tablosunda 13 izinli hücre var |
| `DurumMakinesi.lean` | `odendi_geri_donmez` | Ödenmiş teslimat başka duruma geçmez |
| `DurumMakinesi.lean` | `odendiye_tek_yol` | ÖDENDİ'ye tek giriş: ÖDEME_BEKLİYOR + banka başarılı |
| `DurumMakinesi.lean` | `odenmek_icin_banka_onayi_sart` | Hangi olay dizisi olursa olsun, banka onayı olmadan ödenmiş olunmaz |

**Kodla bağ.** Lean'deki tanımlar `fistik/alan` içindeki formüllerin birebir karşılığıdır. `tests/test_lean.py`, Lean geçiş tablosunun sisteme API üzerinden uygulanan durum testlerinin tablosuyla aynı olduğunu ve teoremlerin varsayımlarının sistemde kural olarak bulunduğunu denetler. Lean, Python kodunun kendisini değil, spesifikasyondaki formülleri kanıtlar; kodun bu formüllere uyduğunu testler gösterir.

**Kanıt yazarken bulunan hata (HKA-09).** Kesinti ve avans teoremleri ancak "oranlar %100'ü, kesinti toplamı %50'yi geçmez" varsayımıyla kanıtlanabildi. Sistem bu sınırları kontrol etmiyordu: yönetici avans oranını %150 yapabiliyordu. Sınırlar parametre doğrulamasına eklendi.
