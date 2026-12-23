import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class PartsQuery(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, str_to_lower=True)
    model: str = Field(min_length=1, max_length=50, examples=["Creta"])
    part: Literal["oil_filter", "air_filter", "brake_pads", "ac_filter"]
    quantity: int = Field(default=1, ge=1, le=100, strict=True)

    @field_validator("part", mode="before")
    @classmethod
    def normalize_part(cls, value: object) -> object:
        if isinstance(value, str):
            return "_".join(value.lower().replace("-", " ").split())
        return value


class PartsResult(BaseModel):
    demo: Literal[True] = True
    model: str
    part: str
    unit: Literal["set", "piece"]
    requested: int
    in_stock: int
    status: Literal["available", "insufficient_stock", "out_of_stock"]
    note: str = "Stock only. No reservation made. An advisor must verify exact fit and price."


def check_stock(path: Path, query: PartsQuery) -> PartsResult | None:
    with closing(sqlite3.connect(path, timeout=2)) as db:
        row = db.execute(
            "SELECT stock FROM demo_parts WHERE model = ? AND part = ?",
            (query.model, query.part),
        ).fetchone()
    if row is None:
        return None
    stock = row[0]
    if stock == 0:
        status = "out_of_stock"
    elif stock < query.quantity:
        status = "insufficient_stock"
    else:
        status = "available"
    return PartsResult(
        model=query.model, part=query.part,
        unit="set" if query.part == "brake_pads" else "piece",
        requested=query.quantity, in_stock=stock, status=status,
    )
