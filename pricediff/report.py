from openpyxl import Workbook


def _sheet(wb, title, header, rows):
    ws = wb.create_sheet(title)
    ws.append(header)
    for row in rows:
        ws.append(row)
    return ws


def _changes(changes):
    return [[c.article, c.name, c.old_price, c.new_price, round(c.delta, 2),
             round(c.percent, 1) if c.percent is not None else None] for c in changes]


def write_report(result, path):
    wb = Workbook()
    wb.remove(wb.active)
    item_header = ["Артикул", "Наименование", "Цена", "Строка в файле"]
    _sheet(wb, "Новые", item_header, [[i.article, i.name, i.price, i.row] for i in result.added])
    _sheet(wb, "Пропали", item_header, [[i.article, i.name, i.price, i.row] for i in result.removed])
    change_header = ["Артикул", "Наименование", "Было", "Стало", "Разница", "%"]
    _sheet(wb, "Подорожали", change_header, _changes(result.up))
    _sheet(wb, "Подешевели", change_header, _changes(result.down))
    _sheet(wb, "Дубли артикулов", ["Файл", "Артикул", "Наименование", "Цена", "Строка в файле"],
           [[f, i.article, i.name, i.price, i.row] for f, i in result.duplicates])
    wb.save(path)
