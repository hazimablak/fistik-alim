/-!
# Para ve ağırlık hesapları (K-08, K-15, KT-2)

Bu dosyadaki tanımlar `fistik/alan/temel.py`, `kalite.py` ve `kesinti.py`
içindeki formüllerin birebir karşılığıdır. Bütün değerler tam sayıdır:
ağırlık 0,1 kg, oranlar baz puan (10000 = %100) ya da 0,1 puan (1000 = %100),
para kuruş birimindedir.

Testler birkaç örneği dener; buradaki teoremler bütün doğal sayılar için
geçerlidir. Kanıtlar Lean 4'ün `omega` karar yordamıyla yapılır.
-/

namespace Fistik

/-- `a / b`, yarım yukarı yuvarlanır. Python: `(2 * a + b) // (2 * b)`. -/
def yuvarla (a b : Nat) : Nat := (2 * a + b) / (2 * b)

/-- Yuvarlama kuruşu en fazla yarım birim kaydırır (b = 10000 için, kesintilerde
kullanılan bölen). -/
theorem yuvarla_yarim_birim (a : Nat) :
    10000 * yuvarla a 10000 ≤ a + 5000 ∧ a < 10000 * yuvarla a 10000 + 5000 := by
  unfold yuvarla
  omega

/-- Yarım tam olarak yukarı yuvarlanır: 0,5 kuruş 1 kuruş olur. -/
example : yuvarla 5000 10000 = 1 := by decide
example : yuvarla 4999 10000 = 0 := by decide

/-- Nem kesintisi (0,1 kg): nem eşiğin üstündeyse `net × (nem − eşik) / 1000`. -/
def nemKesintisi (net nem esik : Nat) : Nat :=
  if nem ≤ esik then 0 else yuvarla (net * (nem - esik)) 1000

/-- **Değerlenen ağırlık eksiye düşmez.** Nem %100'ü (1000) aşmadıkça nem
kesintisi net ağırlığı geçemez. Bu teoremin varsayımı, red sınırının en fazla
%100 olmasını gerektirir: parametre doğrulamasına bu kural eklendi (HKA-09). -/
theorem nem_kesintisi_neti_asmaz (net nem esik : Nat) (h : nem ≤ 1000) :
    nemKesintisi net nem esik ≤ net := by
  unfold nemKesintisi yuvarla
  split
  · omega
  · have hk : nem - esik ≤ 1000 := by omega
    have hp : net * (nem - esik) ≤ net * 1000 := Nat.mul_le_mul_left net hk
    generalize net * (nem - esik) = p at *
    omega

/-- Nem eşiğin altındaysa hiçbir şey düşülmez. -/
theorem nem_esikte_kesinti_yok (net nem esik : Nat) (h : nem ≤ esik) :
    nemKesintisi net nem esik = 0 := by
  simp [nemKesintisi, h]

/-- Bir kesinti: brüt tutar × oran (baz puan), kuruşa yarım yukarı. -/
def kesinti (brut oran : Nat) : Nat := yuvarla (brut * oran) 10000

/-- **Hakediş eksiye düşmez.** Üç kesintinin (stopaj, borsa, Bağ-Kur) oranları
toplamı %50'yi geçmedikçe, her biri ayrı ayrı yuvarlansa bile kesintilerin
toplamı brüt tutarı aşamaz. %50 sınırı olmadan aşabilir: 2 kuruşluk bir brütte
üç oran %25 olursa her kesinti 1 kuruşa yuvarlanır ve toplam 3 kuruş olur
(aşağıdaki `ornek_sinir_olmadan`). Bu yüzden parametre doğrulamasına
"kesinti oranları toplamı en fazla %50" kuralı eklendi (HKA-09). -/
theorem kesintiler_brutu_asmaz (brut r1 r2 r3 : Nat) (h : r1 + r2 + r3 ≤ 5000) :
    kesinti brut r1 + kesinti brut r2 + kesinti brut r3 ≤ brut := by
  unfold kesinti yuvarla
  have h1 : brut * (r1 + r2 + r3) ≤ brut * 5000 := Nat.mul_le_mul_left brut h
  rw [Nat.mul_add, Nat.mul_add] at h1
  generalize brut * r1 = x1 at *
  generalize brut * r2 = x2 at *
  generalize brut * r3 = x3 at *
  omega

/-- Sınır olmadan kesintiler brütü aşabilir: karşı örnek. -/
theorem ornek_sinir_olmadan :
    kesinti 2 2500 + kesinti 2 2500 + kesinti 2 2500 > 2 := by decide

/-- Varsayılan oranlar (%2 + %0,2 + %1 = %3,2) sınırın içindedir. -/
example (brut : Nat) : kesinti brut 200 + kesinti brut 20 + kesinti brut 100 ≤ brut :=
  kesintiler_brutu_asmaz brut 200 20 100 (by decide)

/-- Hakediş = brüt − kesintiler. Spesifikasyondaki temel örnek (AC-10):
970,2 kg × 400,00 TL → brüt 388.080,00 TL, hakediş 375.661,44 TL. -/
def brutTutar (degerlenen kurusKg : Nat) : Nat := yuvarla (degerlenen * kurusKg) 10

theorem ac10_ornegi :
    brutTutar 9702 40000 = 38808000 ∧
    kesinti 38808000 200 = 776160 ∧ kesinti 38808000 20 = 77616 ∧ kesinti 38808000 100 = 388080 ∧
    38808000 - (776160 + 77616 + 388080) = 37566144 := by decide

end Fistik
