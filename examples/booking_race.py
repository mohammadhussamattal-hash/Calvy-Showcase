"""Small, independent demonstration of a booking invariant. Python 3.10+."""

import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier


def book(database, business, slot, customer, start=None):
    with closing(sqlite3.connect(database, timeout=5)) as connection:
        if start is not None:
            start.wait(timeout=5)
        with connection:
            result = connection.execute(
                """INSERT INTO bookings VALUES (?, ?, ?)
                   ON CONFLICT (business, slot) DO NOTHING""",
                (business, slot, customer),
            )
        # Only confirm after the transaction has committed.
        return "confirmed" if result.rowcount == 1 else "unavailable"


def demonstrate(database):
    with closing(sqlite3.connect(database)) as reader:
        reader.execute(
            """CREATE TABLE bookings (
                business TEXT NOT NULL,
                slot TEXT NOT NULL,
                customer TEXT NOT NULL,
                PRIMARY KEY (business, slot)
            )"""
        )
        slot = "2030-01-05T16:30:00Z"
        start = Barrier(2)
        with ThreadPoolExecutor(max_workers=2) as pool:
            requests = {
                name: pool.submit(book, database, "studio", slot, name, start)
                for name in ("Sam", "Noor")
            }
            outcomes = {name: job.result() for name, job in requests.items()}

        assert sorted(outcomes.values()) == ["confirmed", "unavailable"]
        winner = next(name for name, status in outcomes.items() if status == "confirmed")
        rows = reader.execute("SELECT customer FROM bookings").fetchall()
        assert rows == [(winner,)]
        assert book(database, "another studio", slot, "Alex") == "confirmed"
        print(outcomes)
        print("One booking saved. The same time remains independent across businesses.")


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        demonstrate(Path(folder) / "demo.sqlite")
