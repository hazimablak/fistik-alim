"""T-ORN · Gösterim sunucusunun açılışta yüklediği örnek veri.

Canlı sunucu uyuyup uyanınca bellek sıfırlanır; FISTIK_ORNEK_VERI=1 iken sunucu
açılışta örnek veriyi kendisi yükler. Adımlar gerçek REST API'den geçtiği için
kurallardan biri değişip bir adım reddedilirse bu test kırılır."""
from fastapi.testclient import TestClient

from fistik.api import ornek_veri
from fistik.api.uygulama import uygulama_olustur


def test_ORN_sunucu_acilista_ornek_veriyi_yukler(monkeypatch):
    monkeypatch.setenv("FISTIK_ORNEK_VERI", "1")
    c = TestClient(uygulama_olustur(test_modu=True))
    v = c.get("/api/v1/vitrin").json()
    assert v["istatistik"] == {"teslimat": 5, "kg": v["istatistik"]["kg"], "uretici": 3}
    assert {f["sinif"] for f in v["fiyatlar"]} == {"A", "B", "C"}
    t = c.get("/api/v1/teslimatlar", headers={"Authorization": "Bearer YONETICI"}).json()
    assert [x["durum"] for x in t].count("SINIFLANDIRILDI") == 2 and [x["durum"] for x in t].count("REDDEDILDI") == 1
    assert c.get("/api/v1/saat").json()["an"].startswith("2026-09-15T13:00:00")
    assert len(ornek_veri.ADIMLAR) == 16


def test_ORN_uretim_modunda_ornek_veri_yuklenmez(monkeypatch):
    monkeypatch.setenv("FISTIK_ORNEK_VERI", "1")
    c = TestClient(uygulama_olustur(test_modu=False))
    assert c.get("/api/v1/vitrin").json()["istatistik"]["teslimat"] == 0
