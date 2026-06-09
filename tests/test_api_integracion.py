"""
Pruebas de INTEGRACIÓN de la API de tareas.

A diferencia de las pruebas unitarias, aquí NO se aíslan componentes ni se usan
mocks: cada prueba envía una petición HTTP real al endpoint y verifica el efecto
de extremo a extremo a través de todas las capas (ruta → servicio → repositorio →
SQLite). Patrón AAA + nomenclatura Given–When–Then.
"""


class TestHealthCheck:
    def test_health_responde_ok(self, client):
        """Dado el servicio levantado, cuando se consulta /health,
        entonces responde 200 con estado 'ok'."""
        # Act
        respuesta = client.get("/health")
        # Assert
        assert respuesta.status_code == 200
        assert respuesta.get_json()["estado"] == "ok"


class TestCrearTarea:
    def test_crear_tarea_valida_responde_201_y_persiste(self, client):
        """Dado un cuerpo válido, cuando se hace POST,
        entonces responde 201 y la tarea se persiste y puede recuperarse luego."""
        # Act
        respuesta = client.post(
            "/api/tareas",
            json={"titulo": "Comprar café", "descripcion": "para la oficina"},
        )
        # Assert
        assert respuesta.status_code == 201
        cuerpo = respuesta.get_json()
        assert cuerpo["id"] >= 1
        assert cuerpo["titulo"] == "Comprar café"
        assert cuerpo["completada"] is False

        # Verificación de integración: la tarea realmente quedó en la BD.
        recuperada = client.get(f"/api/tareas/{cuerpo['id']}")
        assert recuperada.status_code == 200
        assert recuperada.get_json()["titulo"] == "Comprar café"

    def test_crear_tarea_sin_titulo_responde_400(self, client):
        """Dado un cuerpo sin 'titulo', cuando se hace POST,
        entonces responde 400 con un mensaje de error."""
        respuesta = client.post("/api/tareas", json={"descripcion": "sin titulo"})
        assert respuesta.status_code == 400
        assert "titulo" in respuesta.get_json()["error"].lower()

    def test_crear_tarea_con_titulo_vacio_responde_400(self, client):
        """Dado un 'titulo' con solo espacios, cuando se hace POST, entonces 400."""
        respuesta = client.post("/api/tareas", json={"titulo": "   "})
        assert respuesta.status_code == 400


class TestListarTareas:
    def test_listar_sin_tareas_devuelve_lista_vacia(self, client):
        """Dada una BD recién creada, cuando se listan las tareas,
        entonces se obtiene una lista vacía."""
        respuesta = client.get("/api/tareas")
        assert respuesta.status_code == 200
        assert respuesta.get_json() == []

    def test_listar_devuelve_todas_las_tareas_creadas(self, client):
        """Dadas 3 tareas creadas, cuando se listan, entonces devuelve las 3."""
        # Arrange
        for i in range(3):
            client.post("/api/tareas", json={"titulo": f"Tarea {i}"})
        # Act
        respuesta = client.get("/api/tareas")
        # Assert
        assert respuesta.status_code == 200
        assert len(respuesta.get_json()) == 3


class TestObtenerTarea:
    def test_obtener_tarea_existente(self, client, tarea_creada):
        """Dada una tarea creada, cuando se consulta por su id, entonces 200."""
        respuesta = client.get(f"/api/tareas/{tarea_creada['id']}")
        assert respuesta.status_code == 200
        assert respuesta.get_json()["id"] == tarea_creada["id"]

    def test_obtener_tarea_inexistente_responde_404(self, client):
        """Dado un id que no existe, cuando se consulta, entonces 404."""
        respuesta = client.get("/api/tareas/9999")
        assert respuesta.status_code == 404
        assert "error" in respuesta.get_json()


class TestActualizarTarea:
    def test_actualizar_tarea_cambia_los_datos(self, client, tarea_creada):
        """Dada una tarea, cuando se hace PUT con nuevos datos,
        entonces se actualizan y persisten."""
        # Act
        respuesta = client.put(
            f"/api/tareas/{tarea_creada['id']}",
            json={"titulo": "Título nuevo", "completada": True},
        )
        # Assert
        assert respuesta.status_code == 200
        cuerpo = respuesta.get_json()
        assert cuerpo["titulo"] == "Título nuevo"
        assert cuerpo["completada"] is True

    def test_actualizar_con_completada_no_booleana_responde_400(self, client, tarea_creada):
        """Dado un valor no booleano en 'completada', cuando se hace PUT, entonces 400."""
        respuesta = client.put(
            f"/api/tareas/{tarea_creada['id']}",
            json={"completada": "si"},
        )
        assert respuesta.status_code == 400

    def test_actualizar_tarea_inexistente_responde_404(self, client):
        """Dado un id inexistente, cuando se hace PUT, entonces 404."""
        respuesta = client.put("/api/tareas/9999", json={"titulo": "x"})
        assert respuesta.status_code == 404

    def test_actualizar_con_titulo_solo_espacios_responde_400(self, client, tarea_creada):
        """Dado un 'titulo' con solo espacios, cuando se hace PUT, entonces 400."""
        respuesta = client.put(
            f"/api/tareas/{tarea_creada['id']}",
            json={"titulo": "    "},
        )
        assert respuesta.status_code == 400


class TestCompletarTarea:
    def test_completar_marca_la_tarea(self, client, tarea_creada):
        """Dada una tarea pendiente, cuando se hace PATCH /completar,
        entonces queda marcada como completada."""
        # Arrange: la fixture la crea como no completada.
        assert tarea_creada["completada"] is False
        # Act
        respuesta = client.patch(f"/api/tareas/{tarea_creada['id']}/completar")
        # Assert
        assert respuesta.status_code == 200
        assert respuesta.get_json()["completada"] is True

    def test_completar_tarea_inexistente_responde_404(self, client):
        """Dado un id inexistente, cuando se hace PATCH /completar, entonces 404."""
        assert client.patch("/api/tareas/9999/completar").status_code == 404


class TestValidacionesDeBorde:
    def test_crear_con_titulo_demasiado_largo_responde_400(self, client):
        """Dado un título de más de 120 caracteres, cuando se hace POST, entonces 400."""
        respuesta = client.post("/api/tareas", json={"titulo": "x" * 121})
        assert respuesta.status_code == 400

    def test_crear_con_cuerpo_json_no_objeto_responde_400(self, client):
        """Dado un cuerpo JSON que no es un objeto (una lista), cuando se hace POST,
        entonces responde 400."""
        respuesta = client.post(
            "/api/tareas",
            data="[1, 2, 3]",
            content_type="application/json",
        )
        assert respuesta.status_code == 400

    def test_actualizar_con_cuerpo_json_no_objeto_responde_400(self, client, tarea_creada):
        """Dado un cuerpo JSON que no es un objeto, cuando se hace PUT, entonces 400."""
        respuesta = client.put(
            f"/api/tareas/{tarea_creada['id']}",
            data='"texto plano"',
            content_type="application/json",
        )
        assert respuesta.status_code == 400


class TestEliminarTarea:
    def test_eliminar_tarea_existente_responde_204(self, client, tarea_creada):
        """Dada una tarea, cuando se hace DELETE,
        entonces responde 204 y deja de existir."""
        # Act
        respuesta = client.delete(f"/api/tareas/{tarea_creada['id']}")
        # Assert
        assert respuesta.status_code == 204
        # Verificación de integración: ya no se encuentra.
        assert client.get(f"/api/tareas/{tarea_creada['id']}").status_code == 404

    def test_eliminar_tarea_inexistente_responde_404(self, client):
        """Dado un id inexistente, cuando se hace DELETE, entonces 404."""
        assert client.delete("/api/tareas/9999").status_code == 404
