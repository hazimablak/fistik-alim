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
import re
import secrets
import threading
import time

TUR = 200_000
DENEME_HAKKI = 5
KILIT_SN = 5 * 60
OTURUM_SN = 12 * 60 * 60

# kullanici_id: (ad, rol, tuz, parola özeti). Deneme parolaları: README ve giriş ekranı.
# Bu liste başlangıç (deneme) hesaplarıdır; sistem yöneticisi çalışırken hesap ekleyip silebilir.
KULLANICILAR: dict[str, tuple[str, str, str, str]] = {
    "hasan": ("Hasan Öztürk", "KANTARCI", "e067b7bcf2347dae63eaf8dd58bc1a72",
              "d1ab8be9cbf51f442d96f8be63a4387b09a83d861683b749de6f634670cbc017"),
    "zeynep": ("Zeynep Arslan", "EKSPER", "30abb29d4d8935162f4a2599fdf1005e",
               "c7400e6a66b22ce2a9257dc5de817761a6a5581627100c52a16558d41cd42ab8"),
    "murat": ("Murat Çelik", "MUHASEBE", "18845827778a9dee8a10d9da0ccb1e72",
              "2142620f1c0fe0c87df966d0ee66ecde527fa9638ec737cec719571e72719f98"),
    "fatma": ("Fatma Şahin", "YONETICI", "adeffc777d7531214385342ee847849b",
              "2fa4820e690a7a492daea76a51874250d9d5311127546dc1f09667c61f9eaa71"),
    "elif": ("Elif Kaya", "ADMIN", "5f3fd5b4fe55bbb6d9deb20cf58f3003",
             "076212a3ed6c465979ebc88ba4cf025d57db90108985adc3421f4b43edaf919e"),
}
KULLANICI_ID = re.compile(r"^[a-z][a-z0-9]{2,19}$")
EN_KISA_PAROLA = 8


def liste() -> list[dict]:
    """Başlangıç (deneme) hesapları: giriş ekranında gösterilir."""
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
        self.hesaplar: dict[str, tuple[str, str, str, str]] = dict(KULLANICILAR)

    # ---- Hesap yönetimi (yalnızca sistem yöneticisi çağırır; yetki API katmanında denetlenir)
    def bul(self, kullanici_id: str) -> tuple[str, str] | None:
        k = self.hesaplar.get(kullanici_id)
        return (k[0], k[1]) if k else None

    def tum_liste(self) -> list[dict]:
        return [{"kullaniciId": k, "ad": v[0], "rol": v[1], "deneme": k in KULLANICILAR}
                for k, v in self.hesaplar.items()]

    def ekle(self, kullanici_id: str, ad: str, rol: str, parola: str, roller: tuple[str, ...]) -> dict:
        """Hata durumunda (status, kod, mesaj) fırlatmak yerine döndürür; API bunu Hata'ya çevirir."""
        kid = str(kullanici_id or "").strip().lower()
        ad = " ".join(str(ad or "").split())
        if not KULLANICI_ID.match(kid):
            return {"hata": (422, "GECERSIZ_KULLANICI", "Kullanıcı adı harfle başlamalı; 3-20 küçük harf ya da rakam olmalı")}
        if not ad or len(ad) > 60:
            return {"hata": (422, "GECERSIZ_AD", "Ad soyad 1-60 karakter olmalı")}
        if rol not in roller:
            return {"hata": (422, "GECERSIZ_ROL", "Rol şunlardan biri olmalı: " + ", ".join(roller))}
        if len(str(parola or "")) < EN_KISA_PAROLA:
            return {"hata": (422, "ZAYIF_PAROLA", f"Parola en az {EN_KISA_PAROLA} karakter olmalı")}
        tuz = secrets.token_hex(16)
        oz = parola_ozeti(str(parola), tuz)
        with self._kilit:
            if kid in self.hesaplar:
                return {"hata": (409, "KULLANICI_VAR", "Bu kullanıcı adı zaten var")}
            self.hesaplar[kid] = (ad, rol, tuz, oz)
        return {"kullaniciId": kid, "ad": ad, "rol": rol}

    def sil(self, kullanici_id: str, silen: str | None) -> dict:
        with self._kilit:
            k = self.hesaplar.get(kullanici_id)
            if not k:
                return {"hata": (404, "KULLANICI_YOK", "Böyle bir kullanıcı yok")}
            if kullanici_id == silen:
                return {"hata": (409, "KENDINI_SILEMEZ", "Kendi hesabınızı silemezsiniz")}
            if k[1] == "ADMIN" and sum(1 for v in self.hesaplar.values() if v[1] == "ADMIN") == 1:
                return {"hata": (409, "SON_ADMIN", "Son sistem yöneticisi silinemez")}
            del self.hesaplar[kullanici_id]
            self._hata.pop(kullanici_id, None)
        return {"kullaniciId": kullanici_id, "ad": k[0], "rol": k[1]}

    def hesaplari_sifirla(self) -> None:
        with self._kilit:
            self.hesaplar = dict(KULLANICILAR)

    def giris(self, kullanici_id: str, parola: str) -> tuple[str, dict] | str:
        """Başarıda (token, kullanıcı); hatada 'HATALI' ya da 'KILITLI'."""
        kid = str(kullanici_id or "").strip().lower()
        simdi = self._saat()
        with self._kilit:
            denemeler = [t for t in self._hata.get(kid, []) if simdi - t < KILIT_SN]
            self._hata[kid] = denemeler
            if len(denemeler) >= DENEME_HAKKI:
                return "KILITLI"
        k = self.hesaplar.get(kid)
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
            return {"rol": "URETICI", "kisi": None, "uretici": veri["u"], "kullanici": None}
        # Silinen hesabın açık oturumu da geçersiz olur
        k = self.hesaplar.get(veri.get("k"))
        return {"rol": k[1], "kisi": k[0], "uretici": None, "kullanici": veri.get("k")} if k else None
