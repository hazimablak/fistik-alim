"""Gösterim sunucusu için örnek veri.

Ücretsiz sunucu 15 dakika hareketsiz kalınca uyur; uyanınca bellek sıfırlanır.
FISTIK_ORNEK_VERI=1 (ve test modu) ise sunucu açılırken arayüzdeki "örnek veri"
düğmesinin yaptığını kendisi yapar: aynı adımlar, aynı REST API üzerinden.
Böylece canlı sitede her zaman üreticiler, teslimatlar ve fiyatlar görünür.
"""
# ruff: noqa: E501  (örnek veri tablosu: bir satır bir adım, okunaklı kalsın)
from fastapi import FastAPI
from fastapi.testclient import TestClient

U1, U2, U3 = "U-2026-000001", "U-2026-000002", "U-2026-000003"
GUN = "2026-09-15T"

# (saat, rol tokenı, yöntem, yol, gövde): web/arayuz-kaynak.html içindeki ORNEK listesinin aynısı
ADIMLAR = [
    ("07:00", "KISI:hasan", "POST", "/api/v1/ureticiler", {"ad": "Ali", "soyad": "Yılmaz", "tckn": "12345678901", "telefon": "0555 010 20 30", "iban": "TR120006200000000012345678", "vergiDurumu": "MUSTAHSIL"}),
    ("07:00", "KISI:hasan", "POST", "/api/v1/ureticiler", {"ad": "Ayşe", "soyad": "Demir", "tckn": "23456789012", "telefon": "0555 040 50 60", "iban": "TR340001000000000023456789", "vergiDurumu": "FATURALI"}),
    ("07:00", "KISI:hasan", "POST", "/api/v1/ureticiler", {"ad": "Mehmet", "soyad": "Kaya", "tckn": "34567890123", "telefon": "0555 070 80 90", "iban": "TR560004600000000034567890", "vergiDurumu": "MUSTAHSIL"}),
    ("07:30", "KISI:fatma", "POST", "/api/v1/fiyatlar", {"sinif": "A", "tlKg": "400,00", "gecerlilikBaslangic": GUN + "08:00:00"}),
    ("07:30", "KISI:fatma", "POST", "/api/v1/fiyatlar", {"sinif": "B", "tlKg": "350,00", "gecerlilikBaslangic": GUN + "08:00:00"}),
    ("07:30", "KISI:fatma", "POST", "/api/v1/fiyatlar", {"sinif": "C", "tlKg": "280,00", "gecerlilikBaslangic": GUN + "08:00:00"}),
    ("10:00", "KISI:hasan", "POST", "/api/v1/teslimatlar", {"ureticiId": U1, "brutKg": "1000,0", "cuvalSayisi": 20}),
    ("10:20", "KISI:hasan", "POST", "/api/v1/teslimatlar", {"ureticiId": U2, "brutKg": "640,5", "cuvalSayisi": 13}),
    ("10:45", "KISI:hasan", "POST", "/api/v1/teslimatlar", {"ureticiId": U3, "brutKg": "820,0", "cuvalSayisi": 16, "getirenKisi": "Hasan Kaya"}),
    ("11:00", "KISI:zeynep", "POST", "/api/v1/teslimatlar/T-2026-000001/siniflandirma", {"citlakOrani": "88,00", "nemOrani": "9,0"}),
    ("11:10", "KISI:zeynep", "POST", "/api/v1/teslimatlar/T-2026-000002/siniflandirma", {"citlakOrani": "79,50", "nemOrani": "8,2"}),
    ("11:20", "KISI:zeynep", "POST", "/api/v1/teslimatlar/T-2026-000003/siniflandirma", {"citlakOrani": "70,00", "nemOrani": "16,0"}),
    ("11:30", "KISI:fatma", "POST", "/api/v1/avanslar", {"ureticiId": U1, "tutar": "100000,00"}),
    ("12:10", "KISI:hasan", "POST", "/api/v1/teslimatlar", {"ureticiId": U3, "brutKg": "455,0", "cuvalSayisi": 9}),
    ("12:40", "KISI:hasan", "POST", "/api/v1/teslimatlar", {"ureticiId": U2, "brutKg": "300,0", "cuvalSayisi": 6}),
    ("12:50", "KISI:fatma", "POST", "/api/v1/stok/cikislar", {"sinif": "B", "kg": "200,0", "neden": "SATIS", "alici": "Toptancı Kemal Aydın, Gaziantep", "satisTlKg": "465,00"}),
]


def yukle(app: FastAPI) -> int:
    """Örnek veriyi yükler; yüklenen adım sayısını döndürür. Bir adım reddedilirse durur (hata gizlenmez)."""
    c = TestClient(app)  # lifespan olmadan, yalnızca uç noktaları çağırır
    c.post("/_test/sifirla").raise_for_status()
    for saat, tok, yontem, yol, govde in ADIMLAR:
        c.post("/_test/saat", json={"an": GUN + saat + ":00"}).raise_for_status()
        r = c.request(yontem, yol, json=govde, headers={"Authorization": "Bearer " + tok})
        if r.status_code >= 400:
            raise RuntimeError(f"Örnek veri adımı reddedildi: {yol} → {r.status_code} {r.text}")
    c.post("/_test/saat", json={"an": GUN + "13:00:00"}).raise_for_status()
    return len(ADIMLAR)
