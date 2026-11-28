# EP3 ISY1102 – Seguridad y calidad sobre OWASP Juice Shop

Evaluación Parcial N°3 del ramo **ISY1102 – Seguridad y calidad en el desarrollo de software** (Duoc UC).
Pruebas de seguridad (DAST), automatización funcional, carga y pipeline CI/CD contra **OWASP Juice Shop** desplegado en Docker en **http://localhost:3000**.

> Juice Shop es vulnerable **por diseño**. Los hallazgos se **documentan** como evidencia de calidad; la aplicación no se corrige.

## Estructura del repositorio

```
ef4_juiceshop_playwright/
├── conftest.py                 # URL base, login, cierre de popups, proxy ZAP opcional
├── pytest.ini                  # Opciones: Chromium, video, reporte HTML
├── requirements.txt
├── run_tests.ps1               # Script de ejecución para Windows
├── tests/                      # Pruebas Playwright + pytest
│   ├── test_flujo_compra.py    # Búsqueda, login + carrito
│   ├── test_login.py           # Login exitoso / credenciales inválidas
│   └── test_seguridad.py       # Regresión de seguridad: SQLi y XSS (xfail)
├── carga/
│   └── juiceshop_load.js       # Prueba de carga con k6 (200 VUs)
├── docs/                       # Documentación por ítem + informe
│   ├── 02_dast_zap.md          # DAST con OWASP ZAP
│   ├── 03_automatizacion.md    # Automatización funcional
│   ├── 04_carga.md             # Prueba de carga
│   ├── 05_pipeline.md          # Diagrama CI/CD (Mermaid)
│   ├── 06_normativa.md         # Ley 21.719 + GDPR
│   └── INFORME_EP3.md/.docx    # Informe final
├── evidencias/                 # Capturas EV01–EV14 + reportes ZAP + índice
└── .github/workflows/ci.yml    # Pipeline CI/CD (Quality Gates)
```

## Requisitos

| Herramienta | Versión usada | Instalación en Windows |
|---|---|---|
| Docker Desktop | 29.8.0 | https://www.docker.com/products/docker-desktop |
| Python | 3.12 (≥3.9) | https://www.python.org |
| k6 | 2.4.0 | `winget install k6 --source winget` |
| OWASP ZAP | 2.17.0 | Imagen Docker (ver sección DAST) o app de escritorio |
| pandoc (opcional) | 3.14 | `winget install JohnMacFarlane.Pandoc --source winget` |

---

## 0. Levantar Juice Shop (base de todo)

```powershell
docker run --rm -d --name juiceshop -p 3000:3000 bkimminich/juice-shop
# Verificar que responde (debe dar 200):
(Invoke-WebRequest http://localhost:3000 -UseBasicParsing).StatusCode
```

## 1. Automatización funcional (Playwright + pytest) — ítem 3

Instalación (una sola vez, en la terminal de VS Code):

```powershell
python -m venv venv
venv\Scripts\activate
# Si PowerShell bloquea el script: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
pip install -r requirements.txt
playwright install chromium
```

Ejecución:

```powershell
pytest --headed                  # con navegador visible
pytest                           # sin ventana (modo CI)
pytest -m seguridad --headed     # solo pruebas de seguridad
# o con el script:
.\run_tests.ps1                  # normal   |   .\run_tests.ps1 -Headless
```

**Resultado esperado: `4 passed, 2 xfailed`.** Genera `reporte/reporte.html` y los videos en `test-results/`.
Las 2 pruebas en **XFAIL** (SQLi y XSS) documentan vulnerabilidades: en un pipeline real se quita el `@pytest.mark.xfail` y pasan a ser un Quality Gate que bloquea el despliegue.

Si un selector falla por un cambio de versión de Juice Shop:
```powershell
playwright codegen http://localhost:3000   # graba clics y genera el selector correcto
```

## 2. DAST con OWASP ZAP — ítem 2

ZAP se levantó como contenedor Docker compartiendo la red de Juice Shop (interfaz web Webswing):

```powershell
docker run --rm -d --name zap --network container:juiceshop -u zap `
  -v "${PWD}\evidencias:/zap/wrk:rw" `
  -e ZAP_WEBSWING_OPTS="-host 0.0.0.0 -port 8082 -config api.addrs.addr.name=.* -config api.addrs.addr.regex=true -config api.disablekey=true" `
  zaproxy/zap-stable zap-webswing.sh
```

Para enrutar el navegador por ZAP, primero mapea el puerto al crear Juice Shop:
`-p 127.0.0.1:8082:8082 -p 127.0.0.1:8081:8080`. Luego abre **http://localhost:8081/zap/** (la interfaz de ZAP) y, para pasar los tests por el proxy:

```powershell
$env:ZAP_PROXY = "http://127.0.0.1:8082"
pytest --headed
Remove-Item Env:ZAP_PROXY
# o: .\run_tests.ps1 -Zap
```

En ZAP: **Spider → AJAX Spider → Active Scan** sobre `http://localhost:3000`. Reporte en
`evidencias/zap_reporte.html` / `.json`. Vulnerabilidades evidenciadas: SQLi, DOM XSS, CSP, CORS y `/ftp` (ver `docs/02_dast_zap.md`).

## 3. Prueba de carga con k6 — ítem 4

```powershell
k6 run carga/juiceshop_load.js
```

Escenario: 200 VUs durante ~1,5 min. Umbrales: `p95 < 2000 ms`, error `< 5%`, checks `> 95%`.
Genera `carga/resultado_k6.json`. **k6 devuelve exit code 99 si un umbral se cruza** (es el hallazgo esperado: el p95 falla). Detalle en `docs/04_carga.md`.

## 4. Pipeline CI/CD — ítem 5

Diagrama Mermaid con los Quality Gates en `docs/05_pipeline.md` y el workflow en
`.github/workflows/ci.yml` (ver sección siguiente). Para exportar el diagrama a PNG: pega el
bloque Mermaid en https://mermaid.live y usa *Actions > PNG*.

## 5. Informe y normativa — ítems 6 y 7

- `docs/06_normativa.md` – Ley 19.628 / 21.719 + GDPR.
- `docs/INFORME_EP3.md` – informe final (dictamen **SISTEMA NO CERTIFICADO**).
- Regenerar el `.docx`: `pandoc docs\INFORME_EP3.md -o docs\INFORME_EP3.docx --toc --toc-depth=2`

---

## Integración continua (GitHub Actions)

El workflow `.github/workflows/ci.yml` se ejecuta en cada *push* y *pull request*:

- **Gate 1 – Playwright (real, bloqueante):** levanta Juice Shop como *service container*, instala las dependencias y corre `pytest`. Si algún test funcional falla, **la pipeline falla**. Es el gate que valida la app en cada cambio.
- **Gate 2 – ZAP** y **Gate 3 – k6 (informativos, `continue-on-error`):** se ejecutan como demostración y suben sus reportes como *artifacts*, pero **no bloquean** la pipeline, porque Juice Shop es vulnerable a propósito y siempre arrojarían alertas High y un p95 alto. En un pipeline de producción real se quitaría el `continue-on-error` y estos gates **bloquearían el despliegue**.

Ver el estado de las ejecuciones:
```powershell
gh run list --repo NotProblem001/ef4_juiceshop_playwright
```

## Detener todo

```powershell
docker stop juiceshop zap
Remove-Item Env:ZAP_PROXY -ErrorAction SilentlyContinue
```
Los contenedores se crean con `--rm`, así que se eliminan al detenerse.
