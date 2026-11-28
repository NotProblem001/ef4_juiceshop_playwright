# Ítem 5 – Pipeline CI/CD con Quality Gates

**Objetivo:** integrar las pruebas de este proyecto (Playwright, ZAP y k6) como **Quality Gates** que bloquean el despliegue cuando no se cumplen los criterios de calidad y seguridad.

## 1. Diagrama del pipeline (Mermaid)

```mermaid
flowchart LR
    A[Commit / Pull Request] --> B[Build imagen Docker]
    B --> C[SAST / SCA\nSemgrep · pip-audit / npm audit · Gitleaks]
    C -->|vulnerabilidad crítica| CF[❌ Bloquear y notificar]
    C -->|OK| D[Deploy a staging\nJuice Shop en Docker]

    D --> G1{GATE 1 · Playwright\npytest 100% pass\nsin XFAIL de seguridad}
    G1 -->|❌ falla| G1F[Bloquear despliegue\ny notificar]
    G1 -->|✅ pasa| G2

    G2{GATE 2 · OWASP ZAP\nbaseline / full scan\n0 alertas High}
    G2 -->|❌ falla| G2F[Bloquear despliegue\ny notificar]
    G2 -->|✅ pasa| G3

    G3{GATE 3 · k6\np95 < 2000 ms\nerror < 5%}
    G3 -->|❌ falla| G3F[Bloquear despliegue\ny notificar]
    G3 -->|✅ pasa| H[Aprobación manual]

    H --> I[Despliegue a Producción]
    I --> J[Monitoreo\nlogs · métricas · alertas]

    classDef fail fill:#ffd6d6,stroke:#c00,color:#900;
    class CF,G1F,G2F,G3F fail;
```

> **Exportar a PNG para el informe:** copia el bloque anterior (sin las comillas de ``` ```mermaid```) en **https://mermaid.live**, y usa *Actions > PNG*. Alternativa en VS Code: instala la extensión *Markdown Preview Mermaid Support*, abre la vista previa de este archivo y haz clic derecho sobre el diagrama > *Copy image* (o captura la vista previa).

## 2. Quality Gates (criterios de bloqueo)

| Gate | Herramienta | Criterio de aprobación | Si falla |
|---|---|---|---|
| **Gate 1 – Funcional** | Playwright + pytest | 100 % de los tests PASSED y **sin XFAIL de seguridad** (en el pipeline real se quita el `xfail`: si el test de SQLi/XSS falla, significa que la app es vulnerable) | Bloquea el despliegue y notifica |
| **Gate 2 – Seguridad (DAST)** | OWASP ZAP (baseline / full scan) | **0 alertas de severidad High** | Bloquea el despliegue y notifica |
| **Gate 3 – Carga** | k6 | `p95 < 2000 ms` **y** `http_req_failed < 5 %` | Bloquea el despliegue y notifica |

**Estado actual del sistema frente a los gates (con las pruebas de esta EP3):**

| Gate | Resultado hoy | Detalle |
|---|---|---|
| Gate 1 | ⚠️ Pasa solo porque los tests de seguridad están como `xfail` | Al quitar el `xfail`, SQLi y XSS harían **fallar** el gate |
| Gate 2 | ❌ **Falla** | 2 tipos de alerta **High** (SQL Injection, Path Traversal) |
| Gate 3 | ❌ **Falla** | p95 = 10,03 s (umbral 2.000 ms) |

Con dos gates en rojo, el pipeline **detendría el despliegue a producción**, en línea con el dictamen **SISTEMA NO CERTIFICADO** del informe.

## 3. Workflow real

El diagrama de arriba es el pipeline **conceptual completo** (incluye Build, SAST/SCA y aprobación manual, que requerirían un Dockerfile y secretos no provistos en esta EP3).

El archivo `.github/workflows/ci.yml` es la versión **que se ejecuta en GitHub Actions** en cada push/PR:

- **`playwright` (Gate 1):** real y **bloqueante**. Levanta Juice Shop como *service container*, instala las dependencias y corre `pytest` (sube `reporte/` como artifact). Si un test funcional falla, la pipeline falla.
- **`zap` (Gate 2):** `zaproxy/action-baseline` contra Juice Shop, con `continue-on-error: true`.
- **`k6` (Gate 3):** `grafana/setup-k6-action` + `k6 run`, con `continue-on-error: true`.

Los gates 2 y 3 se marcan como **informativos** porque Juice Shop es vulnerable por diseño y siempre reportarían alertas High y un p95 alto; así la pipeline queda **verde** y a la vez los gates se ejecutan y publican sus hallazgos. En un pipeline de producción se quitaría el `continue-on-error` para que **bloqueen el despliegue**, tal como muestra el diagrama.
