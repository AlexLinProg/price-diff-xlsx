from dataclasses import dataclass, field


@dataclass
class PriceChange:
    article: str
    name: str
    old_price: float
    new_price: float

    @property
    def delta(self):
        return self.new_price - self.old_price

    @property
    def percent(self):
        if not self.old_price:
            return None
        return self.delta / self.old_price * 100


@dataclass
class DiffResult:
    added: list = field(default_factory=list)
    removed: list = field(default_factory=list)
    up: list = field(default_factory=list)
    down: list = field(default_factory=list)
    # (какой файл, Item) - все строки, у которых артикул встречается больше одного раза
    duplicates: list = field(default_factory=list)


def find_duplicates(items):
    counts = {}
    for item in items:
        counts[item.article] = counts.get(item.article, 0) + 1
    return [item for item in items if counts[item.article] > 1]


def index_by_article(items):
    # при дублях берём первую строку, остальные покажем отдельным листом
    result = {}
    for item in items:
        result.setdefault(item.article, item)
    return result


def compare(old_items, new_items, min_percent=0.0):
    """min_percent - изменения цены меньше этого порога (в %) не показываем, чтобы не тонуть в копейках"""
    old = index_by_article(old_items)
    new = index_by_article(new_items)
    res = DiffResult()
    res.duplicates = [("старый", i) for i in find_duplicates(old_items)]
    res.duplicates += [("новый", i) for i in find_duplicates(new_items)]
    res.added = [item for art, item in new.items() if art not in old]
    res.removed = [item for art, item in old.items() if art not in new]

    for art, new_item in new.items():
        old_item = old.get(art)
        if old_item is None or old_item.price is None or new_item.price is None:
            continue
        if round(old_item.price, 2) == round(new_item.price, 2):
            continue
        change = PriceChange(art, new_item.name or old_item.name, old_item.price, new_item.price)
        if change.percent is not None and abs(change.percent) < min_percent:
            continue
        (res.up if change.delta > 0 else res.down).append(change)

    res.up.sort(key=lambda c: c.percent or 0, reverse=True)
    res.down.sort(key=lambda c: c.percent or 0)
    return res
