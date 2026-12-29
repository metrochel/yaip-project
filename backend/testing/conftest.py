"""
Конфигурация тестов для модуля чтения знаний из файла
(factoid_api.create_from_file и связанных функций).

Запуск из корня репозитория:

    backend/.venv/bin/python -m pytest backend/testing

Важно: модули с ORM-моделями (disciplines_api, assets_api, factoid_api)
импортируются до db.create_all(), так как модели регистрируются
в metadata именно при импорте.
"""

import os
import sys

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

import pytest

import disciplines_api  # noqa: F401 — регистрация моделей в metadata
import assets_api  # noqa: F401
import factoid_api  # noqa: F401

from app import app, db
from disciplines_api import Discipline


@pytest.fixture(scope="session")
def _test_database(tmp_path_factory):
    """Перенаправляет БД приложения во временный файл и создаёт таблицы.

    Расширение SQLAlchemy перерегистрируется через db.init_app() —
    при этом движки создаются заново и читают уже обновлённый URL
    (исходный URI в app.py указывает на рабочий db/projdatabase.db).
    """
    tmp = tmp_path_factory.mktemp("factoid_testing")
    assets_dir = tmp / "assets"
    (assets_dir / "md-docs").mkdir(parents=True, exist_ok=True)

    app.extensions.pop("sqlalchemy", None)  # иначе init_app вернётся сразу
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{tmp / 'test.db'}"
    app.config["ASSETS_DIR"] = str(assets_dir)
    db.init_app(app)

    with app.app_context():
        db.create_all()
        yield
        db.session.remove()
        for engine in db.engines.values():
            engine.dispose()


@pytest.fixture()
def ctx(_test_database):
    """App context + очистка всех таблиц после каждого теста."""
    with app.app_context():
        yield
        for table in reversed(db.metadata.sorted_tables):
            db.session.execute(table.delete())
        db.session.commit()


@pytest.fixture()
def discipline_id(ctx):
    """Тестовая дисциплина в БД; её id используется как «легальная» дисциплина."""
    discipline = Discipline("Тестовая дисциплина", "Тестовый преподаватель", "")
    db.session.add(discipline)
    db.session.flush()
    discipline_id = discipline.id
    db.session.commit()
    return discipline_id
