"""Bellek bağdaştırıcıları: Depo ve Saat portlarının basit gerçekleştirmeleri.

BellekDepo kayıtları süreç belleğinde tutar. Kalıcı bir veritabanı (PostgreSQL)
bağdaştırıcısı aynı Depo arayüzünü gerçekleştirir; çekirdek farkı görmez.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from zoneinfo import ZoneInfo

from fistik.alan.fiyat import VARSAYILAN_PARAM
from fistik.alan.temel import Avans, Cikis, Duzeltme, Fiyat, Odeme, ParametreSurumu, Teslimat, Uretici

TR = ZoneInfo("Europe/Istanbul")


@dataclass
class BellekDepo:
    sezon_yil: int = 2026
    sezon_kapali: bool = False
    ureticiler: list[Uretici] = field(default_factory=list)
    teslimatlar: list[Teslimat] = field(default_factory=list)
    fiyatlar: list[Fiyat] = field(default_factory=list)
    avanslar: list[Avans] = field(default_factory=list)
    odemeler: list[Odeme] = field(default_factory=list)
    duzeltmeler: list[Duzeltme] = field(default_factory=list)
    cikislar: list[Cikis] = field(default_factory=list)
    parametreler: list[ParametreSurumu] = field(
        default_factory=lambda: [ParametreSurumu("2000-01-01T00:00:00", dict(VARSAYILAN_PARAM))])
    kayit: list[dict] = field(default_factory=list)
    sayac: dict[str, int] = field(default_factory=dict)

    def yeni_id(self, harf: str) -> str:
        self.sayac[harf] = self.sayac.get(harf, 0) + 1
        return f"{harf}-{self.sezon_yil}-{self.sayac[harf]:06d}"


class SistemSaati:
    """Gerçek saat, Türkiye saatiyle."""

    def simdi(self) -> str:
        return datetime.now(TR).strftime("%Y-%m-%dT%H:%M:%S")


class SahteSaat:
    """Test için ayarlanabilen saat (yalnızca test modunda açılır)."""

    def __init__(self, an: str = "2026-09-15T08:00:00"):
        self.an = an

    def simdi(self) -> str:
        return self.an
