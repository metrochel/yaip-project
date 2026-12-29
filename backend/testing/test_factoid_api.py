"""Тесты чтения знаний из файла: factoid_api.create_from_file
и все функции, связанные с ним.

Функции process_factoid/insert_links/wikilinks_to_md_links/fix_images
и др. проверяются через публичный create_from_file, плюс отдельно
проверяются чистые хелперы (без обращения к БД).
"""

import os

import pytest

import factoid_api
from app import app, db
from assets_api import Asset
from common import (
    FACTOID_TYPE_DEFINITION,
    FACTOID_TYPE_OTHER,
    FACTOID_TYPE_THEOREM,
)


# Документ с двумя модулями: в фактоидах есть перекрёстные ссылки
# в стиле wikilink и вставка изображения.
FILE_CONTENT = """# Модуль 1

#### Определение 1. Клетка

Клетка — основная единица живых организмов. См. [[Модуль 2 *Теорема* Дерево|дерево]].

# Модуль 2

#### Теорема 2. Дерево

Дерево — ациклический граф. Клетка здесь упоминается.

Рисунок: ![[images/tree.png]]
"""


def test_create_from_file(ctx, discipline_id):
    """create_from_file: парсинг, вставка знаний, их контента,
    создание ссылок между ними, фиксация изображений и md-документа."""
    ids, images = factoid_api.create_from_file("notes.md", FILE_CONTENT, discipline_id)

    assert len(ids) == 2
    assert images == ["tree.png"]

    factoids = db.session.execute(db.select(factoid_api.Factoid)).scalars().all()
    by_name = {f.name: f for f in factoids}
    assert set(by_name) == {"Клетка", "Дерево"}

    cell = by_name["Клетка"]
    tree = by_name["Дерево"]

    # Распознаны модули и типы.
    assert cell.type == FACTOID_TYPE_DEFINITION
    assert cell.module == 1
    assert tree.type == FACTOID_TYPE_THEOREM
    assert tree.module == 2

    # Контент первого знания: wikilink [[Модуль 2 *Теорема* Дерево|дерево]]
    # заменён на markdown-ссылку на знание "Дерево".
    assert cell.content == (
        "Клетка — основная единица живых организмов. "
        f"См. [дерево](/factoid/{tree.id})."
    )

    # Контент второго знания: упоминание "Клетка" превращено в ссылку,
    # изображение ![[images/tree.png]] — в markdown.
    assert f"[Клетка](/factoid/{cell.id})" in tree.content
    assert "![tree.png](/assets/images/tree.png)" in tree.content

    # Ссылки созданы в обе стороны.
    links = db.session.execute(db.select(factoid_api.FactoidLink)).scalars().all()
    assert {(link.source, link.target) for link in links} == {
        (cell.id, tree.id),
        (tree.id, cell.id),
    }

    # Зафиксированы ассеты: изображение и md-документ исходного файла.
    assets = db.session.execute(db.select(Asset)).scalars().all()
    assert {(a.name, a.type) for a in assets} == {
        ("tree.png", "image"),
        ("notes.md", "md-doc"),
    }

    # Сам markdown-документ сохранён на диске.
    md_path = os.path.join(app.config["ASSETS_DIR"], "md-docs", "notes.md")
    assert os.path.exists(md_path)
    with open(md_path, encoding="utf-8") as f:
        assert f.read() == FILE_CONTENT


def test_create_from_file_unknown_discipline(ctx):
    """Дисциплина не проверяется: знания создаются даже для несуществующей.
    Это документирует текущее поведение (валидация только в create_factoid)."""
    ids, _ = factoid_api.create_from_file("notes.md", FILE_CONTENT, 999)
    assert len(ids) == 2
    factoids = db.session.execute(db.select(factoid_api.Factoid)).scalars().all()
    assert all(f.discipline == 999 for f in factoids)


def test_create_factoid_unknown_discipline(ctx):
    """create_factoid возвращает -1, если дисциплина не найдена."""
    assert factoid_api.create_factoid("Множество", 999, 1, "Множество — набор элементов.") == -1


# @pytest.mark.xfail(
#     strict=True,
#     reason=(
#         "Баг в create_factoid: вызов db.session.begin() происходит после "
#         "собственного SELECT (проверка дисциплины), который уже автоматически "
#         "начал транзакцию (SQLAlchemy 2.x) - InvalidRequestError. "
#         "Тест будет падать как XPASS после исправления - тогда mark убрать."
#     ),
# )
def test_create_factoid_valid_discipline(ctx, discipline_id):
    factoid_id = factoid_api.create_factoid(
        "Множество", discipline_id, 1, "Множество - набор элементов."
    )
    assert factoid_id > 0


# --- Чистые хелперы process_factoid (без обращения к БД) ---

CACHE_TWO_FACTOIDS = {
    "factoid-names": [(1, "клетка"), (2, "дерево")],
    "max-link-words": 1,
}


def test_insert_links():
    """insert_links: упоминание другого фактоида превращается в ссылку,
    ссылка на самого себя пропускается."""
    content, links = factoid_api.insert_links(
        2, "Дерево — ациклический граф. Клетка здесь упоминается.", CACHE_TWO_FACTOIDS, set()
    )
    assert content == (
        "Дерево — ациклический граф. [Клетка](/factoid/1) здесь упоминается."
    )
    assert links == {1}


def test_wikilinks_to_md_links():
    """wikilinks_to_md_links: адрес вида 'префикс *...* имя' сопоставляется
    с известными фактоидами; неизвестный — заменяется просто текстом."""
    # Резолвится: имя "Клетка" из адреса найдено в кэше.
    content, links = factoid_api.wikilinks_to_md_links(
        "См. [[Модуль 1 *Определение* Клетка|клетку]].", CACHE_TWO_FACTOIDS
    )
    assert content == "См. [клетку](/factoid/1)."
    assert links == {1}

    # Не резолвится: фактоид с таким именем не найден.
    content, links = factoid_api.wikilinks_to_md_links("См. [[Несуществующее|слово]].", CACHE_TWO_FACTOIDS)
    assert content == "См. слово."
    assert links == set()

    # Без символа перед [[ совпадения нет: finditer требует [^!] перед скобками.
    content, links = factoid_api.wikilinks_to_md_links(
        "[[Модуль 1 *Определение* Клетка|клетку]]", CACHE_TWO_FACTOIDS
    )
    assert content == "[[Модуль 1 *Определение* Клетка|клетку]]"
    assert links == set()


def test_process_factoid():
    """process_factoid: полная цепочка для одного фактоида —
    ссылки, формулы, таблицы, изображения."""
    content, links, images = factoid_api.process_factoid(
        2, "Дерево — ациклический граф. Клетка здесь. ![[images/tree.png]]", CACHE_TWO_FACTOIDS
    )
    assert content == (
        "Дерево — ациклический граф. [Клетка](/factoid/1) здесь. "
        "![tree.png](/assets/images/tree.png)"
    )
    assert links == {1}
    assert images == ["tree.png"]


def test_text_fixes():
    """Хелперы форматирования: таблицы/цитаты отделяются пустой строкой,
    изображения переписываются в markdown."""
    # Корректные математические блоки не ломаются.
    math = "Формула:\n\n$$\nE = mc^2\n$$\n\nКонец."
    assert factoid_api.fix_math_expressions(math) == math

    # Таблица отделяется от предыдущего текста пустой строкой.
    table = "Обычная строка\n| x | y |\n|---|---|\n| a | b |"
    assert factoid_api.fix_tables(table) == (
        "Обычная строка\n\n| x | y |\n|---|---|\n| a | b |"
    )

    # Цитата отделяется от окружающего текста пустыми строками.
    quote = "До\n> цитата\n> вторая строка\nПосле"
    assert factoid_api.fix_blockquotes(quote) == (
        "\nДо\n> цитата\n> вторая строка\n\nПосле"
    )

    # Изображения: ![[путь]] -> markdown, пробелы -> _, .excalidraw -> .svg.
    content, images = factoid_api.fix_images(
        "Рисунок: ![[images/my tree.png]] и ![[drawing.excalidraw]]."
    )
    assert content == (
        "Рисунок: ![my_tree.png](/assets/images/my_tree.png) "
        "и ![drawing.excalidraw.svg](/assets/images/drawing.excalidraw.svg)."
    )
    assert images == {"my tree.png", "drawing.excalidraw.svg"}
