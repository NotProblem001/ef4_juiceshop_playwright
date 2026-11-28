# EF4 ISY1102 – Automatización de pruebas sobre OWASP Juice Shop (Playwright + Python)

Pruebas automatizadas contra **http://localhost:3000** (Juice Shop en Docker).

## Estructura

```
ef4_juiceshop_playwright/
├── conftest.py               # URL base, login, cierre de popups, proxy ZAP opcional
├── pytest.ini                # Opciones: Chromium, video, reporte HTML
├── requirements.txt
├── run_tests.ps1             # Script de ejecución para Windows
└── tests/
    ├── test_flujo_compra.py  # Flujo crítico: búsqueda, login + carrito
    ├── test_login.py         # Login exitoso y credenciales inválidas
    └── test_seguridad.py     # Regresión de seguridad: SQLi y XSS (xfail)
```

## Requisitos

1. Docker Desktop con Juice Shop corriendo:
   `docker run --rm -p 3000:3000 bkimminich/juice-shop`
2. Python 3.9 o superior.
3. (Opcional) OWASP ZAP escuchando en `127.0.0.1:8082`.

## Instalación (una sola vez, en la terminal de VS Code)

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

## Ejecución

```powershell
pytest --headed                     # con navegador visible
pytest                              # sin ventana (modo CI/CD)
pytest -m seguridad --headed        # solo pruebas de seguridad
```

Con tráfico a través de ZAP (para que registre y escanee pasivamente):

```powershell
$env:ZAP_PROXY = "http://127.0.0.1:8082"
pytest --headed
Remove-Item Env:ZAP_PROXY           # para volver a ejecutar sin ZAP
```

O con el script: `.\run_tests.ps1`, `.\run_tests.ps1 -Zap`, `.\run_tests.ps1 -Headless`.
(Si PowerShell bloquea el script: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.)

## Evidencias generadas

- `reporte/reporte.html` – reporte con el resultado de cada prueba.
- `test-results/` – video de cada prueba y `evidencia_carrito.png`.

## Resultado esperado

| Prueba | Resultado |
|---|---|
| test_busqueda_de_producto | PASSED |
| test_login_y_agregar_al_carrito | PASSED |
| test_login_exitoso | PASSED |
| test_login_credenciales_invalidas | PASSED |
| test_login_resiste_sql_injection | XFAIL (la app es vulnerable) |
| test_busqueda_resiste_xss | XFAIL (la app es vulnerable) |

Las pruebas de seguridad en **XFAIL** documentan las vulnerabilidades del Capítulo 1.
En un pipeline real se quita `@pytest.mark.xfail` y esas pruebas funcionan como
**Quality Gate**: si fallan, se detiene el despliegue.

## Si un selector falla

Juice Shop cambia entre versiones. Para encontrar el selector correcto:

```powershell
playwright codegen http://localhost:3000
```

Se abre un navegador que graba tus clics y genera el código Python con los selectores.
