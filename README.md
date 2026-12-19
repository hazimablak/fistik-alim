# Fıstık Alım Sistemi

Siirt fıstığı alan bir firma için tartım, kalite sınıflandırma, günlük fiyat, avans, ödeme, depo stoku ve raporlama sistemi. BMH-405 Yazılım Mühendisliği dönem projesi (Dr. Musa Ataş, 2026–2027 Güz).

Sistemin ne yapacağını anlatan belgeler her şeyin tek doğru kaynağıdır; testlerin beklenen değerleri buradan gelir:

- [Spesifikasyon, Aşama 1](docs/spesifikasyon-asama-1.md): problem tanımı, alan bilgisi, paydaşlar, kapsam diyagramı, belirsizlik kaydı
- [Spesifikasyon Paketi, Aşama 2](docs/spesifikasyon-asama-2.md): önerilen kararlar, ortak dil, kullanım senaryoları, 42 kabul kriteri, karar tabloları, durum makineleri, sözleşmeler, kalite senaryoları, arayüz sözleşmesi, mimari, karar kayıtları (ADR-001…007), doğrulama paketi
- [Hata kaynağı analizi raporu](docs/hata-kaynagi-analizi.md): HKA-01…HKA-08
- [Savunma rehberi](docs/savunma-rehberi.md): dersin ve projenin sade anlatımı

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
pytest                                  # 238 test (yaklaşık 35 sn)
FISTIK_OZELLIK_ORNEK=1000 pytest tests/test_ozellik.py   # uzun özellik testleri
python mutantlar/calistir.py            # 18 kendi hatalı sürümümüz; beklenen 18/18
python scripts/model_denetle.py 12      # model denetimi: 12 adıma kadar bütün işlem sıraları
cd lean && lake build                   # Lean 4 kanıtları (lean/README.md)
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
| T-ARC, Ek | `tests/test_mimari_ve_ek.py` | Mimari kural, eşzamanlılık, sözleşme, kişi adlı günlük, vitrin, gerileme | 1 + 22 |
| T-MD | `tests/test_model_denetimi.py` | Model denetimi (Hafta 6): bütün sıralar, değişmezler | 2 |
| T-GÜV | `tests/test_guvenlik.py` | Parola, kilitleme, imzalı oturum, üretim modu | 10 |
| T-LEAN | `tests/test_lean.py` | Lean kanıtlarının kodla bağı, varsayımların kural olması | 7 |
| | | **Toplam** | **238** |

T-MD dışındaki testler sisteme yalnızca REST API üzerinden dokunur (`tests/istemci.py`); beklenen değerler spesifikasyondan gelir, koddan değil. T-MD tasarımı denetler: bir üretici ve iki teslimatlık küçük bir dünyada bütün işlem sıralarını dener ve her adımdan sonra değişmezleri kontrol eder. Rastgele testlerin kaçırdığı iki tasarım hatası (HKA-07, HKA-08) bu yolla bulundu.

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
| `docs/` | Spesifikasyon (Aşama 1 ve 2), hata kaynağı analizi, savunma rehberi | Bütün belgeler |
| `scripts/model_denetle.py` | Model denetleyicisi | Hafta 6, formal yöntemler |
| `lean/` | Lean 4 kanıtları: para hesapları, avans (D-1), durum makinesi | Hafta 6, formal yöntemler |

## Kimlik doğrulama

Personel, kullanıcı adı ve parolayla giriş yapar (`POST /api/v1/oturum`) ve imzalı bir oturum tokenı alır: `Authorization: Bearer S.<veri>.<imza>`. Parolalar tuzlanmış PBKDF2-SHA256 özeti olarak saklanır; art arda 5 hatalı denemede hesap 5 dakika kilitlenir; token 12 saat geçerlidir ve değiştirilirse reddedilir. Üretici, TCKN ve kayıtlı telefonunun son 4 hanesiyle girer (`POST /api/v1/oturum/uretici`) ve yalnızca kendi kayıtlarını görür. Her işlem, yapan kişinin adıyla günlüğe yazılır.

Deneme hesapları (gösterim): `hasan / kantar2026` (kantarcı), `zeynep / kalite2026` (eksper), `murat / muhasebe2026` (muhasebe), `fatma / yonetim2026` (yönetici). Üretici: TCKN `12345678901`, telefon son 4 hane `2030`.

Yalnızca test modunda (`FISTIK_TEST_MODU=1`) testlerin kullandığı basit tokenlar da geçerlidir: `KANTARCI`, `EKSPER`, `MUHASEBE`, `YONETICI`, `BANKA`, `URETICI:<id>`, `KISI:<kullanici-id>`. Üretim modunda bunlar 401 ile reddedilir.

## Sınırlar

- Kayıtlar bellekte tutulur; sunucu yeniden başlayınca silinir. Kalıcı veritabanı (PostgreSQL) bağdaştırıcısı aynı `Depo` portunu gerçekleştirir.
- Banka, vergi dairesi (e-Müstahsil) ve ticaret borsası bağdaştırıcıları bu sürümde yoktur; banka sonucu `/odemeler/{id}/banka-sonucu` ucuna olay olarak gelir.
- Stopaj, borsa ve Bağ-Kur oranları örnek değerlerdir ve müşteriyle doğrulanmalıdır (Ayarlar ekranından ya da `/parametreler` ucundan değiştirilir).
