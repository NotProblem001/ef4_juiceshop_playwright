"""
Configuracion comun de las pruebas (pytest + Playwright).

- JUICE_SHOP_URL : URL de Juice Shop (por defecto http://localhost:3000)
- ZAP_PROXY      : si se define (ej. http://127.0.0.1:8082), el navegador
                   enruta todo su trafico por OWASP ZAP para escaneo pasivo.
"""
import os

import pytest
from playwright.sync_api import Page

BASE_URL = os.getenv("JUICE_SHOP_URL", "http://localhost:3000").rstrip("/")
ZAP_PROXY = os.getenv("ZAP_PROXY", "").strip()

ADMIN_EMAIL = "admin@juice-sh.op"   # usuario por defecto de Juice Shop
ADMIN_PASSWORD = "admin123"


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    """Si ZAP_PROXY esta definido, el navegador sale por el proxy de ZAP.
    Playwright fuerza que localhost tambien pase por el proxy."""
    if ZAP_PROXY:
        return {**browser_type_launch_args, "proxy": {"server": ZAP_PROXY}}
    return browser_type_launch_args


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    """Ventana de tamano fijo e ignorar el certificado de ZAP (si se usa)."""
    return {
        **browser_context_args,
        "viewport": {"width": 1366, "height": 900},
        "ignore_https_errors": True,
    }


@pytest.fixture(autouse=True)
def omitir_popups(page: Page):
    """Pre-carga las cookies que cierran el dialogo de bienvenida y el aviso
    de cookies de Juice Shop, para que no interfieran con los clics."""
    page.context.add_cookies([
        {"name": "welcomebanner_status", "value": "dismiss", "url": BASE_URL},
        {"name": "cookieconsent_status", "value": "dismiss", "url": BASE_URL},
    ])
    yield


@pytest.fixture
def login(page: Page):
    """Devuelve una funcion para iniciar sesion: login(email, password)."""
    def _login(email: str = ADMIN_EMAIL, password: str = ADMIN_PASSWORD) -> None:
        page.goto(f"{BASE_URL}/#/login")
        page.locator("#email").fill(email)
        page.locator("#password").fill(password)
        page.locator("#loginButton").click()
    return _login
