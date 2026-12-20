"""Site kapısı: canlı siteyi yalnız şifreyi bilenlere açar.

FISTIK_SITE_SIFRE ortam değişkeni tanımlıysa her istek önce bu kapıdan geçer.
Şifreyi bir kez giren tarayıcıya 30 gün geçerli imzalı bir çerez yazılır; o cihaz
bir daha sormaz. Değişken boşsa kapı yoktur (testler ve yerel çalışma etkilenmez).
Render'ın sağlık denetimi için /api/v1/saat kapı dışında tutulur.
"""
from __future__ import annotations

import hashlib
import hmac
from urllib.parse import parse_qs

from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse

CEREZ = "fistik_kapi"
SURE_SN = 30 * 24 * 3600
SERBEST = {"/api/v1/saat"}


def _imza(sifre: str) -> str:
    return hmac.new(sifre.encode(), b"fistik-kapi-v1", hashlib.sha256).hexdigest()


def _sayfa(hata: bool) -> str:
    uyari = '<p class="h">Şifre yanlış, tekrar dene.</p>' if hata else ""
    return f"""<!doctype html><html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Fıstık Alım · Giriş</title>
<meta name="robots" content="noindex,nofollow">
<style>
body{{margin:0;min-height:100vh;display:grid;place-items:center;font-family:system-ui,sans-serif;
background:linear-gradient(135deg,#FDE9F0,#FFF7EA 50%,#E8F3DC);color:#2E2A3A}}
form{{background:#FFFDF8;padding:36px 32px;border-radius:24px;box-shadow:0 18px 40px rgba(90,60,30,.15);
width:min(340px,86vw);display:flex;flex-direction:column;gap:14px}}
h1{{margin:0;font-size:24px}} p{{margin:0;color:#5D566B;line-height:1.45}}
input{{font:inherit;padding:12px 14px;border:2px solid #E3D9C9;border-radius:12px}}
input:focus{{outline:3px solid #D9577F;border-color:#D9577F}}
button{{font:inherit;font-weight:700;padding:12px;border:0;border-radius:12px;background:#5C9A2E;color:#fff;cursor:pointer}}
.h{{color:#B0284F;font-weight:700}}
</style></head><body>
<form method="post" action="/kapi">
<h1>Bu site şimdilik kapalı</h1>
<p>Siirt Fıstık Alım Sistemi, ödev teslimine kadar yalnız davetli kişilere açık.</p>
{uyari}
<label for="s">Site şifresi</label>
<input id="s" name="sifre" type="password" autocomplete="current-password" required autofocus>
<button type="submit">Siteyi aç</button>
</form></body></html>"""


def kur(app, sifre: str, muaf) -> None:
    """Kapıyı uygulamaya takar. muaf(): True dönerken (açılıştaki örnek veri yüklemesi) kapı uygulanmaz."""
    beklenen = _imza(sifre)

    @app.middleware("http")
    async def _kapi(request, call_next):
        if muaf() or request.url.path in SERBEST:
            return await call_next(request)
        if request.url.path == "/kapi" and request.method == "POST":
            govde = (await request.body()).decode("utf-8", "replace")
            girilen = parse_qs(govde).get("sifre", [""])[0]
            if hmac.compare_digest(girilen.encode(), sifre.encode()):
                cevap = RedirectResponse("/", status_code=303)
                guvenli = request.url.scheme == "https"
                cevap.set_cookie(CEREZ, beklenen, max_age=SURE_SN, httponly=True, secure=guvenli, samesite="lax")
                return cevap
            return HTMLResponse(_sayfa(True), status_code=401)
        if hmac.compare_digest(request.cookies.get(CEREZ, ""), beklenen):
            return await call_next(request)
        if request.method == "GET" and not request.url.path.startswith("/api/"):
            return HTMLResponse(_sayfa(False), status_code=401, headers={"Cache-Control": "no-store"})
        return JSONResponse({"hata": "SITE_KAPALI", "mesaj": "Site şifresi gerekli"}, status_code=401)
