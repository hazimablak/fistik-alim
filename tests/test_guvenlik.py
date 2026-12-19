"""T-GÜV · Kimlik doğrulama ve oturum (Hafta 15: güvenlik ve sorumluluk).

Parola düz metin tutulmaz (PBKDF2); 5 hatalı denemede hesap kilitlenir; oturum
tokenı imzalıdır; üretim modunda rol tokenları kabul edilmez."""
import os

import pytest
from fastapi.testclient import TestClient

from fistik.api.uygulama import uygulama_olustur
from fistik.baglastiricilar import kullanicilar


def giris(api, kullanici, parola):
    return api.istek("POST", "/oturum", None, json={"kullaniciAdi": kullanici, "parola": parola})


def test_GUV_dogru_parola_token_verir_ve_gunluge_ad_yazar(api):
    uid = api.kur()
    r = giris(api, "hasan", "kantar2026")
    assert r.status == 200 and r.json["kullanici"]["rol"] == "KANTARCI"
    tok = r.json["token"]
    api.saat("2026-09-15T10:00:00")
    assert api.tart(uid, "100.0", 0, rol=tok).status == 201
    son = api.istek("GET", "/kayitlar", "YONETICI").json[0]
    assert (son["olay"], son["kisi"]) == ("Tartım", "Hasan Öztürk")
    assert api.istek("GET", "/oturum", tok).json["rol"] == "KANTARCI"
    assert api.fiyat("A", "410", rol=tok).hata == "YETKI_YOK"


@pytest.mark.parametrize("kullanici,parola", [("hasan", "yanlis"), ("hasan", ""), ("yok", "kantar2026"), ("HASAN ", "x")])
def test_GUV_yanlis_giris_ayni_hatayi_verir(api, kullanici, parola):
    r = giris(api, kullanici, parola)
    assert (r.status, r.hata) == (401, "HATALI_GIRIS")


def test_GUV_bes_hatali_denemede_hesap_kilitlenir(api):
    for _ in range(5):
        assert giris(api, "zeynep", "yanlis").status == 401
    r = giris(api, "zeynep", "kalite2026")   # doğru parola bile kilit süresince reddedilir
    assert (r.status, r.hata) == (423, "HESAP_KILITLI")
    assert giris(api, "fatma", "yonetim2026").status == 200   # kilit yalnızca o hesabı etkiler


def test_GUV_degistirilmis_token_reddedilir(api):
    tok = giris(api, "murat", "muhasebe2026").json["token"]
    v, imza = tok.split(".")[1:]
    sahte = "S." + v[:-2] + ("AA" if not v.endswith("AA") else "BB") + "." + imza
    assert api.istek("GET", "/stok", sahte).hata == "OTURUM_GECERSIZ"
    assert api.istek("GET", "/stok", tok + "0").hata == "OTURUM_GECERSIZ"


def test_GUV_uretici_yalniz_kendi_dokumunu_gorur(api):
    ali = api.kur()
    veli = api.kur(tckn="23456789012", ad="Veli")
    r = api.istek("POST", "/oturum/uretici", None, json={"tckn": "12345678901", "telefonSon4": "0001"})
    assert r.status == 200
    tok = r.json["token"]
    assert api.dokum(ali, rol=tok).status == 200
    assert api.dokum(veli, rol=tok).hata == "YETKI_YOK"
    yanlis = api.istek("POST", "/oturum/uretici", None, json={"tckn": "12345678901", "telefonSon4": "9999"})
    assert yanlis.hata == "HATALI_GIRIS"


def test_GUV_parolalar_duz_metin_tutulmaz():
    for _ad, _rol, tuz, oz in kullanicilar.KULLANICILAR.values():
        assert len(oz) == 64 and len(tuz) == 32
    k = kullanicilar.KULLANICILAR["hasan"]
    assert kullanicilar.parola_ozeti("kantar2026", k[2]) == k[3]
    assert "kantar2026" not in open(kullanicilar.__file__, encoding="utf-8").read().split('"""')[2]


@pytest.mark.skipif(bool(os.environ.get("FISTIK_URL")), reason="üretim modu süreç içinde denenir")
def test_GUV_uretim_modunda_rol_tokenlari_kapali():
    c = TestClient(uygulama_olustur(test_modu=False))
    for tok in ("YONETICI", "KISI:fatma", "URETICI:U-2026-000001", "BANKA"):
        r = c.get("/api/v1/stok", headers={"Authorization": f"Bearer {tok}"})
        assert (r.status_code, r.json()["hata"]) == (401, "KIMLIK_YOK"), tok
    assert c.post("/_test/sifirla").status_code == 404
    tok = c.post("/api/v1/oturum", json={"kullaniciAdi": "fatma", "parola": "yonetim2026"}).json()["token"]
    assert c.get("/api/v1/stok", headers={"Authorization": f"Bearer {tok}"}).status_code == 200
