"""Kendi hatalı sürümlerimiz (mutantlar): her birini koda tek tek yerleştirir,
test paketini çalıştırır ve paketin hatayı yakalayıp yakalamadığını raporlar.

Kullanım:  python mutantlar/calistir.py          (hepsi)
           python mutantlar/calistir.py M-07     (yalnızca biri)
Çıkış kodu 0: bütün mutantlar öldürüldü (mutasyon skoru %100)."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
MUTANTLAR = json.loads((KOK / "mutantlar" / "mutantlar.json").read_text(encoding="utf-8"))


def calistir(m: dict) -> tuple[bool, float, str]:
    dosya = KOK / m["dosya"]
    asil = dosya.read_text(encoding="utf-8")
    if asil.count(m["eski"]) != 1:
        raise SystemExit(f"{m['id']}: hedef metin {dosya.name} içinde tam bir kez bulunmalı")
    dosya.write_text(asil.replace(m["eski"], m["yeni"]), encoding="utf-8")
    t0 = time.time()
    try:
        r = subprocess.run([sys.executable, "-m", "pytest", "tests", "-x", "-q", "-p", "no:cacheprovider"],
                           cwd=KOK, capture_output=True, text=True,
                           env={**os.environ, "FISTIK_OZELLIK_ORNEK": "15"}, timeout=900)
    finally:
        dosya.write_text(asil, encoding="utf-8")
    ilk = next((s for s in r.stdout.splitlines() if s.startswith("FAILED")), "")
    return r.returncode != 0, time.time() - t0, ilk.replace("FAILED ", "")


def main() -> int:
    secili = [m for m in MUTANTLAR if len(sys.argv) < 2 or m["id"] in sys.argv[1:]]
    olen = 0
    print(f"{'No':5} {'Sonuç':11} {'Süre':>6}  Hata · ilk yakalayan test")
    for m in secili:
        oldu, sure, test = calistir(m)
        olen += oldu
        print(f"{m['id']:5} {'öldürüldü' if oldu else 'YAŞIYOR':11} {sure:5.1f}s  {m['aciklama']} · {test or '-'}")
    print(f"\nMutasyon skoru: {olen}/{len(secili)} = %{100 * olen // len(secili)}")
    return 0 if olen == len(secili) else 1


if __name__ == "__main__":
    raise SystemExit(main())
