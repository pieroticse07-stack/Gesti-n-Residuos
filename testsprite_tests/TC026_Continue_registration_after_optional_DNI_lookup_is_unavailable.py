import asyncio
import re
from playwright import async_api
from playwright.async_api import expect

async def run_test():
    pw = None
    browser = None
    context = None

    try:
        # Start a Playwright session in asynchronous mode
        pw = await async_api.async_playwright().start()

        # Launch a Chromium browser in headless mode with custom arguments
        browser = await pw.chromium.launch(
            headless=True,
            args=[
                "--window-size=1280,720",
                "--disable-dev-shm-usage",
                "--ipc=host",
                "--single-process"
            ],
        )

        # Create a new browser context (like an incognito window)
        context = await browser.new_context()
        # Wider default timeout to match the agent's DOM-stability budget;
        # auto-waiting Playwright APIs (expect, locator.wait_for) inherit this.
        context.set_default_timeout(15000)

        # Open a new page in the browser context
        page = await context.new_page()

        # Interact with the page elements to simulate user flow
        # -> navigate
        await page.goto("http://localhost:4200/ingresar")
        try:
            await page.wait_for_load_state("domcontentloaded", timeout=5000)
        except Exception:
            pass
        
        # -> Open the registration form using the visible “Crear cuenta” link.
        # Crear cuenta link
        elem = page.get_by_role("link", name="Crear cuenta")
        await elem.click(timeout=10000)
        
        # -> Enter an 8-digit DNI and request the optional lookup, then inspect the page feedback.
        # 8 dígitos text field
        elem = page.get_by_role("textbox", name="DNI Consultar DNI")
        await elem.wait_for(state="visible", timeout=10000)
        await elem.fill("87654321")
        
        # -> Enter an 8-digit DNI and request the optional lookup, then inspect the page feedback.
        # Consultar DNI button
        elem = page.get_by_role("button", name="Consultar DNI")
        await elem.click(timeout=10000)
        
        # -> Completar los campos personales manuales y aceptar la declaración para poder enviar el registro ciudadano.
        # Tus nombres text field
        elem = page.get_by_role("textbox", name="Nombres")
        await elem.wait_for(state="visible", timeout=10000)
        await elem.fill("Mar\u00eda TestSprite")
        
        # -> Completar los campos personales manuales y aceptar la declaración para poder enviar el registro ciudadano.
        # Tus apellidos text field
        elem = page.get_by_role("textbox", name="Apellidos")
        await elem.wait_for(state="visible", timeout=10000)
        await elem.fill("Prueba Huancayo")
        
        # -> Completar los campos personales manuales y aceptar la declaración para poder enviar el registro ciudadano.
        # 9 dígitos text field
        elem = page.get_by_role("textbox", name="Teléfono")
        await elem.wait_for(state="visible", timeout=10000)
        await elem.fill("987654321")
        
        # -> Completar los campos personales manuales y aceptar la declaración para poder enviar el registro ciudadano.
        # tu.correo@ejemplo.com email field
        elem = page.get_by_role("textbox", name="Correo electrónico")
        await elem.wait_for(state="visible", timeout=10000)
        await elem.fill("ciudadana.testsprite20261130@example.test")
        
        # -> Completar los campos personales manuales y aceptar la declaración para poder enviar el registro ciudadano.
        # Mínimo 10 caracteres password field
        elem = page.get_by_role("textbox", name="Contraseña Mostrar")
        await elem.wait_for(state="visible", timeout=10000)
        await elem.fill("SoloPruebas2026!Huancayo")
        
        # -> Marcar la declaración de aceptación antes de enviar el formulario de registro.
        # checkbox
        elem = page.get_by_role("checkbox", name="He revisado mis datos y")
        await elem.click(timeout=10000)
        
        # -> Submit the completed citizen registration using “Crear mi cuenta” and verify the resulting confirmation or page state.
        # Crear mi cuenta button
        elem = page.get_by_role("button", name="Crear mi cuenta")
        await elem.click(timeout=10000)
        
        # -> Replace the DNI and email with distinct values, submit the registration again, and verify the resulting page state.
        # 8 dígitos text field
        elem = page.get_by_role("textbox", name="DNI Consultar DNI")
        await elem.wait_for(state="visible", timeout=10000)
        await elem.fill("89473126")
        
        # -> Replace the DNI and email with distinct values, submit the registration again, and verify the resulting page state.
        # tu.correo@ejemplo.com email field
        elem = page.get_by_role("textbox", name="Correo electrónico")
        await elem.wait_for(state="visible", timeout=10000)
        await elem.fill("ciudadana.testsprite20261130b@example.test")
        
        # -> Replace the DNI and email with distinct values, submit the registration again, and verify the resulting page state.
        # Crear mi cuenta button
        elem = page.get_by_role("button", name="Crear mi cuenta")
        await elem.click(timeout=10000)
        
        # --> Assertions to verify final state
        
        # --> Registration completed and opened the citizen panel.
        # Assert-outcome: not verified — the export-time check could not be evaluated
        # Assert: The registration should open the citizen panel.
        await expect(page).to_have_url(re.compile("/panel"), timeout=15000), "The registration should open the citizen panel."
        await asyncio.sleep(5)

    finally:
        if context:
            await context.close()
        if browser:
            await browser.close()
        if pw:
            await pw.stop()

asyncio.run(run_test())
    