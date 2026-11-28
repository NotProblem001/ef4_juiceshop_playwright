# Ítem 2 – Pruebas de seguridad DAST con OWASP ZAP

**Herramienta:** OWASP ZAP 2.17.0 (imagen Docker `zaproxy/zap-stable`, interfaz Webswing en http://localhost:8081/zap/)
**Objetivo:** OWASP Juice Shop 20.4.0-SNAPSHOT – http://localhost:3000 (instancia local en Docker; no se escaneó ningún host externo)
**Fecha:** 27-11-2026

## 1. Configuración y metodología

1. **Proxy:** ZAP escucha en `127.0.0.1:8082` (el puerto que usan `conftest.py` y `run_tests.ps1 -Zap`). El contenedor de ZAP comparte la red con el de Juice Shop, de modo que `localhost:3000` resuelve a la app también dentro de ZAP.
   > Nota: las horas de ZAP están en **UTC** porque el contenedor no tiene zona horaria (UTC−3 = hora local de las capturas).
2. **Exploración pasiva:** se ejecutaron los tests Playwright a través del proxy (`.\run_tests.ps1 -Zap`: 4 passed, 2 xfailed). ZAP registró 202 peticiones (EV04).
3. **Spider clásico:** 445 URLs, 286 nodos (EV05b).
4. **AJAX Spider** (necesario por ser una SPA Angular): 338 URLs rastreadas ejecutando el JavaScript (EV05c).
5. **Active Scan** con política por defecto: 23.131 peticiones, 100 % completado (EV06).
6. **Verificación manual** de la explotabilidad con el Request Editor de ZAP y el navegador (SEG-01, SEG-02, SEG-05).
7. **Reporte exportado:** `evidencias/zap_reporte.html` y `evidencias/zap_reporte.json`.

### Resumen de alertas (datos extraídos de `zap_reporte.json`)

| Severidad | Tipos | Instancias | Alertas |
|---|---|---|---|
| **High** | 2 | 3 | SQL Injection (2), Path Traversal (1) |
| **Medium** | 5 | 22 | CSP Header Not Set, CSP: Failure to Define Directive, Cross-Domain Misconfiguration, Missing Anti-clickjacking Header, Session ID in URL Rewrite |
| **Low** | 4 | 16 | Application Error Disclosure, X-Content-Type-Options Header Missing, Timestamp Disclosure, Private IP Disclosure |
| **Informational** | 4 | 13 | Authentication Request Identified, Session Management Response Identified, User Agent Fuzzer, Modern Web Application |
| **Total** | **15** | **54** | |

## 2. Bitácora de pruebas de seguridad

| ID | Tipo de ataque | Herramienta | URL/Endpoint | Resultado | Severidad | OWASP Top 10:2025 | Evidencia |
|---|---|---|---|---|---|---|---|
| SEG-01 | SQL Injection (bypass de login) | ZAP Active Scan + Request Editor | `POST /rest/user/login` (campo `email`); también `GET /rest/products/search?q=` | **Vulnerable.** La entrada se concatena en la consulta SQL. El error 500 filtra la sentencia `SELECT ... FROM Users`; con la carga de bypass se obtiene 200 y un **token JWT de `admin@juice-sh.op`** | **High** – CVSS ≈ 9.1 | A05:2025 – Injection | EV07, EV07b, EV07c, EV08 |
| SEG-02 | DOM XSS | Navegador + Playwright AUT-06 | `/#/search?q=…` | **Vulnerable.** El parámetro `q` llega al DOM sin codificar y ejecuta el script inyectado | **Medium/High** – CVSS ≈ 6.1 | A05:2025 – Injection | EV09 |
| SEG-03 | Cabeceras de seguridad ausentes (CSP) | ZAP (pasivo) | `/` y recursos estáticos | **Vulnerable.** No se envía `Content-Security-Policy`; faltan protecciones anti-clickjacking en varias respuestas | **Medium** (CWE-693) | A02:2025 – Security Misconfiguration | EV10 |
| SEG-04 | CORS mal configurado | ZAP (pasivo) | `/api/*`, `/rest/*` | **Vulnerable.** `Access-Control-Allow-Origin: *`: cualquier origen puede leer las respuestas de la API | **Medium** (CWE-264) | A02:2025 – Security Misconfiguration | EV07b, EV11 |
| SEG-05 | Exposición de directorio | ZAP Spider + navegador | `/ftp` | **Vulnerable.** Listado público con archivos internos (backups, documentos) | **Medium** | A01:2025 – Broken Access Control | EV12 |
| SEG-06 | Path Traversal (a verificar) | ZAP Active Scan | `PUT /api/BasketItems/1` | ZAP lo reporta como High con **confianza Low**. Se documenta como candidato pendiente de verificación manual | High (conf. baja) | A01:2025 – Broken Access Control | zap_reporte.html |
| SEG-07 | Divulgación de errores | ZAP Active Scan | `/rest/*` (500) | Las respuestas de error exponen el stack trace de Sequelize/SQLite y rutas internas del servidor | Low | A10:2025 – Mishandling of Exceptional Conditions | EV07b |

## 3. Interpretación y mitigación

| Alerta | Severidad | Impacto en la calidad (ISO/IEC 25010 – Seguridad) | Mitigación recomendada |
|---|---|---|---|
| SQL Injection (SEG-01) | High | **Confidencialidad:** acceso a cualquier cuenta y lectura de la tabla `Users`. **Integridad:** modificación de datos con los privilegios obtenidos. **Autenticidad:** se anula la autenticación. | Consultas **parametrizadas** o métodos del ORM en vez de concatenar texto; validación del email en el servidor; cuenta de BD con mínimo privilegio. |
| DOM XSS (SEG-02) | Medium/High | **Confidencialidad:** robo del token JWT de `localStorage`. **Integridad:** acciones y cambios en el DOM en nombre de la víctima. | **Codificar la salida** según contexto; evitar `innerHTML` con datos de usuario; **CSP** restrictiva; cookies `HttpOnly`. |
| CSP / Anti-clickjacking (SEG-03) | Medium | **Integridad/confidencialidad:** sin segunda barrera ante XSS ni contra el enmarcado malicioso. | `Content-Security-Policy`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff` en todas las respuestas (p. ej. `helmet`). |
| CORS (SEG-04) | Medium | **Confidencialidad:** un tercero puede leer las respuestas de la API desde el navegador de la víctima. | Restringir CORS a una **lista blanca** de orígenes propios; nunca `*` en endpoints con datos personales. |
| Directorio /ftp (SEG-05) | Medium | **Confidencialidad:** filtración de documentos y backups internos. | Desactivar el listado de directorios; exigir autorización; sacar los archivos sensibles del webroot. |
| Path Traversal (SEG-06) | High (conf. baja) | **Confidencialidad:** posible lectura de archivos del servidor, si se confirma. | Verificar manualmente; validar y normalizar la entrada con lista blanca. |
| Application Error Disclosure (SEG-07) | Low | **Confidencialidad:** revela tecnología, consultas y rutas internas, lo que facilita otros ataques. | Manejador de errores global con mensajes genéricos; detalle solo en logs; `NODE_ENV=production`. |

## 4. Conclusión DAST

Se evidenciaron **5 vulnerabilidades confirmadas** (SEG-01 a SEG-05) más 2 hallazgos adicionales, superando el mínimo de 3 exigido. Las dos de severidad **High** —SQL Injection y la exposición asociada— junto con el **DOM XSS**, comprometen directamente la **confidencialidad** y la **integridad** de los datos. Esto sustenta el dictamen de **SISTEMA NO CERTIFICADO** del informe final.
