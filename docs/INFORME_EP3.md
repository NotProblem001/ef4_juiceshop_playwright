---
title: "Evaluación Parcial N°3 (EP3) – Seguridad y Calidad en el Desarrollo de Software"
subtitle: "Certificación de seguridad y calidad sobre OWASP Juice Shop"
author: "Matías Alejandro Araos Urra"
date: "28 de noviembre de 2026"
---

# Portada

- **Asignatura:** ISY1102 – Seguridad y calidad en el desarrollo de software
- **Sección:** 001V
- **Institución:** Duoc UC
- **Estudiante:** Matías Alejandro Araos Urra
- **Evaluación:** Parcial N°3 (EP3)
- **Sistema evaluado:** OWASP Juice Shop 20.4.0-SNAPSHOT (Docker, http://localhost:3000)
- **Fecha:** 28 de noviembre de 2026

---

# 1. Introducción

El presente informe documenta la evaluación de **seguridad y calidad** realizada sobre OWASP Juice Shop, una aplicación web deliberadamente vulnerable mantenida por OWASP con fines educativos. El trabajo combina pruebas de seguridad dinámicas (DAST), automatización funcional, pruebas de carga y el diseño de un pipeline CI/CD con *Quality Gates*, además del análisis normativo correspondiente a la legislación chilena de protección de datos.

Todas las pruebas se ejecutaron **exclusivamente contra la instancia local en Docker** (http://localhost:3000). Al ser Juice Shop vulnerable por diseño, los hallazgos se **documentan** como evidencia de calidad; no se corrige la aplicación.

# 2. Objetivos

**Objetivo general:** evaluar el nivel de seguridad y calidad de OWASP Juice Shop aplicando técnicas de testing y emitir un dictamen de certificación.

**Objetivos específicos:**
- Identificar vulnerabilidades mediante DAST con OWASP ZAP.
- Automatizar pruebas funcionales y de regresión de seguridad con Playwright.
- Evaluar el desempeño bajo carga con k6 frente a umbrales definidos.
- Diseñar un pipeline CI/CD con Quality Gates que bloqueen el despliegue.
- Relacionar los hallazgos con la Ley 21.719 y el GDPR.

# 3. Alcance y entorno

| Componente | Versión |
|---|---|
| Docker | 29.8.0 |
| OWASP Juice Shop | 20.4.0-SNAPSHOT |
| Python | 3.12.10 |
| pytest / pytest-playwright | 9.2.0 / 0.10.0 (Playwright 1.65.2, Chromium) |
| OWASP ZAP | 2.17.0 (imagen Docker `zaproxy/zap-stable`) |
| k6 | 2.4.0 |
| Sistema operativo | Windows 11 Pro |

**Alcance:** pruebas DAST, funcionales, de carga y análisis normativo sobre la instancia local. **Fuera de alcance:** corrección del código de la aplicación, pruebas contra entornos externos y pentesting de infraestructura.

# 4. Metodología

1. **Entorno:** despliegue de Juice Shop en Docker y verificación de disponibilidad (HTTP 200).
2. **Automatización funcional (Playwright + pytest):** ejecución de 6 pruebas (4 funcionales + 2 de regresión de seguridad).
3. **DAST (OWASP ZAP):** navegación por proxy, Spider, AJAX Spider, Active Scan y verificación manual de explotabilidad.
4. **Carga (k6):** escenario de 200 VUs durante ~1,5 min con umbrales de latencia y error.
5. **CI/CD:** diseño del pipeline con Quality Gates en Mermaid y workflow ilustrativo.
6. **Normativa:** matriz de trazabilidad hallazgo → ley → mitigación.

Detalle por área en los documentos `docs/02`–`docs/06`.

# 5. Resultados DAST (ítem 2)

El Active Scan de ZAP generó 23.131 peticiones y 15 tipos de alerta (2 High, 5 Medium, 4 Low, 4 Informational). Se evidenciaron **5 vulnerabilidades confirmadas**:

| ID | Vulnerabilidad | Endpoint | Severidad | Evidencia |
|---|---|---|---|---|
| SEG-01 | SQL Injection (bypass de login → token de admin) | POST /rest/user/login | **High** | EV07, EV08 |
| SEG-02 | DOM XSS | /#/search | Medium/High | EV09 |
| SEG-03 | CSP / cabeceras de seguridad ausentes | / | Medium | EV10 |
| SEG-04 | CORS mal configurado (`*`) | /api, /rest | Medium | EV11 |
| SEG-05 | Directorio /ftp expuesto | /ftp | Medium | EV12 |

Detalle, interpretación ISO 25010 y mitigaciones en `docs/02_dast_zap.md`.

# 6. Resultados de automatización (ítem 3)

Ejecución `pytest --headed`: **4 passed, 2 xfailed** (EV02, EV03).

| ID | Caso | Resultado |
|---|---|---|
| AUT-01 | Búsqueda de producto | ✅ PASSED |
| AUT-02 | Login + agregar al carrito | ✅ PASSED |
| AUT-03 | Login exitoso | ✅ PASSED |
| AUT-04 | Login con credenciales inválidas | ✅ PASSED |
| AUT-05 | Resistencia a SQL Injection | ⚠️ XFAIL (app vulnerable) |
| AUT-06 | Resistencia a XSS | ⚠️ XFAIL (app vulnerable) |

Los XFAIL documentan las vulnerabilidades sin romper la ejecución; en el pipeline real se quita el `xfail` y pasan a ser Quality Gate. Un selector (AUT-04) se ajustó a la versión 20.4.0. Detalle en `docs/03_automatizacion.md`.

# 7. Resultados de carga (ítem 4)

Escenario: 200 VUs, ~1,5 min, 4 endpoints GET.

| Métrica | Valor | Umbral | Estado |
|---|---|---|---|
| Peticiones | 4.836 (48,4 req/s) | — | — |
| Latencia mediana | 174 ms | — | — |
| Latencia p95 | **9,44 s** | < 2000 ms | ❌ FAIL |
| Tasa de error | 0,00 % | < 5 % | ✅ PASS |
| Checks | 100,00 % | > 95 % | ✅ PASS |

El servicio se mantiene disponible (0 % de errores) pero **no cumple el SLO de latencia**: hay degradación de rendimiento bajo carga. Evidencia EV13, EV14. Detalle en `docs/04_carga.md`.

# 8. Pipeline CI/CD y Quality Gates (ítem 5)

Pipeline: Commit/PR → Build → SAST/SCA → Deploy staging → **Gate 1 (Playwright)** → **Gate 2 (ZAP, 0 High)** → **Gate 3 (k6, p95<2000 ms y error<5%)** → Aprobación manual → Producción → Monitoreo. Cada gate bloquea y notifica si falla.

Estado actual: **Gate 2 falla** (alertas High) y **Gate 3 falla** (p95). El pipeline detendría el despliegue. Diagrama Mermaid y workflow en `docs/05_pipeline.md` y `.github/workflows/ci.yml`.

# 9. Análisis normativo (ítem 6)

Los hallazgos se relacionan con la **Ley 19.628 modificada por la Ley 21.719** (principios de seguridad, confidencialidad, responsabilidad; deber de notificar vulneraciones) y el **GDPR** (Art. 5, 25, 32, 33). SEG-01 y SEG-02 comprometen datos personales (credenciales, sesión) y constituirían una vulneración de seguridad notificable. Matriz de trazabilidad y controles ISO 27001:2022 en `docs/06_normativa.md`.

# 10. Dictamen de certificación

> ## 🔴 SISTEMA NO CERTIFICADO

**Justificación:** se identificaron vulnerabilidades **explotables** de alta severidad que comprometen directamente la **confidencialidad** y la **integridad** de los datos:

- **SEG-01 (SQL Injection):** permite eludir la autenticación y obtener un token de administrador, exponiendo todas las cuentas y datos de usuarios (confidencialidad e integridad).
- **SEG-02 (DOM XSS):** permite el robo del token de sesión y la ejecución de acciones en nombre de la víctima (confidencialidad e integridad).

A esto se suma el **incumplimiento del Quality Gate de carga** (p95 = 9,44 s) y el bloqueo del Gate de seguridad (alertas High). Conforme a los criterios de ISO/IEC 25010 (seguridad) y a la legislación aplicable, **el sistema no puede ser certificado** para su despliegue en producción.

# 11. Conclusiones y recomendaciones

**Conclusiones:**
- Juice Shop presenta vulnerabilidades críticas confirmadas por DAST y automatización.
- El sistema es funcionalmente operativo pero inseguro y con desempeño deficiente bajo carga.
- El pipeline con Quality Gates demuestra cómo estos defectos bloquearían un despliegue real.

**Recomendaciones (prioridad):**
1. **Crítico:** consultas parametrizadas/ORM (SEG-01) y codificación de salida + CSP (SEG-02).
2. **Alto:** restringir CORS, configurar cabeceras de seguridad y proteger `/ftp`.
3. **Medio:** optimizar el desempeño (escalado horizontal, caché, consultas) para cumplir el SLO.
4. **Transversal:** integrar los tres Quality Gates en el pipeline y quitar los `xfail` de seguridad.

# 12. Declaración de uso de IA

Para el desarrollo de esta evaluación se utilizó **Claude (Anthropic)** mediante **Claude Code** como asistente. La IA apoyó en: la generación de scripts (prueba de carga k6, workflow de CI/CD, diagrama Mermaid), la redacción de borradores de la documentación y la guía paso a paso del procedimiento de ejecución.

**Las ejecuciones de las pruebas, la captura de evidencias, la verificación de los resultados y las conclusiones fueron realizadas y validadas por el estudiante.** La IA no sustituyó el criterio profesional ni la validación manual de los hallazgos.

# 13. Anexos – Índice de evidencias

El índice completo con la descripción de cada captura (EV01–EV14) está en `evidencias/INDICE.md`. Reportes adjuntos: `evidencias/zap_reporte.html`, `evidencias/zap_reporte.json` y `carga/resultado_k6.json`.
