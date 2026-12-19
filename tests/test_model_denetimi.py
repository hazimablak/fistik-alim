"""T-MD · Model denetimi (Hafta 6, Ders 2).

Küçük bir dünyada (bir üretici, iki teslimat) bütün işlem sıralarını dener ve her
kabul edilen işlemden sonra değişmezleri kontrol eder. Rastgele testlerin
kaçırdığı iki tasarım hatası (HKA-07, HKA-08) bu yolla bulundu.

Bu grup kara kutu değildir: çekirdeği doğrudan çağırır, çünkü denetlenen şey
API değil tasarımın kendisidir. Derinlik FISTIK_MODEL_DERINLIK ile ayarlanır
(CI: 9, gece: 12)."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import model_denetle  # noqa: E402

from fistik.alan import avans, fiyat  # noqa: E402
from fistik.alan.temel import TeslimatDurumu  # noqa: E402

DERINLIK = int(os.environ.get("FISTIK_MODEL_DERINLIK", "9"))


def test_MD_butun_siralarda_degismezler_korunur():
    s = model_denetle.denetle(DERINLIK)
    assert s.ihlal is None, (s.ihlal, s.yol)
    assert s.durum_sayisi > 1000  # gerçekten geniş bir uzay tarandı


def test_MD_eski_avans_kurali_karsi_ornek_verir(monkeypatch):
    """Denetleyicinin kendisi de sınanır: HKA-01'den önceki avans kuralı geri
    konunca (borç hesaba katılmaz) bir karşı örnek bulunmalı."""
    def eski_limit(d, uretici_id, an):
        p = fiyat.parametreler(d, an)
        sinifli = sum(t.sonuc.hakedis for t in d.teslimatlar
                      if t.uretici_id == uretici_id and t.durum == TeslimatDurumu.SINIFLANDIRILDI)
        return max(0, sinifli * p["AVANS_BP"] // 10000 - sum(a.tutar for a in avans.verilen(d, uretici_id)))
    monkeypatch.setattr(avans, "limit", eski_limit)
    s = model_denetle.denetle(9)
    assert s.ihlal and s.ihlal.startswith("D-1"), s
    assert any("düzelt" in adim for adim in s.yol) and s.yol[-1].startswith("avans"), s.yol
