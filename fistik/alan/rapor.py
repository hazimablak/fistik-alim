"""Raporlama modülü. Gizlediği karar: rapor biçimleri. Veriyi kendisi hesaplamaz,
diğer modüllere sorar (K-19, B-26)."""
from __future__ import annotations

from datetime import date, timedelta

from fistik.alan import odeme, uretici, yetki
from fistik.alan.temel import STOKTA, Hata, TeslimatDurumu
from fistik.portlar import Depo


def sonraki_is_gunu(tarih: str) -> str:
    g = date.fromisoformat(tarih) + timedelta(days=1)
    while g.weekday() >= 5:
        g += timedelta(days=1)
    return g.isoformat()


def _tarih_dogrula(tarih: str | None) -> str:
    try:
        return date.fromisoformat(str(tarih)).isoformat()
    except ValueError:
        raise Hata(400, "GECERSIZ_ISTEK", "tarih YYYY-AA-GG biçiminde olmalı") from None


def gunluk_alim(d: Depo, rol: str, tarih: str | None) -> dict:
    yetki.kontrol(rol, "rapor")
    tarih = _tarih_dogrula(tarih)
    gun = [t for t in d.teslimatlar if t.tartim_ani[:10] == tarih]
    sinif = {k: {"adet": 0, "kg": 0, "brut": 0, "hakedis": 0} for k in "ABC"}
    for t in gun:
        if t.sonuc and t.durum in STOKTA:
            r = sinif[t.sonuc.sinif]
            r["adet"] += 1
            r["kg"] += t.sonuc.degerlenen
            r["brut"] += t.sonuc.brut
            r["hakedis"] += t.sonuc.hakedis
    return {"tarih": tarih, "sinif": sinif, "teslimat": len(gun),
            "bekleyen": sum(t.durum in (TeslimatDurumu.TARTILDI, TeslimatDurumu.ITIRAZDA) for t in gun),
            "reddedilen": sum(t.durum == TeslimatDurumu.REDDEDILDI for t in gun),
            "iptal": sum(t.durum == TeslimatDurumu.IPTAL for t in gun)}


def borsa_tescil(d: Depo, rol: str, tarih: str | None) -> list[dict]:
    yetki.kontrol(rol, "rapor")
    tarih = _tarih_dogrula(tarih)
    son = sonraki_is_gunu(tarih)
    return [{"teslimat": t, "uretici": uretici.getir(d, t.uretici_id), "son_gun": son}
            for t in sorted(d.teslimatlar, key=lambda x: (x.tartim_ani, x.id), reverse=True)
            if t.tartim_ani[:10] == tarih and t.sonuc and t.durum in STOKTA]


def dokum(d: Depo, rol: str, oturum_uretici: str | None, uretici_id: str) -> dict:
    yetki.kontrol(rol, "dokum")
    if rol == "URETICI" and oturum_uretici != uretici_id:
        raise Hata(403, "YETKI_YOK", "Üretici yalnızca kendi dökümünü görebilir")
    u = uretici.getir(d, uretici_id)
    yeni_once = lambda xs: list(reversed(xs))  # noqa: E731
    return {"uretici": u,
            "teslimatlar": yeni_once([t for t in d.teslimatlar if t.uretici_id == u.id]),
            "avanslar": yeni_once([a for a in d.avanslar if a.uretici_id == u.id]),
            "odemeler": yeni_once([o for o in d.odemeler if o.uretici_id == u.id]),
            "duzeltmeler": yeni_once([x for x in d.duzeltmeler if x.uretici_id == u.id]),
            "acik_hakedis": odeme.acik_hakedis(d, u.id), "bakiye": odeme.bakiye(d, u.id)}
