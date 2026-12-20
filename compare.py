import argparse
from pathlib import Path

from pricediff.config import load_supplier
from pricediff.diff import compare
from pricediff.reader import read_price
from pricediff.report import write_report


def main():
    parser = argparse.ArgumentParser(description="Сравнивает два прайса поставщика")
    parser.add_argument("old", help="старый прайс .xlsx")
    parser.add_argument("new", help="новый прайс .xlsx")
    parser.add_argument("-o", "--output", help="куда сохранить отчёт")
    parser.add_argument("-s", "--supplier", help="настройки поставщика .json (см. suppliers/example.json)")
    parser.add_argument("--min-percent", type=float, help="не показывать изменения цены меньше N%%")
    args = parser.parse_args()

    settings = load_supplier(args.supplier)
    if args.min_percent is not None:
        settings["min_percent"] = args.min_percent

    old_path, new_path = Path(args.old), Path(args.new)
    output = Path(args.output) if args.output else new_path.with_name(f"отчёт_{new_path.stem}.xlsx")

    old_items = read_price(old_path, settings["columns"], settings["sheet"])
    new_items = read_price(new_path, settings["columns"], settings["sheet"])
    result = compare(old_items, new_items, settings["min_percent"])
    write_report(result, output, old_path.name, new_path.name)

    print(f"Новые: {len(result.added)}, пропали: {len(result.removed)}, "
          f"подорожали: {len(result.up)}, подешевели: {len(result.down)}")
    print(f"Отчёт: {output}")


if __name__ == "__main__":
    main()
