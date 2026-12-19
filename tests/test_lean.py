"""T-LEAN · Lean 4 kanıtlarının kodla bağı (Hafta 6: formal yöntemler).

`lean/FistikKanit/` içindeki teoremler formüllerin ve durum makinesinin bütün
girdiler için doğru olduğunu kanıtlar; `lake build` CI'da çalışır. Bu dosya
iki şeyi denetler: (1) kanıtlarda atlanmış adım (`sorry`) yok, (2) Lean'deki
geçiş tablosu, sisteme API üzerinden uygulanan durum testlerinin tablosuyla
birebir aynı; (3) Lean teoremlerinin varsayımları sistemde kural olarak var."""
import re
from pathlib import Path

import pytest
from test_durum_makineleri import IZINLI

LEAN = Path(__file__).resolve().parents[1] / "lean" / "FistikKanit"
DURUM = {"tartildi": "TARTILDI", "siniflandirildi": "SINIFLANDIRILDI", "itirazda": "ITIRAZDA",
         "odemeBekliyor": "ODEME_BEKLIYOR", "odendi": "ODENDI", "reddedildi": "REDDEDILDI", "iptal": "IPTAL"}
OLAY = {"siniflandir": ("siniflandir", "uygun"), "siniflandirRed": ("siniflandir", "nemli"), "itiraz": ("itiraz", ""),
        "duzelt": ("duzelt", ""), "iptal": ("iptal", ""), "odemeyeAl": ("odemeye_al", ""),
        "odemeIptal": ("odeme_iptal", ""), "bankaOk": ("banka_basarili", ""), "bankaHata": ("banka_hatasi", "")}


def test_LEAN_kanitlarda_atlanmis_adim_yok():
    for f in LEAN.glob("*.lean"):
        metin = re.sub(r"/-.*?-/|--[^\n]*", "", f.read_text(encoding="utf-8"), flags=re.S)
        assert not re.search(r"\b(sorry|admit)\b", metin), f.name


def test_LEAN_gecis_tablosu_durum_testleriyle_ayni():
    metin = (LEAN / "DurumMakinesi.lean").read_text(encoding="utf-8")
    lean = {}
    for d, o, y in re.findall(r"\|\s*\.(\w+),\s*\.(\w+)\s*=>\s*some\s*\.(\w+)", metin):
        olay, kosul = OLAY[o]
        lean[(DURUM[d], olay, kosul)] = DURUM[y]
    assert lean == IZINLI


@pytest.mark.parametrize("yeni", [{"AVANS_BP": "100.01"}, {"NEM_RED": "100.1"}, {"A_ESIK": "100.01"},
                                  {"STOPAJ_BP": "40.00", "BAGKUR_BP": "10.00", "BORSA_BP": "0.01"}, {"KAPASITE": "0.0"}])
def test_LEAN_varsayimlari_sistemde_kural(api, yeni):
    """HKA-09: teoremlerin varsayımları (oranlar ≤ %100, kesintiler toplamı ≤ %50)
    parametre doğrulamasında kural olarak bulunur."""
    api.kur()
    r = api.istek("POST", "/parametreler", "YONETICI", json=yeni)
    assert (r.status, r.hata) == (422, "GECERSIZ_PARAMETRE"), yeni
