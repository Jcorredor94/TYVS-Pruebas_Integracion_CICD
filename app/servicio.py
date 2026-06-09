"""
Capa de servicio: reglas de negocio de las tareas.

Valida las entradas antes de tocar el repositorio y traduce los datos crudos de la
base en respuestas coherentes. Lanza `ErrorDeValidacion` cuando la entrada es
inválida, lo que la capa de rutas convierte en respuestas HTTP 400.
"""

from __future__ import annotations

from . import repositorio


class ErrorDeValidacion(Exception):
    """La entrada del cliente no cumple las reglas de negocio."""


class TareaNoEncontrada(Exception):
    """Se solicitó una tarea que no existe."""


def _normalizar_tarea(registro: dict) -> dict:
    """Convierte el campo `completada` (0/1 en SQLite) a booleano para la API."""
    registro = dict(registro)
    registro["completada"] = bool(registro["completada"])
    return registro


def crear_tarea(datos: dict) -> dict:
    """Crea una tarea a partir del cuerpo del request (dict)."""
    if not isinstance(datos, dict):
        raise ErrorDeValidacion("El cuerpo debe ser un objeto JSON.")
    titulo = (datos.get("titulo") or "").strip()
    if not titulo:
        raise ErrorDeValidacion("El campo 'titulo' es obligatorio.")
    if len(titulo) > 120:
        raise ErrorDeValidacion("El 'titulo' no puede superar 120 caracteres.")
    descripcion = (datos.get("descripcion") or "").strip()
    registro = repositorio.crear(titulo, descripcion)
    return _normalizar_tarea(registro)


def listar_tareas() -> list[dict]:
    """Devuelve todas las tareas."""
    return [_normalizar_tarea(r) for r in repositorio.listar()]


def obtener_tarea(tarea_id: int) -> dict:
    """Devuelve una tarea por id o lanza TareaNoEncontrada."""
    registro = repositorio.obtener(tarea_id)
    if registro is None:
        raise TareaNoEncontrada(f"No existe la tarea con id {tarea_id}.")
    return _normalizar_tarea(registro)


def actualizar_tarea(tarea_id: int, datos: dict) -> dict:
    """Actualiza una tarea existente con los datos provistos."""
    actual = obtener_tarea(tarea_id)  # valida existencia
    if not isinstance(datos, dict):
        raise ErrorDeValidacion("El cuerpo debe ser un objeto JSON.")

    titulo = (datos.get("titulo") or actual["titulo"]).strip()
    if not titulo:
        raise ErrorDeValidacion("El 'titulo' no puede quedar vacío.")
    descripcion = datos.get("descripcion", actual["descripcion"])
    completada = datos.get("completada", actual["completada"])
    if not isinstance(completada, bool):
        raise ErrorDeValidacion("El campo 'completada' debe ser booleano.")

    registro = repositorio.actualizar(tarea_id, titulo, descripcion, completada)
    return _normalizar_tarea(registro)


def completar_tarea(tarea_id: int) -> dict:
    """Marca una tarea como completada."""
    actual = obtener_tarea(tarea_id)
    registro = repositorio.actualizar(
        tarea_id, actual["titulo"], actual["descripcion"], True
    )
    return _normalizar_tarea(registro)


def eliminar_tarea(tarea_id: int) -> None:
    """Elimina una tarea o lanza TareaNoEncontrada."""
    if not repositorio.eliminar(tarea_id):
        raise TareaNoEncontrada(f"No existe la tarea con id {tarea_id}.")
