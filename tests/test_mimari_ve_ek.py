"""T-ARC · Mimari kural (1 test) ve Ek · eşzamanlılık, sözleşme ve gerileme testleri (17 test)."""
import ast
import re
import threading
from pathlib import Path

import pytest

ALAN = Path(__file__).resolve().parents[1] / "fistik" / "alan"
YASAK_IMPORT = ("fistik.api", "fistik.baglastiricilar", "fastapi", "httpx", "starlette", "sqlalchemy")


def test_ARC_cekirdek_disari_bagimli_degil():
    """ADR-001: iş kuralları bağdaştırıcıları ve web çatısını import etmez."""
    ihlaller = []
    for dosya in ALAN.glob("*.py"):
        for dugum in ast.walk(ast.parse(dosya.read_text(encoding="utf-8"))):
            adlar = [a.name for a in dugum.names] if isinstance(dugum, ast.Import) else \
                [dugum.module or ""] if isinstance(dugum, ast.ImportFrom) else []
            ihlaller += [f"{dosya.name}: {ad}" for ad in adlar if ad.startswith(YASAK_IMPORT)]
    assert ihlaller == []


def ayni_anda(n, f):
    sonuc, ipler = [], [threading.Thread(target=lambda: sonuc.append(f())) for _ in range(n)]
    for i in ipler:
        i.start()
    for i in ipler:
        i.join()
    return sonuc


# ---- Eşzamanlılık (D-6, D-8) ----

@pytest.mark.parametrize("n", [3, 5, 10])
def test_EK_ayni_anda_odeme_hazirla(api, n):
    uid, _ = api.ac10()
    s = [r.status for r in ayni_anda(n, lambda: api.odeme_hazirla(uid))]
    assert s.count(201) == 1 and s.count(409) == n - 1


@pytest.mark.parametrize("n", [2, 5])
def test_EK_ayni_anda_siniflandirma(api, n):
    uid = api.kur()
    api.saat("2026-09-15T10:00:00")
    tid = api.tart(uid, "100.0", 0).json["teslimatId"]
    s = [r.status for r in ayni_anda(n, lambda: api.siniflandir(tid, "88", "7"))]
    assert s.count(200) == 1 and s.count(409) == n - 1


def test_EK_ayni_anda_limite_esit_avans(api):
    uid, _ = api.ac10()
    s = [r.status for r in ayni_anda(2, lambda: api.avans(uid, "187830.72"))]
    assert sorted(s) == [201, 422]


def test_EK_ayni_anda_parcali_avans_limiti_asmaz(api):
    uid, _ = api.ac10()
    r = ayni_anda(5, lambda: api.avans(uid, "50000.00"))
    assert sum(x.status == 201 for x in r) == 3  # 3 × 50.000 ≤ 187.830,72 < 4 × 50.000


def test_EK_ayni_anda_tum_stok_cikisi(api):
    api.ac10()
    s = [r.status for r in ayni_anda(2, lambda: api.stok_cikis("A", "970.2"))]
    assert sorted(s) == [201, 422] and api.stok()["siniflar"]["A"] == "0.0"


def test_EK_ayni_anda_parcali_stok_cikisi(api):
    api.ac10()
    r = ayni_anda(4, lambda: api.stok_cikis("A", "300.0"))
    assert sum(x.status == 201 for x in r) == 3 and api.stok()["siniflar"]["A"] == "70.2"


def test_EK_ayni_anda_itiraz(api):
    _, tid = api.ac10()
    s = [r.status for r in ayni_anda(3, lambda: api.itiraz(tid))]
    assert s.count(200) == 1 and s.count(409) == 2


# ---- Sözleşme ayrıntıları (Hyrum yasası: gözlenebilen davranışlar sabitlenir) ----

def test_EK_teslimat_listesi_en_yeniden_eskiye(api):
    uid = api.kur()
    for saat in ("09:00", "11:00", "10:00"):
        api.saat(f"2026-09-15T{saat}:00")
        api.tart(uid, "100.0", 0)
    zamanlar = [t["tartimAni"] for t in api.istek("GET", "/teslimatlar", "YONETICI").json]
    assert zamanlar == sorted(zamanlar, reverse=True)


def test_EK_odeme_listesi_en_yeniden_eskiye(api):
    uid, _ = api.ac10()
    o1 = api.odeme_hazirla(uid).json["odemeId"]
    api.odeme_iptal(o1)
    o2 = api.odeme_hazirla(uid).json["odemeId"]
    assert [o["odemeId"] for o in api.istek("GET", "/odemeler", "YONETICI").json] == [o2, o1]


def test_EK_hata_govdesi_bicimi(api):
    uid = api.kur()
    r = api.tart(uid, "0.0", 0)
    assert set(r.json) == {"hata", "mesaj", "ayrinti"} and isinstance(r.json["mesaj"], str)


def test_EK_bilinmeyen_teslimat(api):
    r = api.istek("GET", "/teslimatlar/T-2026-999999", "YONETICI")
    assert (r.status, r.hata) == (404, "TESLIMAT_YOK")


def test_EK_ondalik_degerler_metin(api):
    _, tid = api.ac10()
    j = api.teslimat(tid)
    for alan, desen in (("netKg", r"^\d+\.\d$"), ("hakedis", r"^\d+\.\d\d$"), ("birimFiyat", r"^\d+\.\d\d$"),
                        ("citlakOrani", r"^\d+\.\d\d$"), ("nemOrani", r"^\d+\.\d$")):
        assert isinstance(j[alan], str) and re.match(desen, j[alan]), alan
    assert j["tartimAni"].endswith("+03:00")


def test_EK_tartim_anini_sunucu_belirler(api):
    uid = api.kur()
    api.saat("2026-09-15T10:00:00")
    r = api.istek("POST", "/teslimatlar", "KANTARCI",
                  json={"ureticiId": uid, "brutKg": "100.0", "cuvalSayisi": 0, "tartimAni": "2020-01-01T00:00:00"})
    assert r.json["tartimAni"] == "2026-09-15T10:00:00+03:00"


# ---- Gerileme: hata kaynağı analizinden (HKA-01) ----

def test_EK_HKA01_borclu_ureticiye_avans_verilmez(api):
    """Ödenmiş teslimatın değeri düzeltmeyle düşünce üretici borçlanır; bu borç
    kapanmadan yeni teslimatına avans verilirse ödenen hakedişi aşardı (D-1)."""
    uid, tid = api.ac10()
    o = api.odeme_hazirla(uid).json["odemeId"]
    api.odeme_onay(o)
    api.banka(o, True)
    k = api.duzelt(tid, brutKg="500.0", gerekce="yanlış tartım").json["duzeltmeKaydi"]
    assert k["tutar"] == "-189728.00"
    api.saat("2026-09-15T13:00:00")
    t2 = api.tart(uid, "100.0", 0).json["teslimatId"]
    api.siniflandir(t2, "88", "7")
    r = api.avans(uid, "19360.00")
    assert (r.status, r.hata, r.json["ayrinti"]["izinVerilen"]) == (422, "AVANS_LIMIT_ASIMI", "0.00")


def test_EK_uretici_toplu_kayitlari_okuyamaz(api):
    """K-19: üretici yalnızca kendi kayıtlarını görür; toplu okuma uçları kapalı, arayüz
    özeti yalnızca kendi kayıtlarını verir (HKA-06)."""
    ali = api.kur()
    veli = api.kur(tckn="23456789012", ad="Veli")
    api.saat("2026-09-15T10:00:00")
    api.tart(ali, "100.0", 0)
    api.tart(veli, "200.0", 0)
    for yol in ("/kayitlar", "/teslimatlar", "/odemeler"):
        r = api.istek("GET", yol, f"URETICI:{ali}")
        assert (r.status, r.hata) == (403, "YETKI_YOK"), yol
    oz = api.istek("GET", "/arayuz/ozet", f"URETICI:{ali}").json
    assert [u["id"] for u in oz["ureticiler"]] == [ali]
    assert {t["ureticiId"] for t in oz["teslimatlar"]} == {ali} and oz["kayit"] == []
    assert len(api.istek("GET", "/arayuz/ozet", "KANTARCI").json["teslimatlar"]) == 2


def test_EK_vitrin_herkese_acik_ve_kisisel_veri_icermez(api):
    api.kur()
    v = api.istek("GET", "/vitrin").json
    assert set(v) >= {"fiyatlar", "parametreler", "istatistik", "sezon"}
    assert v["istatistik"]["uretici"] == 1 and "12345678901" not in str(v)


def test_EK_HKA07_suren_odemede_avans_verilmez(api):
    """Model denetimiyle bulundu: ödeme sürerken verilen avans o ödemeden düşülmüyordu."""
    uid, _ = api.ac10()
    api.odeme_hazirla(uid)
    api.saat("2026-09-15T12:00:00")
    t2 = api.tart(uid, "500.0", 0).json["teslimatId"]
    api.siniflandir(t2, "88", "7")
    r = api.avans(uid, "1000.00")
    assert (r.status, r.hata) == (409, "ACIK_ODEME_VAR")
    lim = api.istek("GET", "/avanslar/limit", "YONETICI", params={"ureticiId": uid}).json
    assert lim["izinVerilen"] == "0.00"


def test_EK_HKA08_suren_odemede_odenmis_teslimat_duzeltilmez(api):
    """Model denetimiyle bulundu: düzeltmeden doğan borç süren ödemeye yansımıyordu."""
    uid, t1 = api.ac10()
    o1 = api.odeme_hazirla(uid).json["odemeId"]
    api.odeme_onay(o1)
    api.banka(o1, True)
    api.saat("2026-09-15T12:00:00")
    t2 = api.tart(uid, "500.0", 0).json["teslimatId"]
    api.siniflandir(t2, "88", "7")
    o2 = api.odeme_hazirla(uid).json["odemeId"]
    r = api.duzelt(t1, brutKg="100.0", gerekce="kantar ayarı bozuk")
    assert (r.status, r.hata) == (409, "ACIK_ODEME_VAR")
    api.odeme_iptal(o2)
    assert api.duzelt(t1, brutKg="100.0", gerekce="kantar ayarı bozuk").status == 201
    # Yeni ödeme borcu da içerir: 193.600,00 hakediş − 341.510,40 borç (K-17: kalan borç devreder)
    assert api.odeme_hazirla(uid).json["odenecek"] == "-147910.40"


def test_EK_kisi_tokeni_rol_verir_ve_gunluge_ad_yazar(api):
    """QS-3 denetim izi: giriş yapan kişinin adı işlem günlüğünde görünür."""
    kisiler = {k["kullaniciId"]: k for k in api.istek("GET", "/kullanicilar").json}
    assert kisiler["hasan"]["rol"] == "KANTARCI" and kisiler["fatma"]["rol"] == "YONETICI"
    uid = api.kur()
    api.saat("2026-09-15T10:00:00")
    assert api.tart(uid, "100.0", 0, rol="KISI:hasan").status == 201
    son = api.istek("GET", "/kayitlar", "YONETICI").json[0]
    assert (son["olay"], son["rol"], son["kisi"]) == ("Tartım", "KANTARCI", "Hasan Öztürk")
    assert api.fiyat("A", "410", rol="KISI:hasan").hata == "YETKI_YOK"   # rol listeden gelir
    assert api.istek("GET", "/stok", "KISI:yok").status == 401
