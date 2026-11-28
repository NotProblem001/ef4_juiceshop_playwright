# Ítem 3 – Automatización funcional (Playwright + pytest)

**Herramientas:** Python 3.12.10 · pytest 9.2.0 · pytest-playwright 0.10.0 (Playwright 1.65.2, Chromium) · pytest-html 4.2.0
**Objetivo:** OWASP Juice Shop 20.4.0-SNAPSHOT en Docker (http://localhost:3000)
**Ejecución:** `pytest --headed` desde la terminal de VS Code (o `.\run_tests.ps1`)

## 1. Justificación de qué se automatizó

| Criterio | Aplicación en Juice Shop |
|---|---|
| **Frecuencia (regresión)** | Login, búsqueda y carrito se usan en cada sesión y se rompen fácilmente con cualquier cambio en el front-end Angular. Automatizarlos permite repetirlos en cada commit sin costo manual. |
| **Riesgo** | El **login** protege la identidad y los datos personales del usuario. La **compra (carrito)** es el flujo crítico de negocio. Un fallo en cualquiera de los dos tiene un impacto alto en la seguridad y en los ingresos. |
| **Facilidad** | Son flujos estables y deterministas, con selectores accesibles (`#email`, `#password`, `#loginButton`, `aria-label`). Las ventanas emergentes se omiten con cookies (`conftest.py::omitir_popups`). |
| **Seguridad (regresión)** | Dos pruebas verifican que la app resista **SQL Injection** y **XSS**. Así, los hallazgos DAST (SEG-01 y SEG-02) quedan convertidos en pruebas repetibles. |

## 2. Matriz de casos automatizados

| ID | Script | Herramienta | Assertion principal | Resultado | Observación |
|---|---|---|---|---|---|
| AUT-01 | `tests/test_flujo_compra.py::test_busqueda_de_producto` | Playwright + pytest | El resultado de buscar `apple` muestra "Apple Juice" | ✅ PASSED | Regresión de la búsqueda |
| AUT-02 | `tests/test_flujo_compra.py::test_login_y_agregar_al_carrito` | Playwright + pytest | Login OK → snack-bar "Apple Juice" → URL `/basket` → fila "Apple Juice" en el carrito | ✅ PASSED | Flujo crítico de compra; genera `test-results/evidencia_carrito.png` |
| AUT-03 | `tests/test_login.py::test_login_exitoso` | Playwright + pytest | Tras el login con admin, el botón del carrito es visible | ✅ PASSED | ⚠️ En la versión 20.4.0 el carrito también se ve sin sesión, por lo que la assertion es débil (ver §4) |
| AUT-04 | `tests/test_login.py::test_login_credenciales_invalidas` | Playwright + pytest | Aparece "Invalid email or password." y la URL sigue en `/#/login` | ✅ PASSED | Assertion ajustada a la versión 20.4.0 (ver §4) |
| AUT-05 | `tests/test_seguridad.py::test_login_resiste_sql_injection` | Playwright + pytest (`@seguridad`) | Con `' OR 1=1--` debe aparecer un error y no iniciar sesión | ⚠️ XFAIL | La app es vulnerable: el login se salta la autenticación (SEG-01, OWASP A05:2025 Injection) |
| AUT-06 | `tests/test_seguridad.py::test_busqueda_resiste_xss` | Playwright + pytest (`@seguridad`) | `<iframe src="javascript:alert('xss')">` en la búsqueda **no** debe ejecutar ningún `alert` | ⚠️ XFAIL | La app es vulnerable: se ejecuta el `alert` (SEG-02, DOM XSS) |

**Resumen de la ejecución:** `4 passed, 2 xfailed` (EV02). Reporte HTML: `reporte/reporte.html` (EV03). Hay un video por cada test en `test-results/*/video.webm`.

## 3. ¿Por qué XFAIL?

Juice Shop es **vulnerable por diseño**. Las pruebas de seguridad describen el comportamiento *seguro* esperado y se marcan con `@pytest.mark.xfail`: hoy fallan ("fallo esperado") y eso documenta la vulnerabilidad sin romper la ejecución.

- Si el equipo corrige el código, la prueba pasa a **XPASS**, lo que sirve como evidencia de que la mitigación funciona.
- **En un pipeline real se quita el `xfail`.** En ese caso las pruebas `@seguridad` pasan a formar parte del **Quality Gate 1**: si fallan, el pipeline **bloquea el despliegue**. Es lo que se exige en el diagrama CI/CD (100 % pass y sin XFAIL de seguridad).

## 4. Registro de cambios en los tests del profesor

| Archivo | Cambio | Motivo |
|---|---|---|
| `tests/test_login.py` (AUT-04) | `expect(page.locator(CARRITO)).to_be_hidden()` → `expect(page).to_have_url(re.compile(r".*/#/login"))` y `import re` | En la imagen actual `bkimminich/juice-shop` (**20.4.0-SNAPSHOT**), el botón "Show the shopping cart" ("Your Basket 0") se muestra **también a los usuarios anónimos**. Se verificó que sin token el botón está visible, así que la prueba fallaba aunque la app rechazaba el login. Ahora el indicador de "sin sesión" es que la app se queda en `/#/login` (con un login exitoso redirige a `/#/search`). |

Observaciones sin cambio (para mejorar a futuro):
- AUT-03 debería verificar un indicador exclusivo de la sesión, como la presencia de `token` en `localStorage` o el botón *Logout* del menú *Account*.
- AUT-05 usa el mismo selector `CARRITO ... to_be_hidden()`. Hoy da XFAIL correctamente, pero si la app se corrigiera seguiría fallando por el selector. Habría que cambiarlo por la misma verificación de URL antes de quitar el `xfail`.
