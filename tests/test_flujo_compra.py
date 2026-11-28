"""
Flujo critico de negocio (regresion funcional):
Login -> Buscar producto -> Agregar al carrito -> Verificar carrito
"""
import re

from playwright.sync_api import Page, expect

from conftest import BASE_URL

CARRITO = "button[aria-label='Show the shopping cart']"


def test_busqueda_de_producto(page: Page):
    page.goto(f"{BASE_URL}/#/search?q=apple")

    # Assertion: el resultado de busqueda muestra Apple Juice
    expect(page.get_by_text("Apple Juice").first).to_be_visible(timeout=10_000)


def test_login_y_agregar_al_carrito(page: Page, login):
    # Paso 1: login
    login()

    # Assertion 1: login exitoso (aparece el boton del carrito)
    boton_carrito = page.locator(CARRITO)
    expect(boton_carrito).to_be_visible(timeout=10_000)

    # Paso 2: agregar el primer producto del catalogo (Apple Juice)
    page.locator("button[aria-label='Add to Basket']").first.click()

    # Assertion 2: mensaje de confirmacion con el nombre del producto
    confirmacion = page.locator("[class*='snack-bar']").filter(has_text="Apple Juice").first
    expect(confirmacion).to_be_visible(timeout=10_000)

    # Paso 3: abrir el carrito
    boton_carrito.click()
    expect(page).to_have_url(re.compile(r".*/basket"))

    # Assertion 3: el producto esta en el carrito
    fila = page.locator("[class*='mat-column-product']").filter(has_text="Apple Juice").first
    expect(fila).to_be_visible(timeout=10_000)

    page.screenshot(path="test-results/evidencia_carrito.png", full_page=True)
