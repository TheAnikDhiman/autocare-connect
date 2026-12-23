import sqlite3
from contextlib import closing
from pathlib import Path

from app.data.seed import PARTS, REPAIRS


def initialize(path: Path) -> None:
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS demo_repairs (
                job_card_id TEXT PRIMARY KEY,
                vehicle TEXT NOT NULL,
                status TEXT NOT NULL,
                progress_percent INTEGER NOT NULL CHECK(progress_percent BETWEEN 0 AND 100),
                current_stage TEXT NOT NULL
            )
        """)
        db.executemany("""
            INSERT INTO demo_repairs
            (job_card_id, vehicle, status, progress_percent, current_stage)
            VALUES (?, ?, ?, ?, ?) ON CONFLICT(job_card_id) DO NOTHING
        """, REPAIRS)
        db.execute("""
            CREATE TABLE IF NOT EXISTS demo_parts (
                model TEXT NOT NULL,
                part TEXT NOT NULL,
                stock INTEGER NOT NULL CHECK(stock >= 0),
                PRIMARY KEY (model, part)
            )
        """)
        db.executemany("""
            INSERT INTO demo_parts (model, part, stock) VALUES (?, ?, ?)
            ON CONFLICT(model, part) DO NOTHING
        """, PARTS)
