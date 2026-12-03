"""Fixture de navegador y evidencia automática de fallos."""
from pathlib import Path
from datetime import datetime, timezone
import os
import re
import logging
import pytest
import pytest_html
from selenium import webdriver

CAPTURAS = Path(__file__).parent / "reports" / "screenshots"


@pytest.fixture
def driver(request):
    options = webdriver.ChromeOptions()
    if os.getenv("HEADLESS", "0") == "1":
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1440,900")
    if os.getenv("CHROME_BINARY"):
        options.binary_location = os.environ["CHROME_BINARY"]
    navegador = webdriver.Chrome(options=options)
    try:
        navegador.set_page_load_timeout(30)
        logging.info("Starting browser for %s", request.node.name)
        yield navegador
    finally:
        navegador.quit()
        logging.info("Browser closed")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    resultado = yield
    reporte = resultado.get_result()
    setattr(item, f"rep_{reporte.when}", reporte)
    if reporte.failed and reporte.when in {"setup", "call"}:
        navegador = item.funcargs.get("driver")
        if navegador is not None:
            try:
                CAPTURAS.mkdir(parents=True, exist_ok=True)
                timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
                safe_name = re.sub(r"[^\w.-]", "_", item.name)
                ruta = CAPTURAS / f"{timestamp}_{safe_name}.png"
                if not navegador.save_screenshot(str(ruta)):
                    raise RuntimeError("Screenshot could not be saved")
                reporte.extras = getattr(reporte, "extras", []) + [
                    pytest_html.extras.png(navegador.get_screenshot_as_base64(), name=ruta.name)
                ]
                logging.error("Failure screenshot: %s", ruta)
            except Exception:
                logging.exception("Unable to capture screenshot")


def pytest_html_report_title(report):
    report.title = "QA Automation — UI & API"
