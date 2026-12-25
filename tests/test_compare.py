import json
import sys
from pathlib import Path

import pytest
from openpyxl import load_workbook

import compare
from pricediff.config import load_supplier

DEMO = Path(__file__).resolve().parent.parent / "demo"


def run_cli(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["compare.py", *map(str, args)])
    return compare.main()


def test_demo_report(tmp_path, monkeypatch):
    out = tmp_path / "r.xlsx"
    assert run_cli(monkeypatch, DEMO / "old.xlsx", DEMO / "new.xlsx", "-o", out) == 0
    wb = load_workbook(out)
    assert wb.sheetnames == ["Сводка", "Новые", "Пропали", "Подорожали", "Подешевели", "Дубли артикулов"]
    assert wb["Новые"].max_row > 1
    assert wb["Подорожали"].max_row > 1


def test_supplier_columns(make_xlsx, tmp_path, monkeypatch):
    header = ("Арт. поставщика", "Номенклатура", "Цена опт")
    old = make_xlsx("old.xlsx", [["X1", "a", 10]], header=header)
    new = make_xlsx("new.xlsx", [["X1", "a", 12]], header=header)
    cfg = tmp_path / "s.json"
    cfg.write_text(json.dumps({"columns": {"article": "Арт. поставщика", "price": "цена опт"}}), encoding="utf-8")
    out = tmp_path / "r.xlsx"
    assert run_cli(monkeypatch, old, new, "-s", cfg, "-o", out) == 0
    assert load_workbook(out)["Подорожали"].max_row == 2


def test_bad_supplier_field(tmp_path):
    cfg = tmp_path / "s.json"
    cfg.write_text('{"columns": {"цвет": "Цвет"}}', encoding="utf-8")
    with pytest.raises(ValueError):
        load_supplier(cfg)


def test_missing_file(monkeypatch, capsys):
    assert run_cli(monkeypatch, "нет.xlsx", "тоже_нет.xlsx") == 1
    assert "нет такого файла" in capsys.readouterr().out


def test_folder_needs_two_files(tmp_path, monkeypatch, capsys):
    assert run_cli(monkeypatch, "--folder", tmp_path) == 1
    assert "минимум два" in capsys.readouterr().out
