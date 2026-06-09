"""
Aplicación Flask para la gestión de tareas (API REST).

Esta capa expone los endpoints HTTP. La arquitectura está dividida en capas para
que las **pruebas de integración** verifiquen la interacción real entre ellas:

    Rutas (HTTP)  ->  Servicio (reglas de negocio)  ->  Repositorio  ->  SQLite

El patrón *application factory* (`create_app`) permite crear instancias aisladas
de la app apuntando a una base de datos distinta (p. ej. una temporal por test),
lo cual es clave para pruebas de integración reproducibles.
"""

from __future__ import annotations

from flask import Flask

from .db import cerrar_conexion, init_db
from .rutas import bp_tareas


def create_app(db_path: str = "tareas.db") -> Flask:
    """Crea y configura una instancia de la aplicación Flask.

    Args:
        db_path: ruta del archivo SQLite. Las pruebas pasan una ruta temporal.
    """
    app = Flask(__name__)
    app.config["DB_PATH"] = db_path

    # Inicializa el esquema de la base de datos (idempotente).
    with app.app_context():
        init_db()

    # Cierra la conexión SQLite al final de cada request.
    app.teardown_appcontext(cerrar_conexion)

    # Registra el blueprint con los endpoints de tareas.
    app.register_blueprint(bp_tareas)

    @app.get("/health")
    def health():
        """Endpoint de salud usado por el pipeline y monitoreo."""
        return {"estado": "ok"}, 200

    return app
