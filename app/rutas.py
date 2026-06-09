"""
Rutas REST de la API de tareas (capa HTTP).

Traduce peticiones/respuestas HTTP hacia/desde la capa de servicio y convierte las
excepciones de dominio en códigos de estado HTTP apropiados:

    ErrorDeValidacion -> 400 Bad Request
    TareaNoEncontrada -> 404 Not Found
"""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from . import servicio
from .servicio import ErrorDeValidacion, TareaNoEncontrada

bp_tareas = Blueprint("tareas", __name__, url_prefix="/api/tareas")


@bp_tareas.post("")
def crear():
    """POST /api/tareas — crea una tarea."""
    try:
        datos = request.get_json(silent=True) or {}
        tarea = servicio.crear_tarea(datos)
        return jsonify(tarea), 201
    except ErrorDeValidacion as e:
        return jsonify({"error": str(e)}), 400


@bp_tareas.get("")
def listar():
    """GET /api/tareas — lista todas las tareas."""
    return jsonify(servicio.listar_tareas()), 200


@bp_tareas.get("/<int:tarea_id>")
def obtener(tarea_id: int):
    """GET /api/tareas/<id> — obtiene una tarea."""
    try:
        return jsonify(servicio.obtener_tarea(tarea_id)), 200
    except TareaNoEncontrada as e:
        return jsonify({"error": str(e)}), 404


@bp_tareas.put("/<int:tarea_id>")
def actualizar(tarea_id: int):
    """PUT /api/tareas/<id> — actualiza una tarea."""
    try:
        datos = request.get_json(silent=True) or {}
        return jsonify(servicio.actualizar_tarea(tarea_id, datos)), 200
    except TareaNoEncontrada as e:
        return jsonify({"error": str(e)}), 404
    except ErrorDeValidacion as e:
        return jsonify({"error": str(e)}), 400


@bp_tareas.patch("/<int:tarea_id>/completar")
def completar(tarea_id: int):
    """PATCH /api/tareas/<id>/completar — marca la tarea como completada."""
    try:
        return jsonify(servicio.completar_tarea(tarea_id)), 200
    except TareaNoEncontrada as e:
        return jsonify({"error": str(e)}), 404


@bp_tareas.delete("/<int:tarea_id>")
def eliminar(tarea_id: int):
    """DELETE /api/tareas/<id> — elimina una tarea."""
    try:
        servicio.eliminar_tarea(tarea_id)
        return "", 204
    except TareaNoEncontrada as e:
        return jsonify({"error": str(e)}), 404
