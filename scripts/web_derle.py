"""web/arayuz-kaynak.html içindeki /*CEKIRDEK*/ yerine web/cekirdek.js'i, FOTO:<ad> yerine
web/foto/<ad>.webp'nin data adresini koyarak tek dosyalık web/index.html'i üretir (sunucusuz da açılır)."""
import base64
import re
from pathlib import Path

WEB = Path(__file__).resolve().parents[1] / "web"
kaynak = (WEB / "arayuz-kaynak.html").read_text(encoding="utf-8")
cekirdek = (WEB / "cekirdek.js").read_text(encoding="utf-8")


def foto(m: re.Match) -> str:
    veri = base64.b64encode((WEB / "foto" / f"{m.group(1)}.webp").read_bytes()).decode()
    return f"data:image/webp;base64,{veri}"


cikti = re.sub(r"FOTO:(\w+)", foto, kaynak.replace("/*CEKIRDEK*/", cekirdek))
(WEB / "index.html").write_text(cikti, encoding="utf-8")
print("web/index.html üretildi")
