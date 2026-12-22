"""Yetki modülü. Gizlediği karar: hangi rolün hangi işlemi yapabildiği (K-19)."""
from fistik.alan.temel import Hata

ROLLER = ("KANTARCI", "EKSPER", "MUHASEBE", "YONETICI", "ADMIN", "URETICI")
# Personel hesabı açılabilen roller (üretici TCKN ile girer, banka anahtarla bağlanır)
PERSONEL_ROLLERI = ("KANTARCI", "EKSPER", "MUHASEBE", "YONETICI", "ADMIN")

YETKI: dict[str, tuple[str, ...]] = {
    "uretici_kaydet": ("KANTARCI",),
    "uretici_bul": ("KANTARCI", "EKSPER", "MUHASEBE", "YONETICI", "ADMIN"),
    "tartim": ("KANTARCI",),
    "itiraz": ("KANTARCI",),
    "siniflandir": ("EKSPER",),
    "fiyat_gir": ("YONETICI",),
    "param_guncelle": ("YONETICI",),
    "avans_ver": ("YONETICI",),
    "duzelt": ("YONETICI",),
    "teslimat_iptal": ("YONETICI",),
    "odeme_hazirla": ("MUHASEBE",),
    "odeme_onay": ("YONETICI",),
    "odeme_iptal": ("YONETICI",),
    "banka_sonucu": ("BANKA",),
    "stok_cikis": ("YONETICI",),
    "rapor": ("YONETICI", "MUHASEBE", "ADMIN"),
    "dokum": ("YONETICI", "MUHASEBE", "ADMIN", "URETICI"),
    "belge": ("KANTARCI", "EKSPER", "MUHASEBE", "YONETICI", "ADMIN", "URETICI"),  # fiş ve makbuz (K-21)
    "personel_okuma": ("KANTARCI", "EKSPER", "MUHASEBE", "YONETICI", "ADMIN"),
    "sezon": ("YONETICI",),
    # Sistem yöneticisi her şeyi görür, hesap açar/kapatır; para ve tartım işlemi yapmaz (görevler ayrılığı)
    "kullanici_yonet": ("ADMIN",),
}


def kontrol(rol: str, islem: str) -> None:
    if rol not in YETKI[islem]:
        raise Hata(403, "YETKI_YOK", "Bu rolün bu işleme yetkisi yok")
