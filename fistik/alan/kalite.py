"""Kalite modülü. Gizlediği karar: sınıf eşikleri ve nem kesintisi formülü
(K-06, K-07, K-08, K-09, KT-1). Teslimatın sınıflandırma ve itiraz geçişleri de
buradadır."""
from __future__ import annotations

from fistik.alan import fiyat, kesinti, stok, yetki
from fistik.alan.temel import Hata, Olcum, Sonuc, Teslimat, TeslimatDurumu, bul, iz, kg, sayi, sezon_acik, tl, yuvarla
from fistik.portlar import Depo


def sinif_bul(citlak: int, p: dict[str, int]) -> str:
    """KT-1: sınır değeri üst sınıfa girer."""
    if citlak >= p["A_ESIK"]:
        return "A"
    if citlak >= p["B_ESIK"]:
        return "B"
    return "C"


def nem_kesintisi(net: int, nem: int, p: dict[str, int]) -> int:
    """K-08: nem ≤ eşik → 0; üstünde net × (nem − eşik) / 100, 0,1 kg'a yarım yukarı."""
    if nem <= p["NEM_ESIK"]:
        return 0
    return yuvarla(net * (nem - p["NEM_ESIK"]), 1000)


def degerle(d: Depo, t: Teslimat, net: int, citlak: int, nem: int, sabit_fiyat: int | None = None) -> Sonuc | None:
    """Teslimatın sonucunu hesaplar; nem red sınırını aşarsa None döner."""
    p = fiyat.parametreler(d, t.tartim_ani)
    if nem > p["NEM_RED"]:
        return None
    sinif = sinif_bul(citlak, p)
    birim = sabit_fiyat if sabit_fiyat is not None else fiyat.gecerli_fiyat(d, sinif, t.tartim_ani)
    if birim is None:
        raise Hata(422, "FIYAT_TANIMSIZ", f"{sinif} sınıfı için tartım anında ({t.tartim_ani}) geçerli fiyat yok")
    nk = nem_kesintisi(net, nem, p)
    degerlenen = net - nk
    vergi = bul(d.ureticiler, t.uretici_id, "URETICI_YOK", "Üretici").vergi_durumu
    r = kesinti.tutar_hesapla(degerlenen, birim, vergi, p)
    return Sonuc(sinif, nk, degerlenen, birim, r["brut"], r["stopaj"], r["borsa"], r["bagkur"], r["hakedis"])


def siniflandir(d: Depo, rol: str, an: str, teslimat_id: str, citlak_orani, nem_orani) -> Teslimat:
    yetki.kontrol(rol, "siniflandir")
    sezon_acik(d)
    t = bul(d.teslimatlar, teslimat_id, "TESLIMAT_YOK", "Teslimat")
    if t.durum not in (TeslimatDurumu.TARTILDI, TeslimatDurumu.ITIRAZDA):
        raise Hata(409, "GECERSIZ_DURUM", f"Teslimat {t.durum.value} durumunda sınıflandırılamaz")
    citlak, nem = sayi(citlak_orani, 2), sayi(nem_orani, 1)
    if citlak is None or nem is None or not (0 <= citlak <= 10000) or not (0 <= nem <= 1000):
        raise Hata(422, "GECERSIZ_OLCUM", "Çıtlak (en fazla 2 ondalık) ve nem (en fazla 1 ondalık) 0–100 arasında olmalı")
    sonuc = degerle(d, t, t.net, citlak, nem)
    stok.koru(d, t, sonuc)
    once = t.durum
    t.olcum = Olcum(citlak, nem, an)
    if sonuc is None:
        t.durum, t.sonuc = TeslimatDurumu.REDDEDILDI, None
        ayrinti = "Nem red sınırının üstünde: reddedildi"
    else:
        t.durum, t.sonuc = TeslimatDurumu.SINIFLANDIRILDI, sonuc
        ayrinti = f"Sınıf {sonuc.sinif}, değerlenen {kg(sonuc.degerlenen)} kg, hakediş {tl(sonuc.hakedis)} TL"
    olay = "Yeniden sınıflandırıldı" if once == TeslimatDurumu.ITIRAZDA else "Sınıflandırıldı"
    t.gecmis.append({"an": an, "rol": rol, "olay": olay, "ayrinti": ayrinti})
    iz(d, an, rol, "Sınıflandırma", f"{t.fis_no} · {ayrinti}")
    return t


def itiraz(d: Depo, rol: str, an: str, teslimat_id: str) -> Teslimat:
    yetki.kontrol(rol, "itiraz")
    sezon_acik(d)
    t = bul(d.teslimatlar, teslimat_id, "TESLIMAT_YOK", "Teslimat")
    if t.durum != TeslimatDurumu.SINIFLANDIRILDI:
        raise Hata(409, "GECERSIZ_DURUM", "Yalnızca SINIFLANDIRILDI teslimata itiraz edilebilir")
    if t.itiraz_kullanildi:
        raise Hata(409, "ITIRAZ_HAKKI_YOK", "Bu teslimat için itiraz hakkı kullanıldı")
    t.durum, t.itiraz_kullanildi = TeslimatDurumu.ITIRAZDA, True
    t.gecmis.append({"an": an, "rol": rol, "olay": "İtiraz", "ayrinti": "Yeniden ölçüm bekleniyor"})
    iz(d, an, rol, "İtiraz", t.fis_no)
    return t
