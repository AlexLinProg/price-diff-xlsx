"""Собирает два выдуманных прайса для демо: demo/old.xlsx и demo/new.xlsx.
Фирма, товары и цены придуманы, совпадения случайны."""
import random
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font

GOODS = {
    "Саморез по дереву": (3, ["3,5x25", "3,5x35", "3,5x45", "4,2x55", "4,2x75"]),
    "Дюбель-гвоздь": (6, ["6x40", "6x60", "8x80"]),
    "Сверло по бетону": (90, ["5 мм", "6 мм", "8 мм", "10 мм", "12 мм"]),
    "Шпатлёвка финишная": (450, ["5 кг", "20 кг"]),
    "Грунтовка глубокого проникновения": (380, ["5 л", "10 л"]),
    "Кисть плоская": (70, ["25 мм", "50 мм", "75 мм"]),
    "Валик малярный": (220, ["100 мм", "180 мм", "250 мм"]),
    "Перчатки х/б": (25, ["пара", "упаковка 10 пар"]),
    "Лента малярная": (60, ["19 мм", "38 мм", "50 мм"]),
    "Герметик силиконовый": (260, ["белый", "прозрачный"]),
    "Пена монтажная": (420, ["бытовая", "профессиональная"]),
    "Изолента ПВХ": (45, ["синяя", "чёрная"]),
    "Кабель ВВГнг": (95, ["3x1,5", "3x2,5"]),
    "Розетка накладная": (160, ["одинарная", "двойная"]),
    "Выключатель": (150, ["одноклавишный", "двухклавишный"]),
    "Хомут нейлоновый": (120, ["100 мм", "200 мм", "300 мм"]),
    "Уровень строительный": (650, ["40 см", "60 см", "100 см"]),
    "Рулетка": (280, ["3 м", "5 м", "8 м"]),
    "Нож строительный": (190, ["9 мм", "18 мм"]),
    "Лезвия для ножа": (110, ["9 мм", "18 мм"]),
    "Клей плиточный": (420, ["25 кг"]),
    "Затирка для швов": (210, ["белая", "серая", "бежевая"]),
    "Профиль ПН": (160, ["27x28", "50x40"]),
    "Профиль ПП": (190, ["60x27"]),
    "Гипсокартон": (480, ["9,5 мм", "12,5 мм"]),
}


def make_goods(rnd):
    goods = []
    n = 1000
    for name, (base, variants) in GOODS.items():
        for k, v in enumerate(variants):
            n += rnd.randint(1, 7)
            # чем дальше по списку размер, тем дороже
            price = round(base * (1 + 0.3 * k) * rnd.uniform(0.9, 1.1), 2)
            goods.append([f"ДС-{n}", f"{name} {v}", price])
    return goods


def save(path, title, rows, as_text=False):
    wb = Workbook()
    ws = wb.active
    ws.title = "Прайс"
    ws.append([title])
    ws["A1"].font = Font(bold=True, size=14)
    ws.append(["Цены с НДС. Выдуманный поставщик для примера"])
    ws.append([])
    ws.append(["Код", "Наименование", "Цена, руб."])
    for cell in ws[4]:
        cell.font = Font(bold=True)
    for art, name, price in rows:
        if as_text and price >= 1000:
            # часть цен строкой, как бывает в выгрузках из 1С
            price = f"{price:,.2f}".replace(",", " ").replace(".", ",")
        ws.append([art, name, price])
    ws.column_dimensions["A"].width = 12
    ws.column_dimensions["B"].width = 45
    ws.column_dimensions["C"].width = 14
    wb.save(path)


def main():
    rnd = random.Random(42)
    old = make_goods(rnd)
    new = [row[:] for row in old]

    # что-то сняли с продажи
    for row in rnd.sample(new, 6):
        new.remove(row)
    # цены поехали, в основном вверх
    for row in rnd.sample(new, 18):
        row[2] = round(row[2] * rnd.choice([1.04, 1.07, 1.1, 1.12, 1.18, 0.95, 0.9]), 2)
    # новинки
    for i, name in enumerate(["Саморез кровельный 4,8x35", "Анкерный болт 10x100",
                              "Шуруповёрт аккумуляторный", "Биты PH2 набор 10 шт"]):
        new.append([f"ДС-{2000 + i}", name, round(rnd.uniform(20, 4000), 2)])
    # и ошибка поставщика: один артикул на двух разных товарах
    new.append([new[3][0], "Саморез по дереву 3,5x41", new[3][2]])
    old.append([old[10][0], old[10][1], old[10][2]])

    out = Path(__file__).parent / "demo"
    out.mkdir(exist_ok=True)
    save(out / "old.xlsx", "ООО «Демо-Снаб» - прайс на 1 ноября", old)
    save(out / "new.xlsx", "ООО «Демо-Снаб» - прайс на 1 декабря", new, as_text=True)
    print(f"Готово: {out / 'old.xlsx'}, {out / 'new.xlsx'}")


if __name__ == "__main__":
    main()
