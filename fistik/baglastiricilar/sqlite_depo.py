"""SQLite bağdaştırıcısı: Depo portunun kalıcı (veritabanı) gerçekleştirmesi (ADR-001, ADR-008).

Çekirdek (fistik/alan) bu dosyayı tanımaz; yalnızca Depo arayüzünü bilir. Bu bağdaştırıcı
her yazma işlemini tek bir veritabanı işlemi (transaction) olarak yürütür:

    BEGIN IMMEDIATE  -> veritabanı yazmaya kilitlenir; aynı anda gelen ikinci istek bekler
    güncel kayıtları oku -> çekirdek kuralı uygular -> değişen kayıtları yaz
    COMMIT           -> kilit açılır; bekleyen istek artık yeni durumu görür

Böylece aynı anda iki müşteri (ya da iki sunucu süreci) aynı üreticiye ödeme hazırlamaya
çalışırsa ikincisi birincinin sonucunu görür ve kural (D-6: tek süren ödeme) korunur.

Tablolar veri modelindeki sınıflardan (fistik/alan/temel.py) türetilir: her alan bir sütundur;
liste, sözlük ve iç içe kayıtlar JSON metni olarak saklanır. Para, ağırlık ve oranlar
çekirdekteki gibi tam sayıdır (kuruş, 0,1 kg, baz puan; ADR-004).
"""
from __future__ import annotations

import dataclasses
import json
import sqlite3
import typing
from enum import Enum

from fistik.alan.temel import Avans, Cikis, Duzeltme, Fiyat, Odeme, ParametreSurumu, Teslimat, Uretici
from fistik.baglastiricilar.bellek import BellekDepo

# Depo alanı -> (tablo adı, veri sınıfı)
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


def _turler(sinif: type) -> dict[str, typing.Any]:
    return typing.get_type_hints(sinif)


def _basit(tur) -> type | None:
    """Sütuna doğrudan yazılabilen tür (int, str, bool, Enum); değilse None (JSON olarak saklanır)."""
    if typing.get_origin(tur) in (typing.Union, getattr(__import__("types"), "UnionType", None)):
        argumanlar = [a for a in typing.get_args(tur) if a is not type(None)]
        return _basit(argumanlar[0]) if len(argumanlar) == 1 else None
    if isinstance(tur, type) and (issubclass(tur, Enum) or tur in (int, str, bool)):
        return tur
    return None


def _sql_turu(tur) -> str:
    b = _basit(tur)
    return "INTEGER" if b in (int, bool) else "TEXT"


def _yaz(deger):
    if isinstance(deger, Enum):
        return deger.value
    if dataclasses.is_dataclass(deger) or isinstance(deger, (list, dict)):
        return json.dumps(_duz(deger), ensure_ascii=False)
    if isinstance(deger, bool):
        return int(deger)
    return deger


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


def _oku(tur, ham):
    if ham is None:
        return None
    b = _basit(tur)
    if b is bool:
        return bool(ham)
    if b is not None:
        return b(ham)
    return _kur(tur, json.loads(ham))


def _kur(tur, v):
    """JSON'dan okunan değeri, alanın türüne göre (iç içe kayıt, Enum) yeniden kurar."""
    if v is None:
        return None
    koken = typing.get_origin(tur)
    if koken in (typing.Union, getattr(__import__("types"), "UnionType", None)):
        tur = [a for a in typing.get_args(tur) if a is not type(None)][0]
        koken = typing.get_origin(tur)
    if dataclasses.is_dataclass(tur):
        hs = _turler(tur)
        return tur(**{k: _kur(hs[k], x) for k, x in v.items()})
    if koken is list:
        (ic,) = typing.get_args(tur) or (typing.Any,)
        return [_kur(ic, x) for x in v]
    if isinstance(tur, type) and issubclass(tur, Enum):
        return tur(v)
    return v


class SqliteDepo:
    """Veritabanı dosyası. `basla` bir işlem açıp güncel Depo'yu verir, `bitir` yazıp kapatır."""

    def __init__(self, yol: str):
        self.yol = yol
        self._bag: sqlite3.Connection | None = None
        b = self._baglan()
        try:
            self._tablolari_kur(b)
        finally:
            b.close()

    def _baglan(self) -> sqlite3.Connection:
        b = sqlite3.connect(self.yol, timeout=30, isolation_level=None, check_same_thread=False)
        b.execute("PRAGMA foreign_keys = ON")
        b.execute("PRAGMA journal_mode = WAL")   # okuyanlar yazanı beklemez
        return b

    def _tablolari_kur(self, b: sqlite3.Connection) -> None:
        for _, (tablo, sinif) in TABLOLAR.items():
            hs = _turler(sinif)
            sutunlar = []
            for f in dataclasses.fields(sinif):
                tanim = f"{f.name} {_sql_turu(hs[f.name])}"
                if f.name == "id":
                    tanim += " PRIMARY KEY"
                sutunlar.append(tanim)
            if sinif is ParametreSurumu:
                sutunlar[0] += " PRIMARY KEY"
            if "uretici_id" in hs and sinif is not Uretici:
                sutunlar.append("FOREIGN KEY (uretici_id) REFERENCES uretici(id)")
            b.execute(f"CREATE TABLE IF NOT EXISTS {tablo} ({', '.join(sutunlar)})")
        b.execute("CREATE TABLE IF NOT EXISTS islem_gunlugu (sira INTEGER PRIMARY KEY, veri TEXT NOT NULL)")
        b.execute("CREATE TABLE IF NOT EXISTS sayac (harf TEXT PRIMARY KEY, deger INTEGER NOT NULL)")
        b.execute("CREATE TABLE IF NOT EXISTS sezon (tek INTEGER PRIMARY KEY CHECK (tek = 1), "
                  "yil INTEGER NOT NULL, kapali INTEGER NOT NULL)")

    # ---- okuma ------------------------------------------------------------
    def _depo_oku(self, b: sqlite3.Connection) -> BellekDepo:
        d = BellekDepo()
        sezon = b.execute("SELECT yil, kapali FROM sezon").fetchone()
        if sezon:
            d.sezon_yil, d.sezon_kapali = sezon[0], bool(sezon[1])
        for alan, (tablo, sinif) in TABLOLAR.items():
            hs = _turler(sinif)
            adlar = [f.name for f in dataclasses.fields(sinif)]
            satirlar = b.execute(f"SELECT {', '.join(adlar)} FROM {tablo} ORDER BY rowid").fetchall()
            kayitlar = [sinif(**{a: _oku(hs[a], s[i]) for i, a in enumerate(adlar)}) for s in satirlar]
            if alan == "parametreler" and not kayitlar:
                continue   # boş veritabanı: varsayılan parametreler kalır
            setattr(d, alan, kayitlar)
        d.kayit = [json.loads(v) for (v,) in b.execute("SELECT veri FROM islem_gunlugu ORDER BY sira DESC")]
        d.sayac = dict(b.execute("SELECT harf, deger FROM sayac").fetchall())
        return d

    def oku(self) -> BellekDepo:
        b = self._baglan()
        try:
            return self._depo_oku(b)
        finally:
            b.close()

    # ---- yazma ------------------------------------------------------------
    def _depo_yaz(self, b: sqlite3.Connection, d: BellekDepo) -> None:
        b.execute("INSERT OR REPLACE INTO sezon (tek, yil, kapali) VALUES (1, ?, ?)", (d.sezon_yil, int(d.sezon_kapali)))
        for alan in TABLOLAR:   # üretici önce: diğerleri ona bağlı
            tablo, sinif = TABLOLAR[alan]
            adlar = [f.name for f in dataclasses.fields(sinif)]
            anahtar = adlar[0]
            kayitlar = getattr(d, alan)
            yeni = {getattr(k, anahtar) for k in kayitlar}
            for (eski,) in b.execute(f"SELECT {anahtar} FROM {tablo}").fetchall():
                if eski not in yeni:
                    b.execute(f"DELETE FROM {tablo} WHERE {anahtar} = ?", (eski,))
            soru = ", ".join("?" for _ in adlar)
            b.executemany(f"INSERT OR REPLACE INTO {tablo} ({', '.join(adlar)}) VALUES ({soru})",
                          [tuple(_yaz(getattr(k, a)) for a in adlar) for k in kayitlar])
        b.execute("DELETE FROM islem_gunlugu")
        b.executemany("INSERT INTO islem_gunlugu (sira, veri) VALUES (?, ?)",
                      [(i, json.dumps(k, ensure_ascii=False)) for i, k in enumerate(reversed(d.kayit))])
        b.executemany("INSERT OR REPLACE INTO sayac (harf, deger) VALUES (?, ?)", list(d.sayac.items()))

    def basla(self) -> BellekDepo:
        """Yazma işlemi açar (BEGIN IMMEDIATE) ve veritabanındaki güncel durumu döner."""
        self._bag = self._baglan()
        self._bag.execute("BEGIN IMMEDIATE")
        return self._depo_oku(self._bag)

    def bitir(self, d: BellekDepo) -> None:
        """Çekirdeğin yaptığı değişiklikleri yazar ve işlemi kapatır (COMMIT)."""
        b, self._bag = self._bag, None
        try:
            self._depo_yaz(b, d)
            b.execute("COMMIT")
        except Exception:
            b.execute("ROLLBACK")
            raise
        finally:
            b.close()

    def bosalt(self) -> None:
        """Bütün kayıtları siler (yalnızca test modunda, /_test/sifirla)."""
        b = self._baglan()
        try:
            for tablo, _ in reversed(list(TABLOLAR.values())):   # önce üreticiye bağlı tablolar
                b.execute(f"DELETE FROM {tablo}")
            for t in ("islem_gunlugu", "sayac", "sezon"):
                b.execute(f"DELETE FROM {t}")
        finally:
            b.close()
