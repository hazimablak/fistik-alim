"""T-VT · Veritabanı (SQLite) bağdaştırıcısı (ADR-008).

FISTIK_VERITABANI bir dosya yolu olduğunda kayıtlar SQLite'ta kalıcı tutulur.
Bu testler üç şeyi gösterir: (1) veri sunucu kapanıp açılınca kaybolmaz, (2) kayıtlar
gerçek tablolarda, gerçek sütunlarda durur, (3) aynı anda gelen iki müşteri, iki ayrı
sunucu sürecinden gelse bile, kuralı bozamaz (D-6: bir üreticinin tek süren ödemesi)."""
import sqlite3
import threading

import pytest
from fastapi.testclient import TestClient

from fistik.api.uygulama import uygulama_olustur

ALI = "U-2026-000001"
MUH = {"Authorization": "Bearer MUHASEBE"}


@pytest.fixture
def vt(tmp_path, monkeypatch):
    yol = str(tmp_path / "fistik.db")
    monkeypatch.setenv("FISTIK_VERITABANI", yol)
    monkeypatch.setenv("FISTIK_ORNEK_VERI", "1")
    return yol


def sunucu() -> TestClient:
    """Aynı veritabanı dosyasına bağlanan yeni bir sunucu süreci gibi davranır."""
    return TestClient(uygulama_olustur(test_modu=True))


def test_VT_veri_sunucu_yeniden_acilinca_kalir(vt):
    ilk = sunucu()
    assert ilk.get("/api/v1/vitrin").json()["istatistik"]["teslimat"] == 5
    ilk.post("/api/v1/odemeler", json={"ureticiId": ALI}, headers=MUH)
    del ilk                                            # sunucu kapandı
    yeni = sunucu()                                    # yeniden açıldı: örnek veri yeniden yüklenmez
    v = yeni.get("/api/v1/vitrin").json()["istatistik"]
    assert v == {"teslimat": 5, "kg": v["kg"], "uretici": 3}
    o = yeni.get("/api/v1/odemeler", headers=MUH).json()
    assert len(o) == 1 and o[0]["ureticiId"] == ALI and o[0]["durum"] == "HAZIRLANDI"


def test_VT_kayitlar_gercek_tablolarda(vt):
    sunucu()
    b = sqlite3.connect(vt)
    tablolar = {r[0] for r in b.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert {"uretici", "teslimat", "fiyat", "avans", "odeme", "duzeltme", "stok_cikisi",
            "parametre", "islem_gunlugu", "sayac", "sezon"} <= tablolar
    assert b.execute("SELECT ad, soyad FROM uretici WHERE id = ?", (ALI,)).fetchone() == ("Ali", "Yılmaz")
    # Ali'nin sabahki teslimatı: 1.000,0 kg brüt, 20 çuval; ağırlık 0,1 kg biriminde tam sayı (ADR-004)
    brut, dara, net, durum = b.execute(
        "SELECT brut, dara, net, durum FROM teslimat WHERE uretici_id = ? ORDER BY rowid LIMIT 1", (ALI,)).fetchone()
    assert (brut, dara, net, durum) == (10000, 100, 9900, "SINIFLANDIRILDI")
    sutun = {r[1]: r[2] for r in b.execute("PRAGMA table_info(teslimat)")}
    assert sutun["brut"] == "INTEGER" and sutun["durum"] == "TEXT"
    assert b.execute("SELECT tutar FROM avans WHERE uretici_id = ?", (ALI,)).fetchone() == (10000000,)  # kuruş


def test_VT_yabanci_anahtar_kayitsiz_ureticiyi_reddeder(vt):
    sunucu()
    b = sqlite3.connect(vt)
    b.execute("PRAGMA foreign_keys = ON")
    with pytest.raises(sqlite3.IntegrityError):
        b.execute("INSERT INTO avans (id, uretici_id, tutar, an, durum) VALUES ('A-x', 'U-yok', 1, '', 'VERILDI')")


@pytest.mark.parametrize("n", [2, 6])
def test_VT_iki_sunucudan_ayni_anda_odeme_tek_odeme(vt, n):
    """Aynı anda n müşteri, n AYRI sunucu sürecinden (aynı veritabanına) 'ödeme hazırla' der.
    Süreçler arasında ortak bir kilit yok; yalnızca veritabanının işlem kilidi var."""
    sunucu()                                           # örnek veri: Ali'nin ödenmemiş hakedişi var
    istemciler = [sunucu() for _ in range(n)]
    baslat = threading.Barrier(n)
    sonuc: list[int] = []

    def dene(c):
        baslat.wait()
        sonuc.append(c.post("/api/v1/odemeler", json={"ureticiId": ALI}, headers=MUH).status_code)

    ipler = [threading.Thread(target=dene, args=(c,)) for c in istemciler]
    for t in ipler:
        t.start()
    for t in ipler:
        t.join()
    assert sorted(sonuc) == [201] + [409] * (n - 1)
    b = sqlite3.connect(vt)
    assert b.execute("SELECT COUNT(*) FROM odeme WHERE uretici_id = ? AND durum = 'HAZIRLANDI'", (ALI,)).fetchone() == (1,)


def test_VT_ikinci_sunucu_birincinin_yazdigini_gorur(vt):
    a, b = sunucu(), sunucu()
    assert a.post("/api/v1/odemeler", json={"ureticiId": ALI}, headers=MUH).status_code == 201
    r = b.post("/api/v1/odemeler", json={"ureticiId": ALI}, headers=MUH)   # B, A'nın ödemesini görür
    assert r.status_code == 409


def test_VT_reddedilen_islem_veritabanini_bozmaz(vt):
    c = sunucu()
    once = sqlite3.connect(vt).execute("SELECT COUNT(*) FROM avans").fetchone()
    r = c.post("/api/v1/avanslar", json={"ureticiId": ALI, "tutar": "999999999.00"},
               headers={"Authorization": "Bearer YONETICI"})
    assert r.status_code == 422
    assert sqlite3.connect(vt).execute("SELECT COUNT(*) FROM avans").fetchone() == once
