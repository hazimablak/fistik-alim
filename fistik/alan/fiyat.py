"""Fiyat modülü. Gizlediği karar: fiyatın ve parametrelerin nasıl sürümlendiği ve
hangi anın geçerli sayıldığı (K-10, K-11, ADR-002, ADR-003)."""
from __future__ import annotations

from fistik.alan import yetki
from fistik.alan.temel import Fiyat, Hata, ParametreSurumu, sayi
from fistik.portlar import Depo

SINIFLAR = ("A", "B", "C")

VARSAYILAN_PARAM: dict[str, int] = {
    "DARA": 5,            # 0,5 kg / çuval
    "KAPASITE": 300000,   # 30.000,0 kg
    "A_ESIK": 8500,       # %85,00
    "B_ESIK": 7500,       # %75,00
    "NEM_ESIK": 70,       # %7,0
    "NEM_RED": 150,       # %15,0
    "AVANS_BP": 5000,     # %50
    "STOPAJ_BP": 200,     # %2
    "BORSA_BP": 20,       # %0,2
    "BAGKUR_BP": 100,     # %1
}


def parametreler(d: Depo, an: str) -> dict[str, int]:
    """O anda geçerli parametre sürümü."""
    secili = d.parametreler[0]
    for p in d.parametreler:
        if p.baslangic <= an:
            secili = p
    return secili.deger


def gecerli_fiyat(d: Depo, sinif: str, an: str) -> int | None:
    """Başlangıcı an'dan küçük ya da eşit olanların en sonuncusu (KT-3)."""
    secili: Fiyat | None = None
    for f in d.fiyatlar:
        if f.sinif == sinif and f.baslangic <= an and (secili is None or f.baslangic >= secili.baslangic):
            secili = f
    return secili.kurus_kg if secili else None


def fiyat_gir(d: Depo, rol: str, an: str, sinif: str, tl_kg, baslangic: str | None) -> Fiyat:
    yetki.kontrol(rol, "fiyat_gir")
    if sinif not in SINIFLAR:
        raise Hata(400, "GECERSIZ_ISTEK", "Sınıf A, B ya da C olmalı")
    k = sayi(tl_kg, 2)
    if k is None or k <= 0:
        raise Hata(422, "GECERSIZ_FIYAT", "Fiyat sıfırdan büyük ve en fazla 2 ondalıklı olmalı")
    bas = baslangic or an
    if bas < an:
        raise Hata(422, "GECMIS_FIYAT", "Geçmişe dönük fiyat girilemez")
    f = Fiyat(d.yeni_id("F"), sinif, k, bas, an)
    d.fiyatlar.append(f)
    return f


def parametre_guncelle(d: Depo, rol: str, an: str, yeni: dict[str, int]) -> dict[str, int]:
    yetki.kontrol(rol, "param_guncelle")
    deger = {**parametreler(d, an)}
    for k, v in yeni.items():
        if k not in VARSAYILAN_PARAM:
            raise Hata(400, "GECERSIZ_ISTEK", f"Bilinmeyen parametre: {k}")
        deger[k] = v
    for k, v in deger.items():
        if not isinstance(v, int) or isinstance(v, bool) or v < 0:
            raise Hata(422, "GECERSIZ_PARAMETRE", f"{k} geçersiz")
    if deger["B_ESIK"] > deger["A_ESIK"] or deger["NEM_ESIK"] > deger["NEM_RED"]:
        raise Hata(422, "GECERSIZ_PARAMETRE", "Eşikler sırasız")
    # Üst sınırlar, lean/FistikKanit teoremlerinin varsayımlarıdır (HKA-09):
    # bunlar olmadan değerlenen ağırlık ya da hakediş eksiye düşebilir, avans hakedişi aşabilir.
    if deger["A_ESIK"] > 10000 or deger["NEM_RED"] > 1000:
        raise Hata(422, "GECERSIZ_PARAMETRE", "Oranlar %100'ü geçemez")
    if deger["AVANS_BP"] > 10000:
        raise Hata(422, "GECERSIZ_PARAMETRE", "Avans oranı %100'ü geçemez")
    if deger["STOPAJ_BP"] + deger["BORSA_BP"] + deger["BAGKUR_BP"] > 5000:
        raise Hata(422, "GECERSIZ_PARAMETRE", "Kesinti oranlarının toplamı %50'yi geçemez")
    if deger["KAPASITE"] <= 0:
        raise Hata(422, "GECERSIZ_PARAMETRE", "Kantar kapasitesi sıfırdan büyük olmalı")
    d.parametreler.append(ParametreSurumu(an, deger))
    return deger
