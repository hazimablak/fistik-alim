"""Kimlik bağdaştırıcısı: personel hesapları, parola doğrulama ve oturum tokenı.

- Parolalar düz metin olarak değil, tuzlanmış PBKDF2-SHA256 özeti (200.000 tur)
  olarak tutulur; karşılaştırma sabit sürede yapılır.
- Art arda 5 hatalı denemede hesap 5 dakika kilitlenir (423 HESAP_KILITLI).
- Başarılı girişte sunucunun gizli anahtarıyla imzalanmış, 12 saat geçerli bir
  oturum tokenı verilir: `Bearer S.<veri>.<imza>`. Token değiştirilirse imza tutmaz.
- Sunucu rolü bu listeden bulur ve işlem günlüğüne kişinin adını yazar (QS-3).

Bu bir gösterim sürümüdür: deneme hesaplarının parolaları giriş ekranında yazar.
Gerçek kullanımda hesaplar bir veritabanından ya da kurumun kimlik sisteminden
gelir; çekirdek yalnızca rolü gördüğü için değişmez.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
import threading
import time

TUR = 200_000
DENEME_HAKKI = 5
KILIT_SN = 5 * 60
OTURUM_SN = 12 * 60 * 60

# kullanici_id: (ad, rol, tuz, parola özeti). Deneme parolaları: README ve giriş ekranı.
KULLANICILAR: dict[str, tuple[str, str, str, str]] = {
    "hasan": ("Hasan Öztürk", "KANTARCI", "e067b7bcf2347dae63eaf8dd58bc1a72",
              "d1ab8be9cbf51f442d96f8be63a4387b09a83d861683b749de6f634670cbc017"),
    "zeynep": ("Zeynep Arslan", "EKSPER", "30abb29d4d8935162f4a2599fdf1005e",
               "c7400e6a66b22ce2a9257dc5de817761a6a5581627100c52a16558d41cd42ab8"),
    "murat": ("Murat Çelik", "MUHASEBE", "18845827778a9dee8a10d9da0ccb1e72",
              "2142620f1c0fe0c87df966d0ee66ecde527fa9638ec737cec719571e72719f98"),
    "fatma": ("Fatma Şahin", "YONETICI", "adeffc777d7531214385342ee847849b",
              "2fa4820e690a7a492daea76a51874250d9d5311127546dc1f09667c61f9eaa71"),
}


def bul(kullanici_id: str) -> tuple[str, str] | None:
    k = KULLANICILAR.get(kullanici_id)
    return (k[0], k[1]) if k else None


def liste() -> list[dict]:
    return [{"kullaniciId": k, "ad": v[0], "rol": v[1]} for k, v in KULLANICILAR.items()]


def parola_ozeti(parola: str, tuz_hex: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", parola.encode(), bytes.fromhex(tuz_hex), TUR).hex()


class Kimlik:
    """Giriş denemelerini sayar ve oturum tokenlarını imzalar/doğrular."""

    def __init__(self, gizli: str | None = None, saat=time.time):
        self._gizli = (gizli or os.environ.get("FISTIK_GIZLI_ANAHTAR") or secrets.token_hex(32)).encode()
        self._saat = saat
        self._hata: dict[str, list[float]] = {}
        self._kilit = threading.Lock()

    def giris(self, kullanici_id: str, parola: str) -> tuple[str, dict] | str:
        """Başarıda (token, kullanıcı); hatada 'HATALI' ya da 'KILITLI'."""
        kid = str(kullanici_id or "").strip().lower()
        simdi = self._saat()
        with self._kilit:
            denemeler = [t for t in self._hata.get(kid, []) if simdi - t < KILIT_SN]
            self._hata[kid] = denemeler
            if len(denemeler) >= DENEME_HAKKI:
                return "KILITLI"
        k = KULLANICILAR.get(kid)
        # Kullanıcı yoksa da aynı süre harcanır: var olan adlar dışarıdan anlaşılmaz.
        beklenen = k[3] if k else "0" * 64
        dogru = hmac.compare_digest(parola_ozeti(str(parola or ""), k[2] if k else "00" * 16), beklenen) and k
        if not dogru:
            with self._kilit:
                self._hata.setdefault(kid, []).append(simdi)
            return "HATALI"
        with self._kilit:
            self._hata.pop(kid, None)
        return self._imzala({"k": kid, "s": int(simdi) + OTURUM_SN}), {"kullaniciId": kid, "ad": k[0], "rol": k[1]}

    def _imzala(self, veri: dict) -> str:
        v = base64.urlsafe_b64encode(json.dumps(veri, separators=(",", ":")).encode()).decode().rstrip("=")
        imza = hmac.new(self._gizli, v.encode(), hashlib.sha256).hexdigest()
        return f"S.{v}.{imza}"

    def sayaclari_sifirla(self) -> None:
        with self._kilit:
            self._hata.clear()

    def uretici_tokeni(self, uretici_id: str) -> str:
        return self._imzala({"u": uretici_id, "s": int(self._saat()) + OTURUM_SN})

    def deneme_kontrol(self, anahtar: str) -> bool:
        """Anahtar için kilit var mı? (üretici girişi gibi başka giriş türleri için)"""
        simdi = self._saat()
        with self._kilit:
            d = [t for t in self._hata.get(anahtar, []) if simdi - t < KILIT_SN]
            self._hata[anahtar] = d
            return len(d) >= DENEME_HAKKI

    def hata_say(self, anahtar: str, basarili: bool) -> None:
        with self._kilit:
            if basarili:
                self._hata.pop(anahtar, None)
            else:
                self._hata.setdefault(anahtar, []).append(self._saat())

    def dogrula(self, token: str) -> dict | None:
        """Geçerli tokenda {"rol", "kisi", "uretici"}; değilse None."""
        try:
            _, v, imza = token.split(".")
        except ValueError:
            return None
        if not hmac.compare_digest(hmac.new(self._gizli, v.encode(), hashlib.sha256).hexdigest(), imza):
            return None
        try:
            veri = json.loads(base64.urlsafe_b64decode(v + "=" * (-len(v) % 4)))
        except ValueError:
            return None
        if veri.get("s", 0) < self._saat():
            return None
        if "u" in veri:
            return {"rol": "URETICI", "kisi": None, "uretici": veri["u"]}
        k = KULLANICILAR.get(veri.get("k"))
        return {"rol": k[1], "kisi": k[0], "uretici": None} if k else None
