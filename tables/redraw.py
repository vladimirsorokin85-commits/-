"""Перерисовка таблицы склада «в стиле исходника»:
блоки в столбцах, красные заголовки, тонкие рамки, итог под блоком.

На выходе:
  * Склад_В_Окопе_бланк.xlsx — две страницы (3.0 и 2.0), готовые к печати
  * preview/3.0.png, preview/2.0.png — как это выглядит
"""
import os

import openpyxl
from openpyxl.styles import Alignment, Border, Font, Side
from openpyxl.utils import get_column_letter
from PIL import Image, ImageDraw, ImageFont

from sklad_data import SHEET_2, SHEET_3

# ─────────────── оформление (как в исходнике) ───────────────
RED = "B01818"
INK = "1A1A1A"
GRID = "A9B7BD"

BLOCK_TITLE = Font(bold=True, size=11, color=RED)
CELL_FONT = Font(size=11, color=INK)
TOTAL_FONT = Font(bold=True, size=11, color=INK)
TITLE_FONT = Font(bold=True, size=15, color=RED)
SUB_FONT = Font(size=9, italic=True, color="777777")

SIDE = Side(style="thin", color=GRID)
BOX_BORDER = Border(left=SIDE, right=SIDE, top=SIDE, bottom=SIDE)

SIZE_W, QTY_W, GAP_W = 9.5, 7.5, 2.2
BLOCKS_PER_BAND = 6

SHEETS = [("3.0", SHEET_3), ("2.0", SHEET_2)]


def layout(blocks, per_band=BLOCKS_PER_BAND):
    """Раскладывает блоки по полосам: [(row, col, block), ...] + высота листа."""
    placed = []
    row = 2  # строка заголовков
    for start in range(0, len(blocks), per_band):
        band = blocks[start:start + per_band]
        height = 1 + max(len(b[2]) for b in band) + 1  # заголовок + позиции + итог
        for i, block in enumerate(band):
            placed.append((row, i, block))
        row += height + 1  # пустая строка между полосами
    return placed, row


def build_xlsx(path="Склад_В_Окопе_бланк.xlsx"):
    wb = openpyxl.Workbook()

    for idx, (label, blocks) in enumerate(SHEETS):
        ws = wb.active if idx == 0 else wb.create_sheet(label)
        ws.title = label
        ws.sheet_view.showGridLines = False

        placed, last_row = layout(blocks)
        max_col = BLOCKS_PER_BAND * 3 + 1

        # верхняя подпись страницы
        ws.cell(row=1, column=1, value=f"Склад «В Окопе» — лист {label}")
        ws.cell(row=1, column=1).font = TITLE_FONT
        ws.cell(row=1, column=6, value="перерисовано с фото Excel")
        ws.cell(row=1, column=6).font = SUB_FONT
        ws.row_dimensions[1].height = 24

        for row, bindex, (name, cat, items, total) in placed:
            col = bindex * 3
            # заголовок блока — над первой колонкой, как в исходнике
            head = ws.cell(row=row, column=col + 1, value=name)
            head.font = BLOCK_TITLE
            head.alignment = Alignment(vertical="bottom")
            ws.row_dimensions[row].height = 18

            r = row + 1
            for size, qty in items:
                if size == "итог":
                    continue
                size_cell = ws.cell(row=r, column=col + 1, value=(size if size else None))
                qty_cell = ws.cell(row=r, column=col + 2, value=(qty if isinstance(qty, int) else None))
                for cell in (size_cell, qty_cell):
                    cell.border = BOX_BORDER
                    cell.font = CELL_FONT
                qty_cell.alignment = Alignment(horizontal="right")
                ws.row_dimensions[r].height = 16
                r += 1

            # итог под блоком, в колонке количества
            if total is not None:
                cell = ws.cell(row=r, column=col + 2, value=total)
                cell.font = TOTAL_FONT
                cell.alignment = Alignment(horizontal="right")

        for c in range(1, max_col + 1):
            base = (c - 1) % 3
            width = SIZE_W if base == 0 else QTY_W if base == 1 else GAP_W
            ws.column_dimensions[get_column_letter(c)].width = width

        ws.page_setup.paperSize = 8  # A3 — влезает вся ширина как в исходнике
        ws.print_area = f"A1:{get_column_letter(max_col)}{last_row}"
        ws.page_setup.orientation = "landscape"
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.print_options.horizontalCentered = True
        ws.page_margins.left = ws.page_margins.right = 0.3
        ws.page_margins.top = ws.page_margins.bottom = 0.4

    wb.save(path)
    return path


# ─────────────── PNG-превью ───────────────
FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def render_png(label, blocks, path):
    f_title = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", 30)
    f_block = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", 21)
    f_cell = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans.ttf", 21)
    f_total = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", 21)

    placed, last_row = layout(blocks)

    cell_h, pad = 30, 18
    size_w, qty_w, gap_w = 82, 72, 26
    block_w = size_w + qty_w + gap_w
    left, top = 40, 86
    width = left * 2 + BLOCKS_PER_BAND * block_w
    height = top + (last_row - 1) * cell_h + 40

    img = Image.new("RGB", (width, height), "white")
    d = ImageDraw.Draw(img)

    d.text((left, 22), f"Склад «В Окопе» — лист {label}", font=f_title, fill="#" + RED)
    d.text((left, 58), "перерисовано с фото Excel · блоки, размеры и итоги как в исходнике",
           font=ImageFont.truetype(f"{FONT_DIR}/DejaVuSans.ttf", 16), fill="#7A8A90")

    for row, bindex, (name, cat, items, total) in placed:
        x0 = left + bindex * block_w
        y = top + (row - 2) * cell_h
        # длинные названия ужимаем, чтобы не наезжали на соседний блок
        size_px = 21
        f_name = f_block
        while size_px > 12 and d.textlength(name, font=f_name) > block_w - 14:
            size_px -= 1
            f_name = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", size_px)
        d.text((x0 + 2, y + (21 - size_px) // 2), name, font=f_name, fill="#" + RED)

        y += cell_h
        for size, qty in items:
            x1 = x0 + size_w
            x2 = x1 + qty_w
            d.rectangle([x0, y, x1, y + cell_h], outline="#" + GRID)
            d.rectangle([x1, y, x2, y + cell_h], outline="#" + GRID)
            if size:
                d.text((x0 + 6, y + 4), str(size), font=f_cell, fill="#" + INK)
            if isinstance(qty, int):
                tw = d.textlength(str(qty), font=f_cell)
                d.text((x2 - 8 - tw, y + 4), str(qty), font=f_cell, fill="#" + INK)
            y += cell_h

        if total is not None:
            tw = d.textlength(str(total), font=f_total)
            d.text((x0 + size_w + qty_w - 8 - tw, y + 2), str(total), font=f_total, fill="#" + INK)

    img.save(path)
    return path


if __name__ == "__main__":
    os.makedirs("preview", exist_ok=True)
    build_xlsx()
    for label, blocks in SHEETS:
        p = render_png(label, blocks, f"preview/{label}.png")
        print(p)
    print("готово")
