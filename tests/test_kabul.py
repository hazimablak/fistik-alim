"""T-AC · Kabul testleri: AC-01 … AC-52, her kabul kriteri bir test (42 test).
Beklenen değerler Spesifikasyon Paketi'nin Kabul kriterleri bölümünden alınmıştır."""


# ---- Tartım ----

def test_AC01_tartim_net_ve_analiz_bekleyen(api):
    uid = api.kur()
    api.saat("2026-09-15T10:00:00")
    r = api.tart(uid, "1000.0", 20)
    assert r.status == 201
    assert (r.json["durum"], r.json["daraKg"], r.json["netKg"]) == ("TARTILDI", "10.0", "990.0")
    assert api.stok()["analizBekleyenKg"] == "990.0"


def test_AC02_sifir_agirlik(api):
    uid = api.kur()
    r = api.tart(uid, "0.0", 0)
    assert (r.status, r.hata) == (422, "GECERSIZ_AGIRLIK")
    assert api.istek("GET", "/teslimatlar", "YONETICI").json == []


def test_AC03_kapasite_ustu(api):
    uid = api.kur()
    assert api.tart(uid, "30000.1", 0).hata == "GECERSIZ_AGIRLIK"


def test_AC04_hassasiyet(api):
    uid = api.kur()
    r = api.tart(uid, "1000.05", 0)
    assert (r.status, r.hata) == (422, "GECERSIZ_AGIRLIK")


def test_AC05_dara_fazla(api):
    uid = api.kur()
    r = api.tart(uid, "10.0", 20)
    assert (r.status, r.hata) == (422, "DARA_FAZLA")


def test_AC06_kayitsiz_uretici(api):
    api.kur()
    r = api.istek("GET", "/ureticiler", "KANTARCI", params={"tckn": "11111111110"})
    assert (r.status, r.hata) == (404, "URETICI_YOK")


def test_AC07_sezon_kapali(api):
    uid = api.kur()
    api.sezon_kapat()
    r = api.tart(uid, "100.0", 0)
    assert (r.status, r.hata) == (409, "SEZON_KAPALI")


def test_AC08_ayni_gun_iki_teslimat_kendi_fiyati(api):
    uid = api.kur()
    api.saat("2026-09-15T09:00:00")
    t1 = api.tart(uid, "1000.0", 20).json
    api.saat("2026-09-15T09:30:00")
    assert api.fiyat("A", "420.00", "2026-09-15T12:00:00").status == 201
    api.saat("2026-09-15T14:00:00")
    t2 = api.tart(uid, "500.0", 10).json
    api.saat("2026-09-15T15:00:00")
    s1 = api.siniflandir(t1["teslimatId"], "88", "7.0").json
    s2 = api.siniflandir(t2["teslimatId"], "88", "7.0").json
    assert t1["fisNo"] != t2["fisNo"]
    assert (s1["birimFiyat"], s2["birimFiyat"]) == ("400.00", "420.00")


# ---- Sınıflandırma ve tutar ----

def test_AC10_siniflandirma_tutarlari(api):
    uid = api.kur()
    api.saat("2026-09-15T10:00:00")
    tid = api.tart(uid, "1000.0", 20).json["teslimatId"]
    api.saat("2026-09-15T11:00:00")
    r = api.siniflandir(tid, "88.00", "9.0")
    j = r.json
    assert r.status == 200
    assert j["sinif"] == "A" and j["durum"] == "SINIFLANDIRILDI"
    assert (j["nemKesintisiKg"], j["degerlenenKg"], j["birimFiyat"], j["brutTutar"]) == ("19.8", "970.2", "400.00", "388080.00")
    assert j["kesintiler"] == {"stopaj": "7761.60", "borsa": "776.16", "bagkur": "3880.80"}
    assert j["hakedis"] == "375661.44"
    st = api.stok()
    assert st["siniflar"]["A"] == "970.2" and st["analizBekleyenKg"] == "0.0"


def test_AC11_faturali(api):
    _, tid = api.ac10("FATURALI")
    j = api.teslimat(tid)
    assert j["kesintiler"] == {"stopaj": "0.00", "borsa": "776.16", "bagkur": "0.00"}
    assert j["hakedis"] == "387303.84"


def test_AC12_nem_red(api):
    uid = api.kur()
    api.saat("2026-09-15T10:00:00")
    tid = api.tart(uid, "1000.0", 20).json["teslimatId"]
    j = api.siniflandir(tid, "88", "15.1").json
    assert j["durum"] == "REDDEDILDI" and j["hakedis"] is None
    st = api.stok()
    assert st["siniflar"] == {"A": "0.0", "B": "0.0", "C": "0.0"} and st["analizBekleyenKg"] == "0.0"


def test_AC13_fiyat_tanimsiz(api):
    uid = api.kur(fiyatlar=False)
    assert api.fiyat("A", "400.00", "2026-09-15T08:00:00").status == 201
    api.saat("2026-09-15T10:00:00")
    tid = api.tart(uid, "100.0", 0).json["teslimatId"]
    r = api.siniflandir(tid, "80.00", "7.0")
    assert (r.status, r.hata) == (422, "FIYAT_TANIMSIZ")
    assert api.teslimat(tid)["durum"] == "TARTILDI"


def test_AC14_gecersiz_olcum(api):
    uid = api.kur()
    api.saat("2026-09-15T10:00:00")
    tid = api.tart(uid, "100.0", 0).json["teslimatId"]
    r = api.siniflandir(tid, "100.01", "7")
    assert (r.status, r.hata) == (422, "GECERSIZ_OLCUM")


def test_AC15_yeniden_siniflandirma_yasak(api):
    _, tid = api.ac10()
    r = api.siniflandir(tid, "70", "7")
    assert (r.status, r.hata) == (409, "GECERSIZ_DURUM")
    assert api.teslimat(tid)["hakedis"] == "375661.44"


def _fiyat_ani(api, tartim_ani):
    uid = api.kur()
    api.saat("2026-09-15T09:00:00")
    api.fiyat("A", "410.00", "2026-09-15T10:00:00")
    api.saat(tartim_ani)
    tid = api.tart(uid, "100.0", 0).json["teslimatId"]
    api.saat("2026-09-15T11:00:00")
    return api.siniflandir(tid, "88", "7").json["birimFiyat"]


def test_AC16_fiyat_baslangic_ani_dahil(api):
    assert _fiyat_ani(api, "2026-09-15T10:00:00") == "410.00"


def test_AC17_fiyat_baslangic_oncesi(api):
    assert _fiyat_ani(api, "2026-09-15T09:59:59") == "400.00"


def test_AC18_sonraki_fiyat_etkilemez(api):
    uid = api.kur()
    api.saat("2026-09-15T10:00:00")
    tid = api.tart(uid, "100.0", 0).json["teslimatId"]
    api.saat("2026-09-16T08:00:00")
    api.fiyat("A", "380.00", "2026-09-17T08:00:00")
    api.saat("2026-09-17T10:00:00")
    assert api.siniflandir(tid, "88", "7").json["birimFiyat"] == "400.00"


# ---- Avans ----

def test_AC20_limite_esit_avans(api):
    uid, _ = api.ac10()
    r = api.avans(uid, "187830.72")
    assert r.status == 201 and r.json["bakiye"] == "187830.72"


def test_AC21_limit_asimi(api):
    uid, _ = api.ac10()
    r = api.avans(uid, "187830.73")
    assert (r.status, r.hata, r.json["ayrinti"]["izinVerilen"]) == (422, "AVANS_LIMIT_ASIMI", "187830.72")


def test_AC22_onceki_avans_limitten_duser(api):
    uid, _ = api.ac10()
    assert api.avans(uid, "100000.00").status == 201
    r = api.avans(uid, "87830.73")
    assert (r.hata, r.json["ayrinti"]["izinVerilen"]) == ("AVANS_LIMIT_ASIMI", "87830.72")


def test_AC23_hakedis_yoksa_avans_yok(api):
    uid = api.kur()
    r = api.avans(uid, "1.00")
    assert (r.status, r.hata, r.json["ayrinti"]["izinVerilen"]) == (422, "AVANS_LIMIT_ASIMI", "0.00")


def test_AC24_sifir_tutar(api):
    uid, _ = api.ac10()
    r = api.avans(uid, "0.00")
    assert (r.status, r.hata) == (422, "GECERSIZ_TUTAR")


# ---- Ödeme ----

def _ac30(api):
    uid, tid = api.ac10()
    assert api.avans(uid, "100000").status == 201
    o = api.odeme_hazirla(uid)
    assert o.status == 201
    return uid, tid, o.json


def test_AC30_odeme_hazirla(api):
    _, tid, o = _ac30(api)
    assert (o["durum"], o["odenecek"]) == ("HAZIRLANDI", "275661.44")
    assert api.teslimat(tid)["durum"] == "ODEME_BEKLIYOR"


def test_AC31_banka_basarili(api):
    uid, tid, o = _ac30(api)
    api.odeme_onay(o["odemeId"])
    r = api.banka(o["odemeId"], True)
    assert r.json["durum"] == "TAMAMLANDI"
    assert api.teslimat(tid)["durum"] == "ODENDI"
    d = api.dokum(uid).json
    assert d["avanslar"][0]["durum"] == "MAHSUP_EDILDI" and d["bakiye"] == "0.00"


def test_AC32_banka_hatasi(api):
    uid, tid, o = _ac30(api)
    api.odeme_onay(o["odemeId"])
    assert api.banka(o["odemeId"], False).json["durum"] == "BASARISIZ"
    assert api.teslimat(tid)["durum"] == "SINIFLANDIRILDI"
    d = api.dokum(uid).json
    assert d["avanslar"][0]["durum"] == "VERILDI" and d["bakiye"] == "275661.44"


def test_AC33_ikinci_odeme_yasak(api):
    uid, _, _ = _ac30(api)
    r = api.odeme_hazirla(uid)
    assert (r.status, r.hata) == (409, "ODEME_ZATEN_VAR")


def test_AC34_odenecek_yok(api):
    uid = api.kur()
    r = api.odeme_hazirla(uid)
    assert (r.status, r.hata) == (422, "ODENECEK_YOK")


def test_AC35_odeme_iptal(api):
    _, tid, o = _ac30(api)
    assert api.odeme_iptal(o["odemeId"]).json["durum"] == "IPTAL"
    assert api.teslimat(tid)["durum"] == "SINIFLANDIRILDI"


def test_AC36_iki_teslimat_tek_odeme(api):
    uid, t1 = api.ac10()
    api.saat("2026-09-15T12:00:00")
    t2 = api.tart(uid, "100.0", 0).json["teslimatId"]
    h2 = api.siniflandir(t2, "88", "7").json["hakedis"]
    assert h2 == "38720.00"  # 100,0 kg × 400,00 = 40.000,00; kesinti %3,2 = 1.280,00
    o = api.odeme_hazirla(uid).json
    assert o["odenecek"] == "414381.44" and sorted(o["teslimatIdleri"]) == sorted([t1, t2])
    assert {api.teslimat(t1)["durum"], api.teslimat(t2)["durum"]} == {"ODEME_BEKLIYOR"}


# ---- İtiraz, düzeltme, stok, yetki ----

def test_AC40_itiraz(api):
    uid, tid = api.ac10()
    assert api.itiraz(tid).json["durum"] == "ITIRAZDA"
    assert api.odeme_hazirla(uid).hata == "ODENECEK_YOK"


def test_AC41_yeniden_olcum_sinif_degisir(api):
    _, tid = api.ac10()
    api.itiraz(tid)
    j = api.siniflandir(tid, "80.00", "9.0").json
    assert (j["sinif"], j["birimFiyat"], j["brutTutar"], j["durum"]) == ("B", "350.00", "339570.00", "SINIFLANDIRILDI")
    assert api.stok()["siniflar"] == {"A": "0.0", "B": "970.2", "C": "0.0"}


def test_AC42_ikinci_itiraz(api):
    _, tid = api.ac10()
    api.itiraz(tid)
    api.siniflandir(tid, "80", "9")
    r = api.itiraz(tid)
    assert (r.status, r.hata) == (409, "ITIRAZ_HAKKI_YOK")


def test_AC43_duzeltme_gecmis(api):
    uid = api.kur()
    api.saat("2026-09-15T10:00:00")
    tid = api.tart(uid, "1000.0", 20).json["teslimatId"]
    r = api.duzelt(tid, brutKg="1010.0", gerekce="kantar okuma hatası")
    assert r.status == 200 and r.json["teslimat"]["netKg"] == "1000.0"
    gecmis = api.istek("GET", f"/teslimatlar/{tid}", "YONETICI").json["gecmis"]
    assert any("Brüt 1000.0 kg" in (g.get("ayrinti") or "") for g in gecmis)  # eski değer görünür


def test_AC44_gerekce_zorunlu(api):
    uid = api.kur()
    tid = api.tart(uid, "1000.0", 20).json["teslimatId"]
    r = api.duzelt(tid, brutKg="1010.0", gerekce="")
    assert (r.status, r.hata) == (422, "GEREKCE_ZORUNLU")


def test_AC45_kantarci_duzeltemez(api):
    uid = api.kur()
    tid = api.tart(uid, "1000.0", 20).json["teslimatId"]
    r = api.duzelt(tid, rol="KANTARCI", brutKg="1010.0", gerekce="x")
    assert (r.status, r.hata) == (403, "YETKI_YOK")


def test_AC46_odenmis_teslimat_duzeltme_kaydi(api):
    uid, tid, o = _ac30(api)
    api.odeme_onay(o["odemeId"])
    api.banka(o["odemeId"], True)
    r = api.duzelt(tid, brutKg="990.0", gerekce="kantar kalibrasyon hatası")
    assert r.status == 201
    k = r.json["duzeltmeKaydi"]
    j = api.teslimat(tid)
    assert j["durum"] == "ODENDI" and j["brutKg"] == "1000.0" and j["hakedis"] == "375661.44"
    assert k["tutar"].startswith("-") and api.bakiye(uid) == k["tutar"]


def test_AC47_stok_cikisi(api):
    api.ac10()
    assert api.stok_cikis("A", "970.2").status == 201
    assert api.stok()["siniflar"]["A"] == "0.0"


def test_AC48_yetersiz_stok(api):
    api.ac10()
    r = api.stok_cikis("A", "970.3")
    assert (r.status, r.hata) == (422, "YETERSIZ_STOK")
    assert api.stok()["siniflar"]["A"] == "970.2"


def test_AC49_uretici_baskasinin_dokumunu_goremez(api):
    ali = api.kur()
    veli = api.uretici_kaydet(ad="Veli", soyad="K", tckn="22345678901", telefon="1", iban="TR" + "3" * 24,
                              vergiDurumu="MUSTAHSIL").json["ureticiId"]
    r = api.dokum(veli, rol=f"URETICI:{ali}")
    assert (r.status, r.hata) == (403, "YETKI_YOK")
    assert api.dokum(ali, rol=f"URETICI:{ali}").status == 200


def test_AC50_kantarci_fiyat_giremez(api):
    api.kur()
    r = api.fiyat("A", "400.00", rol="KANTARCI")
    assert (r.status, r.hata) == (403, "YETKI_YOK")


def test_AC51_gecmis_fiyat(api):
    api.kur()
    api.saat("2026-09-15T10:00:00")
    r = api.fiyat("A", "400.00", "2026-09-15T09:00:00")
    assert (r.status, r.hata) == (422, "GECMIS_FIYAT")


def test_AC52_sifir_fiyat(api):
    api.kur()
    r = api.fiyat("A", "0.00")
    assert (r.status, r.hata) == (422, "GECERSIZ_FIYAT")
