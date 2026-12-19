"""web/arayuz-kaynak.html içindeki /*CEKIRDEK*/ yerine web/cekirdek.js'i koyarak web/index.html'i üretir."""
from pathlib import Path

WEB = Path(__file__).resolve().parents[1] / "web"
kaynak = (WEB / "arayuz-kaynak.html").read_text(encoding="utf-8")
cekirdek = (WEB / "cekirdek.js").read_text(encoding="utf-8")
(WEB / "index.html").write_text(kaynak.replace("/*CEKIRDEK*/", cekirdek), encoding="utf-8")
print("web/index.html üretildi")
