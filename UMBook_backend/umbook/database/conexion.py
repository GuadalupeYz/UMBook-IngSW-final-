"""
database/conexion.py
Módulo de conexión a SQLite.
En producción devuelve una nueva conexión por llamada.
En tests (UMBOOK_TEST=1) devuelve siempre la misma conexión en memoria.
"""
import sqlite3
import os

DB_PATH  = os.path.join(os.path.dirname(__file__), "umbook.db")
SCHEMA   = os.path.join(os.path.dirname(__file__), "schema.sql")

_test_conn = None

def get_conexion() -> sqlite3.Connection:
    """Devuelve una conexión con row_factory = Row."""
    global _test_conn
    if os.environ.get("UMBOOK_TEST"):
        if _test_conn is None:
            _test_conn = sqlite3.connect(":memory:", check_same_thread=False)
            _test_conn.row_factory = sqlite3.Row
            _test_conn.execute("PRAGMA foreign_keys = ON")
            with open(SCHEMA, encoding="utf-8") as f:
                _test_conn.executescript(f.read())
            _test_conn.commit()
        return _test_conn
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def _close(conn):
    """Cierra la conexión sólo si NO estamos en modo test."""
    if not os.environ.get("UMBOOK_TEST"):
        conn.close()

def inicializar_db():
    if not os.environ.get("UMBOOK_TEST"):
        conn = get_conexion()
        with open(SCHEMA, encoding="utf-8") as f:
            conn.executescript(f.read())
        conn.commit()
        conn.close()
