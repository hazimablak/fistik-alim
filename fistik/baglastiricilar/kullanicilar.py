"""Gösterim kullanıcıları (kimlik bağdaştırıcısı).

Ders projesinde şifre yoktur: giriş ekranında bir kişi seçilir ve istekler
`Bearer KISI:<kullanici-id>` tokenıyla gider. Sunucu rolü bu listeden bulur ve
işlem günlüğüne kişinin adını yazar (denetim izi, QS-3). Gerçek kullanımda bu
bağdaştırıcı imzalı token (JWT) ya da kurumun kimlik sistemiyle değişir;
çekirdek yalnızca rolü görür, değişmez.
"""
from __future__ import annotations

KULLANICILAR: dict[str, tuple[str, str]] = {
    "hasan": ("Hasan Öztürk", "KANTARCI"),
    "zeynep": ("Zeynep Arslan", "EKSPER"),
    "murat": ("Murat Çelik", "MUHASEBE"),
    "fatma": ("Fatma Şahin", "YONETICI"),
}


def bul(kullanici_id: str) -> tuple[str, str] | None:
    return KULLANICILAR.get(kullanici_id)


def liste() -> list[dict]:
    return [{"kullaniciId": k, "ad": ad, "rol": rol} for k, (ad, rol) in KULLANICILAR.items()]
