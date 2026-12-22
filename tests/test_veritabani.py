"""T-VT · Veritabanı bağdaştırıcıları: SQLite ve PostgreSQL (ADR-008).

FISTIK_VERITABANI bir dosya yolu ise SQLite, postgresql:// adresi ise PostgreSQL (ör. Neon) kullanılır.
Bu testler üç şeyi gösterir: (1) veri sunucu kapanıp açılınca kaybolmaz, (2) kayıtlar
gerçek tablolarda, gerçek sütunlarda durur, (3) aynı anda gelen iki müşteri, iki ayrı
sunucu sürecinden gelse bile, kuralı bozamaz (D-6: bir üreticinin tek süren ödemesi)."""
import os
import sqlite3
import threading

import pytest
from fastapi.testclient import TestClient

from fistik.api.uygulama import uygulama_olustur

ALI = "U-2026-000001"
MUH = {"Authorization": "Bearer MUHASEBE"}
YON = {"Authorization": "Bearer YONETICI"}


TABLOLAR = ("stok_cikisi", "duzeltme", "odeme", "avans", "fiyat", "teslimat", "parametre", "uretici",
            "islem_gunlugu", "sayac", "sezon")


@pytest.fixture(params=["sqlite", "postgres"])
def vt(request, tmp_path, monkeypatch):
    """İki veritabanında da aynı testler: SQLite dosyası ve PostgreSQL sunucusu (ör. Neon).
    PostgreSQL testleri FISTIK_TEST_PG=postgresql://... verilince çalışır (CI'da yerel sunucu)."""
    if request.param == "sqlite":
        adres = str(tmp_path / "fistik.db")
    else:
        adres = os.environ.get("FISTIK_TEST_PG", "")
        if not adres:
            pytest.skip("FISTIK_TEST_PG verilmedi")
        import psycopg
        with psycopg.connect(adres, autocommit=True) as b:
            for t in TABLOLAR:
                b.execute(f"DROP TABLE IF EXISTS {t} CASCADE")
    monkeypatch.setenv("FISTIK_VERITABANI", adres)
    monkeypatch.setenv("FISTIK_ORNEK_VERI", "1")
    return adres


def sorgu(vt: str, sql: str, p=()) -> list[tuple]:
    """Veritabanına uygulamayı aşarak doğrudan bakar (SQLite ya da PostgreSQL)."""
    if vt.startswith("postgres"):
        import psycopg
        with psycopg.connect(vt) as b:
            return b.execute(sql.replace("?", "%s"), p).fetchall()
    b = sqlite3.connect(vt)
    try:
        return b.execute(sql, p).fetchall()
    finally:
        b.close()


def yaz(vt: str, sql: str) -> None:
    if vt.startswith("postgres"):
        import psycopg
        with psycopg.connect(vt, autocommit=True) as b:
            b.execute(sql)
        return
    b = sqlite3.connect(vt)
    b.execute(sql)
    b.commit()
    b.close()


def sunucu() -> TestClient:
    """Aynı veritabanına bağlanan yeni bir sunucu süreci gibi davranır."""
    return TestClient(uygulama_olustur(test_modu=True))


def test_VT_veri_sunucu_yeniden_acilinca_kalir(vt):
    ilk = sunucu()
    assert ilk.get("/api/v1/vitrin").json()["istatistik"]["teslimat"] == 5
    ilk.post("/api/v1/odemeler", json={"ureticiId": ALI}, headers=MUH)
    del ilk                                            # sunucu kapandı
    yeni = sunucu()                                    # yeniden açıldı: örnek veri yeniden yüklenmez
    v = yeni.get("/api/v1/vitrin").json()["istatistik"]
    assert v == {"teslimat": 5, "kg": v["kg"], "uretici": 3}
    assert yeni.get("/api/v1/saat").json()["an"].startswith("2026-09-15T13:00:00")   # gün kaldığı yerden sürer
    o = yeni.get("/api/v1/odemeler", headers=MUH).json()
    assert len(o) == 1 and o[0]["ureticiId"] == ALI and o[0]["durum"] == "HAZIRLANDI"


def test_VT_kayitlar_gercek_tablolarda(vt):
    sunucu()
    if vt.startswith("postgres"):
        tablolar = {r[0] for r in sorgu(vt, "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'")}
        sutun = dict(sorgu(vt, "SELECT column_name, data_type FROM information_schema.columns WHERE table_name = 'teslimat'"))
        assert sutun["brut"] == "bigint" and sutun["durum"] == "text"
    else:
        tablolar = {r[0] for r in sorgu(vt, "SELECT name FROM sqlite_master WHERE type='table'")}
        sutun = {r[1]: r[2] for r in sorgu(vt, "PRAGMA table_info(teslimat)")}
        assert sutun["brut"] == "INTEGER" and sutun["durum"] == "TEXT"
    assert set(TABLOLAR) <= tablolar
    assert sorgu(vt, "SELECT ad, soyad FROM uretici WHERE id = ?", (ALI,)) == [("Ali", "Yılmaz")]
    # Ali'nin sabahki teslimatı: 1.000,0 kg brüt, 20 çuval; ağırlık 0,1 kg biriminde tam sayı (ADR-004)
    assert sorgu(vt, "SELECT brut, dara, net, durum FROM teslimat WHERE uretici_id = ? ORDER BY _sira LIMIT 1",
                 (ALI,)) == [(10000, 100, 9900, "SINIFLANDIRILDI")]
    assert sorgu(vt, "SELECT tutar FROM avans WHERE uretici_id = ?", (ALI,)) == [(10000000,)]   # kuruş


def test_VT_yabanci_anahtar_kayitsiz_ureticiyi_reddeder(vt):
    sunucu()
    with pytest.raises(Exception, match="(?i)foreign key"):
        if vt.startswith("postgres"):
            sorgu(vt, "INSERT INTO avans (id, uretici_id, tutar, an, durum) VALUES ('A-x', 'U-yok', 1, '', 'VERILDI')")
        else:
            b = sqlite3.connect(vt)
            b.execute("PRAGMA foreign_keys = ON")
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
    assert sorgu(vt, "SELECT COUNT(*) FROM odeme WHERE uretici_id = ? AND durum = 'HAZIRLANDI'", (ALI,)) == [(1,)]


def test_VT_ikinci_sunucu_birincinin_yazdigini_gorur(vt):
    a, b = sunucu(), sunucu()
    assert a.post("/api/v1/odemeler", json={"ureticiId": ALI}, headers=MUH).status_code == 201
    r = b.post("/api/v1/odemeler", json={"ureticiId": ALI}, headers=MUH)   # B, A'nın ödemesini görür
    assert r.status_code == 409


def test_VT_reddedilen_islem_veritabanini_bozmaz(vt):
    c = sunucu()
    once = sorgu(vt, "SELECT COUNT(*) FROM avans")
    r = c.post("/api/v1/avanslar", json={"ureticiId": ALI, "tutar": "999999999.00"},
               headers={"Authorization": "Bearer YONETICI"})
    assert r.status_code == 422
    assert sorgu(vt, "SELECT COUNT(*) FROM avans") == once


def test_VT_eski_veritabanina_yeni_sutunlar_eklenir_kayit_kaybolmaz(vt):
    """Canlıdaki veritabanı satış alanlarından (alici, birim_fiyat, tutar) önce kurulmuş olabilir."""
    ilk = sunucu()
    ilk.post("/api/v1/stok/cikislar", json={"sinif": "A", "kg": "100.0", "neden": "SATIS"}, headers=YON)
    for s in ("alici", "birim_fiyat", "tutar"):
        yaz(vt, f"ALTER TABLE stok_cikisi DROP COLUMN {s}")
    yeni = sunucu()
    c = yeni.get("/api/v1/stok/cikislar", headers=YON).json()
    assert [(x["kg"], x["alici"]) for x in c] == [("100.0", None), ("200.0", None)]
    r = yeni.post("/api/v1/stok/cikislar", headers=YON,
                  json={"sinif": "A", "kg": "10.0", "neden": "SATIS", "alici": "Selim", "satisTlKg": "500"})
    assert r.status_code == 201
    assert sorgu(vt, "SELECT alici, tutar FROM stok_cikisi WHERE alici = ?", ("Selim",)) == [("Selim", 500000)]
