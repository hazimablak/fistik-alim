"""Ortak temel: hata tipi, birimler, yuvarlama, veri modeli.

Birimler (ADR-004): ağırlık = 0,1 kg (tam sayı), çıtlak = 0,01 %, nem = 0,1 %,
fiyat = kuruş/kg, para = kuruş, kesinti oranı = baz puan (1/10.000).
Kayan nokta hiç kullanılmaz.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Hata(Exception):
    """Sözleşmedeki hata cevabı: HTTP durumu + hata kodu + mesaj (+ ayrıntı)."""

    def __init__(self, status: int, kod: str, mesaj: str, ayrinti: dict | None = None):
        super().__init__(mesaj)
        self.status, self.kod, self.mesaj, self.ayrinti = status, kod, mesaj, ayrinti


def yuvarla(a: int, b: int) -> int:
    """a / b, yarım yukarı yuvarlanır (a ≥ 0, b > 0). K-15."""
    return (2 * a + b) // (2 * b)


_SAYI = re.compile(r"^-?\d+(\.\d+)?$")


def sayi(deger: Any, ondalik: int) -> int | None:
    """'1000,5' | '1000.5' | 1000.5 → ölçekli tam sayı; geçersizse None."""
    if deger is None or isinstance(deger, bool):
        return None
    t = str(deger).strip().replace(" ", "")
    if "," in t:
        t = t.replace(".", "").replace(",", ".")
    if not _SAYI.match(t):
        return None
    neg = t.startswith("-")
    tam, _, kes = t.lstrip("-").partition(".")
    if len(kes) > ondalik:
        return None
    v = int(tam) * 10**ondalik + int((kes + "0" * ondalik)[:ondalik] or 0)
    return -v if neg else v


def metin(v: int, ondalik: int) -> str:
    """Ölçekli tam sayı → API metni: 38808000, 2 → '388080.00'."""
    isaret = "-" if v < 0 else ""
    v = abs(v)
    if ondalik == 0:
        return f"{isaret}{v}"
    b = 10**ondalik
    return f"{isaret}{v // b}.{v % b:0{ondalik}d}"


def tl(k: int) -> str:
    return metin(k, 2)


def kg(d: int) -> str:
    return metin(d, 1)


# ---- Veri modeli -------------------------------------------------------------

class TeslimatDurumu(str, Enum):  # ADR-006: tek durum alanı
    TARTILDI = "TARTILDI"
    SINIFLANDIRILDI = "SINIFLANDIRILDI"
    ITIRAZDA = "ITIRAZDA"
    ODEME_BEKLIYOR = "ODEME_BEKLIYOR"
    ODENDI = "ODENDI"
    REDDEDILDI = "REDDEDILDI"
    IPTAL = "IPTAL"


class OdemeDurumu(str, Enum):
    HAZIRLANDI = "HAZIRLANDI"
    ONAYLANDI = "ONAYLANDI"
    TAMAMLANDI = "TAMAMLANDI"
    BASARISIZ = "BASARISIZ"
    IPTAL = "IPTAL"


class AvansDurumu(str, Enum):
    VERILDI = "VERILDI"
    MAHSUP_EDILDI = "MAHSUP_EDILDI"


STOKTA = {TeslimatDurumu.SINIFLANDIRILDI, TeslimatDurumu.ITIRAZDA,
          TeslimatDurumu.ODEME_BEKLIYOR, TeslimatDurumu.ODENDI}


@dataclass
class Uretici:
    id: str
    ad: str
    soyad: str
    tckn: str
    telefon: str
    iban: str
    vergi_durumu: str  # MUSTAHSIL | FATURALI
    kayit: str


@dataclass
class Olcum:
    citlak: int
    nem: int
    an: str


@dataclass
class Sonuc:
    sinif: str
    nem_kesintisi: int
    degerlenen: int
    birim_fiyat: int
    brut: int
    stopaj: int
    borsa: int
    bagkur: int
    hakedis: int


@dataclass
class Teslimat:
    id: str
    fis_no: str
    uretici_id: str
    tartim_ani: str
    brut: int
    cuval: int
    dara: int
    net: int
    getiren: str
    durum: TeslimatDurumu = TeslimatDurumu.TARTILDI
    itiraz_kullanildi: bool = False
    olcum: Olcum | None = None
    sonuc: Sonuc | None = None
    odeme_id: str | None = None
    gecmis: list[dict] = field(default_factory=list)


@dataclass
class Fiyat:
    id: str
    sinif: str
    kurus_kg: int
    baslangic: str
    giris: str


@dataclass
class Avans:
    id: str
    uretici_id: str
    tutar: int
    an: str
    durum: AvansDurumu = AvansDurumu.VERILDI
    odeme_id: str | None = None


@dataclass
class Odeme:
    id: str
    uretici_id: str
    teslimat_idleri: list[str]
    avans_idleri: list[str]
    duzeltme_idleri: list[str]
    hakedis_toplami: int
    avans_mahsup: int
    duzeltme_toplami: int
    odenecek: int
    olusturma: str
    durum: OdemeDurumu = OdemeDurumu.HAZIRLANDI
    banka_referans: str | None = None
    gecmis: list[dict] = field(default_factory=list)


@dataclass
class Duzeltme:
    id: str
    uretici_id: str
    teslimat_id: str | None
    tutar: int
    aciklama: str
    an: str
    kapandi: bool = False
    odeme_id: str | None = None


@dataclass
class Cikis:
    id: str
    sinif: str
    kg: int
    neden: str  # SATIS | FIRE
    an: str
    alici: str = ""        # satışta: kime
    birim_fiyat: int = 0   # satışta: kuruş/kg
    tutar: int = 0         # satışta: kuruş


@dataclass
class ParametreSurumu:
    baslangic: str
    deger: dict[str, int]


def iz(d: Any, an: str, rol: str, olay: str, ayrinti: str) -> None:
    """Denetim izi (QS-3): kim, ne zaman, ne yaptı. En yeni başta."""
    d.kayit.insert(0, {"an": an, "rol": rol, "olay": olay, "ayrinti": ayrinti})


def bul(liste: list, id_: str, kod: str, ad: str):
    for x in liste:
        if x.id == id_:
            return x
    raise Hata(404, kod, f"{ad} bulunamadı")


def sezon_acik(d: Any) -> None:
    if d.sezon_kapali:
        raise Hata(409, "SEZON_KAPALI", "Sezon kapalı; kayıt değiştirilemez")


def tam_sayi(v: Any) -> int | None:
    """JSON tam sayısı ya da rakam metni → int; aksi halde None."""
    if isinstance(v, bool):
        return None
    if isinstance(v, int):
        return v
    if isinstance(v, str) and v.strip().isdigit():
        return int(v.strip())
    return None
