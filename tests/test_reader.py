import pytest

from pricediff.reader import PriceError, norm_article, parse_price, read_price


@pytest.mark.parametrize("value, expected", [
    (100, 100.0),
    (99.9, 99.9),
    ("1 234,50", 1234.5),
    ("1\xa0234,50 руб.", 1234.5),
    ("1.234,5", 1234.5),
    ("по запросу", None),
    ("", None),
    (None, None),
])
def test_parse_price(value, expected):
    assert parse_price(value) == expected


def test_norm_article():
    assert norm_article(123.0) == "123"
    assert norm_article("  ab  12 ") == "AB 12"


def test_header_not_in_first_row(make_xlsx):
    path = make_xlsx("p.xlsx", [["A1", "Гвозди", "10,5"]], header=("Код", "Товар", "Цена, руб."), title_rows=3)
    items = read_price(path)
    assert len(items) == 1
    assert items[0].article == "A1"
    assert items[0].price == 10.5
    assert items[0].row == 5


def test_empty_rows_skipped(make_xlsx):
    path = make_xlsx("p.xlsx", [["A1", "x", 1], [None, "итого", None], ["A2", "y", 2]])
    assert [i.article for i in read_price(path)] == ["A1", "A2"]


def test_no_header(make_xlsx):
    path = make_xlsx("p.xlsx", [["A1", "x", 1]], header=("что-то", "непонятное", "тут"))
    with pytest.raises(PriceError):
        read_price(path)


def test_wrong_sheet(make_xlsx):
    path = make_xlsx("p.xlsx", [["A1", "x", 1]])
    with pytest.raises(PriceError):
        read_price(path, sheet="Нет такого")
