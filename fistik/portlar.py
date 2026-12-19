"""Portlar (ADR-001): iş kurallarının dış dünyadan ne beklediği.

Çekirdek yalnızca bu arayüzleri bilir; gerçek veritabanı, banka ya da saat
bağdaştırıcıların arkasındadır ve testte sahteleriyle değiştirilir.
"""
from __future__ import annotations

from typing import Protocol

from fistik.alan.temel import Avans, Cikis, Duzeltme, Fiyat, Odeme, ParametreSurumu, Teslimat, Uretici


class Depo(Protocol):
    """Kayıtların nasıl ve nerede saklandığını gizler."""
    sezon_yil: int
    sezon_kapali: bool
    ureticiler: list[Uretici]
    teslimatlar: list[Teslimat]
    fiyatlar: list[Fiyat]
    avanslar: list[Avans]
    odemeler: list[Odeme]
    duzeltmeler: list[Duzeltme]
    cikislar: list[Cikis]
    parametreler: list[ParametreSurumu]
    kayit: list[dict]

    def yeni_id(self, harf: str) -> str: ...


class Saat(Protocol):
    """Şu anın ne olduğunu gizler (tartım anını sunucu belirler)."""

    def simdi(self) -> str: ...
