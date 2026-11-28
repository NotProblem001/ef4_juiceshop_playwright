# Ítem 6 – Análisis normativo

**Marco:** Ley N° 19.628 sobre Protección de la Vida Privada, modificada por la **Ley N° 21.719** (2024), con el **GDPR** (Reglamento (UE) 2016/679) como referencia.

> Nota: los números de artículo de la Ley 21.719 marcados con **[VERIFICAR]** deben contrastarse con el texto oficial publicado en www.bcn.cl antes de la entrega, para no citar una numeración equivocada.

## 1. Marco legal

### Ley 19.628 modificada por la Ley 21.719 (Chile)
La Ley 21.719 moderniza profundamente la protección de datos personales en Chile y la acerca al estándar europeo. Aspectos relevantes:

- **Nueva Agencia de Protección de Datos Personales:** organismo con potestad fiscalizadora y sancionatoria.
- **Principios** del tratamiento: licitud, finalidad, proporcionalidad, calidad, responsabilidad (*accountability*), seguridad, transparencia/información y confidencialidad.
- **Base de licitud:** se exige una base legal para tratar datos (consentimiento u otras bases).
- **Deber de seguridad:** adoptar medidas técnicas y organizativas adecuadas al riesgo.
- **Deber de reportar vulneraciones** de seguridad a la Agencia y, cuando corresponda, a los titulares.
- **Derechos del titular (ARSOPOL):** Acceso, Rectificación, Supresión (cancelación), Oposición, Portabilidad, y derecho a no ser objeto de decisiones automatizadas / bloqueo (según el catálogo de la ley).
- **Sanciones:** multas administrativas escalonadas según la gravedad de la infracción.

### GDPR (referencia europea)
- **Art. 5** – Principios (licitud, lealtad y transparencia; limitación de la finalidad; minimización; exactitud; limitación del plazo; integridad y confidencialidad; responsabilidad proactiva).
- **Art. 25** – Protección de datos **desde el diseño y por defecto** (*privacy by design / by default*).
- **Art. 32** – **Seguridad del tratamiento** (medidas técnicas y organizativas: seudonimización, cifrado, confidencialidad, integridad, disponibilidad y resiliencia).
- **Art. 33** – **Notificación de brechas** a la autoridad de control en un plazo de **72 horas**.

## 2. Matriz de trazabilidad (hallazgo → riesgo legal → mitigación)

| Hallazgo / Prueba | Dato personal en riesgo | Ley 21.719 (principio/obligación) | GDPR (artículo) | Riesgo legal | Medida de mitigación | Evidencia |
|---|---|---|---|---|---|---|
| **SEG-01** SQL Injection en login | Credenciales y cuentas de todos los usuarios; datos de la tabla `Users` | Principio de **seguridad** y **confidencialidad**; deber de adoptar medidas técnicas | Art. 32 (seguridad); Art. 5(1)(f) (integridad y confidencialidad) | Acceso no autorizado masivo = vulneración grave; multa y deber de notificar | Consultas parametrizadas/ORM; validación de entrada; cuenta de BD con mínimo privilegio | EV07, EV08 |
| **SEG-02** DOM XSS en búsqueda | Token de sesión (JWT) y datos del perfil de la víctima | Principio de **seguridad**; privacidad **desde el diseño** | Art. 32; Art. 25 | Secuestro de sesión y suplantación del titular | Codificación de salida; CSP; cookies `HttpOnly` | EV09 |
| **SEG-03** CSP y cabeceras ausentes | Indirecto: facilita XSS y robo de datos de sesión | Principio de **seguridad**; privacidad **por defecto** | Art. 25 (por defecto); Art. 32 | Debilita las defensas; agrava el impacto de otras fallas | `Content-Security-Policy`, `X-Frame-Options`, `X-Content-Type-Options` (p. ej. helmet) | EV10 |
| **SEG-04** CORS `Access-Control-Allow-Origin: *` | Respuestas de la API con datos de usuario | Principio de **confidencialidad** y **proporcionalidad** | Art. 32; Art. 5(1)(f) | Lectura de datos desde orígenes de terceros | Restringir CORS a una lista blanca de orígenes propios | EV11 |
| **SEG-05** Directorio `/ftp` expuesto | Documentos internos y archivos de respaldo (`.bak`, `.kdbx`) | Principio de **confidencialidad**; deber de **seguridad** | Art. 32 | Filtración de información confidencial de la organización | Desactivar listado de directorios; autenticación; sacar archivos del webroot | EV12 |
| **AUT-05 / AUT-06** (regresión de seguridad) | Credenciales / sesión | Principio de **responsabilidad** (*accountability*): demostrar control | Art. 5(2); Art. 25 | Falta de controles verificables de seguridad | Mantener los tests de seguridad como Quality Gate que bloquea el despliegue | EV02, EV03 |
| **Carga (k6)** p95 = 9,44 s | Disponibilidad del servicio que trata datos personales | Principio de **seguridad** (disponibilidad y resiliencia) | Art. 32(1)(b)-(c) | Degradación del servicio; riesgo de denegación bajo carga | Escalamiento horizontal, caché, optimización de consultas | EV13 |

## 3. Relación con ISO/IEC 27001:2022 e ISO/IEC 25010

### ISO/IEC 27001:2022 (controles del Anexo A)
| Control | Nombre | Relación con los hallazgos |
|---|---|---|
| 8.25 | Ciclo de vida de desarrollo seguro | Integrar seguridad en el SDLC (gates del pipeline) |
| 8.26 | Requisitos de seguridad de las aplicaciones | SEG-01…SEG-05: requisitos incumplidos (validación, CORS, cabeceras) |
| 8.27 | Arquitectura de sistemas y principios de ingeniería segura | Privacidad desde el diseño; defensa en profundidad |
| 8.28 | Codificación segura | SEG-01 (consultas parametrizadas), SEG-02 (encoding de salida) |
| 8.29 | Pruebas de seguridad en desarrollo y aceptación | DAST con ZAP y tests de regresión (Gate 1 y Gate 2) |
| 8.33 | Protección de la información de prueba | Manejo de datos y entornos de prueba (Juice Shop en local) |

### ISO/IEC 25010 (calidad del producto)
- **Seguridad:** confidencialidad e integridad comprometidas por SEG-01 y SEG-02.
- **Eficiencia de desempeño (comportamiento temporal):** incumplida según la prueba de carga (p95 = 9,44 s).
- **Fiabilidad (disponibilidad):** se mantiene bajo la carga probada (0 % de errores), aunque con degradación de rendimiento.
