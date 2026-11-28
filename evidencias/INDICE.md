# Índice de evidencias – EP3 ISY1102

Estudiante: Matías Alejandro Araos Urra · Sección 001V · Fecha: 27–28 nov 2026

> ⚠️ Recordatorio de formato: la pauta exige capturas **en pantalla completa con fecha y hora visibles** (extremo superior o inferior derecho). Varias capturas son recortes sin el reloj de Windows; conviene rehacer las definitivas con `Win + Impr Pant`.

| EVxx | Archivo | Descripción | Estado |
|---|---|---|---|
| EV01a | EV01a_juiceshop_navegador.png | Juice Shop abierto en el navegador | ✅ |
| EV01b | EV01b_docker_contenedor.png | Docker Desktop: contenedor `juiceshop` Running en 3000:3000 | ✅ |
| EV01c | EV01c_docker_logs.png | Logs del contenedor (Server listening on port 3000) | ✅ |
| EV02 | EV02_pytest_4passed_2xfailed.png | pytest: 4 passed, 2 xfailed | ✅ |
| EV03 | EV03_reporte_html.png | reporte.html (4 Passed, 2 Expected failures) | ✅ |
| EV04 | EV04_zap_proxy_historial.png | ZAP con el tráfico de los tests por el proxy 8082 | ✅ |
| EV04b | EV04b_zap_sites_tree.png | Árbol de Sites de localhost:3000 en ZAP | ✅ |
| EV04c | EV04c_zap_history.png | Historial de peticiones en ZAP | ✅ |
| EV04d | EV04d_run_tests_ps1_codigo.png | Código de run_tests.ps1 | ✅ |
| EV05a | EV05a_zap_menu_attack.png | Menú Attack (Spider / AJAX Spider / Active Scan) | ✅ |
| EV05b | EV05b_zap_spider_445urls.png | Spider: 445 URLs encontradas | ✅ |
| EV05c | EV05c_zap_ajax_spider_338urls.png | AJAX Spider: 338 URLs (SPA Angular) | ✅ |
| EV06 | EV06_zap_active_scan_100.png | Active Scan 100% (23.131 peticiones) | ✅ |
| EV07 | EV07_SEG01_zap_alertas_sqli.png | SEG-01: alerta SQL Injection en ZAP (High) | ✅ |
| EV07b | EV07b_SEG01_sqli_login_error_sql.png | SEG-01: respuesta 500 que filtra la consulta SQL | ✅ |
| EV07c | EV07c_SEG01_sqli_login_detalle.png | SEG-01: detalle de la alerta (CWE-89) | ✅ |
| EV08 | EV08_SEG01_sqli_token_admin.png | SEG-01: respuesta 200 con token JWT de admin | ✅ |
| EV08a | EV08a_SEG01_sqli_request.png | SEG-01: petición del bypass en el Request Editor | ✅ |
| EV09 | EV09_SEG02_dom_xss_alert.png | SEG-02: alert XSS ejecutado en el navegador | ✅ |
| EV10 | EV10_SEG03_csp_no_configurado.png | SEG-03: alerta CSP Header Not Set (Medium) | ✅ |
| EV10b | EV10b_SEG03_csp_response_sin_header.png | SEG-03: Response sin cabecera CSP | ✅ |
| EV11 | EV11_SEG04_cors_wildcard.png | SEG-04: alerta Cross-Domain Misconfiguration | ✅ |
| EV11b | EV11b_SEG04_cors_response.png | SEG-04: Response con Access-Control-Allow-Origin: * | ✅ |
| EV12 | EV12_SEG05_ftp_listado.png | SEG-05: listado del directorio /ftp | ✅ |
| EV12b | EV12b_SEG05_ftp_acquisitions.png | SEG-05: archivo confidencial acquisitions.md | ✅ |
| EV13 | EV13_k6_resumen_thresholds.png | k6: resumen con p95 FAIL, 0% error, 100% checks | ✅ |
| EV13a | EV13a_k6_inicio.png | k6: inicio de la ejecución | ✅ |
| EV14 | EV14_docker_cpu_memoria_carga.png | Docker Stats: CPU ~160% y memoria 1,66 GB bajo carga | ✅ |

**Archivos de reporte (no son capturas):**
- `zap_reporte.html` – reporte HTML de OWASP ZAP ✅
- `zap_reporte.json` – reporte JSON de OWASP ZAP (usado para contar alertas) ✅
- `../carga/resultado_k6.json` – salida completa de la prueba de carga ✅

## Evidencias pendientes / mejorables
- Rehacer las capturas en **pantalla completa con el reloj visible** (requisito de formato de la pauta).
