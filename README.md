# Fıstık Alım Sistemi

Siirt fıstığı alan bir firma için tartım, kalite sınıflandırma, günlük fiyat, avans, ödeme, depo stoku ve raporlama sistemi. BMH-405 Yazılım Mühendisliği dönem projesi (Dr. Musa Ataş, 2026–2027 Güz).

Sistemin ne yapacağını anlatan belgeler kodun dışındadır ve her şeyin tek doğru kaynağıdır:

- **Spesifikasyon (Aşama 1):** problem tanımı, alan bilgisi, paydaşlar, kapsam diyagramı, belirsizlik kaydı
- **Spesifikasyon Paketi (Aşama 2):** önerilen kararlar, ortak dil, kullanım senaryoları, 42 kabul kriteri, karar tabloları, durum makineleri, sözleşmeler, kalite senaryoları, arayüz sözleşmesi, mimari, karar kayıtları (ADR-001…007), doğrulama paketi

## Canlı gösterim

- **Site:** https://fistik-alim.onrender.com (ilk açılış 30–60 saniye sürebilir; ücretsiz sunucu uykudan uyanır)
- **API belgesi:** https://fistik-alim.onrender.com/docs

Canlı sürüm gösterim içindir: test modu açıktır ve kayıtlar sunucu uyuyunca silinir. Kurulum ayarları `render.yaml` dosyasındadır.

## Hızlı başlangıç

```bash
pip install -e ".[test]"

# Sunucu (gerçek saatle):
uvicorn fistik.api.uygulama:app --port 8000
# Tarayıcıda http://localhost:8000  → web arayüzü
#            http://localhost:8000/docs → API belgesi

# Test modu (ayarlanabilen saat, örnek veri, sıfırlama):
FISTIK_TEST_MODU=1 uvicorn fistik.api.uygulama:app --port 8000
```

Web arayüzü (`web/index.html`) iki modda çalışır. Sunucudan açılınca bütün işlemleri REST API'ye gönderir. Tek başına açılınca (dosya olarak ya da artifact olarak) aynı kuralları tarayıcıdaki çekirdekle uygular; veriler o tarayıcıda kalır.

## Testler

```bash
pytest                                  # 215 kara kutu testi (yaklaşık 30 sn)
FISTIK_OZELLIK_ORNEK=1000 pytest tests/test_ozellik.py   # uzun özellik testleri
python mutantlar/calistir.py            # 15 kendi hatalı sürümümüz; beklenen 15/15
node web/test_cekirdek.js               # tarayıcı çekirdeğinin testleri
ruff check fistik tests mutantlar scripts

# Çalışan bir sunucuya karşı (kodu görmeden):
FISTIK_TEST_MODU=1 uvicorn fistik.api.uygulama:app --port 8000 &
FISTIK_URL=http://localhost:8000 pytest
```

| Grup | Dosya | Teknik | Test |
| --- | --- | --- | --- |
| T-AC | `tests/test_kabul.py` | Kabul testleri, AC-01…AC-52 | 42 |
| T-SB, T-KT | `tests/test_sinir_ve_karar.py` | Sınır değer analizi, karar tabloları | 16 + 9 |
| T-SM | `tests/test_durum_makineleri.py` | Durum geçişi: her izinli geçiş ve her yasak hücre | 58 + 21 |
| T-DS, T-YUV, T-YET | `tests/test_girdiler_ve_yetki.py` | Denklik sınıfları, yuvarlama, yetki | 24 + 4 + 15 |
| T-ÖZ | `tests/test_ozellik.py` | Özellik tabanlı testler P-1…P-7 (Hypothesis) | 7 |
| T-ARC, Ek | `tests/test_mimari_ve_ek.py` | Mimari kural, eşzamanlılık, sözleşme, gerileme | 1 + 18 |
| | | **Toplam** | **215** |

Testler sisteme yalnızca REST API üzerinden dokunur (`tests/istemci.py`); beklenen değerler spesifikasyondan gelir, koddan değil.

## Klasörler ve belgedeki karşılıkları

| Yol | İçerik | Belgede |
| --- | --- | --- |
| `fistik/alan/` | İş kuralları (çekirdek); dış dünyayı import etmez | Mimari · Modüller |
| `fistik/alan/uretici.py` … `yetki.py` | Her dosya bir modül; dosyanın ilk satırı gizlediği kararı söyler | Modüller ve gizledikleri kararlar |
| `fistik/portlar.py` | Depo ve Saat portları | ADR-001 |
| `fistik/baglastiricilar/bellek.py` | Bellek deposu, sistem saati, test saati | ADR-001 |
| `fistik/api/uygulama.py` | REST bağdaştırıcısı | Arayüz sözleşmesi |
| `web/` | Web arayüzü; `cekirdek.js` tarayıcıdaki aynı kurallar | — |
| `tests/` | Kara kutu doğrulama paketi | Kara kutu doğrulama paketi |
| `mutantlar/` | Kendi hatalı sürümlerimiz | Kendi hatalı sürümlerimiz |
| `.github/workflows/` | Doğrulama hattı ve gece hattı | Doğrulama hattı (CI) |
| `docs/hata-kaynagi-analizi.md` | Hata kaynağı analizi raporu | Hafta 14 şablonu |

## Kimlik doğrulama

Her istek `Authorization: Bearer <token>` taşır. Token rolü belirler: `KANTARCI`, `EKSPER`, `MUHASEBE`, `YONETICI`, `BANKA` (banka bağdaştırıcısı) ya da `URETICI:<üretici-id>`. Bu, ders projesi için sadeleştirilmiş bir kimlik doğrulamadır; gerçek kullanımda imzalı token (JWT) aynı rol bilgisini taşır ve çekirdek değişmez.

## Sınırlar

- Kayıtlar bellekte tutulur; sunucu yeniden başlayınca silinir. Kalıcı veritabanı (PostgreSQL) bağdaştırıcısı aynı `Depo` portunu gerçekleştirir.
- Banka, vergi dairesi (e-Müstahsil) ve ticaret borsası bağdaştırıcıları bu sürümde yoktur; banka sonucu `/odemeler/{id}/banka-sonucu` ucuna olay olarak gelir.
- Stopaj, borsa ve Bağ-Kur oranları örnek değerlerdir ve müşteriyle doğrulanmalıdır (Ayarlar ekranından ya da `/parametreler` ucundan değiştirilir).
