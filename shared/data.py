import json
import sqlite3
from pathlib import Path
from contextlib import closing

ROOT = Path(__file__).parent
DB = ROOT / "store.sqlite"
SEED = [
    ("SID-001", "Ana Lima", 1042, "Bluetooth headphones", "in transit", None),
    ("SID-002", "Bruno Reis", 1043, "Backpack", "delivered", 12),
    ("SID-003", "Clara Dias", 1044, "Keyboard", "delivered", 36),
    ("SID-004", "Diego Luz", 1045, "Monitor", "processing", None),
    ("SID-005", "Eva Melo", None, None, None, None),
]


def seed():
    with closing(sqlite3.connect(DB)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS customers(sid TEXT PRIMARY KEY, name TEXT)")
        db.execute("""CREATE TABLE IF NOT EXISTS orders(
            id INTEGER PRIMARY KEY, sid TEXT REFERENCES customers, product TEXT,
            status TEXT, days_since_delivery INTEGER)""")
        for sid, name, oid, *fields in SEED:
            db.execute("INSERT OR IGNORE INTO customers VALUES (?,?)", (sid, name))
            if oid:
                db.execute("INSERT OR IGNORE INTO orders VALUES (?,?,?,?,?)", (oid, sid, *fields))
        return dict(db.execute("SELECT sid,name FROM customers ORDER BY sid"))


def orders(sid):
    with closing(sqlite3.connect(DB)) as db:
        db.row_factory = sqlite3.Row
        return [dict(row) for row in db.execute(
            "SELECT id,product,status,days_since_delivery FROM orders WHERE sid=? ORDER BY id DESC", (sid,))]


def tickets(sid):
    return json.loads((ROOT / "tickets.json").read_text())[sid]
