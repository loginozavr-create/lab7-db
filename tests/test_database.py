"""Модульные тесты для работы с SQLite, JOIN, SQLAlchemy и миграциями Alembic."""

import os
import sqlite3
import tempfile
import unittest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker

from src.sqlite_ops import (
    create_tables,
    insert_user,
    insert_order,
    get_users_with_orders_join,
)
from src.sqlalchemy_model import Base, Product, ProductRepository


class TestDatabaseOperations(unittest.TestCase):
    def test_sqlite_insert_and_join(self):
        conn = sqlite3.connect(":memory:")
        create_tables(conn)

        u1 = insert_user(conn, "Степан", "stepan@example.com")
        u2 = insert_user(conn, "Алексей", "alex@example.com")

        insert_order(conn, u1, "Аудиоинтерфейс", 15000.0)
        insert_order(conn, u1, "Микрофон", 8500.0)
        insert_order(conn, u2, "Струны 10-52", 1200.0)

        joined_rows = get_users_with_orders_join(conn)
        self.assertEqual(len(joined_rows), 3)
        self.assertEqual(joined_rows[0], ("Степан", "Аудиоинтерфейс", 15000.0))
        self.assertEqual(joined_rows[2], ("Алексей", "Струны 10-52", 1200.0))
        conn.close()

    def test_sqlalchemy_single_table(self):
        engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(engine)
        Session = sessionmaker(bind=engine)
        session = Session()

        repo = ProductRepository(session)
        p1 = repo.add_product("Синтезатор", 45000.0, 3)
        p2 = repo.add_product("Мониторы", 32000.0, 5)

        self.assertIsNotNone(p1.id)
        all_products = repo.get_all()
        self.assertEqual(len(all_products), 2)
        self.assertEqual(repo.get_by_name("Мониторы").price, 32000.0)

        session.close()

    def test_alembic_migrations_upgrade_and_downgrade(self):
        fd, db_path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        try:
            alembic_cfg = Config("alembic.ini")
            alembic_cfg.set_main_option("sqlalchemy.url", f"sqlite:///{db_path}")

            command.upgrade(alembic_cfg, "head")

            engine = create_engine(f"sqlite:///{db_path}")
            inspector = inspect(engine)
            tables = inspector.get_table_names()
            self.assertIn("products", tables)
            columns = [col["name"] for col in inspector.get_columns("products")]
            self.assertIn("category", columns)

            command.downgrade(alembic_cfg, "base")
            inspector_after = inspect(engine)
            self.assertNotIn("products", inspector_after.get_table_names())
            engine.dispose()
        finally:
            if os.path.exists(db_path):
                os.remove(db_path)


if __name__ == "__main__":
    unittest.main()