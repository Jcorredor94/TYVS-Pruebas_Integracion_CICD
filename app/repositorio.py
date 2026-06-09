"""
Repositorio de tareas: encapsula todas las consultas SQL.

Aísla el acceso a datos del resto de la aplicación. Las pruebas de integración
ejercitan este repositorio junto con la base de datos real (SQLite), no con mocks.
"""

from __future__ import annotations

from .db import get_db


def crear(titulo: str, descripcion: str = "") -> dict:
    """Inserta una tarea y devuelve el registro creado como diccionario."""
    db = get_db()
    cur = db.execute(
        "INSERT INTO tareas (titulo, descripcion) VALUES (?, ?)",
        (titulo, descripcion),
    )
    db.commit()
    return obtener(cur.lastrowid)


def listar() -> list[dict]:
    """Devuelve todas las tareas ordenadas por id."""
    db = get_db()
    filas = db.execute("SELECT * FROM tareas ORDER BY id").fetchall()
    return [dict(fila) for fila in filas]


def obtener(tarea_id: int) -> dict | None:
    """Devuelve una tarea por id, o None si no existe."""
    db = get_db()
    fila = db.execute("SELECT * FROM tareas WHERE id = ?", (tarea_id,)).fetchone()
    return dict(fila) if fila else None


def actualizar(tarea_id: int, titulo: str, descripcion: str, completada: bool) -> dict | None:
    """Actualiza una tarea existente y devuelve el registro actualizado."""
    db = get_db()
    db.execute(
        "UPDATE tareas SET titulo = ?, descripcion = ?, completada = ? WHERE id = ?",
        (titulo, descripcion, 1 if completada else 0, tarea_id),
    )
    db.commit()
    return obtener(tarea_id)


def eliminar(tarea_id: int) -> bool:
    """Elimina una tarea. Devuelve True si se eliminó algún registro."""
    db = get_db()
    cur = db.execute("DELETE FROM tareas WHERE id = ?", (tarea_id,))
    db.commit()
    return cur.rowcount > 0
