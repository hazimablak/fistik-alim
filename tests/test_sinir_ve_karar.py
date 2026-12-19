"""T-SB · Sınır değer analizi (16 test) ve T-KT · Karar tabloları (9 test)."""
import pytest


def _olc(api, brut, cuval, citlak, nem, vergi="MUSTAHSIL"):
    uid = api.kur(vergi)
    api.saat("2026-09-15T10:00:00")
    tid = api.tart(uid, brut, cuval).json["teslimatId"]
    return api.siniflandir(tid, citlak, nem).json


# ---- T-SB: Sınır örnekleri tablosu ----

@pytest.mark.parametrize("citlak,sinif", [("74.99", "C"), ("75.00", "B"), ("84.99", "B"), ("85.00", "A")])
def test_SB_sinif_siniri(api, citlak, sinif):
    assert _olc(api, "100.0", 0, citlak, "7.0")["sinif"] == sinif


@pytest.mark.parametrize("nem,kesinti", [("7.0", "0.0"), ("7.1", "1.0"), ("15.0", "79.2")])
def test_SB_nem_kesintisi(api, nem, kesinti):  # net 990,0 kg
    assert _olc(api, "1000.0", 20, "88", nem)["nemKesintisiKg"] == kesinti


def test_SB_nem_red_siniri(api):
    assert _olc(api, "1000.0", 20, "88", "15.1")["durum"] == "REDDEDILDI"


@pytest.mark.parametrize("brut,gecerli", [("0.0", False), ("0.1", True), ("30000.0", True), ("30000.1", False)])
def test_SB_brut_agirlik(api, brut, gecerli):
    uid = api.kur()
    r = api.tart(uid, brut, 0)
    assert (r.status == 201) if gecerli else (r.status, r.hata) == (422, "GECERSIZ_AGIRLIK")


@pytest.mark.parametrize("tartim,fiyat", [("2026-09-15T09:59:59", "400.00"), ("2026-09-15T10:00:00", "410.00")])
def test_SB_gecerli_fiyat_ani(api, tartim, fiyat):
    uid = api.kur()
    api.saat("2026-09-15T09:00:00")
    api.fiyat("A", "410.00", "2026-09-15T10:00:00")
    api.saat(tartim)
    tid = api.tart(uid, "100.0", 0).json["teslimatId"]
    assert api.siniflandir(tid, "88", "7").json["birimFiyat"] == fiyat


@pytest.mark.parametrize("tutar,gecerli", [("187830.72", True), ("187830.73", False)])
def test_SB_avans_limiti(api, tutar, gecerli):
    uid, _ = api.ac10()
    r = api.avans(uid, tutar)
    assert (r.status == 201) if gecerli else (r.hata == "AVANS_LIMIT_ASIMI")


# ---- T-KT: Karar tabloları ----

@pytest.mark.parametrize("nem,citlak,sonuc", [
    ("15.1", "95", "REDDEDILDI"),  # KT-1 satır 1
    ("7.0", "85.00", "A"),         # satır 2
    ("7.0", "80.00", "B"),         # satır 3
    ("7.0", "74.99", "C"),         # satır 4
])
def test_KT1_teslimatin_sonucu(api, nem, citlak, sonuc):
    j = _olc(api, "100.0", 0, citlak, nem)
    assert (j["durum"] if sonuc == "REDDEDILDI" else j["sinif"]) == sonuc


@pytest.mark.parametrize("vergi,kesintiler,hakedis", [
    ("MUSTAHSIL", {"stopaj": "7761.60", "borsa": "776.16", "bagkur": "3880.80"}, "375661.44"),  # KT-2 satır 1
    ("FATURALI", {"stopaj": "0.00", "borsa": "776.16", "bagkur": "0.00"}, "387303.84"),         # satır 2
])
def test_KT2_kesintiler(api, vergi, kesintiler, hakedis):
    j = _olc(api, "1000.0", 20, "88.00", "9.0", vergi)
    assert (j["kesintiler"], j["hakedis"]) == (kesintiler, hakedis)


def test_KT3_satir1_tartim_fiyati(api):
    assert _olc(api, "100.0", 0, "88", "7")["birimFiyat"] == "400.00"


def test_KT3_satir2_sonraki_degisiklik_etkilemez(api):
    uid = api.kur()
    api.saat("2026-09-15T10:00:00")
    tid = api.tart(uid, "100.0", 0).json["teslimatId"]
    api.saat("2026-09-15T10:30:00")
    api.fiyat("A", "450.00", "2026-09-15T11:00:00")
    api.saat("2026-09-15T12:00:00")
    assert api.siniflandir(tid, "88", "7").json["birimFiyat"] == "400.00"


def test_KT3_satir3_fiyat_yok(api):
    uid = api.kur(fiyatlar=False)
    api.saat("2026-09-15T10:00:00")
    tid = api.tart(uid, "100.0", 0).json["teslimatId"]
    assert api.siniflandir(tid, "88", "7").hata == "FIYAT_TANIMSIZ"
