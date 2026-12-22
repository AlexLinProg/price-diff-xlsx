import argparse
import json
import sys
import zipfile
from pathlib import Path

from openpyxl.utils.exceptions import InvalidFileException

from pricediff.config import load_supplier
from pricediff.diff import compare
from pricediff.reader import PriceError, read_price
from pricediff.report import write_report

HERE = Path(__file__).resolve().parent
DEFAULT_FOLDER = HERE / "прайсы"
# если положить настройки сюда, они подхватятся без -s (так удобно отдавать клиенту)
DEFAULT_SUPPLIER = HERE / "supplier.json"


def is_price_file(p):
    return (p.suffix.lower() in (".xlsx", ".xlsm") and not p.name.startswith("~$")
            and not p.name.lower().startswith(("отчёт", "отчет", "report")))


def two_latest(folder):
    files = sorted((p for p in folder.iterdir() if is_price_file(p)), key=lambda p: p.stat().st_mtime)
    if len(files) < 2:
        raise PriceError(f"в папке {folder} нужно минимум два прайса .xlsx, сейчас {len(files)}")
    return files[-2], files[-1]


def by_date(a, b):
    # при перетаскивании на кнопку порядок файлов не угадаешь, поэтому старый - тот, что раньше изменён
    return (a, b) if a.stat().st_mtime <= b.stat().st_mtime else (b, a)


def pick_files(args):
    if args.folder is not None:
        folder = Path(args.folder) if args.folder else DEFAULT_FOLDER
        if not folder.is_dir():
            folder.mkdir(parents=True, exist_ok=True)
            raise PriceError(f"положите два прайса в папку {folder} и запустите ещё раз")
        return two_latest(folder)
    if not args.old or not args.new:
        raise PriceError("укажите два файла (старый и новый) или --folder")
    old_path, new_path = Path(args.old), Path(args.new)
    for p in (old_path, new_path):
        if not p.exists():
            raise PriceError(f"нет такого файла: {p}")
    if args.by_date:
        old_path, new_path = by_date(old_path, new_path)
    return old_path, new_path


def run(args):
    supplier = args.supplier or (DEFAULT_SUPPLIER if DEFAULT_SUPPLIER.exists() else None)
    settings = load_supplier(supplier)
    if args.min_percent is not None:
        settings["min_percent"] = args.min_percent

    old_path, new_path = pick_files(args)
    for p in (old_path, new_path):
        if p.suffix.lower() not in (".xlsx", ".xlsm"):
            raise PriceError(f"{p.name}: нужен файл .xlsx (старый .xls можно пересохранить в Excel)")

    output = Path(args.output) if args.output else new_path.with_name(f"отчёт_{new_path.stem}.xlsx")

    old_items = read_price(old_path, settings["columns"], settings["sheet"])
    new_items = read_price(new_path, settings["columns"], settings["sheet"])
    result = compare(old_items, new_items, settings["min_percent"])
    write_report(result, output, old_path.name, new_path.name)

    print(f"Старый: {old_path.name} ({len(old_items)} строк)")
    print(f"Новый:  {new_path.name} ({len(new_items)} строк)")
    print(f"Новые: {len(result.added)}, пропали: {len(result.removed)}, "
          f"подорожали: {len(result.up)}, подешевели: {len(result.down)}")
    if result.duplicates:
        print(f"Внимание: строк с повторяющимися артикулами - {len(result.duplicates)}, см. лист «Дубли артикулов»")
    print(f"Отчёт: {output}")


def main():
    parser = argparse.ArgumentParser(description="Сравнивает два прайса поставщика")
    parser.add_argument("old", nargs="?", help="старый прайс .xlsx")
    parser.add_argument("new", nargs="?", help="новый прайс .xlsx")
    parser.add_argument("-f", "--folder", nargs="?", const="",
                        help="взять два самых свежих прайса из папки (по умолчанию «прайсы» рядом со скриптом)")
    parser.add_argument("--by-date", action="store_true", help="старым считать файл, который изменён раньше")
    parser.add_argument("-o", "--output", help="куда сохранить отчёт")
    parser.add_argument("-s", "--supplier", help="настройки поставщика .json (см. suppliers/example.json)")
    parser.add_argument("--min-percent", type=float, help="не показывать изменения цены меньше N%%")
    args = parser.parse_args()

    try:
        run(args)
    except PriceError as e:
        print(f"Ошибка: {e}")
        return 1
    except PermissionError as e:
        print(f"Не получается записать или открыть файл: {e.filename}. Может, он открыт в Excel? Закройте и повторите")
        return 1
    except (zipfile.BadZipFile, InvalidFileException):
        print("Ошибка: один из файлов не похож на xlsx, может он повреждён или это другой формат")
        return 1
    except (json.JSONDecodeError, ValueError) as e:
        print(f"Ошибка в настройках поставщика: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
