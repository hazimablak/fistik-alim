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
    """Sınıflandırılmış hakediş × AVANS_ORANI − aktif ödemeye bağlı olmayan avanslar.
    Aktif ödemedeki teslimatlar sayılmaz: o ödeme kendi avansını zaten mahsup eder."""
    p = fiyat.parametreler(d, an)
    aktif = next((o for o in d.odemeler if o.uretici_id == uretici_id
                  and o.durum in (OdemeDurumu.HAZIRLANDI, OdemeDurumu.ONAYLANDI)), None)
    bagli = set(aktif.avans_idleri) if aktif else set()
    sinifli = sum(t.sonuc.hakedis for t in d.teslimatlar
                  if t.uretici_id == uretici_id and t.durum == TeslimatDurumu.SINIFLANDIRILDI)
    acik_avans = sum(a.tutar for a in verilen(d, uretici_id) if a.id not in bagli)
    # Açık borç (eksi düzeltmeler) limitten düşülür; aksi halde borçlu üreticiye
    # avans verilip D-1 bozulurdu (özellik testi P-1 ile bulundu; HKA-01).
    acik_duzeltme = sum(x.tutar for x in d.duzeltmeler if x.uretici_id == uretici_id and not x.kapandi
                        and (aktif is None or x.odeme_id != aktif.id))
    return max(0, sinifli * p["AVANS_BP"] // 10000 - acik_avans + min(0, acik_duzeltme))


def ver(d: Depo, rol: str, an: str, uretici_id, tutar) -> Avans:
    yetki.kontrol(rol, "avans_ver")
    u = uretici.getir(d, uretici_id)
    k = sayi(tutar, 2)
    if k is None or k <= 0:
        raise Hata(422, "GECERSIZ_TUTAR", "Tutar sıfırdan büyük ve en fazla 2 ondalıklı olmalı")
    izin = limit(d, u.id, an)
    if k > izin:
        raise Hata(422, "AVANS_LIMIT_ASIMI", "Avans limiti aşıldı", {"izinVerilen": tl(izin)})
    a = Avans(d.yeni_id("A"), u.id, k, an)
    d.avanslar.append(a)
    iz(d, an, rol, "Avans", f"{u.ad} {u.soyad} · {tl(k)} TL")
    return a
