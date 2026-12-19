"""T-SM · Durum geçiş testleri (Hafta 6 ve 10, en güçlü düzey).

Teslimat: 13 izinli geçiş + 45 yasak hücre = 58 test.
Ödeme:    5 izinli geçiş + 16 yasak hücre = 21 test.
Her hücre, geçiş tablosundaki "bu durumdayken bu olay olursa ne olur?" sorusudur.
Yasak hücrede teslimatın durumu değişmez; teslimatı doğrudan hedefleyen olaylar
409 döner. Ödeme olayları başka bir üreticinin ödemesine uygulanır (teslimat o
ödemede değildir, yok sayılır)."""
import pytest

DURUMLAR = ["TARTILDI", "SINIFLANDIRILDI", "ITIRAZDA", "ODEME_BEKLIYOR", "ODENDI", "REDDEDILDI", "IPTAL"]
OLAYLAR = ["siniflandir", "itiraz", "duzelt", "iptal", "odemeye_al", "odeme_iptal", "banka_basarili", "banka_hatasi"]

# İzinli geçişler: (durum, olay, varyant) → beklenen durum
IZINLI = {
    ("TARTILDI", "siniflandir", "uygun"): "SINIFLANDIRILDI",
    ("TARTILDI", "siniflandir", "nemli"): "REDDEDILDI",
    ("TARTILDI", "duzelt", ""): "TARTILDI",
    ("TARTILDI", "iptal", ""): "IPTAL",
    ("SINIFLANDIRILDI", "itiraz", ""): "ITIRAZDA",
    ("SINIFLANDIRILDI", "duzelt", ""): "SINIFLANDIRILDI",
    ("SINIFLANDIRILDI", "odemeye_al", ""): "ODEME_BEKLIYOR",
    ("ITIRAZDA", "siniflandir", "uygun"): "SINIFLANDIRILDI",
    ("ITIRAZDA", "siniflandir", "nemli"): "REDDEDILDI",
    ("ODEME_BEKLIYOR", "odeme_iptal", ""): "SINIFLANDIRILDI",
    ("ODEME_BEKLIYOR", "banka_basarili", ""): "ODENDI",
    ("ODEME_BEKLIYOR", "banka_hatasi", ""): "SINIFLANDIRILDI",
    ("ODENDI", "duzelt", ""): "ODENDI",
}
IZINLI_HUCRE = {(d, o) for d, o, _ in IZINLI}
YASAK = [(d, o) for d in DURUMLAR for o in OLAYLAR if (d, o) not in IZINLI_HUCRE]
assert len(IZINLI) == 13 and len(YASAK) == 45


def durumu_kur(api, hedef: str) -> tuple[str, str]:
    """Ali için `hedef` durumunda bir teslimat üretir (yalnızca API ile)."""
    uid = api.kur()
    api.saat("2026-09-15T10:00:00")
    tid = api.tart(uid, "1000.0", 20).json["teslimatId"]
    api.saat("2026-09-15T11:00:00")
    if hedef == "TARTILDI":
        return uid, tid
    if hedef == "IPTAL":
        assert api.teslimat_iptal(tid).status == 200
        return uid, tid
    if hedef == "REDDEDILDI":
        assert api.siniflandir(tid, "88", "16.0").json["durum"] == "REDDEDILDI"
        return uid, tid
    assert api.siniflandir(tid, "88", "9.0").status == 200
    if hedef == "SINIFLANDIRILDI":
        return uid, tid
    if hedef == "ITIRAZDA":
        assert api.itiraz(tid).status == 200
        return uid, tid
    oid = api.odeme_hazirla(uid).json["odemeId"]
    if hedef == "ODEME_BEKLIYOR":
        return uid, tid
    api.odeme_onay(oid)
    api.banka(oid, True)
    assert api.teslimat(tid)["durum"] == "ODENDI"
    return uid, tid


def baska_odeme(api, asama: str) -> str:
    """Başka bir üretici (Veli) için ödeme: 'hazir' ya da 'onayli'."""
    vid = api.kur(tckn="22345678901", ad="Veli")
    api.saat("2026-09-15T12:00:00")
    t = api.tart(vid, "200.0", 0).json["teslimatId"]
    api.siniflandir(t, "88", "7")
    oid = api.odeme_hazirla(vid).json["odemeId"]
    if asama == "onayli":
        api.odeme_onay(oid)
    return oid


def olayi_uygula(api, uid, tid, durum, olay, varyant=""):
    """Olayı uygular; cevabı döndürür."""
    kendi_odemesi = api.teslimat(tid)["odemeId"] if durum == "ODEME_BEKLIYOR" else None
    if olay == "siniflandir":
        return api.siniflandir(tid, "88", "16.0" if varyant == "nemli" else "9.0")
    if olay == "itiraz":
        return api.itiraz(tid)
    if olay == "duzelt":
        return api.duzelt(tid, brutKg="1010.0", gerekce="kantar okuma hatası")
    if olay == "iptal":
        return api.teslimat_iptal(tid)
    if olay == "odemeye_al":
        return api.odeme_hazirla(uid)
    if olay == "odeme_iptal":
        return api.odeme_iptal(kendi_odemesi or baska_odeme(api, "hazir"))
    if olay in ("banka_basarili", "banka_hatasi"):
        oid = kendi_odemesi or baska_odeme(api, "onayli")
        if kendi_odemesi:
            api.odeme_onay(oid)
        return api.banka(oid, olay == "banka_basarili")
    raise AssertionError(olay)


def _ad(d, o, v):
    return f"{d}-{o}" + (f"-{v}" if v else "")


@pytest.mark.parametrize("durum,olay,varyant", sorted(IZINLI), ids=[_ad(*x) for x in sorted(IZINLI)])
def test_teslimat_izinli_gecis(api, durum, olay, varyant):
    uid, tid = durumu_kur(api, durum)
    r = olayi_uygula(api, uid, tid, durum, olay, varyant)
    assert r.status in (200, 201), r
    assert api.teslimat(tid)["durum"] == IZINLI[(durum, olay, varyant)]


DOGRUDAN = {"siniflandir", "itiraz", "duzelt", "iptal"}


@pytest.mark.parametrize("durum,olay", YASAK, ids=[f"{d}-{o}" for d, o in YASAK])
def test_teslimat_yasak_hucre(api, durum, olay):
    uid, tid = durumu_kur(api, durum)
    once = api.teslimat(tid)
    r = olayi_uygula(api, uid, tid, durum, olay)
    if olay in DOGRUDAN:
        assert r.status == 409 and r.hata in ("GECERSIZ_DURUM", "ITIRAZ_HAKKI_YOK"), r
    sonra = api.teslimat(tid)
    assert sonra == once  # hiçbir alan değişmedi


# ---- Ödeme durum makinesi ----

ODEME_DURUM = ["HAZIRLANDI", "ONAYLANDI", "TAMAMLANDI", "BASARISIZ", "IPTAL"]
ODEME_OLAY = ["onayla", "iptal_et", "banka_basarili", "banka_hatasi"]
ODEME_IZINLI = {
    ("HAZIRLANDI", "onayla", "pozitif"): "ONAYLANDI",
    ("HAZIRLANDI", "onayla", "sifir"): "TAMAMLANDI",
    ("HAZIRLANDI", "iptal_et", ""): "IPTAL",
    ("ONAYLANDI", "banka_basarili", ""): "TAMAMLANDI",
    ("ONAYLANDI", "banka_hatasi", ""): "BASARISIZ",
}
ODEME_YASAK = [(d, o) for d in ODEME_DURUM for o in ODEME_OLAY if (d, o) not in {(a, b) for a, b, _ in ODEME_IZINLI}]
assert len(ODEME_YASAK) == 16


def odeme_kur(api, hedef: str, varyant: str = "pozitif") -> str:
    uid, tid = durumu_kur(api, "SINIFLANDIRILDI")
    if varyant == "sifir":  # ödenecek = 0: avans hakedişin tamamı olamaz; düzeltmeyle borç yaratılır
        api.avans(uid, "187830.72")
        o = api.odeme_hazirla(uid).json["odemeId"]
        api.odeme_onay(o)
        api.banka(o, True)                       # ödendi: 187.830,72 havale
        api.duzelt(tid, brutKg="500.0", gerekce="yanlış tartım")  # borç doğar
        api.saat("2026-09-15T13:00:00")
        t2 = api.tart(uid, "10.0", 0).json["teslimatId"]
        api.siniflandir(t2, "88", "7")
        o2 = api.odeme_hazirla(uid).json
        assert o2["odenecek"].startswith("-") or o2["odenecek"] == "0.00"
        return o2["odemeId"]
    oid = api.odeme_hazirla(uid).json["odemeId"]
    if hedef == "ONAYLANDI":
        api.odeme_onay(oid)
    elif hedef == "TAMAMLANDI":
        api.odeme_onay(oid); api.banka(oid, True)
    elif hedef == "BASARISIZ":
        api.odeme_onay(oid); api.banka(oid, False)
    elif hedef == "IPTAL":
        api.odeme_iptal(oid)
    return oid


def odeme_olayi(api, oid, olay):
    return {"onayla": lambda: api.odeme_onay(oid), "iptal_et": lambda: api.odeme_iptal(oid),
            "banka_basarili": lambda: api.banka(oid, True), "banka_hatasi": lambda: api.banka(oid, False)}[olay]()


@pytest.mark.parametrize("durum,olay,varyant", sorted(ODEME_IZINLI), ids=[_ad(*x) for x in sorted(ODEME_IZINLI)])
def test_odeme_izinli_gecis(api, durum, olay, varyant):
    oid = odeme_kur(api, durum, varyant or "pozitif")
    r = odeme_olayi(api, oid, olay)
    assert r.status == 200 and r.json["durum"] == ODEME_IZINLI[(durum, olay, varyant)]


@pytest.mark.parametrize("durum,olay", ODEME_YASAK, ids=[f"{d}-{o}" for d, o in ODEME_YASAK])
def test_odeme_yasak_hucre(api, durum, olay):
    oid = odeme_kur(api, durum)
    once = api.odeme(oid)
    r = odeme_olayi(api, oid, olay)
    assert (r.status, r.hata) == (409, "GECERSIZ_DURUM")
    assert api.odeme(oid) == once
