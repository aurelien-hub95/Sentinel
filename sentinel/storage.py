import sqlite3
from contextlib import closing

SCHEMA = """CREATE TABLE IF NOT EXISTS alertes (
    id INTEGER PRIMARY KEY, regle TEXT, ip TEXT, debut TEXT, fin TEXT,
    echecs INTEGER, comptes INTEGER, score INTEGER,
    UNIQUE (regle, ip, debut))"""


def enregistrer(base, alertes):
    with closing(sqlite3.connect(base)) as db, db:
        db.execute(SCHEMA)
        db.executemany(
            "INSERT INTO alertes (regle, ip, debut, fin, echecs, comptes, score) "
            "VALUES (?, ?, ?, ?, ?, ?, ?) "
            "ON CONFLICT (regle, ip, debut) DO UPDATE SET "
            "fin=excluded.fin, echecs=excluded.echecs, "
            "comptes=excluded.comptes, score=excluded.score",
            [(a.regle, a.ip, a.debut.isoformat(), a.fin.isoformat(),
              a.echecs, a.comptes, a.score) for a in alertes])
