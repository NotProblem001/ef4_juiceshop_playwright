"""
Pruebas de regresion de SEGURIDAD (vinculadas al Capitulo 1 y al Quality Gate).

Juice Shop es vulnerable POR DISENO, por eso estas pruebas se marcan "xfail":
en el reporte aparecen como "fallo esperado" (XFAIL).
- Si el equipo corrige el codigo, la prueba pasa a XPASS -> evidencia de mitigacion.
- En un pipeline real se quita el xfail: si la prueba falla, se DETIENE el despliegue.
"""
from urllib.parse import quote

import pytest
from playwright.sync_api import Page, expect

from conftest import BASE_URL

CARRITO = "button[aria-label='Show the shopping cart']"


@pytest.mark.seguridad
@pytest.mark.xfail(reason="Juice Shop es vulnerable a SQL Injection en el login (OWASP A03)")
def test_login_resiste_sql_injection(page: Page, login):
    login("' OR 1=1--", "cualquiera")

    # Una app segura muestra error y NO inicia sesion
    expect(page.get_by_text("Invalid email or password.")).to_be_visible(timeout=5_000)
    expect(page.locator(CARRITO)).to_be_hidden()


@pytest.mark.seguridad
@pytest.mark.xfail(reason="Juice Shop es vulnerable a DOM XSS en la busqueda (OWASP A03)")
def test_busqueda_resiste_xss(page: Page):
    dialogos = []

    def registrar(dialogo):
        dialogos.append(dialogo.message)
        dialogo.dismiss()

    page.on("dialog", registrar)

    payload = "<iframe src=\"javascript:alert('xss')\">"
    page.goto(f"{BASE_URL}/#/search?q={quote(payload)}")
    page.wait_for_timeout(3_000)

    # Una app segura NO ejecuta el script inyectado (no aparece alert)
    assert dialogos == [], f"Se ejecuto JavaScript inyectado: {dialogos}"
