"""T-KAPI: site kapısı. FISTIK_SITE_SIFRE tanımlıyken site yalnız şifreyi bilene açılır."""
from fastapi.testclient import TestClient

from fistik.api.uygulama import uygulama_olustur

SIFRE = "deneme-sifre-123"


def _istemci(monkeypatch, sifre=SIFRE, ornek="0"):
    if sifre:
        monkeypatch.setenv("FISTIK_SITE_SIFRE", sifre)
    else:
        monkeypatch.delenv("FISTIK_SITE_SIFRE", raising=False)
    monkeypatch.setenv("FISTIK_ORNEK_VERI", ornek)
    return TestClient(uygulama_olustur(test_modu=True))


def test_kapi_sifresiz_ana_sayfayi_kapatir(monkeypatch):
    c = _istemci(monkeypatch)
    r = c.get("/")
    assert r.status_code == 401 and "Site şifresi" in r.text


def test_kapi_api_de_kapali(monkeypatch):
    c = _istemci(monkeypatch)
    r = c.get("/api/v1/stok", headers={"Authorization": "Bearer YONETICI"})
    assert r.status_code == 401 and r.json()["hata"] == "SITE_KAPALI"


def test_kapi_saglik_denetimi_acik(monkeypatch):
    assert _istemci(monkeypatch).get("/api/v1/saat").status_code == 200


def test_kapi_yanlis_sifre(monkeypatch):
    c = _istemci(monkeypatch)
    r = c.post("/kapi", data={"sifre": "yanlis"}, follow_redirects=False)
    assert r.status_code == 401 and "yanlış" in r.text
    assert c.get("/").status_code == 401


def test_kapi_dogru_sifre_cihazi_hatirlar(monkeypatch):
    c = _istemci(monkeypatch)
    r = c.post("/kapi", data={"sifre": SIFRE}, follow_redirects=False)
    assert r.status_code == 303 and "fistik_kapi" in r.headers["set-cookie"]
    assert c.get("/").status_code == 200
    assert c.get("/api/v1/stok", headers={"Authorization": "Bearer YONETICI"}).status_code == 200


def test_kapi_sahte_cerez_gecmez(monkeypatch):
    c = _istemci(monkeypatch)
    c.cookies.set("fistik_kapi", "uydurma")
    assert c.get("/").status_code == 401


def test_kapi_tanimsizsa_site_acik(monkeypatch):
    assert _istemci(monkeypatch, sifre=None).get("/").status_code == 200


def test_kapi_ornek_veri_yuklemesini_engellemez(monkeypatch):
    c = _istemci(monkeypatch, ornek="1")
    c.post("/kapi", data={"sifre": SIFRE})
    r = c.get("/api/v1/ureticiler?tckn=", headers={"Authorization": "Bearer YONETICI"})
    vit = c.get("/api/v1/arayuz/ozet", headers={"Authorization": "Bearer YONETICI"})
    assert vit.status_code == 200 and len(vit.json().get("ureticiler", [])) == 3, r.text
