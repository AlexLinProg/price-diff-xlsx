import re
from dataclasses import dataclass

from openpyxl import load_workbook

# как обычно называют столбцы в прайсах, сравниваем без регистра
DEFAULT_COLUMNS = {
    "article": ["артикул", "арт.", "код", "код товара", "sku"],
    "name": ["наименование", "название", "товар", "номенклатура"],
    "price": ["цена", "цена, руб", "цена, руб.", "опт", "оптовая цена", "price"],
}

HEADER_SEARCH_ROWS = 30


class PriceError(Exception):
    pass


@dataclass
class Item:
    article: str
    name: str
    price: float | None
    row: int


def parse_price(value):
    """1 234,50 / "1234.5 руб." / 1234.5 -> 1234.5, мусор -> None"""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).replace("\xa0", "").replace(" ", "")
    text = text.replace(",", ".")
    # точка от «руб.» в конце тоже не нужна
    text = re.sub(r"[^0-9.\-]", "", text).strip(".")
    # если точек несколько, то первые были разделителями тысяч
    if text.count(".") > 1:
        head, _, tail = text.rpartition(".")
        text = head.replace(".", "") + "." + tail
    try:
        return float(text)
    except ValueError:
        return None


def norm_article(value):
    # excel любит превращать 00123 в 123.0, хотя бы .0 уберём
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return " ".join(str(value).split()).upper()


def _norm(text):
    return " ".join(str(text).lower().replace("ё", "е").split())


def find_header(rows, columns):
    """Ищет строку заголовков в первых строках листа. Возвращает (номер строки, {поле: индекс столбца})."""
    for row_num, row in enumerate(rows, start=1):
        if row_num > HEADER_SEARCH_ROWS:
            break
        cells = [_norm(c) if c is not None else "" for c in row]
        found = {}
        for field, names in columns.items():
            names = [_norm(n) for n in names]
            for idx, cell in enumerate(cells):
                if cell in names:
                    found[field] = idx
                    break
        if "article" in found and "price" in found:
            return row_num, found
    return None, {}


def read_price(path, columns=None, sheet=None):
    columns = columns or DEFAULT_COLUMNS
    wb = load_workbook(path, read_only=True, data_only=True)
    if sheet:
        if sheet not in wb.sheetnames:
            wb.close()
            raise PriceError(f"{path}: нет листа «{sheet}», есть: {', '.join(wb.sheetnames)}")
        ws = wb[sheet]
    else:
        ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    wb.close()

    header_row, cols = find_header(rows, columns)
    if header_row is None:
        raise PriceError(f"{path}: не нашёл строку с заголовками (артикул и цена)")

    items = []
    for row_num, row in enumerate(rows[header_row:], start=header_row + 1):
        def cell(field):
            idx = cols.get(field)
            if idx is None or idx >= len(row):
                return None
            return row[idx]

        article = cell("article")
        if article is None or str(article).strip() == "":
            continue
        items.append(Item(
            article=norm_article(article),
            name=str(cell("name") or "").strip(),
            price=parse_price(cell("price")),
            row=row_num,
        ))
    return items
