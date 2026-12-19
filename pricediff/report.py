from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

HEADER_FILL = PatternFill("solid", fgColor="DDEBF7")
UP_FILL = PatternFill("solid", fgColor="F8CBAD")
DOWN_FILL = PatternFill("solid", fgColor="C6EFCE")
MONEY = "#,##0.00"


def _sheet(wb, title, header, rows, money_cols=(), fill=None):
    ws = wb.create_sheet(title)
    ws.append(header)
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.fill = HEADER_FILL
    for row in rows:
        ws.append(row)
    ws.freeze_panes = "A2"
    if ws.max_row > 1:
        ws.auto_filter.ref = ws.dimensions

    for col in money_cols:
        for (cell,) in ws.iter_rows(min_row=2, min_col=col, max_col=col):
            cell.number_format = MONEY
    if fill:
        for row in ws.iter_rows(min_row=2):
            row[-1].fill = fill

    # ширина по самому длинному значению, но без фанатизма
    for idx, column in enumerate(ws.columns, start=1):
        longest = max(len(str(c.value)) if c.value is not None else 0 for c in column)
        ws.column_dimensions[get_column_letter(idx)].width = min(max(longest + 2, 10), 60)
    return ws


def _changes(changes):
    return [[c.article, c.name, c.old_price, c.new_price, round(c.delta, 2),
             round(c.percent, 1) if c.percent is not None else None] for c in changes]


def _summary(wb, result, old_name, new_name):
    ws = wb.active
    ws.title = "Сводка"
    rows = [
        ("Старый прайс", old_name or ""),
        ("Новый прайс", new_name or ""),
        ("Сравнено", datetime.now().strftime("%d.%m.%Y %H:%M")),
        (),
        ("Новые товары", len(result.added)),
        ("Пропали", len(result.removed)),
        ("Подорожали", len(result.up)),
        ("Подешевели", len(result.down)),
        ("Строк с дублями артикулов", len(result.duplicates)),
    ]
    for row in rows:
        ws.append(row)
    for (cell,) in ws.iter_rows(min_col=1, max_col=1):
        cell.font = Font(bold=True)
    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 40


def write_report(result, path, old_name=None, new_name=None):
    wb = Workbook()
    _summary(wb, result, old_name, new_name)
    item_header = ["Артикул", "Наименование", "Цена", "Строка в файле"]
    _sheet(wb, "Новые", item_header, [[i.article, i.name, i.price, i.row] for i in result.added],
           money_cols=(3,))
    _sheet(wb, "Пропали", item_header, [[i.article, i.name, i.price, i.row] for i in result.removed],
           money_cols=(3,))
    change_header = ["Артикул", "Наименование", "Было", "Стало", "Разница", "%"]
    _sheet(wb, "Подорожали", change_header, _changes(result.up), money_cols=(3, 4, 5), fill=UP_FILL)
    _sheet(wb, "Подешевели", change_header, _changes(result.down), money_cols=(3, 4, 5), fill=DOWN_FILL)
    _sheet(wb, "Дубли артикулов", ["Файл", "Артикул", "Наименование", "Цена", "Строка в файле"],
           [[f, i.article, i.name, i.price, i.row] for f, i in result.duplicates], money_cols=(4,))
    wb.save(path)
