"""PostgreSQL bağdaştırıcısı (ör. Neon): Depo portunun sunucu veritabanı gerçekleştirmesi (ADR-008).

Ortak mantık sqlite_depo.SqlDepo'dadır; burada yalnızca PostgreSQL'e özgü üç şey var:
bağlantı, yazma kilidi ve "varsa güncelle, yoksa ekle" (upsert) yazımı.

Yazma kilidi: her yazma işlemi `pg_advisory_xact_lock` ile başlar. Aynı anda gelen ikinci
istek (başka bir sunucu sürecinden gelse bile) birincinin COMMIT'ini bekler; işlem bitince
kilit kendiliğinden açılır. Böylece SQLite'taki BEGIN IMMEDIATE ile aynı davranış elde edilir.

Bağlantı adresi FISTIK_VERITABANI ortam değişkeninden gelir (postgresql://...). Adres bir
parola içerir: koda ya da depoya yazılmaz, yalnız sunucu panelinde (Render Environment) durur.
"""
from __future__ import annotations

from fistik.baglastiricilar.sqlite_depo import SqlDepo

YAZMA_KILIDI = 4242   # bu uygulamanın danışma kilidi numarası


class PostgresDepo(SqlDepo):
    YER = "%s"
    TAMSAYI = "BIGINT"   # kuruş tutarları 2,1 milyar sınırını aşabilir

    def __init__(self, adres: str):
        self.adres = adres
        super().__init__()

    def _baglan(self):
        import psycopg  # yalnız PostgreSQL kullanılırken gerekir
        return psycopg.connect(self.adres, autocommit=True, connect_timeout=30)

    def _yazmaya_kilitle(self, b) -> None:
        b.execute("BEGIN")
        b.execute("SELECT pg_advisory_xact_lock(%s)", (YAZMA_KILIDI,))   # ikinci yazar burada bekler

    def _upsert(self, tablo, adlar, anahtar) -> str:
        guncelle = ", ".join(f"{a} = EXCLUDED.{a}" for a in adlar if a != anahtar)
        return (f"INSERT INTO {tablo} ({', '.join(adlar)}) VALUES ({', '.join('%s' for _ in adlar)}) "
                f"ON CONFLICT ({anahtar}) DO UPDATE SET {guncelle}")

    def _sutunlar(self, b, tablo) -> set[str]:
        return {r[0] for r in b.execute("SELECT column_name FROM information_schema.columns "
                                        "WHERE table_schema = current_schema() AND table_name = %s", (tablo,))}

    def _hepsini_calistir(self, b, sql, satirlar) -> None:
        if satirlar:
            with b.cursor() as c:
                c.executemany(sql, satirlar)
