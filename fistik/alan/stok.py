"""Stok modülü. Gizlediği karar: stokun hangi anahtarla (sınıf, sezon) ve hangi
anda güncellendiği (K-18, D-2, D-3). Stok saklanmaz, kayıtlardan türetilir;
böylece D-2 ve D-3 kendiliğinden doğru kalır."""
from __future__ import annotations

from fistik.alan import yetki
from fistik.alan.temel import STOKTA, Cikis, Hata, Sonuc, Teslimat, TeslimatDurumu, iz, kg, sayi
from fistik.portlar import Depo


def hesapla(d: Depo) -> dict[str, int]:
    r = {"analiz_bekleyen": 0, "A": 0, "B": 0, "C": 0}
    for t in d.teslimatlar:
        if t.durum == TeslimatDurumu.TARTILDI:
            r["analiz_bekleyen"] += t.net
        if t.durum in STOKTA and t.sonuc:
            r[t.sonuc.sinif] += t.sonuc.degerlenen
    for c in d.cikislar:
        r[c.sinif] -= c.kg
    return r


def koru(d: Depo, t: Teslimat, yeni: Sonuc | None) -> None:
    """Bir teslimatın stoktaki payı değişirken eski sınıf eksiye düşmesin (D-2)."""
    if not t.sonuc or t.durum not in STOKTA:
        return
    st = hesapla(d)
    kalan = st[t.sonuc.sinif] - t.sonuc.degerlenen + (yeni.degerlenen if yeni and yeni.sinif == t.sonuc.sinif else 0)
    if kalan < 0:
        raise Hata(409, "YETERSIZ_STOK", f"{t.sonuc.sinif} stoğu bu değişikliği karşılamıyor; o sınıftan çıkış yapılmış")


def cikis(d: Depo, rol: str, an: str, sinif, miktar, neden) -> dict[str, int]:
    yetki.kontrol(rol, "stok_cikis")
    if sinif not in ("A", "B", "C") or neden not in ("SATIS", "FIRE"):
        raise Hata(400, "GECERSIZ_ISTEK", "Sınıf (A, B, C) ve neden (SATIS, FIRE) zorunlu")
    m = sayi(miktar, 1)
    if m is None or m <= 0:
        raise Hata(422, "GECERSIZ_AGIRLIK", "Miktar sıfırdan büyük ve en fazla 1 ondalıklı olmalı")
    mevcut = hesapla(d)[sinif]
    if m > mevcut:
        raise Hata(422, "YETERSIZ_STOK", f"{sinif} stoğu yetersiz", {"mevcut": kg(mevcut)})
    d.cikislar.append(Cikis(d.yeni_id("C"), sinif, m, neden, an))
    iz(d, an, rol, "Stok çıkışı", f"{sinif} · {kg(m)} kg · {neden}")
    return hesapla(d)
