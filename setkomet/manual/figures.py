# -*- coding: utf-8 -*-
"""Векторные иллюстрации к руководству по сеткомёту для FPV-дронов.

Все схемы рисуются кодом (reportlab.graphics) и вставляются в PDF как рисунки
с подписями «Рис. N». Фотографии с сайта производителя в песочнице недоступны,
поэтому шаги показаны техническими схемами + сгенерированными 3D-видами.
"""
import os
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.graphics.shapes import (Drawing, Rect, Circle, Line, String, Polygon,
                                       Ellipse, Path, Group, Wedge)
from reportlab.platypus import Spacer, Paragraph

INK = colors.HexColor("#16191D")
BODY = colors.HexColor("#25292E")
GRAY = colors.HexColor("#6C7379")
ACC = colors.HexColor("#D4541F")
ACC_L = colors.HexColor("#F6E7DF")
PANEL = colors.HexColor("#F6F7F8")
LINE = colors.HexColor("#D9DCE0")
WHITE = colors.white
GREEN = colors.HexColor("#2E9E5B")
YELLOW = colors.HexColor("#E0A616")
RED = colors.HexColor("#CF3A28")
BOARD = colors.HexColor("#1E2A26")
BOARD2 = colors.HexColor("#2C4038")
GOLD = colors.HexColor("#C9A227")
COPPER = colors.HexColor("#B87333")
CARBON = colors.HexColor("#2A2E33")
CARBON_L = colors.HexColor("#3C4248")


def _panel(d, w, h, fill=PANEL, stroke=LINE):
    d.add(Rect(0, 0, w, h, fillColor=fill, strokeColor=stroke, strokeWidth=0.6))


def _lbl(d, x, y, text, size=6.4, font="MT", color=BODY, anchor="start"):
    d.add(String(x, y, text, fontName=font, fontSize=size, fillColor=color, textAnchor=anchor))


def _arrow(d, x1, y1, x2, y2, color=ACC, w=1.2, head=2.2 * mm):
    d.add(Line(x1, y1, x2, y2, strokeColor=color, strokeWidth=w))
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    p = [(x2, y2),
         (x2 - head * math.cos(a - 0.42), y2 - head * math.sin(a - 0.42)),
         (x2 - head * math.cos(a + 0.42), y2 - head * math.sin(a + 0.42))]
    flat = [c for pt in p for c in pt]
    d.add(Polygon(flat, fillColor=color, strokeColor=None))


def _num(d, x, y, n, r=3.1 * mm, size=6.6):
    d.add(Circle(x, y, r, fillColor=ACC, strokeColor=WHITE, strokeWidth=0.8))
    _lbl(d, x, y - size * 0.36, str(n), size=size, font="MT-B", color=WHITE, anchor="middle")


def _board(d, x, y, w, h, title=None, led=None):
    """Плата инициации: тёмный текстолит, дорожки, разъёмы."""
    d.add(Rect(x, y, w, h, fillColor=BOARD, strokeColor=INK, strokeWidth=0.8, rx=1.4))
    # дорожки
    for i in range(4):
        d.add(Line(x + 2 * mm, y + h - (3 + i * 2.2) * mm, x + w - 2 * mm,
                   y + h - (3 + i * 2.2) * mm, strokeColor=BOARD2, strokeWidth=0.7))
    # контактные площадки
    for i in range(3):
        d.add(Rect(x + (3 + i * 4.6) * mm, y + 2 * mm, 2.6 * mm, 2.6 * mm,
                   fillColor=GOLD, strokeColor=None))
    # мелкие компоненты
    d.add(Rect(x + w - 11 * mm, y + h - 8 * mm, 5 * mm, 3 * mm, fillColor=colors.HexColor("#4A5A52")))
    d.add(Circle(x + 5 * mm, y + h - 4.5 * mm, 1.2 * mm, fillColor=colors.HexColor("#4A5A52")))
    if led == "green":
        d.add(Circle(x + w - 6 * mm, y + 4 * mm, 1.5 * mm, fillColor=GREEN))
        d.add(Circle(x + w - 6 * mm, y + 4 * mm, 3.2 * mm, fillColor=None,
                     strokeColor=GREEN, strokeWidth=0.5))
    elif led == "red":
        d.add(Circle(x + w - 6 * mm, y + 4 * mm, 1.5 * mm, fillColor=RED))
        d.add(Circle(x + w - 6 * mm, y + 4 * mm, 3.2 * mm, fillColor=None,
                     strokeColor=RED, strokeWidth=0.5))
    if title:
        _lbl(d, x + w / 2, y + h / 2 - 1 * mm, title, size=6.2, font="MT-B",
             color=colors.HexColor("#B9C4BE"), anchor="middle")


def _quad(d, cx, cy, s=1.0, payload=False, arms=4, net=False):
    """FPV-рама вид сверху: лучи, моторы, пропеллеры."""
    arm_len = 13 * mm * s
    for ang, color_thr in ((45, 0), (135, 1), (225, 0), (315, 1)):
        import math
        a = math.radians(ang)
        x2, y2 = cx + arm_len * math.cos(a), cy + arm_len * math.sin(a)
        d.add(Line(cx, cy, x2, y2, strokeColor=CARBON, strokeWidth=3.2 * s))
        d.add(Circle(x2, y2, 2.6 * mm * s, fillColor=CARBON_L, strokeColor=INK, strokeWidth=0.4))
        d.add(Ellipse(x2, y2, 6.6 * mm * s, 1.5 * mm * s, fillColor=colors.HexColor("#8D959B"),
                      strokeColor=None))
    # корпус
    d.add(Rect(cx - 6 * mm * s, cy - 5 * mm * s, 12 * mm * s, 10 * mm * s,
               fillColor=CARBON, strokeColor=INK, strokeWidth=0.6, rx=1))
    # камера
    d.add(Circle(cx, cy - 3.4 * mm * s, 2 * mm * s, fillColor=colors.HexColor("#4E575E")))
    if payload:
        d.add(Rect(cx - 3.4 * mm * s, cy - 1.2 * mm * s, 6.8 * mm * s, 7.4 * mm * s,
                   fillColor=ACC, strokeColor=INK, strokeWidth=0.5, rx=0.8))
        _lbl(d, cx, cy + 1.4 * mm * s, "сеткомёт", size=4.4, font="MT-B", color=WHITE,
             anchor="middle")
    if net:
        for i in range(7):
            d.add(Line(cx - 16 * mm + i * 5 * mm, cy + 9 * mm, cx - 20 * mm + i * 5 * mm,
                       cy + 20 * mm, strokeColor=colors.HexColor("#C8CFD4"), strokeWidth=0.5))
        for i in range(4):
            d.add(Line(cx - 16 * mm + i * 1.2 * mm, cy + (11 + i * 3) * mm,
                       cx + 12 * mm + i * 1.2 * mm, cy + (11 + i * 3) * mm,
                       strokeColor=colors.HexColor("#C8CFD4"), strokeWidth=0.5))


# =====================================================================
def fig_board_scheme(W):
    """Рис. 1 — плата инициации, три провода, распиновка."""
    d = Drawing(W, 46 * mm)
    _panel(d, W, 46 * mm)
    _board(d, 8 * mm, 12 * mm, 34 * mm, 24 * mm, "ПЛАТА ИНИЦИАЦИИ", led="green")
    wires = [("+5 В", ACC, 28, "красный"),
             ("− GND", INK, 23, "чёрный"),
             ("сигнал", YELLOW, 18, "жёлтый")]
    for name, col, y, cname in wires:
        d.add(Line(42 * mm, y * mm, W - 14 * mm, y * mm, strokeColor=col, strokeWidth=2.4))
        _lbl(d, 44 * mm, (y + 1.5) * mm, name, size=6.4, font="MT-B", color=col)
        _lbl(d, (W - 8) * mm, (y - 3.2) * mm, cname, size=5.4, color=GRAY, anchor="end")
    _num(d, 42 * mm, 32 * mm, 1)
    _num(d, 42 * mm, 14 * mm, 2)
    _lbl(d, 8 * mm, 7 * mm, "Красный — +5 В   ·   Чёрный — минус (GND)   ·   "
                           "Жёлтый — сигнал с полётного контроллера", size=5.8, color=BODY)
    _lbl(d, W - 8 * mm, 41 * mm, "вид со стороны деталей", size=5.4, color=GRAY, anchor="end")
    return d


def fig_uart_pads(W):
    """Рис. 2 — поиск свободного UART и пайка сигнального провода."""
    d = Drawing(W, 48 * mm)
    _panel(d, W, 48 * mm)
    # крупный фрагмент платы
    d.add(Rect(6 * mm, 6 * mm, 78 * mm, 36 * mm, fillColor=BOARD, strokeColor=INK,
               strokeWidth=0.8, rx=1.2))
    for i in range(5):
        d.add(Line(8 * mm, 12 * mm + i * 5.4 * mm, 82 * mm, 12 * mm + i * 5.4 * mm,
                   strokeColor=BOARD2, strokeWidth=0.6))
    pads = [("T1", 12), ("R1", 18), ("T2", 24), ("R2", 30), ("T5", 36), ("R5", 42)]
    for name, x in pads:
        busy = name not in ("T5",)
        d.add(Circle(x * mm, 30 * mm, 1.9 * mm, fillColor=GOLD, strokeColor=None))
        _lbl(d, x * mm, 25.4 * mm, name, size=5.6, font="MT-B",
             color=WHITE if not busy else colors.HexColor("#8E9A94"), anchor="middle")
        if busy:
            d.add(Line((x - 1.5) * mm, 29 * mm, (x + 1.5) * mm, 31 * mm,
                       strokeColor=colors.HexColor("#6E7A74"), strokeWidth=0.7))
    # выделяем T5
    d.add(Circle(36 * mm, 30 * mm, 4.2 * mm, fillColor=None, strokeColor=ACC, strokeWidth=1.3))
    # припаянный провод
    d.add(Line(36 * mm, 30 * mm, 44 * mm, 40 * mm, strokeColor=YELLOW, strokeWidth=2.2))
    d.add(Line(44 * mm, 40 * mm, 74 * mm, 40 * mm, strokeColor=YELLOW, strokeWidth=2.2))
    d.add(Circle(36 * mm, 30 * mm, 2.4 * mm, fillColor=colors.HexColor("#E8E4D8"),
                 strokeColor=None))
    # паяльник
    d.add(Line(58 * mm, 12 * mm, 66 * mm, 20 * mm, strokeColor=colors.HexColor("#7A8288"),
               strokeWidth=3))
    d.add(Polygon([66 * mm, 20 * mm, 69 * mm, 22.5 * mm, 67.4 * mm, 18.6 * mm],
                  fillColor=colors.HexColor("#A9B1B7"), strokeColor=None))
    _num(d, 36 * mm, 35.6 * mm, 1)
    _num(d, 66 * mm, 20 * mm, 2)
    _lbl(d, 88 * mm, 40 * mm, "Свободный UART —", size=6.2, font="MT-B", color=INK)
    _lbl(d, 88 * mm, 35.5 * mm, "пин с функцией USER.", size=6.2, color=BODY)
    _lbl(d, 88 * mm, 30 * mm, "У GEPRC F405-HD V2 HD", size=6.2, color=BODY)
    _lbl(d, 88 * mm, 25.5 * mm, "это T5 / TX5 (UART 5).", size=6.2, color=BODY)
    _lbl(d, 88 * mm, 19 * mm, "Занятые пины", size=5.8, font="MT-B", color=GRAY)
    _lbl(d, 88 * mm, 15 * mm, "помечены крестиком.", size=5.8, color=GRAY)
    _lbl(d, 8 * mm, 40.5 * mm, "фрагмент полётного контроллера", size=5.4, color=GRAY)
    return d


def fig_cli_modes(W):
    """Рис. 3 — CLI Betaflight с командами и вкладка «Режимы»."""
    d = Drawing(W, 52 * mm)
    _panel(d, W, 52 * mm, fill=colors.HexColor("#FBFCFC"))
    # окно CLI
    d.add(Rect(5 * mm, 5 * mm, W * 0.52, 42 * mm, fillColor=colors.HexColor("#1B1F23"),
               strokeColor=INK, strokeWidth=0.7))
    d.add(Rect(5 * mm, 43 * mm, W * 0.52, 4 * mm, fillColor=colors.HexColor("#2B3138"),
               strokeColor=None))
    _lbl(d, 7 * mm, 44.2 * mm, "Betaflight Configurator — CLI", size=5.6, color=colors.HexColor("#B9C0C6"))
    lines = [("resource SERIAL_TX5 NONE", colors.HexColor("#9FE0A8")),
             ("save", colors.HexColor("#9FE0A8")),
             ("resource PINIO 1 C12", colors.HexColor("#9FE0A8")),
             ("set pinio_config = 1,1,1,1", colors.HexColor("#F2D98B")),
             ("set pinio_box = 40,0,0,0", colors.HexColor("#F2D98B")),
             ("save", colors.HexColor("#9FE0A8"))]
    for i, (ln, col) in enumerate(lines):
        _lbl(d, 7 * mm, (37.5 - i * 5.1) * mm, "# " + ln if ln in ("save",) else ln,
             size=5.6, font="MONO", color=col)
    # мокап вкладки режимы
    x0 = W * 0.56
    d.add(Rect(x0, 20 * mm, W - x0 - 5 * mm, 27 * mm, fillColor=WHITE, strokeColor=LINE,
               strokeWidth=0.7))
    d.add(Rect(x0, 41.4 * mm, W - x0 - 5 * mm, 5.6 * mm, fillColor=INK, strokeColor=None))
    cols = [("Режим", 0), ("AUX", 0.34), ("Диапазон", 0.58), ("LED", 0.84)]
    for t, fx in cols:
        _lbl(d, x0 + 3 * mm + fx * (W - x0 - 5 * mm), 43 * mm, t, size=5.2, font="MT-B",
             color=WHITE)
    d.add(Rect(x0, 40.8 * mm, W - x0 - 5 * mm, 0.6 * mm, fillColor=ACC, strokeColor=None))
    _lbl(d, x0 + 3 * mm, 35.6 * mm, "USER1", size=5.6, font="MONO-B", color=INK)
    for fx, val, wbox in ((0.34, "AUX 4", 12 * mm), (0.58, "1300–2100", 15 * mm)):
        d.add(Rect(x0 + 3 * mm + fx * (W - x0 - 5 * mm) - 1 * mm, 33.6 * mm, wbox, 4 * mm,
                   fillColor=PANEL, strokeColor=LINE, strokeWidth=0.4))
        _lbl(d, x0 + 3 * mm + fx * (W - x0 - 5 * mm), 35 * mm, val, size=5.2, font="MONO",
             color=BODY)
    d.add(Rect(x0 + 3 * mm + 0.84 * (W - x0 - 5 * mm), 33.6 * mm, 9 * mm, 4 * mm,
               fillColor=ACC, strokeColor=None))
    _lbl(d, x0 + 3 * mm + 0.84 * (W - x0 - 5 * mm) + 4.5 * mm, 35 * mm, "ON", size=5,
         font="MT-B", color=WHITE, anchor="middle")
    _lbl(d, x0 + 3 * mm, 27.6 * mm, "USER2", size=5.4, font="MONO", color=GRAY)
    _lbl(d, x0 + 3 * mm, 23 * mm, "USER3", size=5.4, font="MONO", color=GRAY)
    _lbl(d, W * 0.56, 14 * mm, "1. Команды вводятся в CLI по порядку, после каждой группы — save.",
         size=5.4, color=BODY)
    _lbl(d, W * 0.56, 9.6 * mm, "2. Во вкладке «Режимы» появится USER1 — назначьте на него AUX.",
         size=5.4, color=BODY)
    return d


def fig_check_leds(W):
    """Рис. 4 — проверка без заряда: питание → зелёный, кнопка → красный."""
    d = Drawing(W, 44 * mm)
    _panel(d, W, 44 * mm)
    # тактильная кнопка на пульте
    d.add(Rect(6 * mm, 24 * mm, 26 * mm, 14 * mm, fillColor=colors.HexColor("#31363B"),
               strokeColor=INK, strokeWidth=0.6, rx=1.6))
    d.add(Circle(13 * mm, 31 * mm, 2.6 * mm, fillColor=colors.HexColor("#5A6167")))
    d.add(Rect(19 * mm, 27.6 * mm, 11 * mm, 6.8 * mm, fillColor=ACC, strokeColor=None, rx=1))
    _lbl(d, 24.5 * mm, 30 * mm, "ВЫСТРЕЛ", size=5, font="MT-B", color=WHITE, anchor="middle")
    _lbl(d, 6 * mm, 19 * mm, "кнопка на аппаратуре", size=5.4, color=GRAY)
    _num(d, 13 * mm, 36.4 * mm, 2)
    # плата зелёный
    _board(d, 42 * mm, 22 * mm, 30 * mm, 17 * mm, "ПЛАТА", led="green")
    _lbl(d, 42 * mm, 17 * mm, "подан +5 В → зелёный", size=5.4, color=GREEN)
    _num(d, 57 * mm, 39 * mm, 1)
    # плата красный
    _board(d, 82 * mm, 22 * mm, 30 * mm, 17 * mm, "ПЛАТА", led="red")
    _lbl(d, 82 * mm, 17 * mm, "нажат AUX → красный", size=5.4, color=RED)
    _num(d, 97 * mm, 39 * mm, 3)
    d.add(Rect(118 * mm, 20 * mm, 30 * mm, 20 * mm, fillColor=colors.HexColor("#FBEDEB"),
               strokeColor=RED, strokeWidth=0.7, rx=1.4))
    _lbl(d, 120 * mm, 34 * mm, "без заряда", size=6.6, font="MT-B", color=RED)
    _lbl(d, 120 * mm, 29 * mm, "и без патрона", size=6.6, font="MT-B", color=RED)
    _lbl(d, 120 * mm, 23.5 * mm, "проверка только", size=5.4, color=BODY)
    _lbl(d, 120 * mm, 20 * mm, "на столе", size=5.4, color=BODY)
    return d


def fig_drone_mount(W):
    """Рис. 5 — сеткомёт на раме FPV-дрона: верхнее и нижнее крепление."""
    d = Drawing(W, 56 * mm)
    _panel(d, W, 56 * mm)
    # вид сверху
    _quad(d, 34 * mm, 28 * mm, s=1.0, payload=True)
    _lbl(d, 34 * mm, 47 * mm, "ВЕРХНЕЕ КРЕПЛЕНИЕ", size=5.6, font="MT-B", color=INK,
         anchor="middle")
    _lbl(d, 34 * mm, 5 * mm, "на верхнюю плату, 4 винта M3×16", size=5.4, color=GRAY,
         anchor="middle")
    # вид сбоку
    cx = W * 0.66
    d.add(Rect(cx - 22 * mm, 18 * mm, 44 * mm, 3 * mm, fillColor=CARBON, strokeColor=INK,
               strokeWidth=0.5))
    d.add(Rect(cx - 3 * mm, 21 * mm, 22 * mm, 9 * mm, fillColor=ACC, strokeColor=INK,
               strokeWidth=0.5, rx=1))
    _lbl(d, cx + 8 * mm, 25 * mm, "сеткомёт", size=5.2, font="MT-B", color=WHITE, anchor="middle")
    d.add(Circle(cx + 19 * mm, 25 * mm, 3.2 * mm, fillColor=colors.HexColor("#8D959B")))
    _lbl(d, cx + 19 * mm, 24 * mm, "сеть", size=4.2, color=INK, anchor="middle")
    # винты
    for xx in (cx - 9 * mm, cx + 6 * mm):
        d.add(Line(xx, 23 * mm, xx, 29 * mm, strokeColor=colors.HexColor("#9AA1A7"),
                   strokeWidth=0.8))
        d.add(Circle(xx, 29 * mm, 1.1 * mm, fillColor=colors.HexColor("#9AA1A7")))
    _lbl(d, cx, 47 * mm, "ВИД СБОКУ", size=5.6, font="MT-B", color=INK, anchor="middle")
    _lbl(d, cx, 12 * mm, "дистанция применения 4–6 м", size=5.6, font="MT-B", color=ACC,
         anchor="middle")
    _arrow(d, cx - 14 * mm, 8 * mm, cx + 14 * mm, 8 * mm, color=ACC)
    return d


def fig_patron_assembly(W):
    """Рис. 6 — картридж с транспортировочным кольцом, сборка снаряда."""
    d = Drawing(W, 52 * mm)
    _panel(d, W, 52 * mm)

    def cartridge(x, y, ring=False, label=None, num=None):
        w, h = 20 * mm, 9 * mm
        d.add(Rect(x, y, w, h, fillColor=colors.HexColor("#39424A"), strokeColor=INK,
                   strokeWidth=0.6, rx=1.2))
        d.add(Rect(x + w - 5 * mm, y, 5 * mm, h, fillColor=colors.HexColor("#556270"),
                   strokeColor=INK, strokeWidth=0.5, rx=1))
        for i in range(3):
            d.add(Line(x + (3 + i * 4) * mm, y + 1.4 * mm, x + (3 + i * 4) * mm, y + h - 1.4 * mm,
                       strokeColor=colors.HexColor("#4B555E"), strokeWidth=0.6))
        if ring:
            d.add(Rect(x - 2 * mm, y + 1.6 * mm, 3.2 * mm, h - 3.2 * mm,
                       fillColor=ACC, strokeColor=INK, strokeWidth=0.5, rx=0.6))
        if label:
            _lbl(d, x + w / 2, y - 4.4 * mm, label, size=5.4, color=BODY, anchor="middle")
        if num:
            _num(d, x + 2 * mm, y + h + 3.2 * mm, num)

    cartridge(8 * mm, 28 * mm, ring=True, label="кольцо (1) снято", num=1)
    cartridge(40 * mm, 28 * mm, label="картридж + газогенератор", num=2)
    # снаряд
    x = 74 * mm
    d.add(Rect(x, 25 * mm, 26 * mm, 15 * mm, fillColor=ACC, strokeColor=INK, strokeWidth=0.7,
               rx=2.2))
    _lbl(d, x + 13 * mm, 34.5 * mm, "СНАРЯД", size=6.4, font="MT-B", color=WHITE, anchor="middle")
    _lbl(d, x + 13 * mm, 30 * mm, "сеть 5,7 м²", size=5, color=colors.HexColor("#FBE3D8"),
         anchor="middle")
    _lbl(d, x + 13 * mm, 20 * mm, "основа + картридж", size=5.4, color=BODY, anchor="middle")
    _num(d, x + 13 * mm, 43.5 * mm, 3)
    # стрелки
    _arrow(d, 30 * mm, 32 * mm, 38 * mm, 32 * mm)
    _arrow(d, 62 * mm, 32 * mm, 72 * mm, 32 * mm)
    # на устройстве
    x2 = 108 * mm
    d.add(Rect(x2, 30 * mm, 30 * mm, 4 * mm, fillColor=CARBON, strokeColor=INK, strokeWidth=0.5))
    d.add(Rect(x2 + 4 * mm, 19 * mm, 12 * mm, 11 * mm, fillColor=CARBON_L, strokeColor=INK,
               strokeWidth=0.5, rx=1))
    d.add(Rect(x2 + 5 * mm, 30 * mm, 22 * mm, 7 * mm, fillColor=ACC, strokeColor=INK,
               strokeWidth=0.5, rx=1))
    _lbl(d, x2 + 16 * mm, 33 * mm, "на устройстве", size=4.8, font="MT-B", color=WHITE,
         anchor="middle")
    d.add(Line(x2 + 6 * mm, 29 * mm, x2 + 27 * mm, 29 * mm, strokeColor=colors.HexColor("#B9C0C6"),
               strokeWidth=1.4))
    _lbl(d, x2 + 16 * mm, 15 * mm, "стяжка + проверка LED", size=5.2, color=BODY, anchor="middle")
    _num(d, x2 + 3 * mm, 43.5 * mm, 4)
    return d


def fig_indication(W):
    """Рис. 7 — три светодиода и их значение (крупно)."""
    d = Drawing(W, 40 * mm)
    _panel(d, W, 40 * mm)
    leds = [("ЗЕЛЁНЫЙ", "есть напряжение, +5 В", GREEN, colors.HexColor("#E7F5EC")),
            ("ЖЁЛТЫЙ", "патрон исправен, контакт есть", YELLOW, colors.HexColor("#FDF3DC")),
            ("КРАСНЫЙ", "сигнал выстрела, патрон сработает", RED, colors.HexColor("#FBE9E6"))]
    n = len(leds)
    gap = 4 * mm
    bw = (W - 12 * mm - gap * (n - 1)) / n
    for i, (name, note, col, bg) in enumerate(leds):
        x = 6 * mm + i * (bw + gap)
        d.add(Rect(x, 5 * mm, bw, 30 * mm, fillColor=WHITE, strokeColor=LINE, strokeWidth=0.5))
        d.add(Circle(x + bw / 2, 25 * mm, 6.4 * mm, fillColor=bg, strokeColor=None))
        d.add(Circle(x + bw / 2, 25 * mm, 4.8 * mm, fillColor=col, strokeColor=None))
        d.add(Circle(x + bw / 2 - 1.7 * mm, 26.7 * mm, 1.5 * mm,
                     fillColor=colors.Color(1, 1, 1, alpha=0.45), strokeColor=None))
        _lbl(d, x + bw / 2, 16.4 * mm, name, size=7, font="MT-B", color=INK, anchor="middle")
        words, line, lines = note.split(" "), "", []
        for wd in words:
            if len(line) + len(wd) > 27:
                lines.append(line)
                line = wd
            else:
                line = (line + " " + wd).strip()
        lines.append(line)
        for j, ln in enumerate(lines[:2]):
            _lbl(d, x + bw / 2, (12.4 - j * 3.0) * mm, ln, size=5.6, color=GRAY, anchor="middle")
    return d


def fig_signal_path(W):
    """Рис. 8 — путь сигнала от тумблера до выстрела."""
    d = Drawing(W, 30 * mm)
    _panel(d, W, 30 * mm)
    steps = ["Пульт\nAUX-канал", "Betaflight\nUSER1", "Пин FC\nPINIO 1",
             "Плата\nинициации", "Пиропатрон\nвыстрел"]
    n = len(steps)
    gap = 5 * mm
    bw = (W - 12 * mm - gap * (n - 1)) / n
    for i, s in enumerate(steps):
        x = 6 * mm + i * (bw + gap)
        fill = INK if i < 4 else ACC
        d.add(Rect(x, 8 * mm, bw, 13 * mm, fillColor=fill, strokeColor=None, rx=1))
        for j, ln in enumerate(s.split("\n")):
            _lbl(d, x + bw / 2, (17 - j * 4.2) * mm, ln, size=6.0, font="MT-B", color=WHITE,
                 anchor="middle")
        if i < n - 1:
            _arrow(d, x + bw + 0.6 * mm, 14.5 * mm, x + bw + gap - 0.8 * mm, 14.5 * mm,
                   color=ACC, w=1.2, head=1.9 * mm)
    return d


def fig_frame_holes(W):
    """Рис. 9 — крепление: отверстия M3×16 на верхней плате рамы."""
    d = Drawing(W, 40 * mm)
    _panel(d, W, 40 * mm)
    d.add(Rect(10 * mm, 8 * mm, 62 * mm, 24 * mm, fillColor=CARBON, strokeColor=INK,
               strokeWidth=0.6, rx=2))
    for xx in (16, 36, 56):
        for yy in (13, 27):
            d.add(Circle(xx * mm, yy * mm, 1.5 * mm, fillColor=colors.HexColor("#0E1013")))
            d.add(Circle(xx * mm, yy * mm, 2.4 * mm, fillColor=None,
                         strokeColor=colors.HexColor("#8D959B"), strokeWidth=0.5))
    _lbl(d, 41 * mm, 20 * mm, "верхняя плата рамы", size=5.8, font="MT-B",
         color=colors.HexColor("#B9C0C6"), anchor="middle")
    d.add(Rect(80 * mm, 12 * mm, 28 * mm, 16 * mm, fillColor=ACC, strokeColor=INK,
               strokeWidth=0.5, rx=1.4))
    _lbl(d, 94 * mm, 23 * mm, "пусковое", size=6, font="MT-B", color=WHITE, anchor="middle")
    _lbl(d, 94 * mm, 18.5 * mm, "устройство", size=6, font="MT-B", color=WHITE, anchor="middle")
    for yy in (16, 24):
        _arrow(d, 78 * mm, yy * mm, 74 * mm, yy * mm, color=INK, w=0.9, head=1.8 * mm)
    _lbl(d, 112 * mm, 26 * mm, "4 винта M3×16", size=6, font="MT-B", color=INK)
    _lbl(d, 112 * mm, 21 * mm, "Совместимо с рамой", size=5.6, color=BODY)
    _lbl(d, 112 * mm, 17 * mm, "Mark 4 (7 дюймов).", size=5.6, color=BODY)
    _lbl(d, 112 * mm, 12 * mm, "Для других рам —", size=5.6, color=BODY)
    _lbl(d, 112 * mm, 8.4 * mm, "сверление отверстий.", size=5.6, color=BODY)
    return d
