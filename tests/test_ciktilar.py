"""T-ÇK · Çıktılar (K-21, AC-53…AC-58): PDF ve CSV belgeleri.

Testler belgeyi API'den indirir ve kullanıcının okuyacağı gibi okur: PDF'in metni, CSV'nin satırları.
Beklenen rakamlar spesifikasyondaki AC-10 ve AC-30 örneklerindendir."""
import csv
import io

import pytest
from pypdf import PdfReader

TURLER = ["ureticiler", "teslimatlar", "odemeler", "avanslar", "stok", "fiyatlar", "islem-gunlugu", "gunluk-alim", "borsa-tescil"]


def indir(api, tur, rol="YONETICI", bicim="pdf", **p):
    h = {"Authorization": f"Bearer {rol}"} if rol else {}
    return api.c.get(f"/api/v1/ciktilar/{tur}", params={"bicim": bicim, **p}, headers=h)


def metin(r) -> str:
    assert r.status_code == 200, r.text
    assert r.headers["content-type"] == "application/pdf" and r.content.startswith(b"%PDF")
    return " ".join(" ".join(s.extract_text() for s in PdfReader(io.BytesIO(r.content)).pages).split())


def tablo(r) -> list[list[str]]:
    assert r.status_code == 200, r.text
    return list(csv.reader(io.StringIO(r.content.decode("utf-8-sig")), delimiter=";"))


def olculmus(api, vergi="MUSTAHSIL"):
    uid = api.kur(vergi)
    api.saat("2026-09-15T10:00:00")
    tid = api.tart(uid, "1000.0", 20).json["teslimatId"]
    assert api.siniflandir(tid, "88.00", "9.0").status == 200
    return uid, tid


def odenmis(api, vergi="MUSTAHSIL", avans=None):
    uid, tid = olculmus(api, vergi)
    if avans:
        assert api.avans(uid, avans).status == 201
    oid = api.odeme_hazirla(uid).json["odemeId"]
    api.odeme_onay(oid)
    api.banka(oid, True)
    return uid, tid, oid


def test_AC53_mustahsil_makbuzu_kesintileri_avansi_ve_odeneni_gosterir(api):
    _, _, oid = odenmis(api, avans="100000.00")
    m = metin(indir(api, "makbuz", "MUHASEBE", kimlik=oid))
    for beklenen in ("Müstahsil makbuzu", "Ali Yılmaz", "388.080,00", "7.761,60", "776,16", "3.880,80", "375.661,44",
                     "-100.000,00", "275.661,44", "yerine geçmez"):
        assert beklenen in m, beklenen


def test_AC54_tamamlanmamis_odemenin_makbuzu_alinamaz(api):
    uid, _ = olculmus(api)
    oid = api.odeme_hazirla(uid).json["odemeId"]
    r = indir(api, "makbuz", kimlik=oid)
    assert (r.status_code, r.json()["hata"]) == (409, "GECERSIZ_DURUM")
    api.odeme_onay(oid)
    assert indir(api, "makbuz", kimlik=oid).status_code == 409


def test_AC55_uretici_yalniz_kendi_belgesini_alir(api):
    uid, tid, oid = odenmis(api)
    baska = api.kur(tckn="22345678901", ad="Veli", fiyatlar=False)
    for tur, k in (("kantar-fisi", tid), ("makbuz", oid), ("dokum", uid)):
        assert indir(api, tur, f"URETICI:{uid}", kimlik=k).status_code == 200
        r = indir(api, tur, f"URETICI:{baska}", kimlik=k)
        assert (r.status_code, r.json()["hata"]) == (403, "YETKI_YOK"), tur


def test_AC56_kullanici_listesini_yalniz_admin_alir_parola_gorunmez(api):
    m = metin(indir(api, "kullanicilar", "ADMIN"))
    assert "Hasan Öztürk" in m and "Kantarcı" in m
    assert "kantar2026" not in m
    for rol in ("KANTARCI", "EKSPER", "MUHASEBE", "YONETICI"):
        assert indir(api, "kullanicilar", rol).status_code == 403


def test_AC57_listelerde_tckn_maskeli(api):
    uid, tid = olculmus(api)
    for tur, k in (("ureticiler", ""), ("dokum", uid), ("kantar-fisi", tid)):
        m = metin(indir(api, tur, kimlik=k))
        assert "123*****901" in m and "12345678901" not in m, tur
    assert "12345678901" not in indir(api, "ureticiler", bicim="csv").text


def test_AC58_csv_turkce_excel_bicimi(api):
    olculmus(api)
    r = indir(api, "teslimatlar", bicim="csv")
    assert r.content.startswith(b"\xef\xbb\xbf")          # BOM: Excel ğ, ş harflerini doğru açar
    baslik, satir = tablo(r)
    s = dict(zip(baslik, satir, strict=True))
    assert (s["Üretici"], s["Net kg"], s["Hakediş TL"], s["Durum"]) == ("Ali Yılmaz", "990,0", "375661,44", "Sınıflandırıldı")


def test_CK_faturali_uretici_icin_makbuz_degil_odeme_belgesi(api):
    _, _, oid = odenmis(api, "FATURALI")
    r = indir(api, "makbuz", kimlik=oid)
    m = metin(r)
    assert "Alım ödeme belgesi" in m and "faturayı üretici keser" in m
    assert f"odeme-belgesi-{oid}.pdf" in r.headers["content-disposition"]


def test_CK_csv_formul_gibi_baslayan_ad_etkisiz(api):
    api.kur(ad="=1+1")
    assert "'=1+1" in tablo(indir(api, "ureticiler", bicim="csv"))[1][1]


@pytest.mark.parametrize("bicim", ["pdf", "csv"])
@pytest.mark.parametrize("tur", TURLER)
def test_CK_her_cikti_bos_ve_dolu_sistemde_alinir(api, tur, bicim):
    assert indir(api, tur, bicim=bicim).status_code == 200
    odenmis(api)
    r = indir(api, tur, bicim=bicim)
    assert r.status_code == 200 and "attachment" in r.headers["content-disposition"]


@pytest.mark.parametrize("tur,rol,p,beklenen", [
    ("teslimatlar", None, {}, 401), ("teslimatlar", "BANKA", {}, 403), ("odemeler", "URETICI:U-1", {}, 403),
    ("gunluk-alim", "KANTARCI", {}, 403), ("islem-gunlugu", "EKSPER", {}, 403), ("yok", "YONETICI", {}, 404),
    ("teslimatlar", "YONETICI", {"bicim": "exe"}, 400), ("gunluk-alim", "YONETICI", {"tarih": "dün"}, 400),
    ("makbuz", "YONETICI", {"kimlik": "O-yok"}, 404), ("kantar-fisi", "YONETICI", {"kimlik": "T-yok"}, 404)])
def test_CK_yetkisiz_ve_gecersiz_istek(api, tur, rol, p, beklenen):
    assert indir(api, tur, rol, **p).status_code == beklenen


def test_CK_uzun_liste_cok_sayfaya_bolunur(api):
    uid = api.kur()
    for i in range(45):
        assert api.tart(uid, f"{100 + i}.0", 0).status == 201
    r = indir(api, "teslimatlar")
    assert len(PdfReader(io.BytesIO(r.content)).pages) >= 2
    m = metin(r)
    assert "F-2026-000001" in m and "F-2026-000045" in m


def test_CK_cikti_almak_kaydi_degistirmez(api):
    _, tid, oid = odenmis(api)
    once = api.istek("GET", "/arayuz/ozet", "YONETICI").json
    indir(api, "makbuz", kimlik=oid)
    indir(api, "kantar-fisi", kimlik=tid)
    assert api.istek("GET", "/arayuz/ozet", "YONETICI").json == once
