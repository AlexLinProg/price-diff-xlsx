import sys
from pathlib import Path

import pytest
from openpyxl import Workbook

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture
def make_xlsx(tmp_path):
    def make(name, rows, header=("Артикул", "Наименование", "Цена"), title_rows=0):
        wb = Workbook()
        ws = wb.active
        for i in range(title_rows):
            ws.append([f"какая-то шапка {i}"])
        ws.append(list(header))
        for row in rows:
            ws.append(list(row))
        path = tmp_path / name
        wb.save(path)
        return path
    return make
