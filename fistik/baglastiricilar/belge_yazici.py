"""Belge yazıcı bağdaştırıcısı. Gizlediği karar: bir belgenin PDF'e ve CSV'ye nasıl çizildiği (ADR-009).

Belgede ne yazacağını bilmez; onu fistik/api/ciktilar.py hazırlar. Burada yalnızca çizim vardır,
bu yüzden PDF kütüphanesi değişirse yalnız bu dosya değişir."""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass, field
from pathlib import Path

from fpdf import FPDF, FontFace

FONT = Path(__file__).resolve().parent / "fontlar"  # DejaVu Sans: ğ, ş, ı, İ harfleri için PDF'e gömülür
MUREKKEP, SESSIZ, YESIL, ZEMIN, CIZGI = (47, 37, 34), (107, 92, 83), (67, 115, 32), (244, 248, 236), (222, 212, 200)


@dataclass
class Tablo:
    baslik: str
    kolonlar: list[tuple[str, int, bool]]  # (ad, göreli genişlik, sayı mı)
    satirlar: list[list[str]]
    toplam: list[str] | None = None


@dataclass
class Belge:
    ad: str  # dosya adı (uzantısız, yalnız ASCII)
    baslik: str
    alt: str = ""
    bilgiler: list[tuple[str, str]] = field(default_factory=list)
    tablolar: list[Tablo] = field(default_factory=list)
    ozet: list[tuple[str, str]] = field(default_factory=list)  # son satırı kalın yazılır
    imzalar: list[str] = field(default_factory=list)
    dipnot: str = ""
    yatay: bool = False
    hazirlayan: str = ""
    an: str = ""


class _Sayfa(FPDF):
    def __init__(self, b: Belge):
        super().__init__(orientation="L" if b.yatay else "P", format="A4")
        self.b = b
        self.add_font("D", "", FONT / "DejaVuSans.ttf")
        self.add_font("D", "B", FONT / "DejaVuSans-Bold.ttf")
        self.set_margins(15, 14, 15)
        self.set_auto_page_break(True, 20)
        self.set_title(b.baslik)
        self.set_author("Siirt Fıstık Alım Merkezi")
        self.alias_nb_pages()

    def header(self):
        self.set_font("D", "B", 9)
        self.set_text_color(*YESIL)
        self.cell(0, 5, "SİİRT FISTIK ALIM MERKEZİ")
        self.set_font("D", "", 8)
        self.set_text_color(*SESSIZ)
        self.set_x(self.l_margin)
        self.cell(0, 5, self.b.an, align="R", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(*YESIL)
        self.set_line_width(0.5)
        self.line(self.l_margin, self.get_y() + 1, self.w - self.r_margin, self.get_y() + 1)
        self.ln(6)

    def footer(self):
        self.set_y(-14)
        self.set_font("D", "", 7.5)
        self.set_text_color(*SESSIZ)
        self.cell(0, 5, f"Hazırlayan: {self.b.hazirlayan}")
        self.set_x(self.l_margin)
        self.cell(0, 5, f"Sayfa {self.page_no()} / {{nb}}", align="R")


def pdf(b: Belge) -> bytes:
    s = _Sayfa(b)
    s.add_page()
    s.set_text_color(*MUREKKEP)
    s.set_font("D", "B", 17)
    s.multi_cell(0, 8, b.baslik, new_x="LMARGIN", new_y="NEXT", align="L")
    if b.alt:
        s.set_font("D", "", 9.5)
        s.set_text_color(*SESSIZ)
        s.multi_cell(0, 5.5, b.alt, new_x="LMARGIN", new_y="NEXT", align="L")
    s.ln(3)
    if b.bilgiler:
        with s.table(
            col_widths=(30, 70),
            borders_layout="NONE",
            line_height=6,
            first_row_as_headings=False,
            width=min(s.epw, 150),
            align="L",
            padding=0,
        ) as t:
            for k, v in b.bilgiler:
                r = t.row()
                s.set_font("D", "", 9)
                r.cell(k, style=FontFace(color=SESSIZ))
                r.cell(v, style=FontFace(emphasis="B", color=MUREKKEP))
        s.ln(4)
    for tb in b.tablolar:
        _tablo(s, tb)
    if b.ozet:
        _ozet(s, b.ozet)
    if b.imzalar:
        _imza(s, b.imzalar)
    if b.dipnot:
        s.ln(3)
        s.set_font("D", "", 8)
        s.set_text_color(*SESSIZ)
        s.multi_cell(0, 4.6, b.dipnot, new_x="LMARGIN", new_y="NEXT", align="L")
    return bytes(s.output())


def _tablo(s: _Sayfa, tb: Tablo) -> None:
    if s.will_page_break(24):
        s.add_page()
    s.set_text_color(*MUREKKEP)
    if tb.baslik:
        s.set_font("D", "B", 10.5)
        s.cell(0, 7, tb.baslik, new_x="LMARGIN", new_y="NEXT")
    s.set_font("D", "", 8)
    if not tb.satirlar:
        s.set_text_color(*SESSIZ)
        s.cell(0, 6, "Kayıt yok.", new_x="LMARGIN", new_y="NEXT")
        s.ln(3)
        return
    s.set_draw_color(*CIZGI)
    s.set_line_width(0.2)
    with s.table(
        col_widths=[k[1] for k in tb.kolonlar],
        text_align=["RIGHT" if k[2] else "LEFT" for k in tb.kolonlar],
        borders_layout="HORIZONTAL_LINES",
        line_height=4.4,
        padding=(1.2, 1.9),
        headings_style=FontFace(emphasis="B", color=YESIL, fill_color=ZEMIN),
    ) as t:
        t.row([k[0] for k in tb.kolonlar])
        for x in tb.satirlar:
            t.row(x)
        if tb.toplam:
            t.row(tb.toplam, style=FontFace(emphasis="B", fill_color=ZEMIN))
    s.ln(5)


def _ozet(s: _Sayfa, ozet: list[tuple[str, str]]) -> None:
    yuk = 6.5
    if s.will_page_break(yuk * len(ozet) + 6):
        s.add_page()
    x = s.w - s.r_margin - 95
    for i, (k, v) in enumerate(ozet):
        son = i == len(ozet) - 1
        s.set_font("D", "B" if son else "", 11 if son else 9)
        s.set_text_color(*(YESIL if son else MUREKKEP))
        s.set_x(x)
        if son:
            s.set_fill_color(*ZEMIN)
        s.cell(50, yuk + 2 * son, k, fill=son)
        s.cell(45, yuk + 2 * son, v, align="R", fill=son, new_x="LMARGIN", new_y="NEXT")
    s.ln(3)


def _imza(s: _Sayfa, imzalar: list[str]) -> None:
    if s.will_page_break(30):
        s.add_page()
    s.ln(14)
    s.set_font("D", "", 8.5)
    s.set_text_color(*SESSIZ)
    s.set_draw_color(*SESSIZ)
    en = s.epw / len(imzalar)
    y = s.get_y()
    for i, ad in enumerate(imzalar):
        x = s.l_margin + i * en
        s.line(x + 6, y, x + en - 6, y)
        s.set_xy(x, y + 1.5)
        s.cell(en, 5, ad, align="C")
    s.set_xy(s.l_margin, y + 9)


def _guvenli(v: str, sayi: bool) -> str:
    """Excel, = + - @ ile başlayan metni formül sanıp çalıştırır; ad gibi metin alanlarında başına ' konur."""
    return "'" + v if not sayi and v[:1] in ("=", "+", "-", "@", "\t", "\r") else v


def csv_yaz(b: Belge) -> bytes:
    """Türkçe Excel'in çift tıklayınca doğru açtığı biçim: noktalı virgül, ondalık virgül, UTF-8 BOM."""
    cikti = io.StringIO()
    w = csv.writer(cikti, delimiter=";", lineterminator="\r\n")
    for i, tb in enumerate(b.tablolar):
        if len(b.tablolar) > 1:
            if i:
                w.writerow([])
            w.writerow([tb.baslik])
        w.writerow([k[0] for k in tb.kolonlar])
        for satir in tb.satirlar:
            w.writerow([_guvenli(v.replace(".", "") if k[2] else v, k[2]) for v, k in zip(satir, tb.kolonlar, strict=True)])
    return b"\xef\xbb\xbf" + cikti.getvalue().encode("utf-8")
