"""Тесты для функций разбора текста знаний (file_parsing).

Все функции здесь чистые: не требуют БД и работают на обычном тексте.
"""

import file_parsing as fp
from common import (
    FACTOID_TYPE_DEFINITION,
    FACTOID_TYPE_OTHER,
    FACTOID_TYPE_THEOREM,
)


def test_get_heading_level():
    assert fp.get_heading_level("# Заголовок") == 1
    assert fp.get_heading_level("## Подзаголовок") == 2
    assert fp.get_heading_level("#### Термин") == 4
    # Обычная строка — «заголовок» максимального уровня.
    assert fp.get_heading_level("Обычная строка") == 1000


def test_find_factoid_chunks():
    content = (
        "# Модуль 1\n"
        "\n"
        "#### Определение 1. Клетка\n"
        "\n"
        "Тело — основа живых организмов.\n"
        "\n"
        "# Модуль 2\n"
        "\n"
        "#### Теорема 2. Дерево\n"
        "\n"
        "Ациклический граф.\n"
        "\n"
        "#### Лемма 3. Лемма о сумме"
    )
    chunks = fp.find_factoid_chunks(content)
    print(chunks)
    assert chunks == [
        ("Клетка", 1, "Тело — основа живых организмов.", FACTOID_TYPE_DEFINITION),
        ("Дерево", 2, "Ациклический граф.", FACTOID_TYPE_THEOREM),
        # Заголовок в конце файла — фактоид без содержимого и без типа.
        ("Лемма о сумме", 2, "", FACTOID_TYPE_OTHER),
    ]


def test_transform_name():
    # Слово из падежа приводится к начальной форме, прилагательное согласуется.
    assert fp.transform_name("клетчатку", "") == "Клетчатка"
    assert fp.transform_name("общая клетка", "") == "Общая клетка"


def test_fix_factoid_names():
    # Если в заголовке нет имени — оно берётся из первого курсивного слова тела.
    chunks = [(None, 1, "Изучаем *клетчатку*.", FACTOID_TYPE_OTHER)]
    fixed = fp.fix_factoid_names(chunks)
    assert fixed[0][0] == "Клетчатка"

    # Существующие имена не трогаются.
    named = [("Клетка", 1, "Тело.", FACTOID_TYPE_DEFINITION)]
    assert fp.fix_factoid_names(named) == named


def test_parse_file():
    content = (
        "# Модуль 1\n"
        "\n"
        "#### Определение 1. Клетка\n"
        "\n"
        "Тело — основа живых организмов.\n"
        "\n"
        "#### \n"
        "\n"
        "Изучаем *клетчатку*."
    )
    assert fp.parse_file(content) == [
        ("Клетка", 1, "Тело — основа живых организмов.", FACTOID_TYPE_DEFINITION),
        ("Клетчатка", 1, "Изучаем *клетчатку*.", FACTOID_TYPE_OTHER),
    ]
