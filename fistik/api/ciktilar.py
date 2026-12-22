"""Çıktılar (K-21, ADR-009): hangi belgede ne yazar ve onu kim alabilir.

Hesap yapmaz: tutarlar kayıttan ya da raporlama modülünden gelir, böylece kâğıttaki rakam
ekrandakiyle aynı olur. Çizimi fistik/baglastiricilar/belge_yazici.py yapar."""

from __future__ import annotations

import re

from fistik.alan import fiyat, odeme, rapor, stok, tartim, uretici, yetki
from fistik.alan.temel import Hata, OdemeDurumu, Teslimat, TeslimatDurumu, bul, kg, metin, tl
from fistik.baglastiricilar.belge_yazici import Belge, Tablo
from fistik.portlar import Depo

DURUM_AD = {
    "TARTILDI": "Tartıldı",
    "SINIFLANDIRILDI": "Sınıflandırıldı",
    "ITIRAZDA": "İtirazda",
    "ODEME_BEKLIYOR": "Ödeme bekliyor",
    "ODENDI": "Ödendi",
    "REDDEDILDI": "Reddedildi",
    "IPTAL": "İptal",
    "HAZIRLANDI": "Hazırlandı",
    "ONAYLANDI": "Onaylandı",
    "TAMAMLANDI": "Tamamlandı",
    "BASARISIZ": "Başarısız",
    "VERILDI": "Verildi",
    "MAHSUP_EDILDI": "Mahsup edildi",
}
ROL_AD = {
    "KANTARCI": "Kantarcı",
    "EKSPER": "Eksper",
    "MUHASEBE": "Muhasebe",
    "YONETICI": "Yönetici",
    "ADMIN": "Sistem yöneticisi",
    "URETICI": "Üretici",
    "BANKA": "Banka",
}
VERGI_AD = {"MUSTAHSIL": "Müstahsil", "FATURALI": "Faturalı"}


def tr(s: str) -> str:
    """'388080.00' → '388.080,00'"""
    eksi, s = s.startswith("-"), s.lstrip("-")
    tam, _, kusur = s.partition(".")
    return ("-" if eksi else "") + f"{int(tam):,}".replace(",", ".") + ("," + kusur if kusur else "")


def tr_metin(s: str) -> str:
    """Günlük ayrıntısındaki sayı ve durum kodlarını okunur yapar: '275661.44 TL' → '275.661,44 TL'"""
    s = re.sub(r"-?\d+\.\d+(?= (?:kg|TL))", lambda m: tr(m[0]), s)
    return re.sub(r"→ ([A-Z_]+)$", lambda m: "→ " + DURUM_AD.get(m[1], m[1]), s)


def para(k: int) -> str:
    return tr(tl(k))


def agirlik(x: int) -> str:
    return tr(kg(x))


def gun(an: str) -> str:
    return f"{an[8:10]}.{an[5:7]}.{an[:4]}" + (f" {an[11:16]}" if len(an) > 10 else "")


def maske(tckn: str) -> str:
    return tckn[:3] + "*****" + tckn[-3:]


def iban(v: str) -> str:
    v = v.replace(" ", "")
    return " ".join(v[i : i + 4] for i in range(0, len(v), 4))


def _ad(d: Depo, uid: str) -> str:
    u = uretici.getir(d, uid)
    return f"{u.ad} {u.soyad}"


def _kendi(rol: str, oturum_u: str | None, uid: str) -> None:
    """Üretici yalnız kendi belgesini alır; personel hepsini görür (K-19)."""
    yetki.kontrol(rol, "belge")
    if rol == "URETICI" and oturum_u != uid:
        raise Hata(403, "YETKI_YOK", "Üretici yalnızca kendi belgesini alabilir")


# ---- Tek kayda ait belgeler ----


def fis(d: Depo, rol: str, oturum_u: str | None, id_: str) -> Belge:
    yetki.kontrol(rol, "belge")
    t = tartim.getir(d, id_)
    _kendi(rol, oturum_u, t.uretici_id)
    u, r = uretici.getir(d, t.uretici_id), t.sonuc
    b = Belge(
        "kantar-fisi-" + t.fis_no, "Kantar fişi", f"{t.fis_no} · tartım {gun(t.tartim_ani)}", imzalar=["Kantarcı", "Teslim eden"]
    )
    b.bilgiler = [("Üretici", f"{u.ad} {u.soyad}"), ("TCKN", maske(u.tckn)), ("Durum", DURUM_AD[t.durum.value])]
    if t.getiren:
        b.bilgiler.append(("Getiren kişi", t.getiren))
    if t.olcum:
        b.bilgiler.append(("Ölçüm", f"çıtlak %{tr(metin(t.olcum.citlak, 2))}, nem %{tr(metin(t.olcum.nem, 1))}"))
    s = [
        ["Brüt ağırlık", agirlik(t.brut) + " kg"],
        [f"Dara ({t.cuval} çuval)", agirlik(t.dara) + " kg"],
        ["Net ağırlık", agirlik(t.net) + " kg"],
    ]
    if r:
        s += [
            ["Nem kesintisi", agirlik(r.nem_kesintisi) + " kg"],
            ["Değerlenen", agirlik(r.degerlenen) + " kg"],
            ["Sınıf", r.sinif],
            ["Birim fiyat (tartım anı)", para(r.birim_fiyat) + " TL/kg"],
            ["Brüt tutar", para(r.brut) + " TL"],
            ["Stopaj", para(r.stopaj) + " TL"],
            ["Borsa tescil", para(r.borsa) + " TL"],
            ["Bağ-Kur", para(r.bagkur) + " TL"],
        ]
    b.tablolar = [Tablo("", [("Kalem", 60, False), ("Değer", 40, False)], s, ["Hakediş", para(r.hakedis) + " TL"] if r else None)]
    if t.durum == TeslimatDurumu.TARTILDI:
        b.dipnot = "Kalite ölçümü henüz yapılmadı; sınıf ve tutar ölçümden sonra belli olur."
    return b


SATIR_KOLON = [
    ("Fiş", 20, False),
    ("Tartım", 20, False),
    ("Sınıf", 9, False),
    ("Değerlenen kg", 16, True),
    ("TL/kg", 12, True),
    ("Brüt TL", 19, True),
    ("Stopaj TL", 15, True),
    ("Borsa TL", 14, True),
    ("Bağ-Kur TL", 15, True),
    ("Hakediş TL", 19, True),
]


def _satir(t: Teslimat) -> list[str]:
    r = t.sonuc
    if not r:
        return [t.fis_no, gun(t.tartim_ani)] + [""] * 8
    return [
        t.fis_no,
        gun(t.tartim_ani),
        r.sinif,
        agirlik(r.degerlenen),
        para(r.birim_fiyat),
        para(r.brut),
        para(r.stopaj),
        para(r.borsa),
        para(r.bagkur),
        para(r.hakedis),
    ]


def _toplam(ts: list[Teslimat]) -> list[str]:
    rs = [t.sonuc for t in ts if t.sonuc]
    return [
        "Toplam",
        "",
        "",
        agirlik(sum(r.degerlenen for r in rs)),
        "",
        para(sum(r.brut for r in rs)),
        para(sum(r.stopaj for r in rs)),
        para(sum(r.borsa for r in rs)),
        para(sum(r.bagkur for r in rs)),
        para(sum(r.hakedis for r in rs)),
    ]


def makbuz(d: Depo, rol: str, oturum_u: str | None, id_: str) -> Belge:
    """Ödemesi tamamlanan alımın belgesi. Müstahsilden alımda fatura değil müstahsil makbuzu düzenlenir."""
    yetki.kontrol(rol, "belge")
    o = odeme.getir(d, id_)
    _kendi(rol, oturum_u, o.uretici_id)
    if o.durum != OdemeDurumu.TAMAMLANDI:
        raise Hata(409, "GECERSIZ_DURUM", "Makbuz yalnızca tamamlanmış ödeme için alınır")
    u = uretici.getir(d, o.uretici_id)
    ts = [tartim.getir(d, x) for x in o.teslimat_idleri]
    must = u.vergi_durumu == "MUSTAHSIL"
    b = Belge(
        ("mustahsil-makbuzu-" if must else "odeme-belgesi-") + o.id,
        "Müstahsil makbuzu" if must else "Alım ödeme belgesi",
        f"Ödeme {o.id} · {gun(o.gecmis[-1]['an'])}",
        yatay=True,
        imzalar=["Alıcı firma", "Üretici"],
    )
    b.bilgiler = [
        ("Üretici", f"{u.ad} {u.soyad}"),
        ("TCKN", u.tckn),
        ("IBAN", iban(u.iban)),
        ("Vergi durumu", VERGI_AD[u.vergi_durumu]),
    ]
    if o.banka_referans:
        b.bilgiler.append(("Banka referansı", o.banka_referans))
    b.tablolar = [Tablo("Teslimatlar ve kesintiler", SATIR_KOLON, [_satir(t) for t in ts], _toplam(ts))]
    b.ozet = [("Hakediş toplamı", para(o.hakedis_toplami) + " TL"), ("Mahsup edilen avans", para(-o.avans_mahsup) + " TL")]
    if o.duzeltme_toplami:
        b.ozet.append(("Düzeltmeler", para(o.duzeltme_toplami) + " TL"))
    if o.odenecek >= 0:
        b.ozet.append(("Ödenen", para(o.odenecek) + " TL"))
    else:
        b.ozet.append(("Devreden borç", para(o.odenecek) + " TL"))
    b.dipnot = (
        "" if must else "Bu üretici faturalıdır: faturayı üretici keser, bu belge yalnızca ödemenin dökümüdür. "
    ) + "Ders projesi çıktısıdır; vergi dairesine gönderilmemiştir ve resmî e-Müstahsil makbuzu ya da fatura yerine geçmez."
    return b


def dokum(d: Depo, rol: str, oturum_u: str | None, id_: str) -> Belge:
    r = rapor.dokum(d, rol, oturum_u, id_)
    u = r["uretici"]
    b = Belge("hesap-dokumu-" + u.id, "Üretici hesap dökümü", f"{u.ad} {u.soyad}", yatay=True)
    b.bilgiler = [("TCKN", maske(u.tckn)), ("Vergi durumu", VERGI_AD[u.vergi_durumu])]
    b.tablolar = [
        Tablo(
            "Teslimatlar ve kesintiler",
            SATIR_KOLON + [("Durum", 18, False)],
            [_satir(t) + [DURUM_AD[t.durum.value]] for t in r["teslimatlar"]],
        ),
        Tablo(
            "Avanslar",
            [("No", 25, False), ("Tarih", 25, False), ("Tutar TL", 25, True), ("Durum", 25, False)],
            [[a.id, gun(a.an), para(a.tutar), DURUM_AD[a.durum.value]] for a in r["avanslar"]],
        ),
        Tablo(
            "Ödemeler",
            [("No", 25, False), ("Tarih", 25, False), ("Ödenecek TL", 25, True), ("Durum", 25, False)],
            [[o.id, gun(o.olusturma), para(o.odenecek), DURUM_AD[o.durum.value]] for o in r["odemeler"]],
        ),
        Tablo(
            "Düzeltme kayıtları",
            [("Tarih", 20, False), ("Açıklama", 50, False), ("Tutar TL", 18, True), ("Durum", 12, False)],
            [[gun(x.an), tr_metin(x.aciklama), para(x.tutar), "Kapandı" if x.kapandi else "Açık"] for x in r["duzeltmeler"]],
        ),
    ]
    b.ozet = [("Açık hakediş", para(r["acik_hakedis"]) + " TL"), ("Bakiye", para(r["bakiye"]) + " TL")]
    return b


# ---- Listeler ve raporlar ----


def gunluk_alim(d: Depo, rol: str, tarih: str) -> Belge:
    r = rapor.gunluk_alim(d, rol, tarih)
    s = r["sinif"]
    top = {k: sum(s[x][k] for x in "ABC") for k in ("adet", "kg", "brut", "hakedis")}
    b = Belge("gunluk-alim-" + r["tarih"], "Günlük alım raporu", gun(r["tarih"]))
    b.bilgiler = [
        ("Teslimat", str(r["teslimat"])),
        ("Ölçüm bekleyen", str(r["bekleyen"])),
        ("Reddedilen", str(r["reddedilen"])),
        ("İptal", str(r["iptal"])),
    ]
    b.tablolar = [
        Tablo(
            "Sınıflara göre alım",
            [
                ("Sınıf", 14, False),
                ("Teslimat", 16, True),
                ("Değerlenen kg", 22, True),
                ("Brüt TL", 24, True),
                ("Hakediş TL", 24, True),
            ],
            [[k, str(s[k]["adet"]), agirlik(s[k]["kg"]), para(s[k]["brut"]), para(s[k]["hakedis"])] for k in "ABC"],
            ["Toplam", str(top["adet"]), agirlik(top["kg"]), para(top["brut"]), para(top["hakedis"])],
        )
    ]
    return b


def borsa_tescil(d: Depo, rol: str, tarih: str) -> Belge:
    xs = rapor.borsa_tescil(d, rol, tarih)
    b = Belge("borsa-tescil-" + tarih, "Borsa tescil listesi", f"{gun(tarih)} alımları", yatay=True)
    b.tablolar = [
        Tablo(
            "",
            [
                ("Fiş", 20, False),
                ("Üretici", 28, False),
                ("Sınıf", 9, False),
                ("Miktar kg", 16, True),
                ("Brüt TL", 20, True),
                ("Borsa kesintisi TL", 20, True),
                ("Son tescil günü", 18, False),
            ],
            [
                [
                    x["teslimat"].fis_no,
                    f"{x['uretici'].ad} {x['uretici'].soyad}",
                    x["teslimat"].sonuc.sinif,
                    agirlik(x["teslimat"].sonuc.degerlenen),
                    para(x["teslimat"].sonuc.brut),
                    para(x["teslimat"].sonuc.borsa),
                    gun(x["son_gun"]),
                ]
                for x in xs
            ],
        )
    ]
    return b


def ureticiler(d: Depo, rol: str) -> Belge:
    yetki.kontrol(rol, "uretici_bul")
    b = Belge(
        "ureticiler",
        "Üretici listesi",
        f"{len(d.ureticiler)} üretici",
        yatay=True,
        dipnot="Kişisel veriyi korumak için TCKN maskelidir (KVKK); IBAN bu listede yer almaz.",
    )
    b.tablolar = [
        Tablo(
            "",
            [
                ("No", 20, False),
                ("Ad soyad", 28, False),
                ("TCKN", 18, False),
                ("Telefon", 20, False),
                ("Vergi durumu", 15, False),
                ("Teslimat", 11, True),
                ("Açık hakediş TL", 20, True),
                ("Bakiye TL", 20, True),
            ],
            [
                [
                    u.id,
                    f"{u.ad} {u.soyad}",
                    maske(u.tckn),
                    u.telefon,
                    VERGI_AD[u.vergi_durumu],
                    str(sum(t.uretici_id == u.id and t.durum != TeslimatDurumu.IPTAL for t in d.teslimatlar)),
                    para(odeme.acik_hakedis(d, u.id)),
                    para(odeme.bakiye(d, u.id)),
                ]
                for u in d.ureticiler
            ],
        )
    ]
    return b


def teslimatlar(d: Depo, rol: str) -> Belge:
    yetki.kontrol(rol, "personel_okuma")
    ts = sorted(d.teslimatlar, key=lambda t: (t.tartim_ani, t.id), reverse=True)
    b = Belge("teslimatlar", "Teslimat listesi", f"{len(ts)} teslimat", yatay=True)
    b.tablolar = [
        Tablo(
            "",
            [
                ("Fiş", 19, False),
                ("Tartım", 20, False),
                ("Üretici", 24, False),
                ("Brüt kg", 13, True),
                ("Net kg", 13, True),
                ("Sınıf", 9, False),
                ("Hakediş TL", 19, True),
                ("Durum", 20, False),
            ],
            [
                [
                    t.fis_no,
                    gun(t.tartim_ani),
                    _ad(d, t.uretici_id),
                    agirlik(t.brut),
                    agirlik(t.net),
                    t.sonuc.sinif if t.sonuc else "",
                    para(t.sonuc.hakedis) if t.sonuc else "",
                    DURUM_AD[t.durum.value],
                ]
                for t in ts
            ],
        )
    ]
    return b


def odemeler(d: Depo, rol: str) -> Belge:
    yetki.kontrol(rol, "personel_okuma")
    b = Belge("odemeler", "Ödeme listesi", f"{len(d.odemeler)} ödeme", yatay=True)
    b.tablolar = [
        Tablo(
            "",
            [
                ("No", 20, False),
                ("Tarih", 20, False),
                ("Üretici", 26, False),
                ("Hakediş TL", 20, True),
                ("Avans TL", 18, True),
                ("Düzeltme TL", 18, True),
                ("Ödenecek TL", 20, True),
                ("Durum", 17, False),
            ],
            [
                [
                    o.id,
                    gun(o.olusturma),
                    _ad(d, o.uretici_id),
                    para(o.hakedis_toplami),
                    para(o.avans_mahsup),
                    para(o.duzeltme_toplami),
                    para(o.odenecek),
                    DURUM_AD[o.durum.value],
                ]
                for o in reversed(d.odemeler)
            ],
        )
    ]
    return b


def avanslar(d: Depo, rol: str) -> Belge:
    yetki.kontrol(rol, "personel_okuma")
    b = Belge("avanslar", "Avans listesi", f"{len(d.avanslar)} avans")
    b.tablolar = [
        Tablo(
            "",
            [("No", 22, False), ("Tarih", 22, False), ("Üretici", 28, False), ("Tutar TL", 20, True), ("Durum", 18, False)],
            [[a.id, gun(a.an), _ad(d, a.uretici_id), para(a.tutar), DURUM_AD[a.durum.value]] for a in reversed(d.avanslar)],
        )
    ]
    return b


def stok_belgesi(d: Depo, rol: str) -> Belge:
    yetki.kontrol(rol, "personel_okuma")
    s = stok.hesapla(d)
    b = Belge("depo-stoku", "Depo stoku", f"{d.sezon_yil} sezonu")
    b.tablolar = [
        Tablo(
            "Stok",
            [("Sınıf", 60, False), ("Miktar kg", 40, True)],
            [[k, agirlik(s[k])] for k in "ABC"] + [["Analiz bekleyen", agirlik(s["analiz_bekleyen"])]],
        ),
        Tablo(
            "Çıkışlar",
            [
                ("Tarih", 21, False),
                ("Neden", 10, False),
                ("Alıcı", 32, False),
                ("Sınıf", 9, False),
                ("Miktar kg", 14, True),
                ("TL/kg", 13, True),
                ("Tutar TL", 18, True),
            ],
            [
                [
                    gun(c.an),
                    "Satış" if c.neden == "SATIS" else "Fire",
                    c.alici or "—",
                    c.sinif,
                    agirlik(c.kg),
                    para(c.birim_fiyat) if c.alici else "",
                    para(c.tutar) if c.alici else "",
                ]
                for c in reversed(d.cikislar)
            ],
        ),
    ]
    return b


def satis_fisi(d: Depo, rol: str, id_: str) -> Belge:
    yetki.kontrol(rol, "personel_okuma")
    c = bul(d.cikislar, id_, "CIKIS_YOK", "Stok çıkışı")
    if not c.alici:
        raise Hata(409, "GECERSIZ_DURUM", "Satış fişi yalnızca alıcısı yazılı satış için alınır")
    b = Belge("satis-fisi-" + c.id, "Depo satış fişi", f"{c.id} · {gun(c.an)}", imzalar=["Teslim eden", "Teslim alan"])
    b.bilgiler = [("Alıcı", c.alici)]
    b.tablolar = [
        Tablo(
            "",
            [("Ürün", 40, False), ("Miktar kg", 20, True), ("TL/kg", 18, True), ("Tutar TL", 22, True)],
            [[f"Siirt fıstığı, {c.sinif} sınıfı", agirlik(c.kg), para(c.birim_fiyat), para(c.tutar)]],
        )
    ]
    b.ozet = [("Toplam", para(c.tutar) + " TL")]
    b.dipnot = "KDV ve tahsilat bu sistemin kapsamı dışındadır. Ders projesi çıktısıdır; fatura ya da irsaliye yerine geçmez."
    return b


def fiyatlar(d: Depo, rol: str, an: str) -> Belge:
    yetki.kontrol(rol, "personel_okuma")
    b = Belge("fiyatlar", "Fiyat geçmişi")
    g = {k: fiyat.gecerli_fiyat(d, k, an) for k in "ABC"}
    b.bilgiler = [(f"{k} sınıfı, şu an", para(v) + " TL/kg" if v is not None else "tanımsız") for k, v in g.items()]
    b.tablolar = [
        Tablo(
            "",
            [("Sınıf", 16, False), ("TL/kg", 22, True), ("Geçerlilik başlangıcı", 31, False), ("Girildiği an", 31, False)],
            [
                [f.sinif, para(f.kurus_kg), gun(f.baslangic), gun(f.giris)]
                for f in sorted(d.fiyatlar, key=lambda f: (f.baslangic, f.id), reverse=True)
            ],
        )
    ]
    return b


def gunluk(d: Depo, rol: str) -> Belge:
    yetki.kontrol(rol, "rapor")
    b = Belge("islem-gunlugu", "İşlem günlüğü", f"Son {min(500, len(d.kayit))} kayıt, en yeni üstte", yatay=True)
    b.tablolar = [
        Tablo(
            "",
            [("Zaman", 18, False), ("Kişi", 20, False), ("Rol", 17, False), ("İşlem", 22, False), ("Ayrıntı", 60, False)],
            [
                [gun(k["an"]), k.get("kisi") or "—", ROL_AD.get(k["rol"], k["rol"]), k["olay"], tr_metin(k["ayrinti"])]
                for k in d.kayit[:500]
            ],
        )
    ]
    return b


def kullanici_listesi(rol: str, hesaplar: list[dict]) -> Belge:
    yetki.kontrol(rol, "kullanici_yonet")
    b = Belge(
        "kullanicilar",
        "Kullanıcı listesi",
        f"{len(hesaplar)} personel hesabı",
        dipnot="Parolalar bu belgede yer almaz; sistemde yalnızca özetleri saklanır.",
    )
    b.tablolar = [
        Tablo(
            "",
            [("Ad soyad", 40, False), ("Kullanıcı adı", 30, False), ("Rol", 30, False)],
            [[k["ad"], k["kullaniciId"], ROL_AD[k["rol"]]] for k in hesaplar],
        )
    ]
    return b
