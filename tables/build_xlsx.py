"""Сборка нормальной Excel-таблицы из расшифровки фото склада «В Окопе»."""
from collections import defaultdict

import openpyxl
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from sklad_data import SHEET_2, SHEET_3

# ─────────────────────── палитра ───────────────────────
DARK = "183D45"
H_FILL = PatternFill("solid", fgColor=DARK)
H_FONT = Font(bold=True, color="FFFFFF", size=11)
TITLE_FONT = Font(bold=True, size=16, color=DARK)
SUB_FONT = Font(size=10, italic=True, color="6B7C82")
BOLD = Font(bold=True)
THIN = Side(style="thin", color="C9D6DB")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
BAND = PatternFill("solid", fgColor="EEF4F6")
CENTER = Alignment(horizontal="center", vertical="center")

CAT_FILL = {
    "основное": "DCE9F7",
    "пиксель": "E6DCF7",
    "emp": "F7E0D8",
    "олив": "DFEEDC",
    "кепки": "FBF0CB",
    "прочее": "EDEDED",
}
CAT_RU = {
    "основное": "Основа",
    "пиксель": "Пиксель-принт",
    "emp": "EMP / вышивка",
    "олив": "Олива",
    "кепки": "Кепки · шапки · шарфы",
    "прочее": "Прочее",
}

SHEETS = [("3.0", SHEET_3), ("2.0", SHEET_2)]


def block_qty(items):
    """Сумма по позициям; None-ячейки (пустые на фото) не считаются."""
    return sum(v for _, v in items if isinstance(v, int))


def build():
    wb = openpyxl.Workbook()

    # ─────────── лист 1: Сводка ───────────
    ws = wb.active
    ws.title = "Сводка"
    ws.sheet_view.showGridLines = False
    ws["A1"] = "Склад «В Окопе» — сводка"
    ws["A1"].font = TITLE_FONT
    ws["A2"] = ("Расшифровано с фотографий Excel (листы «3.0» и «2.0»). "
                "Количество пересчитано по позициям, итог из файла — для сверки.")
    ws["A2"].font = SUB_FONT

    headers = ["Лист", "Блок", "Категория", "Позиций",
               "Кол-во по позициям", "Итог в файле", "Разница", "Статус"]
    ws.append([])
    ws.append(headers)
    hrow = ws.max_row
    for c in range(1, len(headers) + 1):
        cell = ws.cell(row=hrow, column=c)
        cell.fill, cell.font, cell.border = H_FILL, H_FONT, BORDER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[hrow].height = 34

    grand_qty = 0
    r = 0
    for label, blocks in SHEETS:
        for name, cat, items, total in blocks:
            r += 1
            qty = block_qty(items)
            grand_qty += qty
            if total is None:
                status, diff = "итог не указан", None
            else:
                diff = qty - total
                status = "сходится" if diff == 0 else f"разница {diff:+d}"

            ws.append([label, name, CAT_RU[cat], len(items), qty,
                       total if total is not None else "—",
                       diff if diff is not None else "—", status])
            row = ws.max_row
            for c in range(1, len(headers) + 1):
                cell = ws.cell(row=row, column=c)
                cell.border = BORDER
                if r % 2 == 0:
                    cell.fill = BAND
            ws.cell(row=row, column=3).fill = PatternFill("solid", fgColor=CAT_FILL[cat])
            for c in (1, 4, 5, 6, 7, 8):
                ws.cell(row=row, column=c).alignment = CENTER

    last_data = ws.max_row
    ws.append([])
    trow = ws.max_row + 1
    ws.cell(row=trow, column=2, value="ИТОГО единиц").font = Font(bold=True, size=12)
    ws.cell(row=trow, column=5, value=grand_qty).font = Font(bold=True, size=12)
    ws.cell(row=trow, column=5).alignment = CENTER

    ws.freeze_panes = f"C{hrow + 1}"
    ws.auto_filter.ref = f"A{hrow}:H{last_data}"
    for i, w in enumerate([7, 30, 22, 9, 18, 13, 10, 17], start=1):
        ws.column_dimensions[get_column_letter(i)].width = w

    rng = f"H{hrow + 1}:H{last_data}"
    ws.conditional_formatting.add(rng, FormulaRule(
        formula=[f'EXACT($H{hrow + 1},"сходится")'],
        fill=PatternFill("solid", fgColor="D8F0DC")))
    ws.conditional_formatting.add(rng, FormulaRule(
        formula=[f'ISNUMBER(SEARCH("разница",$H{hrow + 1}))'],
        fill=PatternFill("solid", fgColor="FFD9D9")))
    ws.conditional_formatting.add(rng, FormulaRule(
        formula=[f'EXACT($H{hrow + 1},"итог не указан")'],
        fill=PatternFill("solid", fgColor="FFF0CE")))

    # ─────────── лист 2: Позиции ───────────
    ws2 = wb.create_sheet("Позиции")
    ws2.sheet_view.showGridLines = False
    ws2["A1"] = "Все позиции построчно"
    ws2["A1"].font = TITLE_FONT
    ws2["A2"] = "Плоский список: удобно фильтровать по блоку, категории, размеру."
    ws2["A2"].font = SUB_FONT

    h2 = ["Лист", "Блок", "Категория", "Размер", "Кол-во"]
    ws2.append([])
    ws2.append(h2)
    hr2 = ws2.max_row
    for c in range(1, len(h2) + 1):
        cell = ws2.cell(row=hr2, column=c)
        cell.fill, cell.font, cell.border = H_FILL, H_FONT, BORDER
        cell.alignment = CENTER

    r = 0
    for label, blocks in SHEETS:
        for name, cat, items, total in blocks:
            for size, qty in items:
                r += 1
                ws2.append([label, name, CAT_RU[cat],
                            size if size else "—",
                            qty if isinstance(qty, int) else "—"])
                row = ws2.max_row
                for c in range(1, len(h2) + 1):
                    cell = ws2.cell(row=row, column=c)
                    cell.border = BORDER
                    if r % 2 == 0:
                        cell.fill = BAND
                ws2.cell(row=row, column=3).fill = PatternFill("solid", fgColor=CAT_FILL[cat])
                for c in (1, 4, 5):
                    ws2.cell(row=row, column=c).alignment = CENTER

    ws2.freeze_panes = f"A{hr2 + 1}"
    ws2.auto_filter.ref = f"A{hr2}:E{ws2.max_row}"
    for i, w in enumerate([7, 30, 22, 11, 10], start=1):
        ws2.column_dimensions[get_column_letter(i)].width = w
    ws2.conditional_formatting.add(f"E{hr2+1}:E{ws2.max_row}", FormulaRule(
        formula=[f'EXACT($E{hr2+1},"—")'], fill=PatternFill("solid", fgColor="FFF0CE")))

    # ─────────── лист 3: По размерам ───────────
    ws3 = wb.create_sheet("По размерам")
    ws3.sheet_view.showGridLines = False
    ws3["A1"] = "Итоги по размерам"
    ws3["A1"].font = TITLE_FONT
    ws3["A2"] = "Сумма по всем блокам сразу — сколько единиц каждого размера на складе."
    ws3["A2"].font = SUB_FONT

    size_tot = defaultdict(int)
    for _, blocks in SHEETS:
        for name, cat, items, total in blocks:
            for size, qty in items:
                if size and isinstance(qty, int):
                    size_tot[size] += qty

    def skey(s):
        p = s.replace("-", "/").split("/")
        try:
            return (0, tuple(int(x) for x in p))
        except ValueError:
            return (1, (s,))

    ws3.append([])
    ws3.append(["Размер", "Кол-во"])
    hr3 = ws3.max_row
    for c in (1, 2):
        cell = ws3.cell(row=hr3, column=c)
        cell.fill, cell.font, cell.border = H_FILL, H_FONT, BORDER
        cell.alignment = CENTER

    for i, size in enumerate(sorted(size_tot, key=skey), start=1):
        ws3.append([size, size_tot[size]])
        row = ws3.max_row
        for c in (1, 2):
            cell = ws3.cell(row=row, column=c)
            cell.border = BORDER
            cell.alignment = CENTER
            if i % 2 == 0:
                cell.fill = BAND

    row = ws3.max_row + 1
    ws3.cell(row=row, column=1, value="ВСЕГО").font = BOLD
    ws3.cell(row=row, column=1).alignment = CENTER
    ws3.cell(row=row, column=2, value=sum(size_tot.values())).font = BOLD
    ws3.cell(row=row, column=2).alignment = CENTER
    ws3.column_dimensions["A"].width = 14
    ws3.column_dimensions["B"].width = 14
    ws3.freeze_panes = f"A{hr3 + 1}"

    # ─────────── лист 4: Проверить ───────────
    ws4 = wb.create_sheet("Проверить")
    ws4.sheet_view.showGridLines = False
    ws4["A1"] = "Что стоит перепроверить"
    ws4["A1"].font = TITLE_FONT
    ws4["A2"] = "Список собран по ходу расшифровки фото."
    ws4["A2"].font = SUB_FONT

    ok_blocks = []
    bad_blocks = []
    no_total = []
    for label, blocks in SHEETS:
        for name, cat, items, total in blocks:
            q = block_qty(items)
            if total is None:
                no_total.append(f"{name} ({label})")
            elif q == total:
                ok_blocks.append(f"{name} — {total}")
            else:
                bad_blocks.append(f"{name} ({label}): видно {q} из {total}")

    notes = [
        ("Как читать «—»",
         "Прочерк означает «на фото клетка пустая или цифра не читается». Это не ноль: "
         "возможно, размер закончился, а возможно — цифра не попала в кадр."),
        ("Блоки, которые сошлись полностью",
         "Сумма позиций равна итогу из файла, значит расшифрованы целиком: "
         + "; ".join(ok_blocks) + "."),
        ("Блоки с расхождением",
         "Сумма по видимым строкам меньше итога — блок обрезан краем фотографии или "
         "часть цифр не читается. Сверьте с оригиналом: " + "; ".join(bad_blocks) + "."),
        ("Блоки без итога",
         "В исходнике не указан итог, поэтому сверять не с чем: "
         + ", ".join(no_total) + "."),
        ("Крупные блоки",
         "Самые большие по количеству: ФЛИС 3.0, кофта 3.0, ЛЕТО 2,1, кепки с лапшой. "
         "Их стоит проверить в первую очередь, если данные пойдут в закупку."),
        ("Размеры 66/5, 68/5, 68/6, 64/5",
         "Встречаются только в блоках «кофты 3,1» и «ЛЕТО 2,1». Обычно размеры идут до 62, "
         "так что стоит глянуть, не опечатка ли это в исходном файле."),
    ]
    ws4.append([])
    ws4.append(["Пункт", "Комментарий"])
    hr4 = ws4.max_row
    for c in (1, 2):
        cell = ws4.cell(row=hr4, column=c)
        cell.fill, cell.font, cell.border = H_FILL, H_FONT, BORDER
        cell.alignment = CENTER

    for name, text in notes:
        ws4.append([name, text])
        row = ws4.max_row
        a = ws4.cell(row=row, column=1)
        b = ws4.cell(row=row, column=2)
        a.font, a.border = BOLD, BORDER
        a.alignment = Alignment(vertical="top", wrap_text=True)
        b.border = BORDER
        b.alignment = Alignment(wrap_text=True, vertical="top")
        ws4.row_dimensions[row].height = 52
    ws4.column_dimensions["A"].width = 32
    ws4.column_dimensions["B"].width = 100

    wb.save("Sklad_V_Okope_svodka.xlsx")
    return grand_qty


if __name__ == "__main__":
    total = build()
    print(f"готово, единиц всего: {total}")
