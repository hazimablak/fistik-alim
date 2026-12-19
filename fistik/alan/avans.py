"""Avans modülü. Gizlediği karar: avans limiti formülü ve mahsup sırası
(K-13, ADR-007, D-1). Hoca notlarındaki örnek değişiklik talebi ("kalite
sınıfına göre farklı avans oranı") yalnızca bu dosyayı değiştirir."""
from __future__ import annotations

from fistik.alan import fiyat, uretici, yetki
from fistik.alan.temel import Avans, AvansDurumu, Hata, OdemeDurumu, TeslimatDurumu, iz, sayi, tl
from fistik.portlar import Depo


def verilen(d: Depo, uretici_id: str) -> list[Avans]:
    return [a for a in d.avanslar if a.uretici_id == uretici_id and a.durum == AvansDurumu.VERILDI]


def limit(d: Depo, uretici_id: str, an: str) -> int:
    """Sınıflandırılmış hakediş × AVANS_ORANI − mahsup edilmemiş avanslar − açık borç.
    Hazırlanmış ya da onaylanmış bir ödemesi olan üreticiye avans verilmez (0)."""
    if acik_odeme(d, uretici_id):
        # Ödeme sürerken verilen avans o ödemeden düşülmez; ardından bir teslimata
        # itiraz edilirse firma hak edilenden fazla öder (model denetimiyle bulundu; HKA-07).
        return 0
    p = fiyat.parametreler(d, an)
    sinifli = sum(t.sonuc.hakedis for t in d.teslimatlar
                  if t.uretici_id == uretici_id and t.durum == TeslimatDurumu.SINIFLANDIRILDI)
    acik_avans = sum(a.tutar for a in verilen(d, uretici_id))
    # Açık borç (eksi düzeltmeler) limitten düşülür; aksi halde borçlu üreticiye
    # avans verilip D-1 bozulurdu (HKA-01).
    acik_duzeltme = sum(x.tutar for x in d.duzeltmeler if x.uretici_id == uretici_id and not x.kapandi)
    return max(0, sinifli * p["AVANS_BP"] // 10000 - acik_avans + min(0, acik_duzeltme))


def acik_odeme(d: Depo, uretici_id: str) -> bool:
    return any(o.uretici_id == uretici_id and o.durum in (OdemeDurumu.HAZIRLANDI, OdemeDurumu.ONAYLANDI)
               for o in d.odemeler)


def ver(d: Depo, rol: str, an: str, uretici_id, tutar) -> Avans:
    yetki.kontrol(rol, "avans_ver")
    u = uretici.getir(d, uretici_id)
    k = sayi(tutar, 2)
    if k is None or k <= 0:
        raise Hata(422, "GECERSIZ_TUTAR", "Tutar sıfırdan büyük ve en fazla 2 ondalıklı olmalı")
    if acik_odeme(d, u.id):
        raise Hata(409, "ACIK_ODEME_VAR", "Bu üreticinin süren bir ödemesi var; "
                   "avans ödeme tamamlanınca ya da iptal edilince verilebilir")
    izin = limit(d, u.id, an)
    if k > izin:
        raise Hata(422, "AVANS_LIMIT_ASIMI", "Avans limiti aşıldı", {"izinVerilen": tl(izin)})
    a = Avans(d.yeni_id("A"), u.id, k, an)
    d.avanslar.append(a)
    iz(d, an, rol, "Avans", f"{u.ad} {u.soyad} · {tl(k)} TL")
    return a
