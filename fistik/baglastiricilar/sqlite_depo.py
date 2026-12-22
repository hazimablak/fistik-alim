"""SQL bağdaştırıcıları: Depo portunun kalıcı (veritabanı) gerçekleştirmesi (ADR-001, ADR-008).

Çekirdek (fistik/alan) bu dosyayı tanımaz; yalnızca Depo arayüzünü bilir. Her yazma işlemi
tek bir veritabanı işlemi (transaction) olarak yürür:

    işlemi aç ve yazmaya kilitle -> aynı anda gelen ikinci istek bekler
    güncel kayıtları oku -> çekirdek kuralı uygular -> değişen kayıtları yaz
    COMMIT -> kilit açılır; bekleyen istek artık yeni durumu görür

Böylece aynı anda iki müşteri (ya da iki sunucu süreci) aynı üreticiye ödeme hazırlamaya
çalışırsa ikincisi birincinin sonucunu görür ve kural (D-6: tek süren ödeme) korunur.

Tablolar veri modelindeki sınıflardan (fistik/alan/temel.py) türetilir: her alan bir sütundur;
liste, sözlük ve iç içe kayıtlar JSON metni olarak saklanır. Para, ağırlık ve oranlar
çekirdekteki gibi tam sayıdır (kuruş, 0,1 kg, baz puan; ADR-004). `_sira` sütunu kayıtların
listedeki sırasını korur.

SqlDepo ortak mantıktır; SqliteDepo (dosya) ve PostgresDepo (postgres_depo.py, ör. Neon)
yalnızca bağlantı, kilit ve SQL lehçesi farklarını tanımlar.
"""
from __future__ import annotations

import dataclasses
import json
import sqlite3
import types
import typing
from enum import Enum

from fistik.alan.temel import Avans, Cikis, Duzeltme, Fiyat, Odeme, ParametreSurumu, Teslimat, Uretici
from fistik.baglastiricilar.bellek import BellekDepo

# Depo alanı -> (tablo adı, veri sınıfı). Sıra önemli: üretici önce, diğerleri ona bağlı.
TABLOLAR: dict[str, tuple[str, type]] = {
    "ureticiler": ("uretici", Uretici),
    "teslimatlar": ("teslimat", Teslimat),
    "fiyatlar": ("fiyat", Fiyat),
    "avanslar": ("avans", Avans),
    "odemeler": ("odeme", Odeme),
    "duzeltmeler": ("duzeltme", Duzeltme),
    "cikislar": ("stok_cikisi", Cikis),
    "parametreler": ("parametre", ParametreSurumu),
}
_BIRLESIK = (typing.Union, types.UnionType)


def _turler(sinif: type) -> dict[str, typing.Any]:
    return typing.get_type_hints(sinif)


def _basit(tur) -> type | None:
    """Sütuna doğrudan yazılabilen tür (int, str, bool, Enum); değilse None (JSON olarak saklanır)."""
    if typing.get_origin(tur) in _BIRLESIK:
        argumanlar = [a for a in typing.get_args(tur) if a is not type(None)]
        return _basit(argumanlar[0]) if len(argumanlar) == 1 else None
    if isinstance(tur, type) and (issubclass(tur, Enum) or tur in (int, str, bool)):
        return tur
    return None


def _duz(v):
    if dataclasses.is_dataclass(v):
        return {f.name: _duz(getattr(v, f.name)) for f in dataclasses.fields(v)}
    if isinstance(v, Enum):
        return v.value
    if isinstance(v, list):
        return [_duz(x) for x in v]
    if isinstance(v, dict):
        return {k: _duz(x) for k, x in v.items()}
    return v


def _yaz(deger):
    if isinstance(deger, Enum):
        return deger.value
    if dataclasses.is_dataclass(deger) or isinstance(deger, (list, dict)):
        return json.dumps(_duz(deger), ensure_ascii=False)
    if isinstance(deger, bool):
        return int(deger)
    return deger


def _kur(tur, v):
    """JSON'dan okunan değeri, alanın türüne göre (iç içe kayıt, Enum) yeniden kurar."""
    if v is None:
        return None
    if typing.get_origin(tur) in _BIRLESIK:
        tur = [a for a in typing.get_args(tur) if a is not type(None)][0]
    if dataclasses.is_dataclass(tur):
        hs = _turler(tur)
        return tur(**{k: _kur(hs[k], x) for k, x in v.items()})
    if typing.get_origin(tur) is list:
        (ic,) = typing.get_args(tur) or (typing.Any,)
        return [_kur(ic, x) for x in v]
    if isinstance(tur, type) and issubclass(tur, Enum):
        return tur(v)
    return v


def _oku(tur, ham):
    if ham is None:
        return None
    b = _basit(tur)
    if b is bool:
        return bool(ham)
    if b is not None:
        return b(ham)
    return _kur(tur, json.loads(ham))


class SqlDepo:
    """Ortak mantık. `basla` bir işlem açıp güncel Depo'yu verir, `bitir` yazıp kapatır."""

    YER = "?"              # SQL parametre işareti
    TAMSAYI = "INTEGER"    # tam sayı sütun türü

    def __init__(self):
        self._bag = None
        b = self._baglan()
        try:
            self._tablolari_kur(b)
        finally:
            b.close()

    # ---- lehçeye göre değişenler (alt sınıflar) ----------------------------
    def _baglan(self):
        raise NotImplementedError

    def _yazmaya_kilitle(self, b) -> None:
        raise NotImplementedError

    def _upsert(self, tablo: str, adlar: list[str], anahtar: str) -> str:
        raise NotImplementedError

    def _sutunlar(self, b, tablo: str) -> set[str]:
        raise NotImplementedError

    def _calistir(self, b, sql: str, p=()):
        return b.execute(sql, p)

    def _hepsini_calistir(self, b, sql: str, satirlar: list) -> None:
        if satirlar:
            b.executemany(sql, satirlar)

    # ---- tablolar -----------------------------------------------------------
    def _sql_turu(self, tur) -> str:
        return self.TAMSAYI if _basit(tur) in (int, bool) else "TEXT"

    def _tablolari_kur(self, b) -> None:
        for _, (tablo, sinif) in TABLOLAR.items():
            hs = _turler(sinif)
            adlar = [f.name for f in dataclasses.fields(sinif)]
            sutunlar = [f"{a} {self._sql_turu(hs[a])}" + (" PRIMARY KEY" if i == 0 else "")
                        for i, a in enumerate(adlar)]
            sutunlar.append(f"_sira {self.TAMSAYI}")
            if "uretici_id" in hs and sinif is not Uretici:
                sutunlar.append("FOREIGN KEY (uretici_id) REFERENCES uretici(id)")
            self._calistir(b, f"CREATE TABLE IF NOT EXISTS {tablo} ({', '.join(sutunlar)})")
            self._eksik_sutunlari_ekle(b, tablo, sinif)
        self._calistir(b, "CREATE TABLE IF NOT EXISTS islem_gunlugu (sira INTEGER PRIMARY KEY, veri TEXT NOT NULL)")
        self._calistir(b, f"CREATE TABLE IF NOT EXISTS sayac (harf TEXT PRIMARY KEY, deger {self.TAMSAYI} NOT NULL)")
        self._calistir(b, f"CREATE TABLE IF NOT EXISTS sezon (tek INTEGER PRIMARY KEY CHECK (tek = 1), "
                          f"yil {self.TAMSAYI} NOT NULL, kapali {self.TAMSAYI} NOT NULL)")

    def _eksik_sutunlari_ekle(self, b, tablo: str, sinif: type) -> None:
        """Veri modeline alan eklenince eski veritabanı bozulmaz: sütun, alanın varsayılan değeriyle eklenir."""
        var, hs = self._sutunlar(b, tablo), _turler(sinif)
        if "_sira" not in var:
            self._calistir(b, f"ALTER TABLE {tablo} ADD COLUMN _sira {self.TAMSAYI}")
        for f in dataclasses.fields(sinif):
            if f.name not in var:
                v = _yaz(f.default) if f.default is not dataclasses.MISSING else None
                varsayilan = "" if v is None else f" DEFAULT {v}" if isinstance(v, int) else f" DEFAULT '{v}'"
                self._calistir(b, f"ALTER TABLE {tablo} ADD COLUMN {f.name} {self._sql_turu(hs[f.name])}{varsayilan}")

    # ---- okuma ------------------------------------------------------------
    def _depo_oku(self, b) -> BellekDepo:
        d = BellekDepo()
        sezon = self._calistir(b, "SELECT yil, kapali FROM sezon").fetchone()
        if sezon:
            d.sezon_yil, d.sezon_kapali = int(sezon[0]), bool(sezon[1])
        for alan, (tablo, sinif) in TABLOLAR.items():
            hs = _turler(sinif)
            adlar = [f.name for f in dataclasses.fields(sinif)]
            satirlar = self._calistir(b, f"SELECT {', '.join(adlar)} FROM {tablo} ORDER BY _sira").fetchall()
            kayitlar = [sinif(**{a: _oku(hs[a], s[i]) for i, a in enumerate(adlar)}) for s in satirlar]
            if alan == "parametreler" and not kayitlar:
                continue   # boş veritabanı: varsayılan parametreler kalır
            setattr(d, alan, kayitlar)
        d.kayit = [json.loads(v) for (v,) in self._calistir(b, "SELECT veri FROM islem_gunlugu ORDER BY sira DESC")]
        d.sayac = {h: int(v) for h, v in self._calistir(b, "SELECT harf, deger FROM sayac").fetchall()}
        return d

    def oku(self) -> BellekDepo:
        b = self._baglan()
        try:
            return self._depo_oku(b)
        finally:
            b.close()

    # ---- yazma ------------------------------------------------------------
    def _depo_yaz(self, b, d: BellekDepo) -> None:
        y = self.YER
        self._calistir(b, "DELETE FROM sezon")
        self._calistir(b, f"INSERT INTO sezon (tek, yil, kapali) VALUES (1, {y}, {y})", (d.sezon_yil, int(d.sezon_kapali)))
        for alan in reversed(list(TABLOLAR)):   # silinenleri önce bağlı tablolardan temizle
            tablo, sinif = TABLOLAR[alan]
            anahtar = dataclasses.fields(sinif)[0].name
            yeni = {getattr(k, anahtar) for k in getattr(d, alan)}
            for (eski,) in self._calistir(b, f"SELECT {anahtar} FROM {tablo}").fetchall():
                if eski not in yeni:
                    self._calistir(b, f"DELETE FROM {tablo} WHERE {anahtar} = {y}", (eski,))
        for alan, (tablo, sinif) in TABLOLAR.items():   # üretici önce yazılır
            adlar = [f.name for f in dataclasses.fields(sinif)]
            satirlar = [tuple(_yaz(getattr(k, a)) for a in adlar) + (i,) for i, k in enumerate(getattr(d, alan))]
            self._hepsini_calistir(b, self._upsert(tablo, adlar + ["_sira"], adlar[0]), satirlar)
        self._calistir(b, "DELETE FROM islem_gunlugu")
        self._hepsini_calistir(b, f"INSERT INTO islem_gunlugu (sira, veri) VALUES ({y}, {y})",
                               [(i, json.dumps(k, ensure_ascii=False)) for i, k in enumerate(reversed(d.kayit))])
        self._hepsini_calistir(b, self._upsert("sayac", ["harf", "deger"], "harf"), list(d.sayac.items()))

    def basla(self) -> BellekDepo:
        """Yazma işlemi açar, veritabanını yazmaya kilitler ve güncel durumu döner."""
        self._bag = self._baglan()
        self._yazmaya_kilitle(self._bag)
        return self._depo_oku(self._bag)

    def bitir(self, d: BellekDepo) -> None:
        """Çekirdeğin yaptığı değişiklikleri yazar ve işlemi kapatır (COMMIT)."""
        b, self._bag = self._bag, None
        try:
            self._depo_yaz(b, d)
            self._calistir(b, "COMMIT")
        except Exception:
            self._calistir(b, "ROLLBACK")
            raise
        finally:
            b.close()

    def bosalt(self) -> None:
        """Bütün kayıtları siler (yalnızca test modunda, /_test/sifirla)."""
        b = self._baglan()
        try:
            for tablo, _ in reversed(list(TABLOLAR.values())):   # önce üreticiye bağlı tablolar
                self._calistir(b, f"DELETE FROM {tablo}")
            for t in ("islem_gunlugu", "sayac", "sezon"):
                self._calistir(b, f"DELETE FROM {t}")
        finally:
            b.close()


class SqliteDepo(SqlDepo):
    """Tek dosyalık SQLite veritabanı (Python'la birlikte gelir)."""

    def __init__(self, yol: str):
        self.yol = yol
        super().__init__()

    def _baglan(self) -> sqlite3.Connection:
        b = sqlite3.connect(self.yol, timeout=30, isolation_level=None, check_same_thread=False)
        b.execute("PRAGMA foreign_keys = ON")
        b.execute("PRAGMA journal_mode = WAL")   # okuyanlar yazanı beklemez
        return b

    def _yazmaya_kilitle(self, b) -> None:
        b.execute("BEGIN IMMEDIATE")              # ikinci yazar burada bekler

    def _upsert(self, tablo, adlar, anahtar) -> str:
        return f"INSERT OR REPLACE INTO {tablo} ({', '.join(adlar)}) VALUES ({', '.join('?' for _ in adlar)})"

    def _sutunlar(self, b, tablo) -> set[str]:
        return {r[1] for r in b.execute(f"PRAGMA table_info({tablo})")}
