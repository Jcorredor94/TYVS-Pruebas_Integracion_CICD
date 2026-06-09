# Reporte de resultados de ejecución

Cubre el criterio *"Métricas y control de calidad: métricas claras de cubrimiento,
reporte detallado y análisis de resultados"* y el requisito *"Reporte de resultados
de ejecución"*.

---

## 1. Resultado de la suite de pruebas

```
============================== 21 passed in 0.65s ==============================
```

Las **21 pruebas de integración** se ejecutan sin fallos, sin errores y sin
falsos positivos/negativos.

| Archivo de pruebas | Casos | Qué valida |
|--------------------|-------|------------|
| `test_api_integracion.py` | 19 | Endpoints CRUD + completar, códigos HTTP, validaciones, persistencia real en SQLite |
| `test_flujo_e2e.py` | 2 | Flujo completo del ciclo de vida de una tarea y aislamiento entre pruebas |

## 2. Métricas de cobertura de código

```
Name                 Stmts   Miss  Cover
-----------------------------------------
app/__init__.py         15      0   100%
app/db.py               18      0   100%
app/repositorio.py      25      0   100%
app/rutas.py            44      0   100%
app/servicio.py         46      0   100%
-----------------------------------------
TOTAL                  148      0   100%
```

- **Cobertura total: 100 %** (umbral exigido por el pipeline: 80 %).
- Reporte navegable: `docs/cobertura_html/index.html`.
- Reporte para CI/herramientas: `docs/coverage.xml`.

## 3. Análisis de resultados

- **Todas las capas quedan cubiertas**: rutas HTTP, servicio (reglas de negocio),
  repositorio (SQL) y la inicialización de la base de datos. Al ser pruebas de
  *integración*, cada caso recorre la pila completa hasta SQLite, por lo que la
  cobertura refleja comportamiento real y no rutas simuladas con mocks.
- **Casos felices y casos de error**: se verifican tanto las respuestas exitosas
  (201, 200, 204) como los errores controlados (400 por validación, 404 por
  recurso inexistente).
- **Reproducibilidad**: cada prueba usa una base de datos SQLite temporal e
  independiente (fixture `app` en `conftest.py`), garantizando aislamiento y
  resultados deterministas en local y en el pipeline.
- **Sin regresiones silenciosas**: el umbral `--cov-fail-under=80` hace que una
  futura caída de cobertura rompa el build, alertando al equipo.

## 4. Cómo regenerar este reporte

```bash
pip install -r requirements.txt
pytest                       # imprime el resumen y la tabla de cobertura
# El log completo queda en docs/log_ejecucion_pruebas.txt
```
