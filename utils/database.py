"""SQLite database: one table per source."""
import sqlite3
from pathlib import Path
import pandas as pd

DB_PATH = Path(__file__).resolve().parent.parent / "cars.db"
TABLES = {1: "source_1_table", 2: "source_2_table"}


def connect():
    return sqlite3.connect(DB_PATH)


def db_version() -> float:
    return DB_PATH.stat().st_mtime if DB_PATH.exists() else 0.0


def load(source: int) -> pd.DataFrame:
    try:
        with connect() as conn:
            return pd.read_sql(f"SELECT * FROM {TABLES[source]}", conn)
    except Exception:
        return pd.DataFrame()


def save(df: pd.DataFrame, source: int, replace=False) -> int:
    """Append (or replace) a cleaned DataFrame; duplicates are removed. Returns row count."""
    df = df.copy()
    for c in df.columns:
        if str(df[c].dtype) == "Int64":
            df[c] = df[c].astype("float").astype("Int64").astype(object).where(df[c].notna(), None)
    with connect() as conn:
        if not replace:
            old = load(source)
            if not old.empty:
                df = pd.concat([old, df], ignore_index=True).drop_duplicates()
        df.to_sql(TABLES[source], conn, if_exists="replace", index=False)
    return len(df)
