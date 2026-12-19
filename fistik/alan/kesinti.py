"""Kesinti modülü. Gizlediği karar: hangi kesintinin, hangi oranla, hangi tabandan
alındığı (K-14, KT-2). Her kesinti bir stratejidir: yeni bir kesinti türü bu
listeye bir satır eklemekle gelir."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from fistik.alan.temel import yuvarla


@dataclass(frozen=True)
class KesintiKurali:
    ad: str
    oran_anahtari: str
    uygulanir: Callable[[str], bool]


KURALLAR: tuple[KesintiKurali, ...] = (
    KesintiKurali("stopaj", "STOPAJ_BP", lambda vergi: vergi == "MUSTAHSIL"),
    KesintiKurali("borsa", "BORSA_BP", lambda vergi: True),
    KesintiKurali("bagkur", "BAGKUR_BP", lambda vergi: vergi == "MUSTAHSIL"),
)


def tutar_hesapla(degerlenen: int, kurus_kg: int, vergi: str, p: dict[str, int]) -> dict[str, int]:
    """KT-2 hesap sırası: brüt tutar kuruşa yuvarlanır; her kesinti brütten ayrı
    hesaplanıp kuruşa yuvarlanır; hakediş = brüt − kesintiler."""
    brut = yuvarla(degerlenen * kurus_kg, 10)
    kesintiler = {k.ad: (yuvarla(brut * p[k.oran_anahtari], 10000) if k.uygulanir(vergi) else 0) for k in KURALLAR}
    return {"brut": brut, **kesintiler, "hakedis": brut - sum(kesintiler.values())}
