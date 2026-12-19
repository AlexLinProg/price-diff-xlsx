import argparse
from pathlib import Path

from pricediff.diff import compare
from pricediff.reader import read_price
from pricediff.report import write_report


def main():
    parser = argparse.ArgumentParser(description="Сравнивает два прайса поставщика")
    parser.add_argument("old", help="старый прайс .xlsx")
    parser.add_argument("new", help="новый прайс .xlsx")
    parser.add_argument("-o", "--output", help="куда сохранить отчёт")
    args = parser.parse_args()

    old_path, new_path = Path(args.old), Path(args.new)
    output = Path(args.output) if args.output else new_path.with_name(f"отчёт_{new_path.stem}.xlsx")

    result = compare(read_price(old_path), read_price(new_path))
    write_report(result, output, old_path.name, new_path.name)

    print(f"Новые: {len(result.added)}, пропали: {len(result.removed)}, "
          f"подорожали: {len(result.up)}, подешевели: {len(result.down)}")
    print(f"Отчёт: {output}")


if __name__ == "__main__":
    main()
