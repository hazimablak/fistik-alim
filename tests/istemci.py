"""Kara kutu test istemcisi: sisteme YALNIZCA arayüz sözleşmesi (REST) üzerinden konuşur.

FISTIK_URL ortam değişkeni verilirse (ör. http://localhost:8000) çalışan bir
sunucuya bağlanır; verilmezse uygulamayı test modunda süreç içinde açar.
Beklenen değerler bu dosyada değil, testlerin içinde ve spesifikasyondan gelir.
"""
from __future__ import annotations

import os

import httpx

A = "/api/v1"


class Cevap:
    def __init__(self, r: httpx.Response):
        self.status = r.status_code
        try:
            self.json = r.json()
        except ValueError:
            self.json = None

    @property
    def hata(self) -> str | None:
        return self.json.get("hata") if isinstance(self.json, dict) else None

    def __repr__(self) -> str:
        return f"<{self.status} {self.json}>"


class Api:
    def __init__(self):
        url = os.environ.get("FISTIK_URL")
        if url:
            self.c = httpx.Client(base_url=url, timeout=30)
        else:
            from fastapi.testclient import TestClient

            from fistik.api.uygulama import uygulama_olustur
            self.c = TestClient(uygulama_olustur(test_modu=True))
        self.sifirla()

    # ---- ham çağrılar ----
    def istek(self, yontem: str, yol: str, rol: str | None = None, json=None, params=None) -> Cevap:
        h = {"Authorization": f"Bearer {rol}"} if rol else {}
        return Cevap(self.c.request(yontem, yol if yol.startswith("/_") else A + yol, headers=h, json=json, params=params))

    def sifirla(self):
        assert self.c.post("/_test/sifirla").status_code == 200

    def saat(self, an: str):
        assert self.c.post("/_test/saat", json={"an": an}).status_code == 200

    # ---- sözleşmedeki uç noktalar ----
    def uretici_kaydet(self, rol="KANTARCI", **alan) -> Cevap:
        return self.istek("POST", "/ureticiler", rol, json=alan)

    def tart(self, uretici_id, brut, cuval, rol="KANTARCI", getiren=None) -> Cevap:
        g = {"ureticiId": uretici_id, "brutKg": brut, "cuvalSayisi": cuval}
        if getiren:
            g["getirenKisi"] = getiren
        return self.istek("POST", "/teslimatlar", rol, json=g)

    def siniflandir(self, tid, citlak, nem, rol="EKSPER") -> Cevap:
        return self.istek("POST", f"/teslimatlar/{tid}/siniflandirma", rol, json={"citlakOrani": citlak, "nemOrani": nem})

    def itiraz(self, tid, rol="KANTARCI") -> Cevap:
        return self.istek("POST", f"/teslimatlar/{tid}/itiraz", rol)

    def duzelt(self, tid, rol="YONETICI", **g) -> Cevap:
        return self.istek("POST", f"/teslimatlar/{tid}/duzeltme", rol, json=g)

    def teslimat_iptal(self, tid, gerekce="yanlış kayıt", rol="YONETICI") -> Cevap:
        return self.istek("POST", f"/teslimatlar/{tid}/iptal", rol, json={"gerekce": gerekce})

    def teslimat(self, tid) -> dict:
        r = self.istek("GET", f"/teslimatlar/{tid}", "YONETICI")
        assert r.status == 200, r
        return r.json["teslimat"]

    def fiyat(self, sinif, tl_kg, baslangic=None, rol="YONETICI") -> Cevap:
        g = {"sinif": sinif, "tlKg": tl_kg}
        if baslangic:
            g["gecerlilikBaslangic"] = baslangic
        return self.istek("POST", "/fiyatlar", rol, json=g)

    def avans(self, uretici_id, tutar, rol="YONETICI") -> Cevap:
        return self.istek("POST", "/avanslar", rol, json={"ureticiId": uretici_id, "tutar": tutar})

    def odeme_hazirla(self, uretici_id, rol="MUHASEBE") -> Cevap:
        return self.istek("POST", "/odemeler", rol, json={"ureticiId": uretici_id})

    def odeme_onay(self, oid, rol="YONETICI") -> Cevap:
        return self.istek("POST", f"/odemeler/{oid}/onay", rol)

    def odeme_iptal(self, oid, rol="YONETICI") -> Cevap:
        return self.istek("POST", f"/odemeler/{oid}/iptal", rol)

    def banka(self, oid, basarili: bool, rol="BANKA") -> Cevap:
        return self.istek("POST", f"/odemeler/{oid}/banka-sonucu", rol, json={"basarili": basarili, "referans": "TST"})

    def odeme(self, oid) -> dict:
        return next(o for o in self.istek("GET", "/odemeler", "YONETICI").json if o["odemeId"] == oid)

    def stok(self) -> dict:
        return self.istek("GET", "/stok", "YONETICI").json

    def stok_cikis(self, sinif, kg, neden="SATIS", rol="YONETICI") -> Cevap:
        return self.istek("POST", "/stok/cikislar", rol, json={"sinif": sinif, "kg": kg, "neden": neden})

    def dokum(self, uretici_id, rol="YONETICI") -> Cevap:
        return self.istek("GET", f"/ureticiler/{uretici_id}/dokum", rol)

    def bakiye(self, uretici_id) -> str:
        return self.dokum(uretici_id).json["bakiye"]

    def sezon_kapat(self, rol="YONETICI") -> Cevap:
        return self.istek("POST", "/sezon/kapat", rol)

    # ---- ortak başlangıç durumu (Kabul kriterleri bölümü) ----
    def kur(self, vergi="MUSTAHSIL", tckn="12345678901", ad="Ali", fiyatlar=True) -> str:
        """Sezon 2026 açık; Ali Yılmaz kayıtlı; 15.09.2026 08:00'den geçerli
        A = 400,00, B = 350,00, C = 280,00 TL/kg. Saat 07:00'de bırakılır."""
        self.saat("2026-09-15T07:00:00")
        r = self.uretici_kaydet(ad=ad, soyad="Yılmaz", tckn=tckn, telefon="0555 000 00 01",
                                iban="TR" + tckn[-1] * 24, vergiDurumu=vergi)
        assert r.status == 201, r
        if fiyatlar and not getattr(self, "_fiyat_var", False):
            for k, f in (("A", "400.00"), ("B", "350.00"), ("C", "280.00")):
                assert self.fiyat(k, f, "2026-09-15T08:00:00").status == 201
            self._fiyat_var = True
        return r.json["ureticiId"]

    def ac10(self, vergi="MUSTAHSIL") -> tuple[str, str]:
        """AC-10'un teslimatı: 10:00'da brüt 1.000,0 kg / 20 çuval; 11:00'de %88 çıtlak, %9 nem."""
        uid = self.kur(vergi)
        self.saat("2026-09-15T10:00:00")
        tid = self.tart(uid, "1000.0", 20).json["teslimatId"]
        self.saat("2026-09-15T11:00:00")
        assert self.siniflandir(tid, "88.00", "9.0").status == 200
        return uid, tid
