"""
Pruebas funcionales de autenticacion.
"""
import re

from playwright.sync_api import Page, expect

CARRITO = "button[aria-label='Show the shopping cart']"


def test_login_exitoso(page: Page, login):
    login()
    expect(page.locator(CARRITO)).to_be_visible(timeout=10_000)


def test_login_credenciales_invalidas(page: Page, login):
    login("noexiste@juice-sh.op", "claveIncorrecta123")

    expect(page.get_by_text("Invalid email or password.")).to_be_visible(timeout=10_000)
    # Juice Shop 20.4.0 muestra el carrito tambien a anonimos; sin sesion se queda en /#/login
    # (antes: expect(page.locator(CARRITO)).to_be_hidden())
    expect(page).to_have_url(re.compile(r".*/#/login"))
