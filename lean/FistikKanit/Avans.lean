/-!
# Avans limiti ve D-1 (K-13, ADR-007, HKA-01)

Python (`fistik/alan/avans.py`):

    limit = max(0, sinifli × AVANS_BP // 10000 − açık_avans + min(0, açık_düzeltme))

Burada borç pozitif bir sayı `borc` olarak yazılır; doğal sayılarda çıkarma
sıfırda durduğu için `max(0, …)` kendiliğinden sağlanır.
-/

namespace Fistik

/-- Avans limiti: tavan − verilmiş avans − açık borç. -/
def avansLimiti (hak oranBp verilen borc : Nat) : Nat :=
  hak * oranBp / 10000 - verilen - borc

/-- **D-1 avans anında korunur.** Oran %100'ü geçmedikçe, limite sığan her
pozitif avanstan sonra verilmiş avanslar ile borcun toplamı, hak edilen
tutarı aşmaz. Oranın üst sınırı olmasaydı (ör. %150) teorem yanlış olurdu;
parametre doğrulamasına "avans oranı en fazla %100" kuralı eklendi (HKA-09). -/
theorem avans_hakedisi_asmaz (hak oranBp verilen borc a : Nat)
    (horan : oranBp ≤ 10000) (hlim : a ≤ avansLimiti hak oranBp verilen borc) (hpoz : 0 < a) :
    verilen + a + borc ≤ hak := by
  unfold avansLimiti at hlim
  have hm : hak * oranBp ≤ hak * 10000 := Nat.mul_le_mul_left hak horan
  generalize hak * oranBp = m at *
  omega

/-- %50 oranla (varsayılan) avans, hakedişin yarısını geçemez. -/
theorem avans_yariyi_asmaz (hak verilen borc a : Nat)
    (hlim : a ≤ avansLimiti hak 5000 verilen borc) (hpoz : 0 < a) :
    2 * (verilen + a + borc) ≤ hak := by
  unfold avansLimiti at hlim
  omega

/-- **Borçlu üreticiye avans verilmez (HKA-01).** Borç tavanı karşılıyorsa limit
sıfırdır ve hiçbir pozitif avans limite sığmaz. -/
theorem borclu_ureticiye_avans_yok (hak oranBp verilen borc : Nat)
    (h : hak * oranBp / 10000 ≤ verilen + borc) :
    avansLimiti hak oranBp verilen borc = 0 := by
  unfold avansLimiti
  omega

/-- Spesifikasyon örneği (AC-20, AC-22): 375.661,44 TL hakedişte limit
187.830,72 TL; 100.000,00 TL avanstan sonra 87.830,72 TL. -/
theorem ac20_ac22_ornegi :
    avansLimiti 37566144 5000 0 0 = 18783072 ∧ avansLimiti 37566144 5000 10000000 0 = 8783072 := by
  decide

end Fistik
