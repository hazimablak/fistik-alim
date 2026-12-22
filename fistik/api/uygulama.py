"""REST API bağdaştırıcısı: Spesifikasyon Paketi'ndeki arayüz sözleşmesi.

Taban adres /api/v1. Her istek `Authorization: Bearer <token>` taşır:
  S.<veri>.<imza>   POST /oturum (kullanıcı adı + parola) ya da POST /oturum/uretici
                    ile alınan imzalı oturum tokenı; günlüğe kişinin adı yazılır.
  BANKA:<anahtar>   banka bağdaştırıcısı (FISTIK_BANKA_ANAHTARI)
Yalnızca test modunda (FISTIK_TEST_MODU=1) ayrıca: KISI:<kullanici-id>,
KANTARCI · EKSPER · MUHASEBE · YONETICI · ADMIN · BANKA · URETICI:<uretici-id>.
Ondalık değerler metin olarak gider ve gelir ("1000.0", "388080.00").
Hatalar: {"hata": KOD, "mesaj": ..., "ayrinti": {...}}.
"""
from __future__ import annotations

import contextvars
import os
import threading
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse, Response

from fistik.alan import avans, fiyat, kalite, odeme, rapor, stok, tartim, uretici, yetki
from fistik.alan.temel import STOKTA, Hata, Teslimat, iz, kg, metin, sayi, tl
from fistik.api import ciktilar
from fistik.baglastiricilar import belge_yazici, kullanicilar
from fistik.baglastiricilar.bellek import BellekDepo, SahteSaat, SistemSaati

TZ = "+03:00"
PARAM_ONDALIK = {"DARA": 1, "KAPASITE": 1, "A_ESIK": 2, "B_ESIK": 2, "NEM_ESIK": 1, "NEM_RED": 1,
                 "AVANS_BP": 2, "STOPAJ_BP": 2, "BORSA_BP": 2, "BAGKUR_BP": 2}
KISI: contextvars.ContextVar[str | None] = contextvars.ContextVar("kisi", default=None)
KULLANICI: contextvars.ContextVar[str | None] = contextvars.ContextVar("kullanici", default=None)
WEB = Path(__file__).resolve().parents[2] / "web" / "index.html"


def zaman(an: str | None) -> str | None:
    return an + TZ if an else None


def zaman_oku(v: Any) -> str | None:
    """'2026-09-15T10:00', '...:00', '...+03:00' → '2026-09-15T10:00:00'."""
    if v in (None, ""):
        return None
    s = str(v).strip().replace(" ", "T")
    if s.endswith(TZ):
        s = s[: -len(TZ)]
    if len(s) == 16:
        s += ":00"
    if len(s) != 19 or s[10] != "T":
        raise Hata(400, "GECERSIZ_ISTEK", "Zaman YYYY-AA-GGTSS:DD[:ss] biçiminde olmalı")
    return s


# ---- JSON biçimleri ----------------------------------------------------------

def j_uretici(u) -> dict:
    return {"ureticiId": u.id, "ad": u.ad, "soyad": u.soyad, "tckn": u.tckn, "telefon": u.telefon,
            "iban": u.iban, "vergiDurumu": u.vergi_durumu}


def j_teslimat(t: Teslimat) -> dict:
    r = t.sonuc
    return {
        "teslimatId": t.id, "fisNo": t.fis_no, "ureticiId": t.uretici_id, "tartimAni": zaman(t.tartim_ani),
        "brutKg": kg(t.brut), "cuvalSayisi": t.cuval, "daraKg": kg(t.dara), "netKg": kg(t.net),
        "getirenKisi": t.getiren or None, "durum": t.durum.value, "itirazKullanildi": t.itiraz_kullanildi,
        "citlakOrani": metin(t.olcum.citlak, 2) if t.olcum else None,
        "nemOrani": metin(t.olcum.nem, 1) if t.olcum else None,
        "sinif": r.sinif if r else None, "nemKesintisiKg": kg(r.nem_kesintisi) if r else None,
        "degerlenenKg": kg(r.degerlenen) if r else None, "birimFiyat": tl(r.birim_fiyat) if r else None,
        "brutTutar": tl(r.brut) if r else None,
        "kesintiler": {"stopaj": tl(r.stopaj), "borsa": tl(r.borsa), "bagkur": tl(r.bagkur)} if r else None,
        "hakedis": tl(r.hakedis) if r else None, "odemeId": t.odeme_id,
    }


def j_gecmis(g: list[dict]) -> list[dict]:
    return [{**x, "an": zaman(x["an"])} for x in g]


def j_odeme(o) -> dict:
    return {"odemeId": o.id, "ureticiId": o.uretici_id, "teslimatIdleri": o.teslimat_idleri,
            "avansIdleri": o.avans_idleri, "duzeltmeIdleri": o.duzeltme_idleri,
            "hakedisToplami": tl(o.hakedis_toplami), "avansMahsup": tl(o.avans_mahsup),
            "duzeltmeToplami": tl(o.duzeltme_toplami), "odenecek": tl(o.odenecek),
            "durum": o.durum.value, "olusturma": zaman(o.olusturma), "bankaReferans": o.banka_referans,
            "gecmis": j_gecmis(o.gecmis)}


def j_avans(a) -> dict:
    return {"avansId": a.id, "ureticiId": a.uretici_id, "tutar": tl(a.tutar), "an": zaman(a.an),
            "durum": a.durum.value, "odemeId": a.odeme_id}


def j_duzeltme(x) -> dict:
    return {"duzeltmeId": x.id, "ureticiId": x.uretici_id, "teslimatId": x.teslimat_id, "tutar": tl(x.tutar),
            "aciklama": x.aciklama, "an": zaman(x.an), "kapandi": x.kapandi}


def j_stok(d) -> dict:
    s = stok.hesapla(d)
    return {"sezon": d.sezon_yil, "sezonKapali": d.sezon_kapali, "analizBekleyenKg": kg(s["analiz_bekleyen"]),
            "siniflar": {k: kg(s[k]) for k in "ABC"}}


def j_param(p: dict[str, int]) -> dict:
    return {k: metin(v, PARAM_ONDALIK[k]) for k, v in p.items()}


def _deve(ad: str) -> str:
    parca = ad.split("_")
    return parca[0] + "".join(x.title() for x in parca[1:])


def _arayuz_bicimi(v: Any) -> Any:
    """Arayüz özeti: iç kayıtları tam sayı birimleriyle, deveHörgücü adlarla verir."""
    from dataclasses import fields, is_dataclass
    from enum import Enum
    if is_dataclass(v):
        return {_deve(f.name): _arayuz_bicimi(getattr(v, f.name)) for f in fields(v)}
    if isinstance(v, Enum):
        return v.value
    if isinstance(v, dict):
        return {k: _arayuz_bicimi(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_arayuz_bicimi(x) for x in v]
    return v


# ---- Uygulama ----------------------------------------------------------------

def uygulama_olustur(test_modu: bool | None = None) -> FastAPI:
    ortamdan = test_modu is None   # sunucu olarak çalışıyor (testler test_modu'nu açıkça verir)
    if test_modu is None:
        test_modu = os.environ.get("FISTIK_TEST_MODU") == "1"
    app = FastAPI(title="Fıstık Alım Sistemi", version="1.0.0",
                  description="BMH-405 dönem projesi · Siirt fıstığı alım ve üretici ödeme sistemi")
    durum: dict[str, Any] = {"d": BellekDepo(), "saat": SahteSaat() if test_modu else SistemSaati()}
    kilit = threading.Lock()  # D-6: aynı anda gelen istekler sırayla işlenir
    # Veritabanı (ADR-008): FISTIK_VERITABANI bir dosya yolu ise SQLite, postgresql:// adresi ise PostgreSQL;
    # boşsa bellekte (testler ve hızlı gösterim). Çekirdek iki durumda da aynı Depo arayüzünü görür.
    vt_yolu = os.environ.get("FISTIK_VERITABANI", "")
    if vt_yolu.startswith(("postgres://", "postgresql://")):   # ör. Neon
        from fistik.baglastiricilar.postgres_depo import PostgresDepo
        durum["vt"] = PostgresDepo(vt_yolu)
    elif vt_yolu:
        from fistik.baglastiricilar.sqlite_depo import SqliteDepo
        durum["vt"] = SqliteDepo(vt_yolu)
    if durum.get("vt"):
        durum["d"] = durum["vt"].oku()

    @contextmanager
    def yazma():
        """Bir yazma işlemi: süreç içinde kilit + veritabanında tek işlem (BEGIN IMMEDIATE ... COMMIT).
        İki istek aynı anda gelirse ikincisi birincinin COMMIT'ini bekler ve güncel durumu görür."""
        with kilit:
            vt = durum.get("vt")
            if vt:
                durum["d"] = vt.basla()
            try:
                yield durum["d"]
            finally:
                if vt:
                    vt.bitir(durum["d"])
    durum["kimlik"] = kullanicilar.Kimlik()
    banka_anahtari = os.environ.get("FISTIK_BANKA_ANAHTARI")

    @app.exception_handler(Hata)
    async def _hata(_: Request, e: Hata):
        return JSONResponse({"hata": e.kod, "mesaj": e.mesaj, "ayrinti": e.ayrinti}, status_code=e.status)

    def oturum(req: Request) -> tuple[str, str | None]:
        h = req.headers.get("authorization", "")
        if not h.startswith("Bearer "):
            raise Hata(401, "KIMLIK_YOK", "Authorization: Bearer <token> başlığı gerekli")
        tok = h[7:].strip()
        KISI.set(None)
        KULLANICI.set(None)
        if tok.startswith("S."):
            o = durum["kimlik"].dogrula(tok)
            if not o:
                raise Hata(401, "OTURUM_GECERSIZ", "Oturum süresi doldu ya da token geçersiz; yeniden giriş yapın")
            KISI.set(o["kisi"])
            KULLANICI.set(o["kullanici"])
            return o["rol"], o["uretici"]
        if banka_anahtari and tok == "BANKA:" + banka_anahtari:
            return "BANKA", None
        if not test_modu:
            raise Hata(401, "KIMLIK_YOK", "Geçersiz token")
        if tok.startswith("KISI:"):
            k = durum["kimlik"].bul(tok[5:])
            if not k:
                raise Hata(401, "KIMLIK_YOK", "Bilinmeyen kullanıcı")
            KISI.set(k[0])
            KULLANICI.set(tok[5:])
            return k[1], None
        if tok.startswith("URETICI:"):
            return "URETICI", tok[8:]
        if tok in yetki.ROLLER or tok == "BANKA":
            return tok, None
        raise Hata(401, "KIMLIK_YOK", "Geçersiz token")

    async def govde(req: Request) -> dict:
        try:
            b = await req.json()
        except Exception:
            raise Hata(400, "GECERSIZ_ISTEK", "Gövde geçerli JSON olmalı") from None
        if not isinstance(b, dict):
            raise Hata(400, "GECERSIZ_ISTEK", "Gövde bir JSON nesnesi olmalı")
        return b

    def damgala(d, once: int) -> None:
        """Bu istekte eklenen günlük kayıtlarına giriş yapan kişinin adını yazar."""
        kisi = KISI.get()
        if kisi:
            for k in d.kayit[: len(d.kayit) - once]:
                k["kisi"] = kisi

    def islem(f):
        with yazma() as d:
            once = len(d.kayit)
            try:
                return f(d, durum["saat"].simdi())
            finally:
                damgala(d, once)

    A = "/api/v1"

    # Üreticiler
    @app.post(A + "/ureticiler", status_code=201)
    async def uretici_kaydet(req: Request):
        rol, _ = oturum(req)
        b = await govde(req)
        u = islem(lambda d, an: uretici.kaydet(d, rol, an, b.get("ad"), b.get("soyad"), b.get("tckn"),
                                               b.get("telefon"), b.get("iban"), b.get("vergiDurumu")))
        return {"ureticiId": u.id}

    @app.get(A + "/ureticiler")
    async def uretici_listele(req: Request, tckn: str | None = None):
        rol, _ = oturum(req)
        if tckn is not None:
            return j_uretici(islem(lambda d, an: uretici.bul_tckn(d, rol, tckn)))
        yetki.kontrol(rol, "uretici_bul")
        return [j_uretici(u) for u in reversed(durum["d"].ureticiler)]

    @app.get(A + "/ureticiler/{uid}/dokum")
    async def uretici_dokum(req: Request, uid: str):
        rol, oturum_u = oturum(req)
        r = islem(lambda d, an: rapor.dokum(d, rol, oturum_u, uid))
        return {"uretici": j_uretici(r["uretici"]), "teslimatlar": [j_teslimat(t) for t in r["teslimatlar"]],
                "avanslar": [j_avans(a) for a in r["avanslar"]], "odemeler": [j_odeme(o) for o in r["odemeler"]],
                "duzeltmeler": [j_duzeltme(x) for x in r["duzeltmeler"]],
                "acikHakedis": tl(r["acik_hakedis"]), "bakiye": tl(r["bakiye"])}

    # Fiyatlar ve parametreler
    @app.post(A + "/fiyatlar", status_code=201)
    async def fiyat_gir(req: Request):
        rol, _ = oturum(req)
        b = await govde(req)
        bas = zaman_oku(b.get("gecerlilikBaslangic"))
        f = islem(lambda d, an: fiyat.fiyat_gir(d, rol, an, b.get("sinif"), b.get("tlKg"), bas))
        return {"fiyatId": f.id, "sinif": f.sinif, "tlKg": tl(f.kurus_kg), "gecerlilikBaslangic": zaman(f.baslangic)}

    @app.get(A + "/fiyatlar/gecerli")
    async def fiyat_gecerli(req: Request, an: str | None = None):
        oturum(req)
        zaman_ = zaman_oku(an) or durum["saat"].simdi()
        d = durum["d"]
        return {k: (tl(v) if (v := fiyat.gecerli_fiyat(d, k, zaman_)) is not None else None) for k in "ABC"}

    @app.get(A + "/fiyatlar")
    async def fiyat_listele(req: Request):
        oturum(req)
        fs = sorted(durum["d"].fiyatlar, key=lambda f: (f.baslangic, f.id), reverse=True)
        return [{"fiyatId": f.id, "sinif": f.sinif, "tlKg": tl(f.kurus_kg), "gecerlilikBaslangic": zaman(f.baslangic),
                 "girildigiAn": zaman(f.giris)} for f in fs]

    @app.get(A + "/parametreler")
    async def param_oku(req: Request):
        oturum(req)
        return j_param(fiyat.parametreler(durum["d"], durum["saat"].simdi()))

    @app.post(A + "/parametreler", status_code=201)
    async def param_yaz(req: Request):
        rol, _ = oturum(req)
        b = await govde(req)
        yeni = {}
        for k, v in b.items():
            if k not in PARAM_ONDALIK:
                raise Hata(400, "GECERSIZ_ISTEK", f"Bilinmeyen parametre: {k}")
            yeni[k] = sayi(v, PARAM_ONDALIK[k])
            if yeni[k] is None:
                raise Hata(422, "GECERSIZ_PARAMETRE", f"{k} geçersiz")
        return j_param(islem(lambda d, an: fiyat.parametre_guncelle(d, rol, an, yeni)))

    # Teslimatlar
    @app.post(A + "/teslimatlar", status_code=201)
    async def tartim_kaydet(req: Request):
        rol, _ = oturum(req)
        b = await govde(req)
        t = islem(lambda d, an: tartim.tart(d, rol, an, b.get("ureticiId"), b.get("brutKg"),
                                            b.get("cuvalSayisi"), b.get("getirenKisi")))
        return j_teslimat(t)

    @app.get(A + "/teslimatlar")
    async def teslimat_listele(req: Request, ureticiId: str | None = None,
                               tarih: str | None = None):
        rol, _ = oturum(req)
        yetki.kontrol(rol, "personel_okuma")
        q = req.query_params
        st = q.get("durum")
        ts = [t for t in durum["d"].teslimatlar
              if (not ureticiId or t.uretici_id == ureticiId) and (not st or t.durum.value == st)
              and (not tarih or t.tartim_ani[:10] == tarih)]
        return [j_teslimat(t) for t in sorted(ts, key=lambda x: (x.tartim_ani, x.id), reverse=True)]

    @app.get(A + "/teslimatlar/{tid}")
    async def teslimat_getir(req: Request, tid: str):
        rol, _ = oturum(req)
        yetki.kontrol(rol, "personel_okuma")
        t = tartim.getir(durum["d"], tid)
        return {"teslimat": j_teslimat(t), "gecmis": j_gecmis(t.gecmis)}

    @app.post(A + "/teslimatlar/{tid}/siniflandirma")
    async def siniflandir(req: Request, tid: str):
        rol, _ = oturum(req)
        b = await govde(req)
        return j_teslimat(islem(lambda d, an: kalite.siniflandir(d, rol, an, tid, b.get("citlakOrani"), b.get("nemOrani"))))

    @app.post(A + "/teslimatlar/{tid}/itiraz")
    async def itiraz(req: Request, tid: str):
        rol, _ = oturum(req)
        return j_teslimat(islem(lambda d, an: kalite.itiraz(d, rol, an, tid)))

    @app.post(A + "/teslimatlar/{tid}/duzeltme")
    async def duzelt(req: Request, tid: str):
        rol, _ = oturum(req)
        b = await govde(req)
        r = islem(lambda d, an: tartim.duzelt(d, rol, an, tid, b.get("brutKg"), b.get("cuvalSayisi"), b.get("gerekce")))
        if "duzeltme" in r:
            return JSONResponse({"duzeltmeKaydi": j_duzeltme(r["duzeltme"])}, status_code=201)
        return {"teslimat": j_teslimat(r["teslimat"])}

    @app.post(A + "/teslimatlar/{tid}/iptal")
    async def teslimat_iptal(req: Request, tid: str):
        rol, _ = oturum(req)
        b = await govde(req)
        return j_teslimat(islem(lambda d, an: tartim.iptal(d, rol, an, tid, b.get("gerekce"))))

    # Avans
    @app.post(A + "/avanslar", status_code=201)
    async def avans_ver(req: Request):
        rol, _ = oturum(req)
        b = await govde(req)

        def f(d, an):
            a = avans.ver(d, rol, an, b.get("ureticiId"), b.get("tutar"))
            return {"avansId": a.id, "tutar": tl(a.tutar), "bakiye": tl(odeme.bakiye(d, a.uretici_id))}
        return islem(f)

    @app.get(A + "/avanslar/limit")
    async def avans_limit(req: Request, ureticiId: str):
        rol, _ = oturum(req)
        yetki.kontrol(rol, "avans_ver")
        d = durum["d"]
        uretici.getir(d, ureticiId)
        return {"ureticiId": ureticiId, "izinVerilen": tl(avans.limit(d, ureticiId, durum["saat"].simdi())),
                "acikHakedis": tl(odeme.acik_hakedis(d, ureticiId))}

    # Ödemeler
    @app.post(A + "/odemeler", status_code=201)
    async def odeme_hazirla(req: Request):
        rol, _ = oturum(req)
        b = await govde(req)
        return j_odeme(islem(lambda d, an: odeme.hazirla(d, rol, an, b.get("ureticiId"))))

    @app.get(A + "/odemeler")
    async def odeme_listele(req: Request):
        rol, _ = oturum(req)
        yetki.kontrol(rol, "personel_okuma")
        return [j_odeme(o) for o in reversed(durum["d"].odemeler)]

    @app.post(A + "/odemeler/{oid}/onay")
    async def odeme_onay(req: Request, oid: str):
        rol, _ = oturum(req)
        return j_odeme(islem(lambda d, an: odeme.onayla(d, rol, an, oid)))

    @app.post(A + "/odemeler/{oid}/iptal")
    async def odeme_iptal(req: Request, oid: str):
        rol, _ = oturum(req)
        return j_odeme(islem(lambda d, an: odeme.iptal(d, rol, an, oid)))

    @app.post(A + "/odemeler/{oid}/banka-sonucu")
    async def banka_sonucu(req: Request, oid: str):
        rol, _ = oturum(req)
        b = await govde(req)
        return j_odeme(islem(lambda d, an: odeme.banka_sonucu(d, rol, an, oid, b.get("basarili"), b.get("referans"))))

    # Stok, raporlar, sezon, günlük
    @app.get(A + "/stok")
    async def stok_oku(req: Request):
        rol, _ = oturum(req)
        yetki.kontrol(rol, "personel_okuma")
        return j_stok(durum["d"])

    @app.post(A + "/stok/cikislar", status_code=201)
    async def stok_cikis(req: Request):
        rol, _ = oturum(req)
        b = await govde(req)
        islem(lambda d, an: stok.cikis(d, rol, an, b.get("sinif"), b.get("kg"), b.get("neden"),
                                          b.get("alici"), b.get("satisTlKg")))
        return j_stok(durum["d"])

    @app.get(A + "/stok/cikislar")
    async def stok_cikislari(req: Request):
        rol, _ = oturum(req)
        yetki.kontrol(rol, "personel_okuma")
        return [{"cikisId": c.id, "sinif": c.sinif, "kg": kg(c.kg), "neden": c.neden, "an": zaman(c.an), "alici": c.alici or None,
                 "satisTlKg": tl(c.birim_fiyat) if c.alici else None, "tutar": tl(c.tutar) if c.alici else None}
                for c in reversed(durum["d"].cikislar)]

    @app.get(A + "/raporlar/gunluk-alim")
    async def rapor_gunluk(req: Request, tarih: str | None = None):
        rol, _ = oturum(req)
        r = islem(lambda d, an: rapor.gunluk_alim(d, rol, tarih or an[:10]))
        return {**r, "sinif": {k: {"adet": v["adet"], "kg": kg(v["kg"]), "brutTutar": tl(v["brut"]),
                                   "hakedis": tl(v["hakedis"])} for k, v in r["sinif"].items()}}

    @app.get(A + "/raporlar/borsa-tescil")
    async def rapor_borsa(req: Request, tarih: str | None = None):
        rol, _ = oturum(req)
        r = islem(lambda d, an: rapor.borsa_tescil(d, rol, tarih or an[:10]))
        return [{"fisNo": x["teslimat"].fis_no, "ureticiId": x["uretici"].id,
                 "uretici": x["uretici"].ad + " " + x["uretici"].soyad, "sinif": x["teslimat"].sonuc.sinif,
                 "kg": kg(x["teslimat"].sonuc.degerlenen), "brutTutar": tl(x["teslimat"].sonuc.brut),
                 "borsaKesintisi": tl(x["teslimat"].sonuc.borsa), "sonTescilGunu": x["son_gun"]} for x in r]

    @app.post(A + "/sezon/kapat")
    async def sezon_kapat(req: Request):
        rol, _ = oturum(req)

        def f(d, an):
            yetki.kontrol(rol, "sezon")
            d.sezon_kapali = True
            iz(d, an, rol, "Sezon", f"{d.sezon_yil} sezonu kapatıldı")
            return {"sezon": d.sezon_yil, "sezonKapali": True}
        return islem(f)

    @app.post(A + "/sezon/ac")
    async def sezon_ac(req: Request):
        rol, _ = oturum(req)

        def f(d, an):
            yetki.kontrol(rol, "sezon")
            d.sezon_kapali = False
            iz(d, an, rol, "Sezon", f"{d.sezon_yil} sezonu açıldı")
            return {"sezon": d.sezon_yil, "sezonKapali": False}
        return islem(f)

    @app.get(A + "/kayitlar")
    async def kayitlar(req: Request):
        rol, _ = oturum(req)
        yetki.kontrol(rol, "personel_okuma")
        return [{**k, "an": zaman(k["an"])} for k in durum["d"].kayit[:500]]


    # Çıktılar (K-21): PDF ve Excel'in açtığı CSV. Yalnızca okur; kayıtları değiştirmez.
    @app.get(A + "/ciktilar/{tur}")
    async def cikti(req: Request, tur: str, bicim: str = "pdf", kimlik: str = "", tarih: str | None = None):
        rol, uid = oturum(req)
        if bicim not in ("pdf", "csv"):
            raise Hata(400, "GECERSIZ_ISTEK", "bicim pdf ya da csv olmalı")
        d, an = durum["d"], durum["saat"].simdi()
        gun_ = tarih or an[:10]
        turler = {
            "kantar-fisi": lambda: ciktilar.fis(d, rol, uid, kimlik),
            "makbuz": lambda: ciktilar.makbuz(d, rol, uid, kimlik),
            "dokum": lambda: ciktilar.dokum(d, rol, uid, kimlik),
            "gunluk-alim": lambda: ciktilar.gunluk_alim(d, rol, gun_),
            "borsa-tescil": lambda: ciktilar.borsa_tescil(d, rol, gun_),
            "ureticiler": lambda: ciktilar.ureticiler(d, rol),
            "teslimatlar": lambda: ciktilar.teslimatlar(d, rol),
            "odemeler": lambda: ciktilar.odemeler(d, rol),
            "avanslar": lambda: ciktilar.avanslar(d, rol),
            "stok": lambda: ciktilar.stok_belgesi(d, rol),
            "satis-fisi": lambda: ciktilar.satis_fisi(d, rol, kimlik),
            "fiyatlar": lambda: ciktilar.fiyatlar(d, rol, an),
            "islem-gunlugu": lambda: ciktilar.gunluk(d, rol),
            "kullanicilar": lambda: ciktilar.kullanici_listesi(rol, durum["kimlik"].tum_liste()),
        }
        if tur not in turler:
            raise Hata(404, "CIKTI_YOK", "Böyle bir çıktı yok")
        with kilit:   # belge hazırlanırken kayıt değişmesin
            b = turler[tur]()
        if rol == "URETICI":
            u = uretici.getir(d, uid)
            b.hazirlayan = f"{u.ad} {u.soyad} (üretici)"
        else:
            b.hazirlayan = f"{KISI.get()} ({ciktilar.ROL_AD[rol]})" if KISI.get() else ciktilar.ROL_AD[rol]
        b.an = ciktilar.gun(an)
        icerik, tip = ((belge_yazici.pdf(b), "application/pdf") if bicim == "pdf"
                       else (belge_yazici.csv_yaz(b), "text/csv; charset=utf-8"))
        return Response(icerik, media_type=tip, headers={
            "Content-Disposition": f'attachment; filename="{b.ad}.{bicim}"', "Cache-Control": "no-store"})

    @app.get(A + "/arayuz/ozet", include_in_schema=False)
    async def arayuz_ozet(req: Request):
        """Web arayüzü için okuma ucu (arayüz bağdaştırıcısı): kayıtlar tek seferde.
        Personel bütün kayıtları, üretici yalnızca kendi kayıtlarını alır (K-19).
        Yazma işlemleri yalnızca sözleşmedeki uç noktalardan yapılır."""
        rol, uid = oturum(req)
        if rol != "URETICI":
            yetki.kontrol(rol, "personel_okuma")
        d = durum["d"]
        with kilit:
            alanlar = ("ureticiler", "teslimatlar", "fiyatlar", "avanslar", "odemeler", "duzeltmeler",
                       "cikislar", "parametreler", "kayit")
            v = {k: _arayuz_bicimi(getattr(d, k)) for k in alanlar}
            if rol == "URETICI":
                v["ureticiler"] = [x for x in v["ureticiler"] if x["id"] == uid]
                for k in ("teslimatlar", "avanslar", "odemeler", "duzeltmeler"):
                    v[k] = [x for x in v[k] if x["ureticiId"] == uid]
                v["cikislar"], v["kayit"] = [], []
            return {"surum": 1, "sezon": {"yil": d.sezon_yil, "kapali": d.sezon_kapali}, **v,
                    "sayac": dict(d.sayac) if rol != "URETICI" else {}, "saat": durum["saat"].simdi(),
                    "testModu": test_modu}

    @app.get(A + "/vitrin")
    async def vitrin():
        """Herkese açık tanıtım sayfası: geçerli fiyatlar, oranlar ve sezon özeti (kişisel veri yok)."""
        d = durum["d"]
        with kilit:
            st = [t for t in d.teslimatlar if t.durum.value != "IPTAL"]
            kgs = sum(t.sonuc.degerlenen for t in st if t.sonuc and t.durum in STOKTA)
            return {"sezon": {"yil": d.sezon_yil, "kapali": d.sezon_kapali},
                    "fiyatlar": _arayuz_bicimi(d.fiyatlar), "parametreler": _arayuz_bicimi(d.parametreler),
                    "istatistik": {"teslimat": len(st), "kg": kgs, "uretici": len(d.ureticiler)},
                    "saat": durum["saat"].simdi(), "testModu": test_modu}

    @app.post(A + "/oturum")
    async def oturum_ac(req: Request):
        b = await govde(req)
        r = durum["kimlik"].giris(b.get("kullaniciAdi"), b.get("parola"))
        if r == "KILITLI":
            raise Hata(423, "HESAP_KILITLI", "Art arda 5 hatalı deneme: hesap 5 dakika kilitlendi")
        if r == "HATALI":
            raise Hata(401, "HATALI_GIRIS", "Kullanıcı adı ya da parola yanlış")
        token, k = r
        with yazma() as d:
            iz(d, durum["saat"].simdi(), k["rol"], "Giriş", k["ad"])
            d.kayit[0]["kisi"] = k["ad"]
        return {"token": token, "kullanici": k}

    @app.post(A + "/oturum/uretici")
    async def oturum_uretici(req: Request):
        """Üretici girişi: TCKN ve kayıtlı telefonun son 4 hanesi (gösterim)."""
        b = await govde(req)
        tckn, son4 = str(b.get("tckn") or "").strip(), str(b.get("telefonSon4") or "").strip()
        anahtar = "u:" + tckn
        if durum["kimlik"].deneme_kontrol(anahtar):
            raise Hata(423, "HESAP_KILITLI", "Art arda 5 hatalı deneme: 5 dakika bekleyin")
        u = next((x for x in durum["d"].ureticiler if x.tckn == tckn), None)
        tel = "".join(c for c in (u.telefon if u else "") if c.isdigit())
        dogru = bool(u) and len(son4) == 4 and tel.endswith(son4)
        durum["kimlik"].hata_say(anahtar, dogru)
        if not dogru:
            raise Hata(401, "HATALI_GIRIS", "TCKN ya da telefonun son 4 hanesi yanlış")
        return {"token": durum["kimlik"].uretici_tokeni(u.id),
                "kullanici": {"ureticiId": u.id, "ad": f"{u.ad} {u.soyad}", "rol": "URETICI"}}

    @app.get(A + "/oturum")
    async def oturum_bilgi(req: Request):
        rol, uid = oturum(req)
        return {"rol": rol, "ad": KISI.get(), "ureticiId": uid}

    @app.get(A + "/kullanicilar")
    async def kullanici_listesi():
        """Giriş ekranı için gösterim kullanıcıları (şifresiz; ders projesi)."""
        return kullanicilar.liste()

    # Hesap yönetimi: yalnızca sistem yöneticisi (ADMIN)
    def _sonuc(r: dict) -> dict:
        if "hata" in r:
            raise Hata(*r["hata"])
        return r

    @app.get(A + "/yonetim/kullanicilar")
    async def hesap_listesi(req: Request):
        rol, _ = oturum(req)
        yetki.kontrol(rol, "kullanici_yonet")
        return durum["kimlik"].tum_liste()

    @app.post(A + "/yonetim/kullanicilar", status_code=201)
    async def hesap_ekle(req: Request):
        rol, _ = oturum(req)
        yetki.kontrol(rol, "kullanici_yonet")
        b = await govde(req)
        k = _sonuc(durum["kimlik"].ekle(b.get("kullaniciId"), b.get("ad"), b.get("rol"), b.get("parola"),
                                        yetki.PERSONEL_ROLLERI))
        with yazma() as d:
            iz(d, durum["saat"].simdi(), rol, "Kullanıcı eklendi", f"{k['ad']} ({k['kullaniciId']}, {k['rol']})")
            d.kayit[0]["kisi"] = KISI.get()
        return k

    @app.delete(A + "/yonetim/kullanicilar/{kid}")
    async def hesap_sil(kid: str, req: Request):
        rol, _ = oturum(req)
        yetki.kontrol(rol, "kullanici_yonet")
        k = _sonuc(durum["kimlik"].sil(kid, KULLANICI.get()))
        with yazma() as d:
            iz(d, durum["saat"].simdi(), rol, "Kullanıcı silindi", f"{k['ad']} ({k['kullaniciId']}, {k['rol']})")
            d.kayit[0]["kisi"] = KISI.get()
        return {"silindi": k["kullaniciId"]}

    @app.get(A + "/saat")
    async def saat_oku():
        return {"an": zaman(durum["saat"].simdi()), "testModu": test_modu}

    if test_modu:  # Sahte saat ve sıfırlama: yalnızca testte (FISTIK_TEST_MODU=1)
        @app.post("/_test/saat")
        async def _saat(req: Request):
            b = await govde(req)
            durum["saat"].an = zaman_oku(b.get("an"))
            return {"an": zaman(durum["saat"].an)}

        @app.post("/_test/sifirla")
        async def _sifirla():
            with kilit:
                durum["d"] = BellekDepo()
                if durum.get("vt"):
                    durum["vt"].bosalt()
                durum["saat"] = SahteSaat()
                durum["kimlik"].sayaclari_sifirla()  # açık oturumlar geçerli kalır
                durum["kimlik"].hesaplari_sifirla()
            return {"tamam": True}

    @app.get("/", include_in_schema=False)
    async def ana_sayfa():
        if WEB.exists():
            return FileResponse(WEB)
        return JSONResponse({"mesaj": "Fıstık Alım Sistemi API · /docs"})

    # Site kapısı: FISTIK_SITE_SIFRE tanımlıysa site yalnız şifreyi bilenlere açılır.
    site_sifre = os.environ.get("FISTIK_SITE_SIFRE", "")
    if site_sifre:
        from fistik.api import kapi
        kapi.kur(app, site_sifre, lambda: durum.get("tohumlaniyor", False))

    # Gösterim sunucusu: test modunda açılışta örnek veri yüklenir (FISTIK_ORNEK_VERI=0 ile kapatılır).
    ornek = os.environ.get("FISTIK_ORNEK_VERI", "1" if ortamdan else "0") == "1"
    if test_modu and ornek and durum["d"].ureticiler:
        # Veritabanında örnek gün zaten var (sunucu yeniden açıldı): sahte saat o günün 13.00'ünden sürer,
        # yoksa 08.00'e dönen saat sabahki kayıtların gerisinde kalırdı.
        from fistik.api import ornek_veri
        durum["saat"].an = ornek_veri.GUN + "13:00:00"
    if test_modu and ornek and not durum["d"].ureticiler:   # veritabanı doluysa yeniden yükleme
        from fistik.api import ornek_veri
        durum["tohumlaniyor"] = True
        try:
            ornek_veri.yukle(app)
        finally:
            durum["tohumlaniyor"] = False

    return app


app = uygulama_olustur()
