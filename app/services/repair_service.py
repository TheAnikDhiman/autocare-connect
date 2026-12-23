import sqlite3
from contextlib import closing
from pathlib import Path

from app.models.schemas import RepairStatus


def find_repair(path: Path, job_card_id: str) -> RepairStatus | None:
    with closing(sqlite3.connect(path, timeout=2)) as db:
        db.row_factory = sqlite3.Row
        row = db.execute(
            "SELECT job_card_id, vehicle, status, progress_percent, current_stage "
            "FROM demo_repairs WHERE job_card_id = ?", (job_card_id,),
        ).fetchone()
    return RepairStatus(**dict(row)) if row else None
