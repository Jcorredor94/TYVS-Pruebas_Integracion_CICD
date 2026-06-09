"""
Configuración de pytest para las pruebas de integración.

Cada prueba recibe una aplicación Flask **real** apuntando a una base de datos
SQLite **temporal y aislada**, y un cliente HTTP de pruebas. Así se ejercita la
integración completa entre rutas, servicio, repositorio y base de datos, sin
afectar datos reales y de forma reproducible.
"""

import os
import tempfile

import pytest

from app import create_app


@pytest.fixture
def app():
    """App Flask con una base de datos SQLite temporal (una por prueba)."""
    # Arrange: archivo de BD temporal exclusivo de esta prueba.
    fd, ruta_db = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    aplicacion = create_app(db_path=ruta_db)
    aplicacion.config["TESTING"] = True

    yield aplicacion

    # Teardown: eliminar el archivo temporal al terminar.
    os.unlink(ruta_db)


@pytest.fixture
def client(app):
    """Cliente HTTP de pruebas para hacer peticiones a la API."""
    return app.test_client()


@pytest.fixture
def tarea_creada(client):
    """Crea una tarea de ejemplo y devuelve su representación JSON."""
    respuesta = client.post(
        "/api/tareas",
        json={"titulo": "Tarea base", "descripcion": "creada por fixture"},
    )
    return respuesta.get_json()
