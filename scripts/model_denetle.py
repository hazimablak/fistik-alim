"""Küçük bir model denetleyicisi (Hafta 6, Ders 2: formal yöntemler ve model denetimi).

Testler birkaç işlem sırasını dener; model denetleyicisi küçük bir dünyada
*bütün* sıraları dener. Dünya: bir müstahsil üretici, en fazla iki teslimat,
sabit fiyatlar. Her adımda uygulanabilecek bütün işlemler (tartım, sınıflandırma,
itiraz, düzeltme, iptal, avans, ödeme hazırlama, onay, iptal, banka sonucu)
sırayla denenir; kurala aykırı olanlar zaten reddedilir. Kabul edilen her
işlemden sonra değişmezler kontrol edilir. Aynı duruma ikinci kez gelinirse o
dal kesilir (durum uzayı araması).

TLA+ ya da Alloy gibi bir araç yerine çekirdeğin kendisi kullanılır: model,
gerçek iş kurallarıdır. Bu yüzden bulunan bir karşı örnek doğrudan gerçek bir
hatadır.

Kullanım:  python scripts/model_denetle.py [derinlik]
"""
from __future__ import annotations

import copy
import sys
import time
from collections import deque
from dataclasses import dataclass

from fistik.alan import avans, fiyat, kalite, odeme, stok, tartim, uretici
from fistik.alan.temel import STOKTA, Hata, OdemeDurumu, TeslimatDurumu
from fistik.baglastiricilar.bellek import BellekDepo

AKTIF = (OdemeDurumu.HAZIRLANDI, OdemeDurumu.ONAYLANDI)
HAK_SAYILAN = (TeslimatDurumu.SINIFLANDIRILDI, TeslimatDurumu.ODEME_BEKLIYOR, TeslimatDurumu.ODENDI)
EN_FAZLA_TESLIMAT = 2


@dataclass
class Sonuc:
    derinlik: int
    durum_sayisi: int
    gecis_sayisi: int
    sure: float
    ihlal: str | None = None
    yol: list[str] | None = None


def baslangic() -> tuple[BellekDepo, str]:
    d = BellekDepo()
    u = uretici.kaydet(d, "KANTARCI", "2026-09-15T07:00:00", "Ali", "Yılmaz", "12345678901",
                       "0555", "TR" + "1" * 24, "MUSTAHSIL")
    for s, f in (("A", "400.00"), ("B", "350.00"), ("C", "280.00")):
        fiyat.fiyat_gir(d, "YONETICI", "2026-09-15T07:30:00", s, f, "2026-09-15T08:00:00")
    return d, u.id


def islemler(d: BellekDepo, uid: str):
    """Bu durumda denenecek işlemler: (ad, fonksiyon) çiftleri."""
    if len(d.teslimatlar) < EN_FAZLA_TESLIMAT:
        yield "tart 500,0 kg", lambda d, an: tartim.tart(d, "KANTARCI", an, uid, "500.0", 0)
    for t in d.teslimatlar:
        tid, no = t.id, t.id[-1]
        yield f"T{no} sınıflandır A", lambda d, an, tid=tid: kalite.siniflandir(d, "EKSPER", an, tid, "88", "7")
        yield f"T{no} sınıflandır (nem %16, red)", lambda d, an, tid=tid: kalite.siniflandir(d, "EKSPER", an, tid, "88", "16")
        yield f"T{no} itiraz", lambda d, an, tid=tid: kalite.itiraz(d, "KANTARCI", an, tid)
        yield f"T{no} düzelt → 100,0 kg", lambda d, an, tid=tid: tartim.duzelt(d, "YONETICI", an, tid, "100.0", 0, "kantar")
        yield f"T{no} iptal", lambda d, an, tid=tid: tartim.iptal(d, "YONETICI", an, tid, "yanlış kayıt")
    yield "avans (izin verilen en yüksek)", lambda d, an: avans.ver(d, "YONETICI", an, uid, _tl(avans.limit(d, uid, an)))
    yield "ödeme hazırla", lambda d, an: odeme.hazirla(d, "MUHASEBE", an, uid)
    for o in d.odemeler:
        oid = o.id
        yield f"{oid[-1]}. ödeme onay", lambda d, an, oid=oid: odeme.onayla(d, "YONETICI", an, oid)
        yield f"{oid[-1]}. ödeme iptal", lambda d, an, oid=oid: odeme.iptal(d, "YONETICI", an, oid)
        yield f"{oid[-1]}. ödeme banka başarılı", lambda d, an, oid=oid: odeme.banka_sonucu(d, "BANKA", an, oid, True)
        yield f"{oid[-1]}. ödeme banka hatası", lambda d, an, oid=oid: odeme.banka_sonucu(d, "BANKA", an, oid, False)


def _tl(kurus: int) -> str:
    return f"{kurus // 100}.{kurus % 100:02d}"


def imza(d: BellekDepo) -> tuple:
    """İki durumun aynı olup olmadığını anlamak için zaman ve kayıt dışı özet."""
    return (
        tuple((t.durum, t.net, t.itiraz_kullanildi, t.odeme_id, t.sonuc.hakedis if t.sonuc else None)
              for t in d.teslimatlar),
        tuple((a.tutar, a.durum, a.odeme_id) for a in d.avanslar),
        tuple((o.durum, o.odenecek) for o in d.odemeler),
        tuple((x.tutar, x.kapandi, x.odeme_id) for x in d.duzeltmeler),
    )


def degismezler(d: BellekDepo, uid: str, ad: str) -> str | None:
    """Kabul edilen işlemden sonra her zaman doğru olması gerekenler."""
    # D-1: yeni bir avans ya da havaleden sonra ödenen, hak edileni aşmaz.
    if ad.startswith("avans") or ad.endswith("banka başarılı"):
        odenen = sum(a.tutar for a in d.avanslar if a.uretici_id == uid) + sum(
            max(0, o.odenecek) for o in d.odemeler if o.uretici_id == uid and o.durum == OdemeDurumu.TAMAMLANDI)
        hak = sum(t.sonuc.hakedis for t in d.teslimatlar if t.uretici_id == uid and t.durum in HAK_SAYILAN) + sum(
            x.tutar for x in d.duzeltmeler if x.uretici_id == uid and x.teslimat_id)
        if odenen > hak:
            return f"D-1 bozuldu: ödenen {_tl(odenen)} TL > hak edilen {_tl(hak)} TL"
    # D-2: stok eksiye düşmez.
    st = stok.hesapla(d)
    if min(st["A"], st["B"], st["C"]) < 0:
        return f"D-2 bozuldu: stok eksi {st}"
    # D-6: bir üreticinin aynı anda en fazla bir açık ödemesi olur.
    if sum(o.durum in AKTIF for o in d.odemeler) > 1:
        return "D-6 bozuldu: iki açık ödeme"
    # Ödeme ile teslimat durumları birbirini tutar.
    acik = {o.id for o in d.odemeler if o.durum in AKTIF}
    for t in d.teslimatlar:
        if (t.durum == TeslimatDurumu.ODEME_BEKLIYOR) != (t.odeme_id in acik):
            return f"Durum tutarsız: {t.id} {t.durum.value}, ödeme {t.odeme_id}"
        if t.sonuc and not (0 <= t.sonuc.hakedis <= t.sonuc.brut and t.sonuc.degerlenen <= t.net):
            return f"Tutar sınırı bozuldu: {t.id}"
        if t.durum in STOKTA and t.sonuc is None:
            return f"Stoktaki teslimatın sonucu yok: {t.id}"
    return None


def denetle(derinlik: int = 9) -> Sonuc:
    bas = time.perf_counter()
    d0, uid = baslangic()
    gorulen = {imza(d0)}
    kuyruk = deque([(d0, [])])
    gecis = 0
    while kuyruk:
        d, yol = kuyruk.popleft()
        if len(yol) >= derinlik:
            continue
        an = f"2026-09-15T10:{len(yol):02d}:00"
        for ad, f in islemler(d, uid):
            yeni = copy.deepcopy(d)
            try:
                f(yeni, an)
            except Hata:
                continue  # kurala aykırı işlem reddedildi: geçiş yok
            gecis += 1
            hata = degismezler(yeni, uid, ad)
            if hata:
                return Sonuc(derinlik, len(gorulen), gecis, time.perf_counter() - bas, hata, yol + [ad])
            k = imza(yeni)
            if k not in gorulen:
                gorulen.add(k)
                kuyruk.append((yeni, yol + [ad]))
    return Sonuc(derinlik, len(gorulen), gecis, time.perf_counter() - bas)


def main() -> int:
    derinlik = int(sys.argv[1]) if len(sys.argv) > 1 else 9
    s = denetle(derinlik)
    print(f"Derinlik {s.derinlik}: {s.durum_sayisi} farklı durum, {s.gecis_sayisi} geçiş, {s.sure:.1f} sn")
    if s.ihlal:
        print("KARŞI ÖRNEK:", s.ihlal)
        for i, adim in enumerate(s.yol, 1):
            print(f"  {i}. {adim}")
        return 1
    print("Bütün sıralarda değişmezler korundu.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
