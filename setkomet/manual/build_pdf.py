# -*- coding: utf-8 -*-
"""Сборка PDF-руководства «Сеткомёт для FPV-дронов».

Запуск:  python3 setkomet/manual/build_pdf.py
Результат: setkomet/manual/rukovodstvo-setkomet-fpv.pdf
"""
import os
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph,
                               Spacer, Table, TableStyle, Image, KeepTogether,
                               NextPageTemplate, PageBreak, Flowable,
                               CondPageBreak)
from reportlab.graphics.shapes import Drawing, Rect, Circle, Line, String, Polygon
from reportlab.graphics import renderPDF

HERE = os.path.dirname(os.path.abspath(__file__))
import sys
sys.path.insert(0, HERE)
import figures as F2
F = os.path.join(HERE, "fonts")
IMG = os.path.join(HERE, "img")
OUT = os.path.join(HERE, "rukovodstvo-setkomet-fpv.pdf")

# ---------------------------------------------------------------- fonts
pdfmetrics.registerFont(TTFont("MT", os.path.join(F, "Montserrat-400.ttf")))
pdfmetrics.registerFont(TTFont("MT-SB", os.path.join(F, "Montserrat-600.ttf")))
pdfmetrics.registerFont(TTFont("MT-B", os.path.join(F, "Montserrat-700.ttf")))
pdfmetrics.registerFont(TTFont("MT-EB", os.path.join(F, "Montserrat-800.ttf")))
pdfmetrics.registerFont(TTFont("MONO", os.path.join(F, "JetBrainsMono-400.ttf")))
pdfmetrics.registerFont(TTFont("MONO-B", os.path.join(F, "JetBrainsMono-700.ttf")))
registerFontFamily("MT", normal="MT", bold="MT-B", italic="MT", boldItalic="MT-B")
registerFontFamily("MONO", normal="MONO", bold="MONO-B",
                   italic="MONO", boldItalic="MONO-B")

# ---------------------------------------------------------------- palette
INK = colors.HexColor("#16191D")
BODY = colors.HexColor("#25292E")
GRAY = colors.HexColor("#6C7379")
ACC = colors.HexColor("#D4541F")
ACC_L = colors.HexColor("#F6E7DF")
PANEL = colors.HexColor("#F3F4F6")
LINE = colors.HexColor("#D9DCE0")
WHITE = colors.white

PW, PH = A4
ML = MR = 18 * mm
MT_ = 20 * mm
MB = 18 * mm
CW = PW - ML - MR

# ---------------------------------------------------------------- styles
def S(name, **kw):
    base = dict(fontName="MT", fontSize=9.6, leading=14.4, textColor=BODY,
                alignment=TA_LEFT, spaceBefore=0, spaceAfter=0)
    base.update(kw)
    return ParagraphStyle(name, **base)

st_body = S("body", spaceAfter=4.2, alignment=TA_JUSTIFY)
st_lead = S("lead", fontSize=10.6, leading=16, textColor=INK, spaceAfter=6)
st_h1 = S("h1", fontName="MT-EB", fontSize=19, leading=22, textColor=INK)
st_h1num = S("h1num", fontName="MT-EB", fontSize=34, leading=34, textColor=ACC)
st_h2 = S("h2", fontName="MT-B", fontSize=11.2, leading=14, textColor=INK,
          spaceBefore=7, spaceAfter=3)
st_h3 = S("h3", fontName="MT-B", fontSize=9.8, leading=13, textColor=INK,
          spaceBefore=5, spaceAfter=2)
st_small = S("small", fontSize=8.2, leading=11.4, textColor=GRAY)
st_cap = S("cap", fontSize=7.8, leading=10.5, textColor=GRAY)
from reportlab.lib.enums import TA_JUSTIFY as _TJ
st_bullet = S("bullet", fontSize=9.6, leading=13.8, spaceAfter=2.6, alignment=_TJ,
              leftIndent=5 * mm, firstLineIndent=-5 * mm)
st_th = S("th", fontName="MT-B", fontSize=8.2, leading=11, textColor=WHITE)
st_td = S("td", fontSize=8.8, leading=12, textColor=BODY)
st_tdb = S("tdb", fontName="MT-B", fontSize=8.8, leading=12, textColor=INK)
st_code = S("code", fontName="MONO", fontSize=8.6, leading=13, textColor=INK)
st_callout = S("callout", fontSize=9, leading=13.4, textColor=INK, alignment=TA_JUSTIFY)
st_chk = S("chk", fontSize=9.4, leading=13.4, textColor=INK)


def P(t, s=st_body):
    return Paragraph(t, s)


def rule(w=CW, thick=0.7, color=LINE, space=0):
    t = Table([[""]], colWidths=[w], rowHeights=[thick])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), color),
                           ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                           ("TOPPADDING", (0, 0), (-1, -1), 0),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    if space:
        return [Spacer(1, space), t, Spacer(1, space)]
    return t


class SectionHead(Flowable):
    """Крупный номер раздела + название на акцентной плашке."""
    def __init__(self, num, title, sub=""):
        Flowable.__init__(self)
        self.num, self.title, self.sub = num, title, sub
        self.h = 17 * mm if sub else 13 * mm

    def wrap(self, aw, ah):
        self.width = aw
        return aw, self.h

    def draw(self):
        c = self.canv
        c.setFillColor(ACC)
        c.rect(0, self.h - 13 * mm, 13 * mm, 13 * mm, stroke=0, fill=1)
        c.setFillColor(WHITE)
        c.setFont("MT-EB", 17)
        tw = c.stringWidth(self.num, "MT-EB", 17)
        c.drawString((13 * mm - tw) / 2, self.h - 9.2 * mm, self.num)
        c.setFillColor(INK)
        c.setFont("MT-EB", 15)
        c.drawString(16.5 * mm, self.h - 6.4 * mm, self.title)
        c.setFillColor(ACC)
        c.rect(16.5 * mm, self.h - 9.4 * mm, 16 * mm, 0.9 * mm, stroke=0, fill=1)
        if self.sub:
            c.setFillColor(GRAY)
            c.setFont("MT", 8.4)
            c.drawString(16.5 * mm, self.h - 13.2 * mm, self.sub)


class StepBar(Flowable):
    """Заголовок шага: оранжевый квадрат с номером + название."""
    def __init__(self, num, title, height=8.6 * mm):
        Flowable.__init__(self)
        self.num, self.title, self.h = num, title, height

    def wrap(self, aw, ah):
        self.width = aw
        return aw, self.h

    def draw(self):
        c = self.canv
        c.setFillColor(ACC)
        c.rect(0, 0.6 * mm, 7.4 * mm, 7.4 * mm, stroke=0, fill=1)
        c.setFillColor(WHITE)
        c.setFont("MT-B", 9)
        tw = c.stringWidth(self.num, "MT-B", 9)
        c.drawString((7.4 * mm - tw) / 2, 3.1 * mm, self.num)
        c.setFillColor(INK)
        c.setFont("MT-B", 10.6)
        c.drawString(10 * mm, 2.6 * mm, self.title)


def callout(text, kind="note"):
    """Плашка: note | warn | ok | danger. Ярлык — полосой сверху."""
    if kind == "warn":
        band, bg = colors.HexColor("#E8A33D"), colors.HexColor("#FDF6E8")
        label = "ВНИМАНИЕ"
    elif kind == "danger":
        band, bg = colors.HexColor("#C0392B"), colors.HexColor("#FBEDEB")
        label = "БЕЗОПАСНОСТЬ"
    elif kind == "ok":
        band, bg = colors.HexColor("#2E7D4F"), colors.HexColor("#EDF6F0")
        label = "ПРОВЕРКА"
    else:
        band, bg = ACC, ACC_L
        label = "ПРИМЕЧАНИЕ"
    lab = Paragraph('<font name="MT-B" size="7.4" color="#FFFFFF">%s</font>' % label,
                    S("lbl", fontSize=7.4, leading=9, textColor=WHITE))
    body = Paragraph(text, st_callout)
    t = Table([[lab], [body]], colWidths=[CW])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), band),
        ("BACKGROUND", (0, 1), (0, 1), bg),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (0, 0), 3),
        ("BOTTOMPADDING", (0, 0), (0, 0), 3),
        ("TOPPADDING", (0, 1), (0, 1), 6),
        ("BOTTOMPADDING", (0, 1), (0, 1), 7),
    ]))
    return t


def code_block(lines):
    rows, widths = [], [CW]
    if isinstance(lines, str):
        lines = [lines]
    for ln in lines:
        rows.append([Paragraph(ln.replace(" ", "&nbsp;"), st_code)])
    t = Table([[r] for r in rows], colWidths=widths)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F4F5F7")),
        ("LINEBEFORE", (0, 0), (0, -1), 2.2, ACC),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t


def bullets(items, style=st_bullet, indent=5 * mm):
    out = []
    for it in items:
        out.append(Paragraph('<font color="#D4541F"><b>■</b></font>&nbsp;&nbsp;' + it, style))
    return out


def checkbox(size=3.4 * mm):
    d = Drawing(size, size)
    d.add(Rect(0.5, 0.5, size - 1, size - 1, fillColor=WHITE, strokeColor=ACC, strokeWidth=1.1))
    return d


def checklist(items):
    rows = []
    for it in items:
        rows.append([checkbox(), Paragraph(it, st_chk)])
    t = Table(rows, colWidths=[7 * mm, CW - 7 * mm])
    st = [("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
          ("VALIGN", (1, 0), (1, -1), "TOP"),
          ("LEFTPADDING", (0, 0), (0, -1), 0),
          ("LEFTPADDING", (1, 0), (1, -1), 2),
          ("TOPPADDING", (0, 0), (-1, -1), 5),
          ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]
    for i in range(len(rows) - 1):
        st.append(("LINEBELOW", (0, i), (-1, i), 0.4, LINE))
    t.setStyle(TableStyle(st))
    return t


def data_table(header, rows, widths=None, align_center_cols=()):
    data = [[Paragraph(h, st_th) for h in header]]
    for r in rows:
        data.append([Paragraph(c, st_td) if i not in align_center_cols
                     else Paragraph(c, S("c", fontName="MT", fontSize=8.8, leading=12,
                                         textColor=BODY, alignment=TA_CENTER))
                     for i, c in enumerate(r)])
    if widths is None:
        widths = [CW / len(header)] * len(header)
    t = Table(data, colWidths=widths, repeatRows=1)
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), INK),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
        ("LINEBELOW", (0, 1), (-1, -2), 0.5, LINE),
        ("LINEBELOW", (0, -1), (-1, -1), 1.2, ACC),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            style.append(("BACKGROUND", (0, i), (-1, i), PANEL))
    t.setStyle(TableStyle(style))
    return t


# ---------------------------------------------------------------- diagrams
def dgm_wires():
    d = Drawing(CW, 34 * mm)
    d.add(Rect(0, 0, CW, 34 * mm, fillColor=PANEL, strokeColor=LINK if False else None, strokeWidth=0))
    d.add(Rect(0, 0, CW, 34 * mm, fillColor=colors.HexColor("#FAFBFC"), strokeColor=LINE, strokeWidth=0.6))
    # board block
    d.add(Rect(9 * mm, 8 * mm, 26 * mm, 18 * mm, fillColor=INK, strokeColor=None))
    d.add(String(22 * mm, 15.5 * mm, "ПЛАТА", fontName="MT-B", fontSize=6.2,
                 fillColor=WHITE, textAnchor="middle"))
    d.add(String(22 * mm, 11.5 * mm, "ИНИЦИАЦИИ", fontName="MT-B", fontSize=6.2,
                 fillColor=WHITE, textAnchor="middle"))
    wires = [("красный", "+5 В  —  питание", colors.HexColor("#C0392B"), 22),
             ("чёрный", "−  (минус питания, GND)", colors.HexColor("#2B2F33"), 17),
             ("жёлтый", "сигнал с полётного контроллера", colors.HexColor("#D9A406"), 12)]
    # fc block
    d.add(Rect(CW - 42 * mm, 8 * mm, 26 * mm, 18 * mm, fillColor=WHITE, strokeColor=INK, strokeWidth=1))
    d.add(String(CW - 29 * mm, 18 * mm, "ПОЛЁТНЫЙ", fontName="MT-B", fontSize=6.2,
                 fillColor=INK, textAnchor="middle"))
    d.add(String(CW - 29 * mm, 14 * mm, "КОНТРОЛЛЕР", fontName="MT-B", fontSize=6.2,
                 fillColor=INK, textAnchor="middle"))
    for name, note, col, y in wires:
        d.add(Line(35 * mm, y * mm, CW - 42 * mm, y * mm, strokeColor=col, strokeWidth=2.2))
        d.add(String(37 * mm, (y + 1.6) * mm, note, fontName="MT", fontSize=6.4, fillColor=BODY))
    d.add(String(CW - 31 * mm, 30 * mm, "3 провода платы инициации", fontName="MT-B",
                 fontSize=7, fillColor=GRAY, textAnchor="middle"))
    return d


def dgm_chain():
    d = Drawing(CW, 30 * mm)
    d.add(Rect(0, 0, CW, 30 * mm, fillColor=colors.HexColor("#FAFBFC"), strokeColor=LINE, strokeWidth=0.6))
    steps = ["Пульт\nAUX-канал", "Betaflight\nрежим USER1", "Пин FC\nPINIO 1", "Плата\nинициации", "Пиропатрон\n→ выстрел"]
    n = len(steps)
    gap = 5 * mm
    bw = (CW - 12 * mm - gap * (n - 1)) / n
    for i, s in enumerate(steps):
        x = 6 * mm + i * (bw + gap)
        fill = INK if i < 4 else ACC
        d.add(Rect(x, 8.5 * mm, bw, 13 * mm, fillColor=fill, strokeColor=None, rx=1))
        lines = s.split("\n")
        for j, ln in enumerate(lines):
            d.add(String(x + bw / 2, (17 - j * 4.2) * mm, ln, fontName="MT-B", fontSize=6.3,
                         fillColor=WHITE, textAnchor="middle"))
        if i < n - 1:
            ax = x + bw + 0.7 * mm
            d.add(Polygon([ax, 15 * mm, ax + gap - 1.4 * mm, 15 * mm], fillColor=None, strokeColor=None))
            d.add(Line(ax, 15 * mm, ax + gap - 1.6 * mm, 15 * mm, strokeColor=ACC, strokeWidth=1.4))
            d.add(Polygon([ax + gap - 1.6 * mm, 15.9 * mm, ax + gap - 1.6 * mm, 14.1 * mm,
                           ax + gap - 0.2 * mm, 15 * mm], fillColor=ACC, strokeColor=None))
    return d


def dgm_paket():
    d = Drawing(CW, 40 * mm)
    d.add(Rect(0, 0, CW, 40 * mm, fillColor=colors.HexColor("#FAFBFC"), strokeColor=LINE, strokeWidth=0.6))
    # blocks
    blocks = [(6, "ОСНОВА", "пусковое устройство", INK),
              (52, "+ КАРТРИДЖ", "после снятия кольца", INK),
              (98, "= СНАРЯД", "собран", ACC),
              (144, "НА УСТРОЙСТВЕ", "стяжка + проверка LED", INK)]
    bw, bh = 40 * mm, 12 * mm
    for x_mm, name, sub, col in blocks:
        x = x_mm * mm
        d.add(Rect(x, 20 * mm, bw, bh, fillColor=col, strokeColor=None))
        d.add(String(x + bw / 2, 27.6 * mm, name, fontName="MT-B", fontSize=7.2,
                     fillColor=WHITE, textAnchor="middle"))
        d.add(String(x + bw / 2, 23.4 * mm, sub, fontName="MT", fontSize=6.2,
                     fillColor=colors.HexColor("#D8DCE0"), textAnchor="middle"))
    for x_mm in (46, 92, 138):
        x = x_mm * mm
        d.add(Line(x, 26 * mm, x + 5.2 * mm, 26 * mm, strokeColor=ACC, strokeWidth=1.4))
        d.add(Polygon([x + 5.2 * mm, 27 * mm, x + 5.2 * mm, 25 * mm, x + 6.4 * mm, 26 * mm],
                      fillColor=ACC, strokeColor=None))
    d.add(String(6 * mm, 13 * mm, "Без снятого транспортировочного кольца (1) картридж не сработает.",
                 fontName="MT", fontSize=7, fillColor=BODY))
    d.add(String(6 * mm, 8 * mm, "Перед монтажом красный светодиод должен быть погашен.",
                 fontName="MT", fontSize=7, fillColor=BODY))
    return d


def dgm_leds():
    d = Drawing(CW, 42 * mm)
    d.add(Rect(0, 0, CW, 42 * mm, fillColor=colors.HexColor("#FAFBFC"), strokeColor=LINE, strokeWidth=0.6))
    leds = [("ЗЕЛЁНЫЙ", "есть напряжение", colors.HexColor("#2E9E5B"), "#E7F5EC"),
            ("ЖЁЛТЫЙ", "патрон исправен, контакт есть", colors.HexColor("#E0A616"), "#FDF3DC"),
            ("КРАСНЫЙ", "сигнал выстрела", colors.HexColor("#CF3A28"), "#FBE9E6")]
    n = 3
    gap = 4 * mm
    bw = (CW - 12 * mm - gap * (n - 1)) / n
    for i, (name, note, col, bg) in enumerate(leds):
        x = 6 * mm + i * (bw + gap)
        d.add(Rect(x, 6 * mm, bw, 29 * mm, fillColor=colors.white, strokeColor=LINE, strokeWidth=0.5))
        cy = 25 * mm
        d.add(Circle(x + bw / 2, cy, 7.2 * mm, fillColor=bg, strokeColor=None))
        d.add(Circle(x + bw / 2, cy, 5.4 * mm, fillColor=col, strokeColor=None))
        d.add(Circle(x + bw / 2 - 1.9 * mm, cy + 1.9 * mm, 1.7 * mm,
                     fillColor=colors.Color(1, 1, 1, alpha=0.4), strokeColor=None))
        d.add(String(x + bw / 2, 15.6 * mm, name, fontName="MT-B", fontSize=7.4,
                     fillColor=INK, textAnchor="middle"))
        # wrap note on two lines manually if long
        words, line, lines = note.split(" "), "", []
        for w in words:
            if len(line) + len(w) > 24:
                lines.append(line)
                line = w
            else:
                line = (line + " " + w).strip()
        lines.append(line)
        for j, ln in enumerate(lines[:2]):
            d.add(String(x + bw / 2, (12.4 - j * 3.0) * mm, ln, fontName="MT", fontSize=6.4,
                         fillColor=GRAY, textAnchor="middle"))
    return d


# ---------------------------------------------------------------- page furniture
def cover_page(canv, doc):
    canv.saveState()
    img_path = os.path.join(IMG, "cover.jpg")
    iw, ih = 1024, 1536
    scale = max(PW / iw, PH / ih)
    w, h = iw * scale, ih * scale
    canv.drawImage(img_path, (PW - w) / 2, (PH - h) / 2, w, h, mask="auto")
    # dark bottom band
    canv.setFillColor(INK)
    canv.setFillAlpha(0.93)
    canv.rect(0, 0, PW, 118 * mm, stroke=0, fill=1)
    canv.setFillAlpha(1)
    canv.setFillColor(ACC)
    canv.rect(0, 118 * mm, PW, 2.4 * mm, stroke=0, fill=1)

    canv.setFillColor(colors.HexColor("#AEB4BA"))
    canv.setFont("MT-B", 8.2)
    canv.drawString(ML, 103 * mm, "РУКОВОДСТВО  ПО  ЭКСПЛУАТАЦИИ")
    canv.setFillColor(WHITE)
    canv.setFont("MT-EB", 27)
    canv.drawString(ML, 86 * mm, "СЕТКОМЁТ")
    canv.setFont("MT-EB", 27)
    canv.drawString(ML, 74 * mm, "ДЛЯ FPV-ДРОНОВ")
    canv.setFillColor(ACC)
    canv.rect(ML, 68.5 * mm, 22 * mm, 1.2 * mm, stroke=0, fill=1)

    canv.setFillColor(colors.HexColor("#C9CED4"))
    canv.setFont("MT", 9.4)
    canv.drawString(ML, 57 * mm, "Подключение платы инициации · настройка вывода в Betaflight")
    canv.drawString(ML, 51.5 * mm, "проверка · сборка и установка снаряда")

    canv.setFillColor(colors.HexColor("#878E95"))
    canv.setFont("MT", 7.8)
    canv.drawString(ML, 26 * mm, "Рабочая дистанция 4–6 м   ·   питание +5 В   ·   площадь сетки 5,7 м²")
    canv.setStrokeColor(colors.HexColor("#3A4046"))
    canv.setLineWidth(0.6)
    canv.line(ML, 21 * mm, PW - MR, 21 * mm)
    canv.setFont("MT", 7.6)
    canv.drawString(ML, 14 * mm, "Версия 1.0")
    canv.drawRightString(PW - MR, 14 * mm, "по материалам npo-polet.ru")
    canv.restoreState()


def body_page(canv, doc):
    canv.saveState()
    if doc.page > 2:
        canv.setFillColor(GRAY)
        canv.setFont("MT-B", 6.8)
        canv.drawString(ML, PH - 12 * mm, "СЕТКОМЁТ ДЛЯ FPV-ДРОНОВ")
        canv.drawRightString(PW - MR, PH - 12 * mm, "РУКОВОДСТВО ПО ЭКСПЛУАТАЦИИ")
        canv.setStrokeColor(LINE)
        canv.setLineWidth(0.6)
        canv.line(ML, PH - 14.5 * mm, PW - MR, PH - 14.5 * mm)
    # footer
    canv.setFillColor(ACC)
    canv.rect(ML, 11 * mm, 6 * mm, 1.2 * mm, stroke=0, fill=1)
    canv.setFillColor(GRAY)
    canv.setFont("MT", 7.4)
    canv.drawString(ML + 8 * mm, 10.4 * mm, "Сеткомёт для FPV-дронов · руководство по эксплуатации")
    canv.setFont("MT-B", 9)
    canv.setFillColor(INK)
    canv.drawRightString(PW - MR, 10 * mm, str(doc.page - 1))
    canv.restoreState()


class Doc(BaseDocTemplate):
    def __init__(self, fn, **kw):
        BaseDocTemplate.__init__(self, fn, pagesize=A4,
                                 leftMargin=ML, rightMargin=MR,
                                 topMargin=MT_, bottomMargin=MB,
                                 title="Руководство по эксплуатации: сеткомёт для FPV-дронов",
                                 author="НПО «Полёт»", subject="Сеткомёт для FPV-дронов",
                                 creator="В ОКОПЕ")
        cover_frame = Frame(0, 0, PW, PH, id="cover",
                            leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        body_frame = Frame(ML, MB, CW, PH - MT_ - MB, id="body",
                           leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([
            PageTemplate(id="Cover", frames=[cover_frame], onPage=cover_page),
            PageTemplate(id="Body", frames=[body_frame], onPage=body_page),
        ])


# ---------------------------------------------------------------- content
def figbox(drawing, num, caption):
    """Рисунок со сквозной нумерацией и подписью."""
    return [Spacer(1, 4), drawing, Spacer(1, 1.6 * mm),
            P('<font name="MT-B" color="#D4541F">Рис. %s.</font>&nbsp;&nbsp;%s' % (num, caption),
              st_cap)]


def photo(path, width_mm, num, caption, align="CENTER"):
    """Фотография по центру с подписью «Рис. N»."""
    from PIL import Image as PILImage
    iw, ih = PILImage.open(path).size
    w = width_mm * mm
    img = Image(path, width=w, height=w * ih / iw)
    t = Table([[img]], colWidths=[CW])
    t.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), align),
                           ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                           ("TOPPADDING", (0, 0), (-1, -1), 0),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    return [Spacer(1, 5), t, Spacer(1, 1.8 * mm),
            P('<font name="MT-B" color="#D4541F">Рис. %s.</font>&nbsp;&nbsp;%s' % (num, caption),
              st_cap)]


def photo_pair(items, width_mm, num, caption, gap=6):
    """Две фотографии рядом по центру одной подписью."""
    from PIL import Image as PILImage
    cells, widths = [], []
    for path, wmm in items:
        iw, ih = PILImage.open(path).size
        w = wmm * mm
        cells.append(Image(path, width=w, height=w * ih / iw))
        widths.append(wmm * mm)
    n = len(items)
    total = sum(widths) + gap * mm * (n - 1)
    lead = (CW - total) / 2.0
    row, cols = [], [lead]
    for i, c in enumerate(cells):
        row.append(c)
        if i > 0:
            cols[-1] += 0
        cols.append(widths[i])
        if i < n - 1:
            row.append("")
            cols.append(gap * mm)
    t = Table([row], colWidths=cols)
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                           ("TOPPADDING", (0, 0), (-1, -1), 0),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    return [Spacer(1, 5), t, Spacer(1, 1.8 * mm),
            P('<font name="MT-B" color="#D4541F">Рис. %s.</font>&nbsp;&nbsp;%s' % (num, caption),
              st_cap)]


def figure(path, caption, width_mm=170, ratio=None):
    from PIL import Image as PILImage
    iw, ih = PILImage.open(path).size
    w = width_mm * mm
    h = w * ih / iw
    img = Image(path, width=w, height=h)
    return [Spacer(1, 3), img, Spacer(1, 3), P(caption, st_cap)]


def build():
    IMG = os.path.join(HERE, "img")
    story = []
    story.append(NextPageTemplate("Body"))
    story.append(PageBreak())

    # ---------------- page 2: contents + key facts
    story.append(Spacer(1, 2 * mm))
    story.append(P('<font name="MT-EB" size="20" color="#16191D">Содержание</font>', st_body))
    story.append(Spacer(1, 3 * mm))
    toc = [
        ("0", "Перед началом: комплект и безопасность", "2"),
        ("1", "Подключение платы инициации", "3"),
        ("2", "Настройка вывода в Betaflight", "4"),
        ("3", "Проверка настройки и подключения", "7"),
        ("4", "Индикация и порядок установки патрона", "8"),
        ("5", "Сборка и установка снаряда", "9"),
        ("6", "Характеристики, комплект поставки, особенности", "11"),
        ("7", "Памятка перед вылетом и контакты", "12"),
    ]
    rows = []
    for num, title, page in toc:
        rows.append([P('<font name="MT-EB" size="11" color="#D4541F">%s</font>' % num, st_td),
                     P('<font name="MT-SB" size="9.6" color="#16191D">%s</font>' % title, st_td),
                     P('<font name="MT" size="9" color="#6C7379">%s</font>' % page,
                       S("pg", alignment=TA_CENTER, fontSize=9, leading=12))])
    t = Table(rows, colWidths=[10 * mm, CW - 22 * mm, 12 * mm])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LINEBELOW", (0, 0), (-1, -2), 0.5, LINE),
    ]))
    story.append(t)

    story.append(Spacer(1, 8 * mm))
    story.append(P('<font name="MT-EB" size="12" color="#16191D">Коротко об устройстве</font>', st_h2))
    story.append(Spacer(1, 1 * mm))
    story.append(P("Сеткомёт для FPV-дронов — пусковое устройство с электронным механизмом "
                   "спуска, которое запускает сеть с полётного контроллера. Выстрел инициируется "
                   "управляющим сигналом с полётного контроллера: команда с пульта переводит "
                   "выбранный пин в высокий уровень, плата инициации подаёт ток на пиропатрон, "
                   "и снаряд с сетью вылетает.", st_lead))
    story.append(P("Эффективная дистанция применения — <b>от 4 до 6 метров</b>. Устройство "
                   "рассчитано на работу с платой инициации, которая подключается к питанию дрона "
                   "и к свободному выводу полётного контроллера.", st_body))

    story.append(Spacer(1, 4 * mm))
    facts = [["Напряжение питания", "+5 В"],
             ["Рабочий ток", "0,7 А"],
             ["Логический сигнал", "от +3 до +5 В"],
             ["Площадь сетки", "5,7 м²"],
             ["Рабочая дистанция", "4–6 м"]]
    rows = [[P('<font name="MT" size="8.6" color="#6C7379">%s</font>' % k, st_td),
             P('<font name="MT-B" size="8.6" color="#16191D">%s</font>' % v, st_td)] for k, v in facts]
    t2 = Table(rows, colWidths=[CW / 2, CW / 2])
    t2.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PANEL),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LINEBELOW", (0, 0), (-1, -2), 0.5, colors.white),
    ]))
    story.append(t2)

    story.append(Spacer(1, 8 * mm))
    story.append(callout("<b>Пиропатрон — это пиротехническое изделие.</b> Все работы по монтажу, "
                         "настройке и проверке выполняйте <b>без заряда</b> и без установленного "
                         "патрона. Снаряд устанавливается на пусковое устройство последним — "
                         "после того, как электроника проверена. Не направляйте пусковое устройство "
                         "на людей и на себя.", "danger"))
    story.append(Spacer(1, 11 * mm))

    # ---------------- Перед началом
    story.append(CondPageBreak(78 * mm))
    story.append(SectionHead("0", "Перед началом", "Комплект, инструменты, правила безопасности"))
    story.append(Spacer(1, 3 * mm))
    story.append(P("Проверьте комплект поставки и подготовьте рабочие места. Для монтажа "
                   "понадобятся паяльник, припой и флюс, для крепления снаряда — стяжка из "
                   "комплекта, для настройки — компьютер с Betaflight Configurator и USB-кабель.", st_body))
    story.append(Spacer(1, 2 * mm))
    story.append(data_table(
        ["Позиция", "Кол-во"],
        [["Пусковая установка", "1 шт."],
         ["Картридж", "3 шт."],
         ["Снаряд", "1 шт."],
         ["Газогенератор для смены картриджа", "3 шт."],
         ["Стяжка для крепления картриджа", "3 шт."],
         ["Плата инициации с проводами", "1 шт."]],
        widths=[CW - 28 * mm, 28 * mm], align_center_cols=(1,)))

    story.append(Spacer(1, 7 * mm))
    story.append(P("Правила безопасности", st_h2))
    story.append(Spacer(1, 1 * mm))
    for b in bullets([
        "Проверка и настройка — только без заряда и без патрона. Питание для проверки "
        "подаётся от штатного аккумулятора, но патрон в патронник не вставляется.",
        "Перед установкой снаряда убедитесь, что <b>красный светодиод не горит</b>: это значит, "
        "что сигнала выстрела нет.",
        "Пайку выполняйте с отключённым питанием. Не оставляйте оголённых проводов на раме.",
        "Не допускайте короткого замыкания выходов платы инициации: ток через плату рассчитан "
        "на патрон сопротивлением 7–9 Ом.",
        "Всегда соблюдайте местные требования к обращению с пиротехническими изделиями и "
        "дронами.",
    ]):
        story.append(b)
    story.append(Spacer(1, 11 * mm))

    # ---------------- 1
    story.append(CondPageBreak(78 * mm))
    story.append(SectionHead("1", "Подключение платы инициации",
                             "Три провода: питание, минус, управляющий сигнал"))
    story.append(Spacer(1, 3 * mm))
    story.append(P("Плата инициации подключается к питанию дрона и к свободному выводу "
                   "полётного контроллера. Распиновка указана на самой плате и продублирована "
                   "в таблице ниже.", st_body))
    story.append(Spacer(1, 3 * mm))
    story.append(data_table(
        ["Провод", "Назначение", "Куда подключать"],
        [["<b>Красный</b>", "+5 В — питание платы", "Стабильные +5 В борта (BEC 5 В)"],
         ["<b>Чёрный</b>", "− (минус) питания", "GND, общий с полётным контроллером"],
         ["<b>Жёлтый</b>", "управляющий сигнал", "Свободный пин полётного контроллера"]],
        widths=[26 * mm, CW - 26 * mm - 62 * mm, 62 * mm]))

    story.append(Spacer(1, 6 * mm))
    story += photo(os.path.join(IMG, "board.jpg"), 52, 1,
                   "Плата инициации: сверху — красный (+5 В), чёрный (−) и жёлтый (сигнал) провода, "
                   "снизу — выводы на пиропатрон. Зелёный светодиод горит при поданном питании")

    story.append(Spacer(1, 5 * mm))
    story.append(Spacer(1, 5 * mm))
    story.append(callout("Питание подавайте от того же источника, от которого питается полётный "
                         "контроллер, — так минус и «земля» сигнала будут общими. Если питание "
                         "берёте с отдельного BEC, соедините его минус с GND полётного контроллера.", "note"))
    story.append(Spacer(1, 4 * mm))
    story.append(P("Путь сигнала", st_h2))
    story.append(Spacer(1, 1.5 * mm))
    story += figbox(F2.fig_signal_path(CW), 2,
                    "Путь сигнала: от тумблера на пульте до срабатывания пиропатрона")
    story.append(Spacer(1, 11 * mm))

    # ---------------- 2
    story.append(CondPageBreak(78 * mm))
    story.append(SectionHead("2", "Настройка вывода в Betaflight",
                             "Пример для полётного контроллера GEPRC F405-HD V2 HD"))
    story.append(Spacer(1, 3 * mm))
    story.append(P("Выбранный вывод (пин) полётного контроллера должен выдавать логическую "
                   "1 или 0 по команде с пульта. Дальше — пошаговая настройка на примере "
                   "GEPRC F405-HD V2 HD; на других платах названия портов и пинов отличаются, "
                   "принцип тот же.", st_body))
    story.append(Spacer(1, 3 * mm))

    story.append(StepBar("2.1", "Выберите свободный пин"))
    story.append(Spacer(1, 1 * mm))
    story.append(P("Найдите на полётном контроллере свободный порт UART — пин, поддерживающий "
                   "функцию <b>USER</b> в Betaflight. У GEPRC F405-HD V2 HD это порт <b>T5</b> "
                   "или <b>TX5</b> (UART 5): обозначение зависит от производителя. Проверьте "
                   "распиновку своей платы — нужен именно вывод передатчика свободного UART.", st_body))
    story.append(Spacer(1, 3 * mm))

    story.append(StepBar("2.2", "Припаяйте сигнальный провод"))
    story.append(Spacer(1, 1 * mm))
    story.append(P("Припаяйте жёлтый (сигнальный) провод от платы инициации к найденному "
                   "свободному порту — в примере это <b>TX5</b> (UART 5). Пайку выполняйте "
                   "коротким жалом, не перегревая площадку; после пайки проверьте, что провод "
                   "не задевает винты и пропеллеры.", st_body))
    story.append(Spacer(1, 3 * mm))

    story += photo(os.path.join(IMG, "fc-tx5.jpg"), 92, 3,
                   "Свободный вывод TX5 на полётном контроллере GEPRC F405-HD V2 HD — "
                   "к нему припаивается жёлтый (сигнальный) провод")
    story += photo(os.path.join(IMG, "wiring.jpg"), 92, 4,
                   "Плата инициации, подключённая к полётному контроллеру: сигнальный провод "
                   "заведён на TX5, питание — от +5 В и GND борта")
    story.append(Spacer(1, 4 * mm))
    story.append(StepBar("2.3", "Подключитесь к Betaflight"))
    story.append(Spacer(1, 1 * mm))
    story.append(P("Подключите полётный контроллер к Betaflight Configurator. Откройте вкладку "
                   "<b>Ports</b> и убедитесь, что выбранный UART не используется: напротив него "
                   "не должно быть включённых переключателей (Configuration / MSP / Serial RX "
                   "и т. п.).", st_body))
    story.append(Spacer(1, 3 * mm))

    story.append(StepBar("2.4", "Освободите вывод"))
    story.append(Spacer(1, 1 * mm))
    story.append(P("Откройте <b>CLI</b>. Если вывод занят (например, на нём висит UART), "
                   "освободите его командой <font name='MONO'>resource</font>. Пример для TX5:", st_body))
    story.append(Spacer(1, 1.5 * mm))
    story.append(code_block(["resource SERIAL_TX5 NONE", "save"]))
    story.append(Spacer(1, 3 * mm))

    story.append(StepBar("2.5", "Назначьте вывод"))
    story.append(Spacer(1, 1 * mm))
    story.append(P("Введите команду, указав свой пин. В примере это <b>C12</b> — пин, "
                   "соответствующий UART5_TX на STM32F405. Команда назначает его как выход "
                   "PINIO 1:", st_body))
    story.append(Spacer(1, 1.5 * mm))
    story.append(code_block(["resource PINIO 1 C12", "save"]))
    story.append(Spacer(1, 1.5 * mm))
    story += photo(os.path.join(IMG, "pin-c12.jpg"), 66, 5,
                   "Пин C12 в распиновке STM32F405 — это UART5_TX; в CLI он назначается "
                   "как выход PINIO 1")
    story.append(P("Номер пина для вашей платы ищите в документации на полётный контроллер "
                   "(раздел «resource mapping») или командой <font name='MONO'>resource</font> "
                   "в CLI: она показывает текущее соответствие выводов и ресурсов.", st_small))
    story.append(Spacer(1, 11 * mm))

    # 2.6 page
    story.append(Spacer(1, 2 * mm))
    story.append(StepBar("2.6", "Настройте режим (Mode)"))
    story.append(Spacer(1, 1 * mm))
    story.append(P("Чтобы выводить на пин высокий уровень (логическую единицу) по команде "
                   "с пульта, введите в CLI две команды и сохраните настройки:", st_body))
    story.append(Spacer(1, 1.5 * mm))
    story.append(code_block(["set pinio_config = 1,1,1,1",
                             "set pinio_box = 40,0,0,0",
                             "save"]))
    story.append(Spacer(1, 3 * mm))
    story.append(P("Что означают параметры:", st_h3))
    story.append(Spacer(1, 1 * mm))
    for b in bullets([
        "<font name='MONO'>pinio_config = 1,1,1,1</font> — режим работы выходов PINIO: "
        "1 означает «прямое управление» (выход повторяет состояние режима).",
        "<font name='MONO'>pinio_box = 40,0,0,0</font> — привязка PINIO 1 к боксу USER1 "
        "(код 40). Остальные три выхода не используются (0).",
    ], style=st_bullet):
        story.append(b)
    story.append(Spacer(1, 3 * mm))
    story.append(P("Во вкладке <b>«Режимы»</b> (Modes) появится <b>USER1</b> — назначьте на него "
                   "любой свободный AUX-канал пульта и задайте диапазон, в котором должен "
                   "срабатывать выстрел.", st_body))
    story.append(Spacer(1, 3 * mm))

    story += photo(os.path.join(IMG, "bf-modes.jpg"), 132, 6,
                   "Вкладка «Режимы»: USER1 привязан к AUX 2, диапазон 1800–2100 — "
                   "это и есть канал выстрела")
    story.append(Spacer(1, 5 * mm))
    story.append(callout("Проверьте логику до подключения патрона: при включении USER1 "
                         "на плате инициации должен загораться <b>красный</b> светодиод, "
                         "при выключении — гаснуть. Если индикация работает наоборот, "
                         "проверьте, что <font name='MONO'>pinio_config</font> начинается с 1, "
                         "а <font name='MONO'>pinio_box</font> — с 40.", "note"))
    story.append(Spacer(1, 6 * mm))
    story.append(P("Шпаргалка: все команды CLI по порядку", st_h2))
    story.append(Spacer(1, 1.5 * mm))
    story.append(code_block(["# 2.4  освободить вывод (пример: TX5 / UART 5)",
                             "resource SERIAL_TX5 NONE",
                             "save",
                             "",
                             "# 2.5  назначить вывод как PINIO 1 (пример: пин C12)",
                             "resource PINIO 1 C12",
                             "save",
                             "",
                             "# 2.6  логическая 1 по команде с пульта + режим USER1",
                             "set pinio_config = 1,1,1,1",
                             "set pinio_box = 40,0,0,0",
                             "save"]))
    story.append(Spacer(1, 2 * mm))
    story.append(P("Строки, начинающиеся с <font name='MONO'>#</font>, — комментарии для себя: "
                   "в CLI их вводить не нужно. После каждой группы команд выполняется "
                   "<font name='MONO'>save</font>, иначе настройки пропадут при отключении питания.", st_small))
    story.append(Spacer(1, 11 * mm))

    # ---------------- 3
    story.append(CondPageBreak(78 * mm))
    story.append(SectionHead("3", "Проверка настройки и подключения",
                             "Выполняется без заряда и без патрона"))
    story.append(Spacer(1, 3 * mm))
    story.append(callout("Проверка выполняется <b>без заряда</b>. Патрон в патронник не вставляйте, "
                         "снаряд не устанавливайте.", "warn"))
    story.append(Spacer(1, 5 * mm))

    story += photo(os.path.join(IMG, "check-red.jpg"), 52, 7,
                   "Проверка без заряда: при нажатии кнопки выстрела загорается красный "
                   "светодиод — плата получила сигнал (патрон при этом не установлен)")
    story.append(Spacer(1, 4 * mm))
    story.append(StepBar("3.1", "Подключите питание"))
    story.append(Spacer(1, 1 * mm))
    story.append(P("Подайте питание на дрон. На плате инициации должен загореться <b>зелёный</b> "
                   "светодиод. Если он не горит — проверьте полярность и наличие +5 В на красном "
                   "и чёрном проводах.", st_body))
    story.append(Spacer(1, 4 * mm))
    story.append(StepBar("3.2", "Нажмите кнопку выстрела на аппаратуре"))
    story.append(Spacer(1, 1 * mm))
    story.append(P("Не подключая заряд, нажмите кнопку выстрела (переведите AUX-канал, "
                   "назначенный на USER1). На плате инициации должен загореться <b>красный</b> "
                   "светодиод. Если он не загорелся — проверьте правильность подключения "
                   "и настройку вывода в Betaflight (см. раздел 2).", st_body))
    story.append(Spacer(1, 4 * mm))

    story.append(P("Проверьте себя по списку:", st_h3))
    story.append(Spacer(1, 1.5 * mm))
    story.append(checklist([
        "Зелёный светодиод горит при поданном питании.",
        "Красный светодиод загорается при нажатии кнопки выстрела и гаснет при отпускании.",
        "Красный не горит, когда USER1 выключен.",
        "Провод не задевает пропеллеры, винты и раму.",
        "Питание платы — стабильные +5 В, минус общий с полётным контроллером.",
    ]))
    story.append(Spacer(1, 7 * mm))
    story.append(P("Что должно происходить по шагам", st_h2))
    story.append(Spacer(1, 1.5 * mm))
    story.append(data_table(
        ["Шаг проверки", "Ожидаемая реакция", "Если реакции нет"],
        [["Подано питание", "Зелёный светодиод горит", "Проверить +5 В, минус и пайку"],
         ["Кнопка выстрела нажата", "Зелёный + красный горят", "Вернуться к разделу 2"],
         ["Кнопка отпущена", "Красный погас", "Проверить диапазон AUX и режим USER1"],
         ["Питание снято", "Все светодиоды погасли", "Проверить, нет ли питания от USB"]],
        widths=[CW * 0.30, CW * 0.34, CW * 0.36]))
    story.append(Spacer(1, 6 * mm))
    story.append(callout("После успешной проверки питание снимается. Патрон вставляется "
                         "только при установленном снаряде — перед применением, а не на столе.", "ok"))
    story.append(Spacer(1, 11 * mm))

    # ---------------- 4
    story.append(CondPageBreak(78 * mm))
    story.append(SectionHead("4", "Индикация и порядок установки патрона",
                             "Что означают светодиоды платы инициации"))
    story.append(Spacer(1, 3 * mm))
    story.append(P("Светодиоды платы инициации показывают, что происходит на каждом шаге: "
                   "есть ли напряжение, исправен ли патрон, пришёл ли сигнал выстрела.", st_body))
    story.append(Spacer(1, 5 * mm))
    story += photo(os.path.join(IMG, "leds.jpg"), 152, 8,
                   "Индикация платы инициации: зелёный — подано напряжение, жёлтый — патрон "
                   "исправен, красный — пришёл сигнал выстрела")
    story.append(Spacer(1, 4 * mm))
    story.append(data_table(
        ["Цвет", "Что означает", "Что делать"],
        [["<b>Зелёный</b>", "Есть напряжение — на плату приходит питание",
          "Подайте питание, если он не горит. Проверьте +5 В и минус."],
         ["<b>Жёлтый</b>", "Патрон исправен, контакт есть",
          "Вставьте патрон в патронник, затем установите снаряд с сетью (раздел 5)."],
         ["<b>Красный</b>", "Сигнал выстрела",
          "Загорается при управляющем сигнале. При установленном пиропатроне в этот момент "
          "он срабатывает."]],
        widths=[24 * mm, CW - 24 * mm - 62 * mm, 62 * mm]))
    story.append(Spacer(1, 6 * mm))
    story.append(P("Порядок действий с патроном", st_h2))
    story.append(Spacer(1, 1.5 * mm))
    order = [
        ("01", "Убедитесь, что красный светодиод не горит", "Сигнала выстрела нет — можно работать."),
        ("02", "Вставьте патрон в патронник", "До упора. Плата должна показать жёлтый светодиод: "
                                            "патрон исправен, контакт есть."),
        ("03", "Соберите снаряд и установите его на пусковое устройство", "Основа + картридж, "
                                                                       "затем накрутите на устройство и закрепите стяжкой (раздел 5)."),
        ("04", "Сверьте индикацию и только потом взлетайте", "См. таблицу выше и памятку в разделе 7."),
    ]
    rows = [[P('<font name="MT-EB" size="14" color="#D4541F">%s</font>' % n, st_td),
             P('<font name="MT-B" size="9.2" color="#16191D">%s</font>' % t, st_td),
             P('<font name="MT" size="8.8" color="#4A5157">%s</font>', st_td)] for n, t, d_ in order]
    rows = [[r[0], r[1], P(d_, st_td)] for r, (n, t, d_) in zip(rows, order)]
    rows = [[P('<font name="MT-EB" size="14" color="#D4541F">%s</font>' % n, st_td),
             P('<font name="MT-B" size="9.2" color="#16191D">%s</font>' % t, st_td),
             P(d_, S("d2", fontName="MT", fontSize=8.8, leading=12, textColor=colors.HexColor("#4A5157")))]
            for n, t, d_ in order]
    t = Table(rows, colWidths=[13 * mm, 74 * mm, CW - 87 * mm])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LINEBELOW", (0, 0), (-1, -2), 0.5, LINE),
    ]))
    story.append(t)
    story.append(Spacer(1, 11 * mm))

    # ---------------- 5
    story.append(CondPageBreak(78 * mm))
    story.append(SectionHead("5", "Сборка и установка снаряда",
                             "Основа + сменный картридж, затем монтаж на пусковое устройство"))
    story.append(Spacer(1, 3 * mm))
    story.append(P("Снаряд собирается из основы и сменного картриджа, затем устанавливается "
                   "на пусковое устройство. Все действия выполняйте, когда красный светодиод "
                   "не горит.", st_body))
    story.append(Spacer(1, 4 * mm))
    steps5 = [
        ("5.1", "Снимите транспортировочное кольцо",
         "Удалите транспортировочное кольцо <b>(1)</b> с нового картриджа. Без этого картридж "
         "не сработает."),
        ("5.2", "Соберите снаряд",
         "Соедините основу и сменный картридж до характерного упора. Сетка должна быть "
         "уложена внутри снаряда без перехлёстов."),
        ("5.3", "Установите снаряд на пусковое устройство",
         "Убедитесь, что <b>красный светодиод не горит</b>. Накрутите снаряд на пусковое "
         "устройство и закрепите его стяжкой из комплекта."),
        ("5.4", "Проверьте индикацию",
         "Сверьте светодиоды с разделом 4: зелёный — питание есть, жёлтый — патрон исправен, "
         "красный — сигнала выстрела нет."),
    ]
    for num, title, text in steps5:
        story.append(StepBar(num, title))
        story.append(Spacer(1, 1 * mm))
        story.append(P(text, st_body))
        story.append(Spacer(1, 3.5 * mm))
    story += photo_pair([(os.path.join(IMG, "cartridge-ring.jpg"), 52),
                         (os.path.join(IMG, "patron.jpg"), 52)], 52, 9,
                        "Слева — транспортировочное кольцо (1) на картридже, его снимают перед "
                        "установкой; справа — снаряд с газогенератором")
    story.append(Spacer(1, 11 * mm))
    story.append(callout("Стяжка крепит снаряд на пусковом устройстве и одновременно "
                         "страхует картридж. Не используйте вместо неё изоленту или резинки: "
                         "при выстреле снаряд должен уходить свободно, а картридж — оставаться "
                         "на месте.", "note"))
    story.append(Spacer(1, 7 * mm))
    story.append(P("Замена картриджа после выстрела", st_h2))
    story.append(Spacer(1, 1.5 * mm))
    story.append(P("В комплекте три картриджа, три газогенератора и три стяжки — этого хватает "
                   "на три снаряжения. Порядок замены тот же, что и при первой установке:", st_body))
    story.append(Spacer(1, 2 * mm))
    for b in bullets([
        "Снимите стяжку и удалите отработанный картридж с пускового устройства.",
        "Установите новый газогенератор и новый картридж, предварительно сняв с него "
        "транспортировочное кольцо (1).",
        "Соберите снаряд, накрутите его на пусковое устройство и закрепите новой стяжкой.",
        "Проверьте индикацию (раздел 4): жёлтый — патрон исправен, красный — сигнала выстрела нет.",
    ]):
        story.append(b)

    story.append(Spacer(1, 7 * mm))
    story.append(P("Крепление на раму", st_h2))
    story.append(Spacer(1, 1.5 * mm))
    story.append(P("Пусковое устройство ставится на верхнюю плату рамы винтовым соединением "
                   "<b>M3×16</b>. Крепление из стартового комплекта совместимо с 7-дюймовой "
                   "FPV-рамой <b>Mark 4</b>; для других рам может потребоваться дополнительное "
                   "сверление отверстий. После монтажа проверьте, что провода платы инициации "
                   "не попадают под винты и не задевают пропеллеры.", st_body))
    story.append(Spacer(1, 5 * mm))
    story += photo(os.path.join(IMG, "device-mount.jpg"), 140, 10,
                   "Пусковое устройство с кабелем и разъёмом платы инициации — так оно "
                   "ставится на раму дрона")
    story.append(Spacer(1, 5 * mm))
    story.append(P("Частые ошибки при сборке", st_h2))
    story.append(Spacer(1, 1.5 * mm))
    story.append(data_table(
        ["Ошибка", "К чему приводит", "Как правильно"],
        [["Забыли снять транспортировочное кольцо (1)", "Картридж не срабатывает",
          "Снимать кольцо сразу при распаковке картриджа"],
         ["Картридж без газогенератора", "Нет импульса на выброс сети",
          "Ставить газогенератор из комплекта до монтажа картриджа"],
         ["Снаряд не закреплён стяжкой", "Снаряд уходит вместе с устройством или теряется",
          "Стяжка из комплекта, затянута до упора"],
         ["Сетка уложена с перехлёстами", "Сеть не раскрывается в полёте",
          "Укладывать сетку ровно, без узлов и перекрутов"]],
        widths=[CW * 0.34, CW * 0.32, CW * 0.34]))
    story.append(Spacer(1, 11 * mm))

    # ---------------- 6
    story.append(CondPageBreak(78 * mm))
    story.append(SectionHead("6", "Характеристики и особенности",
                             "Технические параметры и комплект поставки"))
    story.append(Spacer(1, 3 * mm))
    story.append(data_table(
        ["Параметр", "Значение"],
        [["Модификация", "сеткомёт для FPV-дронов"],
         ["Напряжение питания", "+5 В"],
         ["Уровень логического сигнала", "от +3 до +5 В"],
         ["Рабочий ток", "0,7 А"],
         ["Сопротивление патрона", "от 7 до 9 Ом"],
         ["Допустимый ток через плату", "7 А"],
         ["Площадь сетки", "5,7 м²"],
         ["Рабочая дистанция", "от 4 до 6 м"],
         ["Способ инициации", "логическая 1 / 0"],
         ["Требования к установке", "винтовое соединение M3×16"]],
        widths=[CW * 0.42, CW * 0.58]))
    story.append(Spacer(1, 7 * mm))
    story.append(P("Комплект поставки", st_h2))
    story.append(Spacer(1, 1.5 * mm))
    story.append(data_table(
        ["Позиция", "Количество"],
        [["Пусковая установка", "1 шт."],
         ["Картридж", "3 шт."],
         ["Снаряд", "1 шт."],
         ["Газогенератор для смены картриджа", "3 шт."],
         ["Стяжка для крепления картриджа", "3 шт."]],
        widths=[CW - 30 * mm, 30 * mm], align_center_cols=(1,)))
    story.append(Spacer(1, 11 * mm))
    story.append(P("Особенности устройства", st_h2))
    story.append(Spacer(1, 1.5 * mm))
    feats = [
        ("Электронный механизм спуска",
         "Значительно увеличивает вероятность срабатывания патрона по сравнению с механическими "
         "аналогами и уменьшает размер устройства — поэтому сеткомёт можно ставить на любые "
         "FPV-дроны."),
        ("Компактность и универсальность",
         "Крепление из стартового комплекта совместимо с 7-дюймовой FPV-рамой Mark 4. Для других "
         "рам может потребоваться дополнительное сверление отверстий."),
        ("Плата инициации с индикацией",
         "Индикация позволяет убедиться в правильности установки патрона. Плата совместима "
         "со всеми полётными контроллерами."),
    ]
    for name, text in feats:
        story.append(P('<font color="#D4541F">■</font>&nbsp;&nbsp;<b>' + name + '.</b> ' + text,
                       st_bullet))
        story.append(Spacer(1, 1.5 * mm))

    story.append(Spacer(1, 7 * mm))
    compat_head = [P("Совместимость и ограничения", st_h2)]
    compat_tbl = data_table(
        ["Что", "Как обстоит дело"],
        [["Полётные контроллеры", "Плата инициации совместима со всеми полётными контроллерами, "
                                  "у которых есть свободный пин под PINIO"],
         ["Рамы", "Стартовое крепление — под 7-дюймовую раму Mark 4; для других рам нужно "
                  "сверление отверстий"],
         ["Дистанция", "Эффективная работа — 4–6 м. Ближе сеть не успевает раскрыться, "
                       "дальше — падает энергия"],
         ["Питание", "Только +5 В. Питание выше нормы выведет плату из строя"],
        ["Патрон", "Сопротивление 7–9 Ом; допустимый ток через плату — до 7 А"]],
        widths=[CW * 0.30, CW * 0.70])
    story.append(KeepTogether(compat_head + [Spacer(1, 1.5 * mm), compat_tbl]))
    story.append(Spacer(1, 8 * mm))
    story.append(P("Частые вопросы", st_h2))
    story.append(Spacer(1, 2 * mm))
    for q, a in [
        ("Нужен ли отдельный BEC для платы инициации?",
         "Не обязательно: подойдут стабильные +5 В борта, от которых питается полётный "
         "контроллер. Главное — общий минус с контроллером."),
        ("Можно ли поставить сеткомёт на 5-дюймовую раму?",
         "Да. Стартовое крепление рассчитано на 7-дюймовую раму Mark 4, для других рам "
         "может потребоваться сверление отверстий под M3×16."),
        ("Что будет, если случайно включить USER1 в полёте?",
         "Если патрон установлен — произойдёт выстрел. Назначайте USER1 на отдельный AUX, "
         "не связанный с ARM, и не устанавливайте снаряд до момента применения."),
        ("Почему не загорается жёлтый светодиод?",
         "Нет надёжного контакта патрона. Переустановите патрон до упора и проверьте "
         "контактные площадки."),
        ("Как убедиться, что выбран правильный пин?",
         "После настройки красный светодиод должен загораться по кнопке и гаснуть при её "
         "отпускании (раздел 3). Если реакции нет — проверьте номер пина по документации "
         "полётного контроллера."),
    ]:
        story.append(P('<font name="MT-B" size="9.4" color="#16191D">' + q + '</font>',
                       S("q", fontName="MT-B", fontSize=9.4, leading=12.6, textColor=INK,
                         spaceBefore=4, spaceAfter=2)))
        story.append(P(a, st_body))
    story.append(Spacer(1, 11 * mm))

    # ---------------- 7
    story.append(PageBreak())
    story.append(SectionHead("7", "Памятка перед вылетом", "Одна страница — распечатать и положить в кейс"))
    story.append(Spacer(1, 4 * mm))
    story.append(P("Проверка перед каждым применением", st_h2))
    story.append(Spacer(1, 2 * mm))
    story.append(checklist([
        "Плата инициации подключена: +5 В, минус, сигнал на свободный пин FC.",
        "В Betaflight: UART освобождён, назначен PINIO 1, режим USER1 привязан к AUX.",
        "Проверка без заряда пройдена: зелёный — есть, красный — по кнопке.",
        "Транспортировочное кольцо с картриджа снято, основа и картридж собраны.",
        "Патрон в патроннике, жёлтый светодиод горит.",
        "Красный светодиод не горит, снаряд закреплён стяжкой.",
        "Пусковое устройство не направлено на людей; дистанция применения 4–6 м.",
    ]))
    story.append(Spacer(1, 7 * mm))
    story.append(KeepTogether([P("Если что-то не так", st_h2), Spacer(1, 2 * mm),
        data_table(["Симптом", "Вероятная причина", "Что сделать"],
                   [["Не горит зелёный", "Нет питания на плате",
                     "Проверить +5 В и минус, пайку проводов"],
                    ["Нет красного по кнопке", "Пин или режим настроены неверно",
                     "Повторить раздел 2: resource PINIO 1, pinio_box = 40"],
                    ["Красный горит постоянно", "USER1 активен или инверсия режима",
                     "Проверить диапазон AUX и pinio_config"],
                    ["Нет жёлтого после установки патрона", "Плохой контакт патрона",
                     "Переустановить патрон до упора, проверить контакты"]],
                   widths=[CW * 0.30, CW * 0.30, CW * 0.40])]))
    story.append(Spacer(1, 7 * mm))
    story.append(P("Отметка о проверке", st_h2))
    story.append(Spacer(1, 2 * mm))
    log = [[P('<font name="MT" size="8" color="#6C7379">Дата</font>', st_td),
            P('<font name="MT" size="8" color="#6C7379">Борт / оператор</font>', st_td),
            P('<font name="MT" size="8" color="#6C7379">Подпись</font>', st_td)]]
    for _ in range(3):
        log.append([P("", st_td), P("", st_td), P("", st_td)])
    lt = Table(log, colWidths=[CW * 0.24, CW * 0.56, CW * 0.20], rowHeights=[7 * mm] * 4)
    lt.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("LINEBELOW", (0, 1), (-1, -1), 0.5, LINE),
        ("BACKGROUND", (0, 0), (-1, 0), PANEL),
        ("LEFTPADDING", (0, 0), (-1, 0), 5),
    ]))
    story.append(lt)
    story.append(Spacer(1, 8 * mm))
    contact = Table([[P('<font name="MT-B" size="8" color="#D4541F">ВОПРОСЫ ПО РАБОТЕ УСТРОЙСТВА</font>',
                        S("c1", fontSize=8, leading=11))],
                     [P('<font name="MT-SB" size="10.4" color="#FFFFFF">+7 (910) 577-57-51</font>'
                        '<font name="MT" size="10.4" color="#8A9096">&nbsp;&nbsp;·&nbsp;&nbsp;</font>'
                        '<font name="MT-SB" size="10.4" color="#FFFFFF">npo-polet@yandex.ru</font>'
                        '<font name="MT" size="10.4" color="#8A9096">&nbsp;&nbsp;·&nbsp;&nbsp;</font>'
                        '<font name="MT-SB" size="10.4" color="#FFFFFF">Telegram @Perehvatnet</font>',
                        S("c2", fontSize=10.4, leading=14))]],
                   colWidths=[CW])
    contact.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), INK),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (0, 0), 8), ("BOTTOMPADDING", (0, 0), (0, 0), 1),
        ("TOPPADDING", (0, 1), (0, 1), 1), ("BOTTOMPADDING", (0, 1), (0, 1), 9),
    ]))
    story.append(contact)
    story.append(Spacer(1, 4 * mm))
    story.append(P("Руководство составлено по материалам страницы "
                   "npo-polet.ru/knowledge/instrukcii/rukovodstvo-setkomet-fpv. "
                   "Производитель может менять конструкцию и комплектацию; при расхождениях "
                   "ориентируйтесь на маркировку платы и документацию производителя.", st_small))

    doc = Doc(OUT)
    doc.build(story)
    print("OK", OUT, os.path.getsize(OUT))


if __name__ == "__main__":
    build()
