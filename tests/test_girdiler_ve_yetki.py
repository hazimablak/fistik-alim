"""T-DS · Denklik sınıfları: geçersiz girdi sınıfları (24 test),
T-YUV · Yuvarlama (4 test), T-YET · Yetki (15 test)."""
import pytest

GECERLI = dict(ad="Ali", soyad="Yılmaz", tckn="12345678901", telefon="0555 000 00 01",
               iban="TR" + "1" * 24, vergiDurumu="MUSTAHSIL")


@pytest.mark.parametrize("alan,deger,kod", [
    ("tckn", "", "GECERSIZ_TCKN"),
    ("tckn", "1234567890", "GECERSIZ_TCKN"),        # 10 hane
    ("tckn", "123456789012", "GECERSIZ_TCKN"),      # 12 hane
    ("tckn", "12345abc901", "GECERSIZ_TCKN"),       # harf
    ("tckn", "02345678901", "GECERSIZ_TCKN"),       # 0 ile başlıyor
    ("iban", "", "GECERSIZ_IBAN"),
    ("iban", "DE" + "1" * 24, "GECERSIZ_IBAN"),     # TR yok
    ("iban", "TR" + "1" * 23, "GECERSIZ_IBAN"),     # 23 rakam
    ("iban", "TR" + "1" * 25, "GECERSIZ_IBAN"),     # 25 rakam
    ("iban", "TR" + "1" * 23 + "X", "GECERSIZ_IBAN"),
    ("vergiDurumu", "KOOPERATIF", "GECERSIZ_ISTEK"),
    ("ad", "", "GECERSIZ_ISTEK"),
])
def test_DS_uretici_kaydi(api, alan, deger, kod):
    r = api.uretici_kaydet(**{**GECERLI, alan: deger})
    assert r.hata == kod and r.status in (400, 422)


@pytest.mark.parametrize("brut,cuval,kod", [
    ("abc", 0, "GECERSIZ_AGIRLIK"), ("-5.0", 0, "GECERSIZ_AGIRLIK"), ("", 0, "GECERSIZ_AGIRLIK"),
    ("100.0", -1, "GECERSIZ_ISTEK"), ("100.0", 1.5, "GECERSIZ_ISTEK"), ("100.0", "iki", "GECERSIZ_ISTEK"),
])
def test_DS_tartim(api, brut, cuval, kod):
    uid = api.kur()
    assert api.tart(uid, brut, cuval).hata == kod


@pytest.mark.parametrize("citlak,nem", [("-1", "7"), ("yüksek", "7"), ("88", "nemli"), ("88", "100.1")])
def test_DS_olcum(api, citlak, nem):
    uid = api.kur()
    api.saat("2026-09-15T10:00:00")
    tid = api.tart(uid, "100.0", 0).json["teslimatId"]
    assert api.siniflandir(tid, citlak, nem).hata == "GECERSIZ_OLCUM"


@pytest.mark.parametrize("tutar", ["bin", "-100.00"])
def test_DS_avans_tutari(api, tutar):
    uid, _ = api.ac10()
    assert api.avans(uid, tutar).hata == "GECERSIZ_TUTAR"


# ---- T-YUV: yuvarlama (K-15, ADR-004) ----

@pytest.mark.parametrize("ad,vergi,fiyat,brut,beklenen", [
    ("YUV-1", "MUSTAHSIL", "333.33", "0.1", ("33.33", "0.67", "0.07", "0.33", "32.26")),
    ("YUV-2", "FATURALI", "333.33", "0.1", ("33.33", "0.00", "0.07", "0.00", "33.26")),
    ("YUV-3", "MUSTAHSIL", "12.34", "0.5", ("6.17", "0.12", "0.01", "0.06", "5.98")),
    ("YUV-4", "MUSTAHSIL", "2.50", "0.1", ("0.25", "0.01", "0.00", "0.00", "0.24")),  # 0,005 → 0,01 (yarım yukarı)
])
def test_YUV(api, ad, vergi, fiyat, brut, beklenen):
    uid = api.kur(vergi)
    api.saat("2026-09-15T09:00:00")
    api.fiyat("A", fiyat, "2026-09-15T09:30:00")
    api.saat("2026-09-15T10:00:00")
    tid = api.tart(uid, brut, 0).json["teslimatId"]
    j = api.siniflandir(tid, "88", "7").json
    k = j["kesintiler"]
    assert (j["brutTutar"], k["stopaj"], k["borsa"], k["bagkur"], j["hakedis"]) == beklenen


# ---- T-YET: yetki (K-19) ----

def _yetki_vakalari():
    return [
        ("fiyat-kantarci", lambda a, u, t: a.fiyat("A", "400", rol="KANTARCI")),
        ("fiyat-eksper", lambda a, u, t: a.fiyat("A", "400", rol="EKSPER")),
        ("fiyat-muhasebe", lambda a, u, t: a.fiyat("A", "400", rol="MUHASEBE")),
        ("avans-kantarci", lambda a, u, t: a.avans(u, "10", rol="KANTARCI")),
        ("avans-muhasebe", lambda a, u, t: a.avans(u, "10", rol="MUHASEBE")),
        ("siniflandir-kantarci", lambda a, u, t: a.siniflandir(t, "88", "7", rol="KANTARCI")),
        ("tartim-eksper", lambda a, u, t: a.tart(u, "100", 0, rol="EKSPER")),
        ("odeme-hazirla-yonetici", lambda a, u, t: a.odeme_hazirla(u, rol="YONETICI")),
        ("odeme-onay-muhasebe", lambda a, u, t: a.odeme_onay("O-2026-000001", rol="MUHASEBE")),
        ("duzelt-kantarci", lambda a, u, t: a.duzelt(t, rol="KANTARCI", brutKg="10", gerekce="x")),
        ("iptal-eksper", lambda a, u, t: a.teslimat_iptal(t, rol="EKSPER")),
        ("stok-cikis-muhasebe", lambda a, u, t: a.stok_cikis("A", "1", rol="MUHASEBE")),
        ("rapor-kantarci", lambda a, u, t: a.istek("GET", "/raporlar/gunluk-alim", "KANTARCI", params={"tarih": "2026-09-15"})),
        ("banka-sonucu-muhasebe", lambda a, u, t: a.banka("O-2026-000001", True, rol="MUHASEBE")),
    ]


@pytest.mark.parametrize("ad,cagri", _yetki_vakalari(), ids=[v[0] for v in _yetki_vakalari()])
def test_YET_rol_yetkisi(api, ad, cagri):
    uid = api.kur()
    api.saat("2026-09-15T10:00:00")
    tid = api.tart(uid, "100.0", 0).json["teslimatId"]
    r = cagri(api, uid, tid)
    assert (r.status, r.hata) == (403, "YETKI_YOK")


def test_YET_token_yok(api):
    r = api.istek("GET", "/stok", None)
    assert (r.status, r.hata) == (401, "KIMLIK_YOK")
