"""Üretici Kayıt modülü. Gizlediği karar: TCKN ve IBAN doğrulama kuralları ve
üretici bilgisinin nasıl saklandığı (K-03)."""
from __future__ import annotations

import re

from fistik.alan import yetki
from fistik.alan.temel import Hata, Uretici, bul, iz
from fistik.portlar import Depo

_TCKN = re.compile(r"^[1-9]\d{10}$")
_IBAN = re.compile(r"^TR\d{24}$")


def kaydet(d: Depo, rol: str, an: str, ad, soyad, tckn, telefon, iban, vergi_durumu) -> Uretici:
    yetki.kontrol(rol, "uretici_kaydet")
    ad, soyad, telefon = (str(x or "").strip() for x in (ad, soyad, telefon))
    if not ad or not soyad or not telefon:
        raise Hata(400, "GECERSIZ_ISTEK", "Ad, soyad ve telefon zorunlu")
    tckn = str(tckn or "").strip()
    if not _TCKN.match(tckn):
        raise Hata(422, "GECERSIZ_TCKN", "TCKN 11 haneli olmalı ve 0 ile başlamamalı")
    iban = str(iban or "").replace(" ", "").upper()
    if not _IBAN.match(iban):
        raise Hata(422, "GECERSIZ_IBAN", "IBAN TR ile başlamalı ve ardından 24 rakam gelmeli")
    if vergi_durumu not in ("MUSTAHSIL", "FATURALI"):
        raise Hata(400, "GECERSIZ_ISTEK", "Vergi durumu MUSTAHSIL ya da FATURALI olmalı")
    if any(u.tckn == tckn for u in d.ureticiler):
        raise Hata(409, "TCKN_KAYITLI", "Bu TCKN ile kayıtlı bir üretici var")
    u = Uretici(d.yeni_id("U"), ad, soyad, tckn, telefon, iban, vergi_durumu, an)
    d.ureticiler.append(u)
    iz(d, an, rol, "Üretici kaydı", f"{ad} {soyad}")
    return u


def bul_tckn(d: Depo, rol: str, tckn) -> Uretici:
    yetki.kontrol(rol, "uretici_bul")
    for u in d.ureticiler:
        if u.tckn == str(tckn or "").strip():
            return u
    raise Hata(404, "URETICI_YOK", "Bu TCKN ile kayıtlı üretici yok")


def getir(d: Depo, uretici_id: str) -> Uretici:
    return bul(d.ureticiler, uretici_id, "URETICI_YOK", "Üretici")
