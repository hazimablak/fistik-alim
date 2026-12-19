"""Tartım modülü. Gizlediği karar: daranın nasıl hesaplandığı ve tartım
düzeltmelerinin geçmişinin nasıl tutulduğu (K-04, K-05, K-12, K-17, K-20)."""
from __future__ import annotations

from fistik.alan import fiyat, kalite, stok, uretici, yetki
from fistik.alan.temel import Duzeltme, Hata, OdemeDurumu, Teslimat, TeslimatDurumu, bul, iz, kg, sayi, sezon_acik, tam_sayi, tl
from fistik.portlar import Depo


def agirlik_dogrula(brut_kg, cuval_sayisi, p: dict[str, int]) -> dict[str, int]:
    brut = sayi(brut_kg, 1)
    if brut is None or brut <= 0 or brut > p["KAPASITE"]:
        raise Hata(422, "GECERSIZ_AGIRLIK",
                   f"Brüt ağırlık 0,1 ile {kg(p['KAPASITE'])} kg arasında ve en fazla 1 ondalıklı olmalı")
    cuval = tam_sayi(cuval_sayisi)
    if cuval is None or cuval < 0:
        raise Hata(400, "GECERSIZ_ISTEK", "Çuval sayısı 0 ya da pozitif tam sayı olmalı")
    dara = cuval * p["DARA"]
    if dara >= brut:
        raise Hata(422, "DARA_FAZLA", f"Dara ({kg(dara)} kg) brüt ağırlıktan küçük olmalı")
    return {"brut": brut, "cuval": cuval, "dara": dara, "net": brut - dara}


def tart(d: Depo, rol: str, an: str, uretici_id, brut_kg, cuval_sayisi, getiren_kisi=None) -> Teslimat:
    yetki.kontrol(rol, "tartim")
    sezon_acik(d)
    u = uretici.getir(d, uretici_id)
    a = agirlik_dogrula(brut_kg, cuval_sayisi, fiyat.parametreler(d, an))
    tid = d.yeni_id("T")
    t = Teslimat(id=tid, fis_no=tid.replace("T-", "F-", 1), uretici_id=u.id, tartim_ani=an,
                 getiren=str(getiren_kisi or "").strip(), **a)
    t.gecmis.append({"an": an, "rol": rol, "olay": "Tartıldı",
                     "ayrinti": f"Brüt {kg(a['brut'])} kg, {a['cuval']} çuval, net {kg(a['net'])} kg"})
    d.teslimatlar.append(t)
    iz(d, an, rol, "Tartım", f"{t.fis_no} · {u.ad} {u.soyad} · net {kg(t.net)} kg")
    return t


def getir(d: Depo, teslimat_id: str) -> Teslimat:
    return bul(d.teslimatlar, teslimat_id, "TESLIMAT_YOK", "Teslimat")


def duzelt(d: Depo, rol: str, an: str, teslimat_id: str, brut_kg, cuval_sayisi, gerekce) -> dict:
    yetki.kontrol(rol, "duzelt")
    gerekce = str(gerekce or "").strip()
    if not gerekce:
        raise Hata(422, "GEREKCE_ZORUNLU", "Düzeltme için gerekçe zorunlu")
    sezon_acik(d)
    t = getir(d, teslimat_id)
    if t.durum not in (TeslimatDurumu.TARTILDI, TeslimatDurumu.SINIFLANDIRILDI, TeslimatDurumu.ODENDI):
        raise Hata(409, "GECERSIZ_DURUM", f"{t.durum.value} durumundaki teslimat düzeltilemez")
    p = fiyat.parametreler(d, t.tartim_ani)
    a = agirlik_dogrula(kg(t.brut) if brut_kg is None else brut_kg, t.cuval if cuval_sayisi is None else cuval_sayisi, p)
    eski, yeni = f"Brüt {kg(t.brut)} kg, {t.cuval} çuval", f"Brüt {kg(a['brut'])} kg, {a['cuval']} çuval"

    if t.durum == TeslimatDurumu.ODENDI:  # K-17, ADR-005: kayıt değişmez
        if any(o.uretici_id == t.uretici_id and o.durum in (OdemeDurumu.HAZIRLANDI, OdemeDurumu.ONAYLANDI)
               for o in d.odemeler):
            # Fark süren ödemeye yansımaz; o ödeme önce iptal edilmeli ya da tamamlanmalı (HKA-08).
            raise Hata(409, "ACIK_ODEME_VAR", "Üreticinin süren bir ödemesi var; ödenmiş teslimat, "
                       "o ödeme iptal edilince ya da tamamlanınca düzeltilebilir")
        sonuc = kalite.degerle(d, t, a["net"], t.olcum.citlak, t.olcum.nem, sabit_fiyat=t.sonuc.birim_fiyat)
        yeni_hak = sonuc.hakedis if sonuc else 0
        k = Duzeltme(d.yeni_id("D"), t.uretici_id, t.id, yeni_hak - t.sonuc.hakedis, f"{gerekce} ({eski} → {yeni})", an)
        d.duzeltmeler.append(k)
        t.gecmis.append({"an": an, "rol": rol, "olay": "Düzeltme kaydı", "ayrinti": f"{k.aciklama}; fark {tl(k.tutar)} TL"})
        iz(d, an, rol, "Düzeltme kaydı", f"{t.fis_no} · {tl(k.tutar)} TL")
        return {"duzeltme": k}

    if t.durum == TeslimatDurumu.SINIFLANDIRILDI:
        sonuc = kalite.degerle(d, t, a["net"], t.olcum.citlak, t.olcum.nem, sabit_fiyat=t.sonuc.birim_fiyat)
        if sonuc is None:
            raise Hata(422, "GECERSIZ_AGIRLIK", "Düzeltme sonucu geçersiz")
        stok.koru(d, t, sonuc)
        t.sonuc = sonuc
    t.brut, t.cuval, t.dara, t.net = a["brut"], a["cuval"], a["dara"], a["net"]
    t.gecmis.append({"an": an, "rol": rol, "olay": "Düzeltildi", "ayrinti": f"{gerekce}: {eski} → {yeni}"})
    iz(d, an, rol, "Düzeltme", f"{t.fis_no} · {eski} → {yeni}")
    return {"teslimat": t}


def iptal(d: Depo, rol: str, an: str, teslimat_id: str, gerekce) -> Teslimat:
    yetki.kontrol(rol, "teslimat_iptal")
    gerekce = str(gerekce or "").strip()
    if not gerekce:
        raise Hata(422, "GEREKCE_ZORUNLU", "İptal için gerekçe zorunlu")
    sezon_acik(d)
    t = getir(d, teslimat_id)
    if t.durum != TeslimatDurumu.TARTILDI:
        raise Hata(409, "GECERSIZ_DURUM", "Yalnızca TARTILDI teslimat iptal edilebilir")
    t.durum = TeslimatDurumu.IPTAL
    t.gecmis.append({"an": an, "rol": rol, "olay": "İptal", "ayrinti": gerekce})
    iz(d, an, rol, "Teslimat iptal", t.fis_no)
    return t
