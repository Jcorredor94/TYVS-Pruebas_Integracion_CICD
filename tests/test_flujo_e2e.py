"""
Prueba de integración de FLUJO COMPLETO (end-to-end).

Simula un escenario real de uso encadenando varios endpoints y verificando que
el estado se mantiene coherente a través de todas las capas. Esto valida la
"integración de servicios" más allá de operaciones aisladas.
"""


def test_flujo_completo_ciclo_de_vida_de_una_tarea(client):
    """Dado el sistema vacío, cuando un usuario crea, consulta, completa y elimina
    una tarea en secuencia, entonces cada paso refleja correctamente el estado."""

    # 1. Inicialmente no hay tareas.
    assert client.get("/api/tareas").get_json() == []

    # 2. Se crea una tarea.
    creacion = client.post(
        "/api/tareas",
        json={"titulo": "Preparar release", "descripcion": "v1.0"},
    )
    assert creacion.status_code == 201
    tarea_id = creacion.get_json()["id"]

    # 3. Aparece en el listado.
    listado = client.get("/api/tareas").get_json()
    assert len(listado) == 1
    assert listado[0]["completada"] is False

    # 4. Se completa.
    completar = client.patch(f"/api/tareas/{tarea_id}/completar")
    assert completar.status_code == 200
    assert completar.get_json()["completada"] is True

    # 5. El cambio persiste al volver a consultarla.
    assert client.get(f"/api/tareas/{tarea_id}").get_json()["completada"] is True

    # 6. Se elimina y el sistema vuelve a quedar vacío.
    assert client.delete(f"/api/tareas/{tarea_id}").status_code == 204
    assert client.get("/api/tareas").get_json() == []


def test_aislamiento_entre_pruebas_la_bd_inicia_vacia(client):
    """Dado que cada prueba usa una BD temporal propia, cuando inicia esta prueba,
    entonces no ve datos creados por otras pruebas (reproducibilidad)."""
    # Si el aislamiento por fixture funciona, la lista debe estar vacía.
    assert client.get("/api/tareas").get_json() == []
