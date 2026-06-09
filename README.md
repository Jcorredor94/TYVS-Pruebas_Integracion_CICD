# TYVS — Pruebas de Integración y Pipeline CI/CD (Unidad 4)

Evidencia técnica del proyecto integrador de **Testing y Validación de Software**.
Implementa una **API REST** (gestión de tareas) y un conjunto de **pruebas de
integración** automatizadas que recorren toda la pila de la aplicación, integradas
en un **pipeline CI/CD** con GitHub Actions que **bloquea la integración de código
si las pruebas fallan**.

> **Resultado de la última ejecución:** ✅ 21 pruebas aprobadas · **100 % de cobertura**
> (umbral del pipeline: 80 %).

---

## 1. Arquitectura (por qué son pruebas de _integración_)

La aplicación está dividida en capas. Las pruebas no usan _mocks_: cada caso envía
una petición HTTP real y se verifica el efecto de extremo a extremo a través de
todas las capas, incluida la base de datos SQLite.

```
Cliente HTTP (test_client)
        │
        ▼
  app/rutas.py        Capa HTTP (endpoints REST, códigos de estado)
        │
        ▼
  app/servicio.py     Reglas de negocio y validaciones
        │
        ▼
  app/repositorio.py  Acceso a datos (consultas SQL)
        │
        ▼
  app/db.py           Conexión SQLite (base de datos real)
```

### Endpoints de la API

| Método   | Ruta                         | Descripción            |
| -------- | ---------------------------- | ---------------------- |
| `GET`    | `/health`                    | Estado del servicio    |
| `POST`   | `/api/tareas`                | Crear tarea            |
| `GET`    | `/api/tareas`                | Listar tareas          |
| `GET`    | `/api/tareas/<id>`           | Obtener una tarea      |
| `PUT`    | `/api/tareas/<id>`           | Actualizar una tarea   |
| `PATCH`  | `/api/tareas/<id>/completar` | Marcar como completada |
| `DELETE` | `/api/tareas/<id>`           | Eliminar una tarea     |

---

## 2. Estructura del proyecto

```
TYVS-Pruebas_Integracion_CICD/
├── app/                         # Aplicación (API REST por capas)
│   ├── __init__.py              # application factory (create_app)
│   ├── db.py                    # conexión e inicialización de SQLite
│   ├── repositorio.py           # consultas SQL
│   ├── servicio.py              # reglas de negocio / validaciones
│   └── rutas.py                 # endpoints REST (blueprint)
├── tests/                       # Pruebas de integración
│   ├── conftest.py              # app + BD temporal aislada + client
│   ├── test_api_integracion.py  # pruebas por endpoint (19)
│   └── test_flujo_e2e.py        # flujo completo end-to-end (2)
├── docs/                        # Documentación y evidencias
│   ├── 03_pipeline_y_restriccion_merge.md
│   ├── 04_reporte_resultados.md
│   ├── log_ejecucion_pruebas.txt
│   ├── coverage.xml
│   └── cobertura_html/          # reporte navegable (abrir index.html)
├── .github/workflows/ci-cd.yml  # pipeline CI/CD (gate de integración)
├── run.py                       # levantar la API localmente
├── pytest.ini
├── requirements.txt
└── .gitignore
```

---

## 3. Cómo ejecutarlo localmente

### Requisitos

- Python 3.10 o superior (probado en 3.12).

### Instalar dependencias

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Ejecutar las pruebas de integración (con cobertura)

```bash
pytest
```

Esto ejecuta las 21 pruebas, muestra la cobertura, genera `docs/cobertura_html/`
y `docs/coverage.xml`, y **falla si la cobertura baja del 80 %**.

### Levantar la API y probarla manualmente (opcional)

```bash
python run.py
# En otra terminal:
curl http://127.0.0.1:5000/health
curl -X POST http://127.0.0.1:5000/api/tareas \
     -H "Content-Type: application/json" \
     -d '{"titulo":"Mi primera tarea"}'
curl http://127.0.0.1:5000/api/tareas
```

---

## 4. Pipeline CI/CD y restricción de integración

El workflow `.github/workflows/ci-cd.yml`:

- Ejecuta las pruebas automáticamente en cada **push** y **Pull Request**.
- El job de despliegue (`build-deploy`) **solo corre si las pruebas pasan**
  (`needs: pruebas`).

Para que GitHub **impida el merge** cuando las pruebas fallan, se activan las
_branch protection rules_ (paso a paso en `docs/03_pipeline_y_restriccion_merge.md`).

---

## 5. Criterios de la rúbrica y dónde se cumplen

| Criterio (rúbrica U4)                                                                               | Cumplimiento                                                              |
| --------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| Implementación de pruebas automatizadas (estructuradas, ejecutables, con cobertura y documentación) | `tests/` (21 pruebas, 100 % cobertura) + este README                      |
| Configuración del pipeline CI/CD (automatiza pruebas y restringe integración si fallan)             | `.github/workflows/ci-cd.yml` + `docs/03_pipeline_y_restriccion_merge.md` |
| Métricas y control de calidad (métricas, reporte y análisis)                                        | `docs/04_reporte_resultados.md`, `coverage.xml`, `cobertura_html/`        |
| Restricción de integración obligatoria                                                              | Job `build-deploy` con `needs: pruebas` + branch protection documentada   |

---
