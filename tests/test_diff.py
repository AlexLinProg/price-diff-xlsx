from pricediff.diff import compare
from pricediff.reader import Item


def item(art, price, name="товар", row=2):
    return Item(art, name, price, row)


def test_added_and_removed():
    res = compare([item("A", 10), item("B", 20)], [item("B", 20), item("C", 30)])
    assert [i.article for i in res.added] == ["C"]
    assert [i.article for i in res.removed] == ["A"]
    assert res.up == [] and res.down == []


def test_price_up_and_down():
    res = compare([item("A", 100), item("B", 100), item("C", 100)],
                  [item("A", 110), item("B", 95), item("C", 100)])
    assert [(c.article, round(c.percent)) for c in res.up] == [("A", 10)]
    assert [(c.article, round(c.percent)) for c in res.down] == [("B", -5)]


def test_min_percent():
    res = compare([item("A", 100), item("B", 100)], [item("A", 100.5), item("B", 120)], min_percent=1)
    assert [c.article for c in res.up] == ["B"]


def test_no_price_is_not_a_change():
    res = compare([item("A", None)], [item("A", 50)])
    assert res.up == [] and res.down == []


def test_up_sorted_by_percent():
    res = compare([item("A", 100), item("B", 100)], [item("A", 105), item("B", 150)])
    assert [c.article for c in res.up] == ["B", "A"]


def test_duplicates():
    res = compare([item("A", 1, row=2), item("A", 2, row=3), item("B", 1)], [item("B", 1, row=2), item("B", 1, row=9)])
    assert [(f, i.row) for f, i in res.duplicates] == [("старый", 2), ("старый", 3), ("новый", 2), ("новый", 9)]
    # при дублях сравниваем по первой строке
    assert res.up == [] and res.down == []
