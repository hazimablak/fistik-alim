"""T-ÖZ · Özellik tabanlı testler (Hafta 11): P-1 … P-7.

Tek bir beklenen değer yerine her zaman geçerli olan kuralları rastgele işlem
dizileriyle sınar. Örnek sayısı FISTIK_OZELLIK_ORNEK ile ayarlanır (CI: 40,
gece: 1000)."""
import os
import threading

from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st
from istemci import Api

ORNEK = int(os.environ.get("FISTIK_OZELLIK_ORNEK", "40"))
AYAR = settings(max_examples=ORNEK, deadline=None, suppress_health_check=list(HealthCheck), derandomize=False)

ISLEM = st.tuples(st.sampled_from(["tart", "tart", "olc", "olc", "avans", "hazirla", "onay", "iptal",
                                   "banka_ok", "banka_hata", "itiraz", "duzelt", "cikis"]),
                  st.integers(0, 2), st.integers(0, 10**6))
DIZI = st.lists(ISLEM, min_size=1, max_size=18)


def _ref_kurus(metin: str) -> int:
    t, _, k = metin.lstrip("-").partition(".")
    v = int(t) * 100 + int((k + "00")[:2])
    return -v if metin.startswith("-") else v


def kur_ortam():
    a = Api()
    a._fiyat_var = False
    uids = [a.kur(tckn=f"1234567890{i}", ad=f"U{i}", vergi="FATURALI" if i == 1 else "MUSTAHSIL") for i in range(3)]
    a.saat("2026-09-15T10:00:00")
    return a, uids


def calistir(a: Api, uids, islemler, sonra=None):
    """İşlemleri uygular; kurala aykırı istekler hata kodlarıyla reddedilebilir."""
    for i, (ad, ui, n) in enumerate(islemler):
        a.saat(f"2026-09-15T{10 + i // 60:02d}:{i % 60:02d}:00")
        uid = uids[ui]
        ts = a.istek("GET", "/teslimatlar", "YONETICI", params={"ureticiId": uid}).json
        os_ = [o for o in a.istek("GET", "/odemeler", "YONETICI").json if o["ureticiId"] == uid]
        t = ts[n % len(ts)]["teslimatId"] if ts else None
        o = os_[0]["odemeId"] if os_ else None
        if ad == "tart":
            r = a.tart(uid, f"{1 + n % 3000}.{n % 10}", n % 30)
        elif ad == "olc" and t:
            r = a.siniflandir(t, str(50 + n % 50), f"{n % 17}.{n % 10}")
        elif ad == "avans":
            lim = a.istek("GET", "/avanslar/limit", "YONETICI", params={"ureticiId": uid}).json["izinVerilen"]
            r = a.avans(uid, lim if n % 2 else f"{(n % 50000)}.{n % 100:02d}")
        elif ad == "hazirla":
            r = a.odeme_hazirla(uid)
        elif ad == "onay" and o:
            r = a.odeme_onay(o)
        elif ad == "iptal" and o:
            r = a.odeme_iptal(o)
        elif ad in ("banka_ok", "banka_hata") and o:
            r = a.banka(o, ad == "banka_ok")
        elif ad == "itiraz" and t:
            r = a.itiraz(t)
        elif ad == "duzelt" and t:
            r = a.duzelt(t, brutKg=f"{1 + n % 3000}.0", gerekce="test")
        elif ad == "cikis":
            r = a.stok_cikis("ABC"[n % 3], f"{n % 500}.{n % 10}")
        else:
            continue
        assert r.status < 500, r
        if sonra:
            sonra(ad, uid, r)


def odenen_ve_hak(a: Api, uid) -> tuple[int, int]:
    d = a.dokum(uid).json
    odenen = sum(_ref_kurus(x["tutar"]) for x in d["avanslar"]) + sum(
        max(0, _ref_kurus(o["odenecek"])) for o in d["odemeler"] if o["durum"] == "TAMAMLANDI")
    hak = sum(_ref_kurus(t["hakedis"]) for t in d["teslimatlar"]
              if t["hakedis"] and t["durum"] in ("SINIFLANDIRILDI", "ODEME_BEKLIYOR", "ODENDI"))
    hak += sum(_ref_kurus(x["tutar"]) for x in d["duzeltmeler"] if x["teslimatId"])
    return odenen, hak


@AYAR
@given(DIZI)
def test_P1_odenen_hakedisi_asmaz(islemler):
    """D-1: yeni bir avans ya da havaleden sonra ödenen toplam hakediş toplamını aşmaz."""
    a, uids = kur_ortam()

    def kontrol(ad, uid, r):
        if (ad == "avans" and r.status == 201) or (ad == "banka_ok" and r.status == 200):
            odenen, hak = odenen_ve_hak(a, uid)
            assert odenen <= hak, (ad, odenen, hak)
    calistir(a, uids, islemler, kontrol)


@AYAR
@given(DIZI)
def test_P2_stok_eksiye_dusmez_ve_formule_esit(islemler):
    a, uids = kur_ortam()

    def kontrol(*_):
        st_ = a.stok()
        for k in "ABC":
            assert not st_["siniflar"][k].startswith("-")
    calistir(a, uids, islemler, kontrol)
    # D-2 formülü: sınıfa giren değerlenen − çıkışlar
    ts = a.istek("GET", "/teslimatlar", "YONETICI").json
    giris = {k: sum(int(t["degerlenenKg"].replace(".", "")) for t in ts if t["sinif"] == k
                    and t["durum"] in ("SINIFLANDIRILDI", "ITIRAZDA", "ODEME_BEKLIYOR", "ODENDI")) for k in "ABC"}
    cikis = {k: 0 for k in "ABC"}
    for kay in a.istek("GET", "/kayitlar", "YONETICI").json:
        if kay["olay"] == "Stok çıkışı":
            s, m, _ = kay["ayrinti"].split(" · ")
            cikis[s] += int(m.replace(" kg", "").replace(".", ""))
    st_ = a.stok()
    for k in "ABC":
        assert int(st_["siniflar"][k].replace(".", "")) == giris[k] - cikis[k]


@AYAR
@given(DIZI)
def test_P3_analiz_bekleyen(islemler):
    a, uids = kur_ortam()

    def kontrol(*_):
        ts = a.istek("GET", "/teslimatlar", "YONETICI").json
        beklenen = sum(int(t["netKg"].replace(".", "")) for t in ts if t["durum"] == "TARTILDI")
        assert int(a.stok()["analizBekleyenKg"].replace(".", "")) == beklenen
    calistir(a, uids, islemler, kontrol)


@AYAR
@given(DIZI)
def test_P4_hazirla_iptal_gidis_donus(islemler):
    a, uids = kur_ortam()
    calistir(a, uids, islemler)
    for uid in uids:
        if any(o["durum"] in ("HAZIRLANDI", "ONAYLANDI") for o in a.dokum(uid).json["odemeler"]):
            continue
        once = (a.istek("GET", "/teslimatlar", "YONETICI", params={"ureticiId": uid}).json, a.bakiye(uid))
        r = a.odeme_hazirla(uid)
        if r.status != 201:
            continue
        a.odeme_iptal(r.json["odemeId"])
        sonra = (a.istek("GET", "/teslimatlar", "YONETICI", params={"ureticiId": uid}).json, a.bakiye(uid))
        assert once == sonra


def referans_hakedis(degerlenen_dg: int, kurus_kg: int, mustahsil: bool) -> int:
    """KT-2'den bağımsız yazılmış referans hesaplayıcı (diferansiyel test)."""
    def yy(a, b):
        q, r = divmod(a, b)
        return q + (1 if 2 * r >= b else 0)
    brut = yy(degerlenen_dg * kurus_kg, 10)
    kes = yy(brut * 20, 10000) + (yy(brut * 200, 10000) + yy(brut * 100, 10000) if mustahsil else 0)
    return brut - kes


@AYAR
@given(st.integers(1, 300000), st.integers(0, 600), st.integers(5000, 10000), st.integers(0, 150),
       st.integers(1, 99999), st.booleans())
def test_P5_referans_hesaplayiciyla_ayni(brut, cuval, citlak, nem, kurus, mustahsil):
    if cuval * 5 >= brut:
        return
    a = Api()
    a._fiyat_var = True
    a.saat("2026-09-15T07:00:00")
    uid = a.uretici_kaydet(ad="P", soyad="Q", tckn="12345678901", telefon="1", iban="TR" + "1" * 24,
                           vergiDurumu="MUSTAHSIL" if mustahsil else "FATURALI").json["ureticiId"]
    for k in "ABC":
        a.fiyat(k, f"{kurus // 100}.{kurus % 100:02d}", "2026-09-15T08:00:00")
    a.saat("2026-09-15T10:00:00")
    tid = a.tart(uid, f"{brut // 10}.{brut % 10}", cuval).json["teslimatId"]
    j = a.siniflandir(tid, f"{citlak // 100}.{citlak % 100:02d}", f"{nem // 10}.{nem % 10}").json
    net = brut - cuval * 5
    nk = 0 if nem <= 70 else (2 * net * (nem - 70) + 1000) // 2000
    assert _ref_kurus(j["hakedis"]) == referans_hakedis(net - nk, kurus, mustahsil)


@AYAR
@given(DIZI)
def test_P6_hakedis_siniri(islemler):
    a, uids = kur_ortam()
    calistir(a, uids, islemler)
    for t in a.istek("GET", "/teslimatlar", "YONETICI").json:
        if t["hakedis"]:
            assert 0 <= _ref_kurus(t["hakedis"]) <= _ref_kurus(t["brutTutar"])
            assert int(t["degerlenenKg"].replace(".", "")) <= int(t["netKg"].replace(".", ""))


@settings(max_examples=max(5, ORNEK // 4), deadline=None, suppress_health_check=list(HealthCheck))
@given(st.integers(2, 10))
def test_P7_ayni_anda_tek_odeme(n):
    a = Api()
    a._fiyat_var = False
    uid, _ = a.ac10()
    sonuclar = []
    ipler = [threading.Thread(target=lambda: sonuclar.append(a.odeme_hazirla(uid).status)) for _ in range(n)]
    for i in ipler:
        i.start()
    for i in ipler:
        i.join()
    assert sonuclar.count(201) == 1 and sonuclar.count(409) == n - 1
