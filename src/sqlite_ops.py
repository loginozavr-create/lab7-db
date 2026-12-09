"""Задания 2 и 8: Вставка данных в таблицу SQLite и выполнение JOIN."""

import sqlite3
from typing import List, Tuple


def create_tables(conn: sqlite3.Connection) -> None:
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            item_name TEXT NOT NULL,
            amount REAL NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
        """
    )
    conn.commit()


def insert_user(conn: sqlite3.Connection, name: str, email: str) -> int:
    cursor = conn.cursor()
    cursor.execute("INSERT INTO users (name, email) VALUES (?, ?)", (name, email))
    conn.commit()
    return cursor.lastrowid


def insert_order(
    conn: sqlite3.Connection, user_id: int, item_name: str, amount: float
) -> int:
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO orders (user_id, item_name, amount) VALUES (?, ?, ?)",
        (user_id, item_name, amount),
    )
    conn.commit()
    return cursor.lastrowid


def get_users_with_orders_join(
    conn: sqlite3.Connection,
) -> List[Tuple[str, str, float]]:
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT users.name, orders.item_name, orders.amount
        FROM users
        INNER JOIN orders ON users.id = orders.user_id
        ORDER BY orders.id ASC
        """
    )
    return cursor.fetchall()