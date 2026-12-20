import sqlite3
from pathlib import Path

DB_PATH = Path("data/output/flights_quality.db")


def init_db() -> sqlite3.Connection:
    """Temiz uçuş verilerini ve kalite koşu özetlerini tutacak SQLite tablolarını oluşturur."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS clean_flights (
            yr INTEGER NOT NULL,
            mo INTEGER NOT NULL,
            carrier TEXT NOT NULL,
            flights INTEGER NOT NULL,
            cancelled INTEGER NOT NULL,
            diverted INTEGER NOT NULL,
            dep_del15 INTEGER NOT NULL,
            arr_del15 INTEGER NOT NULL,
            dep_delay_avg_min REAL,
            arr_delay_avg_min REAL,
            arr_delay_total_hrs REAL,
            taxi_out_avg_min REAL,
            distance_miles_total REAL,
            carrier_delay_hrs REAL,
            weather_delay_hrs REAL,
            nas_delay_hrs REAL,
            security_delay_hrs REAL,
            late_aircraft_delay_hrs REAL,
            loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (yr, mo, carrier)
        );

        CREATE TABLE IF NOT EXISTS quality_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_file TEXT NOT NULL,
            total_rows INTEGER NOT NULL,
            clean_rows INTEGER NOT NULL,
            quarantine_rows INTEGER NOT NULL,
            pass_rate REAL NOT NULL,
            run_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    return conn


def _to_float_or_none(val: str):
    val = (val or "").strip()
    if val == "":
        return None
    try:
        return float(val)
    except ValueError:
        return None


def save_clean_flights(conn: sqlite3.Connection, rows: list[dict]) -> None:
    conn.executemany(
        """
        INSERT OR REPLACE INTO clean_flights (
            yr, mo, carrier, flights, cancelled, diverted,
            dep_del15, arr_del15, dep_delay_avg_min, arr_delay_avg_min,
            arr_delay_total_hrs, taxi_out_avg_min, distance_miles_total,
            carrier_delay_hrs, weather_delay_hrs, nas_delay_hrs,
            security_delay_hrs, late_aircraft_delay_hrs
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (
                int(r["yr"]),
                int(r["mo"]),
                r["carrier"].strip(),
                int(float(r["flights"])),
                int(float(r["cancelled"])),
                int(float(r["diverted"])),
                int(float(r["dep_del15"])),
                int(float(r["arr_del15"])),
                _to_float_or_none(r.get("dep_delay_avg_min")),
                _to_float_or_none(r.get("arr_delay_avg_min")),
                _to_float_or_none(r.get("arr_delay_total_hrs")),
                _to_float_or_none(r.get("taxi_out_avg_min")),
                _to_float_or_none(r.get("distance_miles_total")),
                _to_float_or_none(r.get("carrier_delay_hrs")),
                _to_float_or_none(r.get("weather_delay_hrs")),
                _to_float_or_none(r.get("nas_delay_hrs")),
                _to_float_or_none(r.get("security_delay_hrs")),
                _to_float_or_none(r.get("late_aircraft_delay_hrs")),
            )
            for r in rows
        ],
    )
    conn.commit()


def save_quality_run(
    conn: sqlite3.Connection,
    source_file: str,
    total_rows: int,
    clean_rows: int,
    quarantine_rows: int,
) -> None:
    pass_rate = round((clean_rows / total_rows) * 100, 2) if total_rows else 0.0
    conn.execute(
        """
        INSERT INTO quality_runs (source_file, total_rows, clean_rows, quarantine_rows, pass_rate)
        VALUES (?, ?, ?, ?, ?)
        """,
        (source_file, total_rows, clean_rows, quarantine_rows, pass_rate),
    )
    conn.commit()