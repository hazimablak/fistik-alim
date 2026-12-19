"""Kalite kapısı: tests/ ya da mutantlar/ altında değişiklik varsa PR'de 'test-onayli'
etiketi olmalı. Etiketi bir insan, değişikliğin gerekçesini spesifikasyonda
gördükten sonra koyar (Hafta 11: testleri kandırmaya karşı korunma)."""
import json
import os
import subprocess
import sys

taban = sys.argv[1] if len(sys.argv) > 1 else "origin/main"
komut = ["git", "diff", "--name-only", f"{taban}...HEAD"]
degisen = subprocess.run(komut, capture_output=True, text=True, check=True).stdout.split()
testler = [d for d in degisen if d.startswith(("tests/", "mutantlar/"))]
etiketler = json.loads(os.environ.get("ETIKETLER", "[]") or "[]")

if testler and "test-onayli" not in etiketler:
    print("Test dosyaları değişti ama 'test-onayli' etiketi yok:")
    print("\n".join("  " + d for d in testler))
    print("Bir insan, beklenen değerin spesifikasyondan geldiğini kontrol edip etiketi koymalı.")
    sys.exit(1)
print(f"Kapı geçti ({len(testler)} test dosyası değişti, etiketler: {etiketler})")
