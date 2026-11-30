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
        
        # -> Open the citizen registration page using the visible “Crear cuenta” link.
        # Crear cuenta link
        elem = page.get_by_role("link", name="Crear cuenta")
        await elem.click(timeout=10000)
        
        # -> Enter unique synthetic DNI, citizen names, phone number, and email in the registration form.
        # 8 dígitos text field
        elem = page.get_by_role("textbox", name="DNI Consultar DNI")
        await elem.wait_for(state="visible", timeout=10000)
        await elem.fill("87654321")
        
        # -> Enter unique synthetic DNI, citizen names, phone number, and email in the registration form.
        # Tus nombres text field
        elem = page.get_by_role("textbox", name="Nombres")
        await elem.wait_for(state="visible", timeout=10000)
        await elem.fill("TestSprite Ciudadana")
        
        # -> Enter unique synthetic DNI, citizen names, phone number, and email in the registration form.
        # Tus apellidos text field
        elem = page.get_by_role("textbox", name="Apellidos")
        await elem.wait_for(state="visible", timeout=10000)
        await elem.fill("QA Huancayo")
        
        # -> Enter unique synthetic DNI, citizen names, phone number, and email in the registration form.
        # 9 dígitos text field
        elem = page.get_by_role("textbox", name="Teléfono")
        await elem.wait_for(state="visible", timeout=10000)
        await elem.fill("987654321")
        
        # -> Enter unique synthetic DNI, citizen names, phone number, and email in the registration form.
        # tu.correo@ejemplo.com email field
        elem = page.get_by_role("textbox", name="Correo electrónico")
        await elem.wait_for(state="visible", timeout=10000)
        await elem.fill("ciudadana.qa.20261130@example.test")
        
        # -> Complete the password and consent fields, then submit “Crear mi cuenta” and verify the registration result.
        # Mínimo 10 caracteres password field
        elem = page.get_by_role("textbox", name="Contraseña Mostrar")
        await elem.wait_for(state="visible", timeout=10000)
        await elem.fill("SoloPruebas2026!Huancayo")
        
        # -> Complete the password and consent fields, then submit “Crear mi cuenta” and verify the registration result.
        # checkbox
        elem = page.get_by_role("checkbox", name="He revisado mis datos y")
        await elem.click(timeout=10000)
        
        # -> Complete the password and consent fields, then submit “Crear mi cuenta” and verify the registration result.
        # Crear mi cuenta button
        elem = page.get_by_role("button", name="Crear mi cuenta")
        await elem.click(timeout=10000)
        
        # -> Sign out from the citizen dashboard so the new account can be tested through the sign-in form.
        # Cerrar sesión button
        elem = page.get_by_role("button", name="Cerrar sesión")
        await elem.click(timeout=10000)
        
        # -> Open the “Iniciar sesión” page and inspect the sign-in form before entering credentials.
        # Iniciar sesión link
        elem = page.get_by_role("link", name="Iniciar sesión")
        await elem.click(timeout=10000)
        
        # -> Enter the newly created citizen account’s email and password, submit “Ingresar,” and verify the protected dashboard and citizen role.
        # tu.correo@ejemplo.com email field
        elem = page.get_by_role("textbox", name="Correo electrónico")
        await elem.wait_for(state="visible", timeout=10000)
        await elem.fill("ciudadana.qa.20261130@example.test")
        
        # -> Enter the newly created citizen account’s email and password, submit “Ingresar,” and verify the protected dashboard and citizen role.
        # Mínimo 10 caracteres password field
        elem = page.get_by_role("textbox", name="Contraseña Mostrar")
        await elem.wait_for(state="visible", timeout=10000)
        await elem.fill("SoloPruebas2026!Huancayo")
        
        # -> Enter the newly created citizen account’s email and password, submit “Ingresar,” and verify the protected dashboard and citizen role.
        # Ingresar button
        elem = page.get_by_role("button", name="Ingresar")
        await elem.click(timeout=10000)
        
        # --> Assertions to verify final state
        
        # --> The protected dashboard is displayed at /panel.
        # Assert-outcome: not verified — the export-time check could not be evaluated
        # Assert: The protected dashboard URL should contain /panel.
        await expect(page).to_have_url(re.compile("/panel"), timeout=15000), "The protected dashboard URL should contain /panel."
        await asyncio.sleep(5)

    finally:
        if context:
            await context.close()
        if browser:
            await browser.close()
        if pw:
            await pw.stop()

asyncio.run(run_test())
    