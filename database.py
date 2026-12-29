import os, sqlite3
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

# Data lives in the user's profile, so reinstalling or updating the app keeps it.
DATA_DIR = Path(os.getenv("EMS_DATA_DIR") or Path(os.getenv("LOCALAPPDATA", Path.home())) / "EMS")
DB_PATH = DATA_DIR / "ems.db"
SCHEMA = Path(__file__).with_name("database.sql")

sqlite3.register_adapter(Decimal, str)
sqlite3.register_adapter(date, date.isoformat)
sqlite3.register_converter("DECIMAL", lambda b: Decimal(b.decode()).quantize(Decimal("0.01")))
sqlite3.register_converter("DATE", bytes.decode)

def _datediff(end, start):
    return (date.fromisoformat(end) - date.fromisoformat(start)).days

def _connect():
    conn = sqlite3.connect(DB_PATH, detect_types=sqlite3.PARSE_DECLTYPES)
    conn.execute("PRAGMA foreign_keys=ON")
    conn.create_function("CONCAT", -1, lambda *a: "".join(str(v) for v in a))
    conn.create_function("CURDATE", 0, lambda: date.today().isoformat())
    conn.create_function("NOW", 0, lambda: datetime.now().isoformat(" ", "seconds"))
    conn.create_function("DATEDIFF", 2, _datediff)
    conn.create_function("YEAR", 1, lambda d: int(d[:4]))
    return conn

def init():
    """Create the database and any missing tables."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = _connect()
    try:
        conn.executescript(SCHEMA.read_text(encoding="utf-8"))
        conn.commit()
    finally:
        conn.close()

def _execute(sql, params, fetch):
    conn = _connect()
    try:
        cur = conn.execute(sql.replace("%s", "?"), params)
        if fetch:
            return cur.fetchall()
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()

def query(sql, params=()):
    return _execute(sql, params, True)

def run(sql, params=()):
    return _execute(sql, params, False)

def transaction(statements):
    """Run several (sql, params) writes; all succeed or none do."""
    conn = _connect()
    try:
        with conn:
            for sql, params in statements:
                conn.execute(sql.replace("%s", "?"), params)
    finally:
        conn.close()
