"""Ödeme modülü. Gizlediği karar: ödemenin nasıl toplandığı ve durum geçişleri
(K-16, K-17, ADR-005, D-6). Bankayla konuşmak banka bağdaştırıcısının işidir;
banka sonucu bu modüle bir olay olarak gelir."""
from __future__ import annotations

from fistik.alan import avans, uretici, yetki
from fistik.alan.temel import AvansDurumu, Duzeltme, Hata, Odeme, OdemeDurumu, TeslimatDurumu, bul, iz, tl
from fistik.portlar import Depo

AKTIF = (OdemeDurumu.HAZIRLANDI, OdemeDurumu.ONAYLANDI)


def aktif_odeme(d: Depo, uretici_id: str) -> Odeme | None:
    return next((o for o in d.odemeler if o.uretici_id == uretici_id and o.durum in AKTIF), None)


def acik_hakedis(d: Depo, uretici_id: str) -> int:
    return sum(t.sonuc.hakedis for t in d.teslimatlar if t.uretici_id == uretici_id
               and t.durum in (TeslimatDurumu.SINIFLANDIRILDI, TeslimatDurumu.ODEME_BEKLIYOR))


def acik_duzeltmeler(d: Depo, uretici_id: str) -> list[Duzeltme]:
    return [x for x in d.duzeltmeler if x.uretici_id == uretici_id and not x.kapandi]


def bakiye(d: Depo, uretici_id: str) -> int:
    """Açık hakediş − mahsup edilmemiş avans ± açık düzeltmeler (− ise borç)."""
    return (acik_hakedis(d, uretici_id) - sum(a.tutar for a in avans.verilen(d, uretici_id))
            + sum(x.tutar for x in acik_duzeltmeler(d, uretici_id)))


def getir(d: Depo, odeme_id: str) -> Odeme:
    return bul(d.odemeler, odeme_id, "ODEME_YOK", "Ödeme")


def hazirla(d: Depo, rol: str, an: str, uretici_id) -> Odeme:
    yetki.kontrol(rol, "odeme_hazirla")
    u = uretici.getir(d, uretici_id)
    if aktif_odeme(d, u.id):
        raise Hata(409, "ODEME_ZATEN_VAR", "Bu üretici için hazırlanmış ya da onaylanmış bir ödeme var")
    ts = [t for t in d.teslimatlar if t.uretici_id == u.id and t.durum == TeslimatDurumu.SINIFLANDIRILDI]
    if not ts:
        raise Hata(422, "ODENECEK_YOK", "Ödenecek sınıflandırılmış teslimat yok")
    av = avans.verilen(d, u.id)
    dz = [x for x in acik_duzeltmeler(d, u.id) if x.odeme_id is None]
    hak, av_t, dz_t = sum(t.sonuc.hakedis for t in ts), sum(a.tutar for a in av), sum(x.tutar for x in dz)
    o = Odeme(d.yeni_id("O"), u.id, [t.id for t in ts], [a.id for a in av], [x.id for x in dz],
              hak, av_t, dz_t, hak - av_t + dz_t, an)
    o.gecmis.append({"an": an, "rol": rol, "olay": "Hazırlandı"})
    d.odemeler.append(o)
    for t in ts:
        t.durum, t.odeme_id = TeslimatDurumu.ODEME_BEKLIYOR, o.id
        t.gecmis.append({"an": an, "rol": rol, "olay": "Ödemeye alındı", "ayrinti": o.id})
    for x in dz:
        x.odeme_id = o.id
    iz(d, an, rol, "Ödeme hazırlandı", f"{o.id} · {u.ad} {u.soyad} · {tl(o.odenecek)} TL")
    return o


def _geri_al(d: Depo, o: Odeme, an: str, rol: str, neden: str) -> None:
    for tid in o.teslimat_idleri:
        t = bul(d.teslimatlar, tid, "TESLIMAT_YOK", "Teslimat")
        t.durum, t.odeme_id = TeslimatDurumu.SINIFLANDIRILDI, None
        t.gecmis.append({"an": an, "rol": rol, "olay": neden, "ayrinti": o.id})
    for x in d.duzeltmeler:
        if x.odeme_id == o.id:
            x.odeme_id = None


def _tamamla(d: Depo, o: Odeme, an: str, rol: str) -> None:
    o.durum = OdemeDurumu.TAMAMLANDI
    o.gecmis.append({"an": an, "rol": rol, "olay": "Banka havaleyi gönderdi" if o.odenecek > 0 else "Havalesiz kapatıldı"})
    for tid in o.teslimat_idleri:
        t = bul(d.teslimatlar, tid, "TESLIMAT_YOK", "Teslimat")
        t.durum = TeslimatDurumu.ODENDI
        t.gecmis.append({"an": an, "rol": rol, "olay": "Ödendi", "ayrinti": o.id})
    for a in d.avanslar:
        if a.id in o.avans_idleri:
            a.durum, a.odeme_id = AvansDurumu.MAHSUP_EDILDI, o.id
    for x in d.duzeltmeler:
        if x.id in o.duzeltme_idleri:
            x.kapandi = True
    if o.odenecek < 0:  # K-17: kalan borç sonraki ödemeden düşülür
        d.duzeltmeler.append(Duzeltme(d.yeni_id("D"), o.uretici_id, None, o.odenecek, f"{o.id} sonrası devreden borç", an))


def onayla(d: Depo, rol: str, an: str, odeme_id: str) -> Odeme:
    yetki.kontrol(rol, "odeme_onay")
    o = getir(d, odeme_id)
    if o.durum != OdemeDurumu.HAZIRLANDI:
        raise Hata(409, "GECERSIZ_DURUM", "Yalnızca HAZIRLANDI ödeme onaylanabilir")
    if o.odenecek <= 0:
        _tamamla(d, o, an, rol)
    else:
        o.durum = OdemeDurumu.ONAYLANDI
        o.gecmis.append({"an": an, "rol": rol, "olay": "Onaylandı; havale talimatı bankaya gitti"})
    iz(d, an, rol, "Ödeme onayı", f"{o.id} → {o.durum.value}")
    return o


def iptal(d: Depo, rol: str, an: str, odeme_id: str) -> Odeme:
    yetki.kontrol(rol, "odeme_iptal")
    o = getir(d, odeme_id)
    if o.durum != OdemeDurumu.HAZIRLANDI:
        raise Hata(409, "GECERSIZ_DURUM", "Yalnızca HAZIRLANDI ödeme iptal edilebilir")
    o.durum = OdemeDurumu.IPTAL
    o.gecmis.append({"an": an, "rol": rol, "olay": "İptal edildi"})
    _geri_al(d, o, an, rol, "Ödeme iptal edildi")
    iz(d, an, rol, "Ödeme iptal", o.id)
    return o


def banka_sonucu(d: Depo, rol: str, an: str, odeme_id: str, basarili, referans=None) -> Odeme:
    yetki.kontrol(rol, "banka_sonucu")
    if not isinstance(basarili, bool):
        raise Hata(400, "GECERSIZ_ISTEK", "basarili alanı true ya da false olmalı")
    o = getir(d, odeme_id)
    if o.durum != OdemeDurumu.ONAYLANDI:
        raise Hata(409, "GECERSIZ_DURUM", "Banka sonucu yalnızca ONAYLANDI ödeme için işlenir")
    o.banka_referans = str(referans or "") or None
    if basarili:
        _tamamla(d, o, an, rol)
    else:
        o.durum = OdemeDurumu.BASARISIZ
        o.gecmis.append({"an": an, "rol": rol, "olay": "Banka havaleyi gönderemedi"})
        _geri_al(d, o, an, rol, "Banka hatası; ödeme başarısız")
    iz(d, an, rol, "Banka sonucu", f"{o.id} → {o.durum.value}")
    return o
