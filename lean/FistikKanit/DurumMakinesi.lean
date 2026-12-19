/-!
# Teslimat durum makinesi (Spesifikasyon Paketi, geçiş tablosu; ADR-006)

`gecis d o = some d'` izinli bir geçiştir; `none` tablodaki "—" (yasak, 409)
hücresidir. Tek "?" hücresi (B-31: reddedilen teslimata itiraz) müşteri cevap
verene kadar yasak sayılır.
-/

namespace Fistik

inductive Durum
  | tartildi | siniflandirildi | itirazda | odemeBekliyor | odendi | reddedildi | iptal
  deriving DecidableEq, Repr

inductive Olay
  | siniflandir | siniflandirRed | itiraz | duzelt | iptal | odemeyeAl | odemeIptal | bankaOk | bankaHata
  deriving DecidableEq, Repr

open Durum Olay

def gecis : Durum → Olay → Option Durum
  | .tartildi, .siniflandir => some .siniflandirildi
  | .tartildi, .siniflandirRed => some .reddedildi
  | .tartildi, .duzelt => some .tartildi
  | .tartildi, .iptal => some .iptal
  | .siniflandirildi, .itiraz => some .itirazda
  | .siniflandirildi, .duzelt => some .siniflandirildi
  | .siniflandirildi, .odemeyeAl => some .odemeBekliyor
  | .itirazda, .siniflandir => some .siniflandirildi
  | .itirazda, .siniflandirRed => some .reddedildi
  | .odemeBekliyor, .odemeIptal => some .siniflandirildi
  | .odemeBekliyor, .bankaOk => some .odendi
  | .odemeBekliyor, .bankaHata => some .siniflandirildi
  | .odendi, .duzelt => some .odendi      -- kayıt değişmez, düzeltme kaydı açılır (K-17)
  | _, _ => none

def durumlar : List Durum := [.tartildi, .siniflandirildi, .itirazda, .odemeBekliyor, .odendi, .reddedildi, .iptal]
def olaylar : List Olay := [.siniflandir, .siniflandirRed, .itiraz, .duzelt, .iptal, .odemeyeAl, .odemeIptal, .bankaOk, .bankaHata]

/-- Geçiş tablosunda 13 izinli hücre var (T-SM-T'deki 13 olumlu test); bunların
10'u durumu değiştirir, 3'ü "düzelt" olayının durumu koruyan döngüsüdür.
Geri kalan 7 × 9 − 13 = 50 hücre yasaktır. -/
theorem izinli_gecis_sayisi :
    (durumlar.flatMap fun d => olaylar.filterMap fun o => gecis d o).length = 13 ∧
    (durumlar.flatMap fun d => olaylar.filterMap fun o =>
        (gecis d o).bind fun d' => if d' = d then none else some d').length = 10 := by
  decide

/-- **Ödenmiş teslimat geri dönmez.** ÖDENDİ durumundan hiçbir olay başka bir
duruma götürmez. -/
theorem odendi_geri_donmez (o : Olay) (d : Durum) (h : gecis .odendi o = some d) : d = .odendi := by
  cases o <;> simp [gecis] at h <;> exact h.symm

/-- İPTAL ve REDDEDİLDİ son durumlardır: hiçbir olay kabul edilmez. -/
theorem iptal_son_durum (o : Olay) : gecis .iptal o = none := by cases o <;> rfl
theorem reddedildi_son_durum (o : Olay) : gecis .reddedildi o = none := by cases o <;> rfl

/-- **Para yalnızca bankadan geçince ödenir.** ÖDENDİ durumuna girmenin tek yolu
ÖDEME_BEKLİYOR durumundan "banka başarılı" olayıdır. -/
theorem odendiye_tek_yol (d : Durum) (o : Olay) (h : gecis d o = some .odendi) :
    (d = .odemeBekliyor ∧ o = .bankaOk) ∨ d = .odendi := by
  cases d <;> cases o <;> simp [gecis] at h ⊢

/-- **Sınıflandırılmadan ödemeye alınmaz.** ÖDEME_BEKLİYOR durumuna yalnızca
SINIFLANDIRILDI durumundan girilir. -/
theorem odemeye_yalniz_siniflandirilmis (d : Durum) (o : Olay) (h : gecis d o = some .odemeBekliyor) :
    d = .siniflandirildi := by
  cases d <;> cases o <;> simp [gecis] at h ⊢

/-- Bir olay dizisini uygular; yasak bir adımda durur (`none`). -/
def uygula : Durum → List Olay → Option Durum
  | d, [] => some d
  | d, o :: os => (gecis d o).bind fun d' => uygula d' os

/-- **Hiçbir olay dizisi tartılmış bir teslimatı sınıflandırma ve banka onayı
olmadan ödenmiş yapamaz**: ÖDENDİ'ye ulaşan her dizide "banka başarılı" vardır. -/
theorem odenmek_icin_banka_onayi_sart (os : List Olay) (d : Durum) (hd : d ≠ .odendi)
    (h : uygula d os = some .odendi) : Olay.bankaOk ∈ os := by
  induction os generalizing d with
  | nil => simp [uygula] at h; exact absurd h hd
  | cons o os ih =>
    simp only [uygula] at h
    cases hg : gecis d o with
    | none => simp [hg] at h
    | some d' =>
      simp [hg] at h
      by_cases ho : o = .bankaOk
      · simp [ho]
      · have : d' ≠ .odendi := by
          intro e; subst e
          rcases odendiye_tek_yol d o hg with ⟨_, h2⟩ | h3
          · exact ho h2
          · exact hd h3
        exact List.mem_cons_of_mem _ (ih d' this h)

end Fistik
