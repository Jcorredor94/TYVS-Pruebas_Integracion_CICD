"""
Capa de acceso a la base de datos SQLite.

Usa el patrón de conexión por contexto de aplicación de Flask (`g`), de modo que
cada request reutiliza una única conexión y esta se cierra automáticamente al
finalizar. La ruta del archivo se toma de `app.config["DB_PATH"]`.
"""

from __future__ import annotations

import sqlite3

from flask import current_app, g

ESQUEMA = """
CREATE TABLE IF NOT EXISTS tareas (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo      TEXT    NOT NULL,
    descripcion TEXT    NOT NULL DEFAULT '',
    completada  INTEGER NOT NULL DEFAULT 0,
    creada_en   TEXT    NOT NULL DEFAULT (datetime('now'))
);
"""


def get_db() -> sqlite3.Connection:
    """Devuelve la conexión SQLite asociada al contexto actual (la crea si no existe)."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DB_PATH"])
        g.db.row_factory = sqlite3.Row  # filas accesibles por nombre de columna
        g.db.execute("PRAGMA foreign_keys = ON;")
    return g.db


def cerrar_conexion(exception=None) -> None:
    """Cierra la conexión al terminar el contexto de la aplicación."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    """Crea el esquema de la base de datos si no existe."""
    db = get_db()
    db.executescript(ESQUEMA)
    db.commit()
