from dataclasses import dataclass

from openpyxl import load_workbook


@dataclass
class Item:
    article: str
    name: str
    price: float | None
    row: int


def read_price(path):
    # пока что жёстко: A - артикул, B - название, C - цена, заголовок в первой строке
    wb = load_workbook(path, read_only=True, data_only=True)
    ws = wb.active
    items = []
    for i, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if not row or row[0] is None:
            continue
        items.append(Item(str(row[0]).strip(), str(row[1] or "").strip(), row[2], i))
    wb.close()
    return items
