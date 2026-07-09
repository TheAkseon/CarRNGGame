import sqlite3
from pathlib import Path

from game.models import Car, Player

DB_PATH = Path(__file__).resolve().parent.parent / "cars_rng.db"

_SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id     INTEGER PRIMARY KEY,
    money       INTEGER NOT NULL DEFAULT 0,
    chance_mult REAL NOT NULL DEFAULT 1.0,
    garage_cap  INTEGER NOT NULL DEFAULT 20
);

CREATE TABLE IF NOT EXISTS inventory (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL,
    car_name    TEXT NOT NULL,
    rarity      TEXT NOT NULL,
    value       INTEGER NOT NULL,
    base_chance REAL NOT NULL,
    points      INTEGER NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS pending_spins (
    user_id     INTEGER PRIMARY KEY,
    car_name    TEXT NOT NULL,
    rarity      TEXT NOT NULL,
    value       INTEGER NOT NULL,
    base_chance REAL NOT NULL,
    points      INTEGER NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);
"""


def _row_to_car(row: sqlite3.Row) -> Car:
    return Car(
        name=row["car_name"],
        rarity=row["rarity"],
        value=row["value"],
        base_chance=row["base_chance"],
        points=row["points"],
    )


class Database:
    def __init__(self, path: Path = DB_PATH) -> None:
        self.path = path

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def init(self) -> None:
        with self._connect() as conn:
            conn.executescript(_SCHEMA)

    def get_or_create_user(self, user_id: int) -> Player:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT user_id, money, chance_mult, garage_cap FROM users WHERE user_id = ?",
                (user_id,),
            ).fetchone()
            if row is None:
                conn.execute(
                    "INSERT INTO users (user_id) VALUES (?)",
                    (user_id,),
                )
                return Player(user_id=user_id)
            return Player(
                user_id=row["user_id"],
                money=row["money"],
                chance_mult=row["chance_mult"],
                garage_cap=row["garage_cap"],
            )

    def get_pending_car(self, user_id: int) -> Car | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT car_name, rarity, value, base_chance, points FROM pending_spins WHERE user_id = ?",
                (user_id,),
            ).fetchone()
            if row is None:
                return None
            return _row_to_car(row)

    def set_pending_car(self, user_id: int, car: Car) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO pending_spins (user_id, car_name, rarity, value, base_chance, points)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    car_name = excluded.car_name,
                    rarity = excluded.rarity,
                    value = excluded.value,
                    base_chance = excluded.base_chance,
                    points = excluded.points
                """,
                (user_id, car.name, car.rarity, car.value, car.base_chance, car.points),
            )

    def clear_pending_car(self, user_id: int) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM pending_spins WHERE user_id = ?", (user_id,))

    def add_to_inventory(self, user_id: int, car: Car) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO inventory (user_id, car_name, rarity, value, base_chance, points)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (user_id, car.name, car.rarity, car.value, car.base_chance, car.points),
            )

    def get_inventory(self, user_id: int) -> list[Car]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT car_name, rarity, value, base_chance, points
                FROM inventory
                WHERE user_id = ?
                ORDER BY id
                """,
                (user_id,),
            ).fetchall()
            return [_row_to_car(row) for row in rows]

    def count_inventory(self, user_id: int) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COUNT(*) AS cnt FROM inventory WHERE user_id = ?",
                (user_id,),
            ).fetchone()
            return int(row["cnt"])

    def add_money(self, user_id: int, amount: int) -> int:
        with self._connect() as conn:
            conn.execute(
                "UPDATE users SET money = money + ? WHERE user_id = ?",
                (amount, user_id),
            )
            row = conn.execute(
                "SELECT money FROM users WHERE user_id = ?",
                (user_id,),
            ).fetchone()
            return int(row["money"])