# Fıstık Alım Sistemi

Siirt fıstığı alan bir firma için tartım, kalite sınıflandırma, günlük fiyat, avans, ödeme, depo stoku ve raporlama sistemi. BMH-405 Yazılım Mühendisliği dönem projesi (Dr. Musa Ataş, 2026–2027 Güz).

**📄 [Proje raporu](RAPOR.md):** gereksinimler, belirsizlikler, kararlar, tasarım, testler ve sonuçlar tek belgede.

Sistemin ne yapacağını anlatan belgeler her şeyin tek doğru kaynağıdır; testlerin beklenen değerleri buradan gelir:

- [Spesifikasyon, Aşama 1](docs/spesifikasyon-asama-1.md): problem tanımı, alan bilgisi, paydaşlar, kapsam diyagramı, belirsizlik kaydı
- [Spesifikasyon Paketi, Aşama 2](docs/spesifikasyon-asama-2.md): önerilen kararlar, ortak dil, kullanım senaryoları, 51 kabul kriteri, karar tabloları, durum makineleri, sözleşmeler, kalite senaryoları, arayüz sözleşmesi, mimari, karar kayıtları (ADR-001…009), doğrulama paketi
- [Hata kaynağı analizi raporu](docs/hata-kaynagi-analizi.md): HKA-01…HKA-09
- [Savunma rehberi](docs/savunma-rehberi.md): dersin ve projenin sade anlatımı

## Canlı gösterim

- **Site:** https://fistik-alim.onrender.com (ilk açılış 30–60 saniye sürebilir; ücretsiz sunucu uykudan uyanır)
- **API belgesi:** https://fistik-alim.onrender.com/docs

Canlı sürüm gösterim içindir: test modu açıktır. Kayıtlar Neon üzerindeki PostgreSQL veritabanında tutulur, sunucu uyuyup uyansa da kalır. Kurulum ayarları `render.yaml` dosyasındadır.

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
pytest                                  # 324 test; FISTIK_TEST_PG=postgresql://... verilirse 332 (PostgreSQL testleriyle)
FISTIK_OZELLIK_ORNEK=1000 pytest tests/test_ozellik.py   # uzun özellik testleri
python mutantlar/calistir.py            # 21 kendi hatalı sürümümüz; beklenen 21/21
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
| T-ADM | `tests/test_kullanici_yonetimi.py` | Sistem yöneticisi, hesap ekleme/silme, sınır değerler, görevler ayrılığı | 21 |
| T-ORN | `tests/test_ornek_veri.py` | Gösterim sunucusunun açılışta yüklediği örnek veri | 2 |
| T-KAPI | `tests/test_kapi.py` | Site kapısı: FISTIK_SITE_SIFRE varken site yalnız şifreyi bilene açılır | 8 |
| T-VT | `tests/test_veritabani.py` | SQLite ve PostgreSQL: kalıcılık, tablolar, yabancı anahtar, iki sunucudan aynı anda ödeme (PostgreSQL için +8, CI’da çalışır), eski veritabanına yeni sütun | 8 |
| T-ÇK | `tests/test_ciktilar.py` | PDF ve CSV çıktıları: makbuz tutarları, yetki, maskeli TCKN, Excel biçimi, çok sayfa, depo satışı | 47 |
| | | **Toplam** | **324** |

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

Deneme hesapları (gösterim): `hasan / kantar2026` (kantarcı), `zeynep / kalite2026` (eksper), `murat / muhasebe2026` (muhasebe), `fatma / yonetim2026` (yönetici), `elif / admin2026` (sistem yöneticisi). Üretici: TCKN `12345678901`, telefon son 4 hane `2030`.

### Roller ve ekranlar

Her kişi yalnızca kendi işinin ekranlarını görür; sunucu da aynı kuralı uygular (başka rolün işlemi `403 YETKI_YOK`).

| Rol | Menü |
| --- | --- |
| Kantarcı | Bugün, Yeni tartım, Tartılanlar, Üreticiler |
| Eksper | Bugün, Ölçüm bekleyenler, Ölçüm geçmişi, Depo stoku |
| Muhasebe | Bugün, Ödeme hazırlama, Avanslar, Üretici dökümü, Raporlar, Üreticiler |
| Yönetici | Bugün, Günlük fiyat, Teslimatlar, Avans ver, Ödeme onayı, Depo stoku, Raporlar, Üretici dökümü, Üreticiler, İşlem günlüğü, Ayarlar |
| Sistem yöneticisi (ADMIN) | Bütün ekranlar, ayrıca Kullanıcılar ve Proje belgeleri |
| Üretici | Kendi dökümü |

Sistem yöneticisi her şeyi görür ve personel hesabı açar/kapatır (`GET/POST /api/v1/yonetim/kullanicilar`, `DELETE /api/v1/yonetim/kullanicilar/{id}`), ama tartım, sınıflandırma, fiyat, avans ve ödeme onayı yapamaz: hesap açan kişinin parayla ilgili işlem yapmaması güvenlik kuralıdır (görevler ayrılığı). Kendi hesabını ve son sistem yöneticisini silemez; silinen kişinin açık oturumu hemen kapanır. Kullanıcı adı 3-20 küçük harf ya da rakam, parola en az 8 karakterdir.

Yalnızca test modunda (`FISTIK_TEST_MODU=1`) testlerin kullandığı basit tokenlar da geçerlidir: `KANTARCI`, `EKSPER`, `MUHASEBE`, `YONETICI`, `ADMIN`, `BANKA`, `URETICI:<id>`, `KISI:<kullanici-id>`. Üretim modunda bunlar 401 ile reddedilir.

## Veritabanı

`FISTIK_VERITABANI` bir dosya yolu ise kayıtlar SQLite’ta (`fistik/baglastiricilar/sqlite_depo.py`), `postgresql://...` adresi ise PostgreSQL’de, örneğin Neon’da (`fistik/baglastiricilar/postgres_depo.py`) kalıcı tutulur (ADR-008); verilmezse bellekte. PostgreSQL’de yazma kilidi `pg_advisory_xact_lock`, SQLite’ta `BEGIN IMMEDIATE`. Tablolar: `uretici`, `teslimat`, `fiyat`, `avans`, `odeme`, `duzeltme`, `stok_cikisi`, `parametre`, `islem_gunlugu`, `sayac`, `sezon`. Her yazma tek bir işlemdir (`BEGIN IMMEDIATE … COMMIT`); aynı anda gelen ikinci istek birincinin bitmesini bekler. Çekirdek bu dosyayı tanımaz, yalnızca `Depo` arayüzünü bilir.

```bash
FISTIK_VERITABANI=fistik.db uvicorn fistik.api.uygulama:app
sqlite3 fistik.db "SELECT id, ad, soyad FROM uretici"
```

## Siteyi davetlilere kapatmak

`FISTIK_SITE_SIFRE` ortam değişkeni tanımlıysa site önce bir şifre sorar (`fistik/api/kapi.py`). Şifreyi bir kez giren tarayıcı 30 gün hatırlanır; değişken silinince site herkese açılır. Render sağlık denetimi (`/api/v1/saat`) kapının dışındadır. Şifre depoya yazılmaz, yalnız Render panelinde tutulur.

## Sınırlar

- Bağımlılık taramasında tek bir istisna var: CVE-2026-137940 (Pillow). Pillow, PDF kütüphanesiyle gelir; uygulama resim işlemediği için açık tetiklenmez. Düzeltilmiş sürüm çıkınca istisna kaldırılacak.
- Kayıtların kalıcılığı `FISTIK_VERITABANI` ayarına bağlıdır: PostgreSQL’de (canlı sürüm) ve SQLite dosyasında kalır; ayar verilmezse bellekte tutulur ve sunucu kapanınca silinir. Test modunda veritabanı boşsa örnek veri kendiliğinden yüklenir (`fistik/api/ornek_veri.py`; kapatmak için `FISTIK_ORNEK_VERI=0`). Admin ekranından sonradan eklenen personel hesapları veritabanına yazılmaz, sunucu yeniden açılınca silinir.
- Banka, vergi dairesi (e-Müstahsil) ve ticaret borsası bağdaştırıcıları bu sürümde yoktur; banka sonucu `/odemeler/{id}/banka-sonucu` ucuna olay olarak gelir.
- Stopaj, borsa ve Bağ-Kur oranları örnek değerlerdir ve müşteriyle doğrulanmalıdır (Ayarlar ekranından ya da `/parametreler` ucundan değiştirilir).
