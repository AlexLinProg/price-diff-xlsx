from dataclasses import dataclass, field


@dataclass
class DiffResult:
    added: list = field(default_factory=list)
    removed: list = field(default_factory=list)


def index_by_article(items):
    result = {}
    for item in items:
        result.setdefault(item.article, item)
    return result


def compare(old_items, new_items):
    old = index_by_article(old_items)
    new = index_by_article(new_items)
    res = DiffResult()
    res.added = [item for art, item in new.items() if art not in old]
    res.removed = [item for art, item in old.items() if art not in new]
    return res
