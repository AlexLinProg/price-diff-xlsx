import json
from pathlib import Path

from .reader import DEFAULT_COLUMNS


def load_supplier(path=None):
    """Настройки под конкретного поставщика. Без файла - стандартные названия столбцов."""
    settings = {"columns": dict(DEFAULT_COLUMNS), "sheet": None, "min_percent": 0.0}
    if not path:
        return settings

    data = json.loads(Path(path).read_text(encoding="utf-8"))
    for field, names in data.get("columns", {}).items():
        if field not in DEFAULT_COLUMNS:
            raise ValueError(f"{path}: непонятный столбец «{field}», можно: {', '.join(DEFAULT_COLUMNS)}")
        settings["columns"][field] = [names] if isinstance(names, str) else list(names)
    settings["sheet"] = data.get("sheet") or None
    settings["min_percent"] = float(data.get("min_percent", 0))
    return settings
