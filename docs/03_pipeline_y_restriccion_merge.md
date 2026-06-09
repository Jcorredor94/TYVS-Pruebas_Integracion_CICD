# Pipeline CI/CD y restricción de integración

Cubre los criterios de la rúbrica *"Configuración del pipeline CI/CD"* y la
restricción obligatoria: *"el pipeline debe ejecutar pruebas automáticamente antes
de permitir merges o integraciones"*.

---

## 1. ¿Qué hace el pipeline?

El archivo `.github/workflows/ci-cd.yml` define dos jobs:

### Job `pruebas` (Integración Continua)
1. Clona el repositorio.
2. Configura Python (matriz 3.10 / 3.11 / 3.12).
3. Instala dependencias (`requirements.txt`).
4. Ejecuta `pytest`, que corre las **21 pruebas de integración** y mide cobertura.
   - Si alguna prueba falla **o** la cobertura baja del 80 %, el paso devuelve
     error y el job se marca como **fallido**.
5. Publica el reporte de cobertura HTML como artefacto descargable.

### Job `build-deploy` (Despliegue Continuo)
- Declara `needs: pruebas`. **Solo se ejecuta si el job `pruebas` terminó en verde.**
- Levanta la aplicación y hace un *smoke test* contra `/health`.
- Representa el punto donde iría el despliegue real (Render, Railway, Docker, etc.).

```
push / pull_request
        │
        ▼
   ┌──────────┐   falla   ┌─────────────────────────┐
   │ pruebas  │──────────▶│ pipeline ROJO, no hay CD │
   └──────────┘           └─────────────────────────┘
        │ pasa
        ▼
   ┌──────────────┐
   │ build-deploy │  (smoke test + despliegue)
   └──────────────┘
```

---

## 2. Restricción de integración (bloquear merges si fallan las pruebas)

El pipeline ya **ejecuta las pruebas automáticamente en cada Pull Request**. Para
que GitHub **impida físicamente el merge** cuando las pruebas fallan, se activan las
*Branch protection rules*. Esto se configura una sola vez en el repositorio:

1. En GitHub: **Settings → Branches → Add branch ruleset** (o *Add rule*).
2. **Branch name pattern:** `main`
3. Activar:
   - ✅ **Require a pull request before merging**
   - ✅ **Require status checks to pass before merging**
     - En *Status checks*, seleccionar el check **`Pruebas de integracion + cobertura`**
       (el job `pruebas` del workflow).
   - ✅ **Require branches to be up to date before merging** (opcional pero recomendado).
4. Guardar.

Con esta regla activa:

> Si un desarrollador abre un PR hacia `main` y las pruebas de integración fallan,
> el botón **"Merge"** queda **deshabilitado** hasta que el check pase en verde.

Así se cumple la restricción: **no se integra código a la rama principal sin que
las pruebas automatizadas hayan pasado.**

> Nota: las *branch protection rules* son una configuración del repositorio en
> GitHub (no un archivo del proyecto), por eso se documentan aquí paso a paso.
> El mecanismo técnico que las habilita —el check automático del pipeline— ya está
> implementado y versionado en `.github/workflows/ci-cd.yml`.
