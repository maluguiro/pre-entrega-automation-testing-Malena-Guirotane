# Proyecto final — QA Automation | Malena Guirotane

Framework de pruebas funcionales UI sobre [SauceDemo](https://www.saucedemo.com/) y de contratos HTTP sobre [JSONPlaceholder](https://jsonplaceholder.typicode.com/). Proyecto integrador de Talento Tech.

## Tecnología y estructura

Python 3.12 (recomendado), Selenium WebDriver, Pytest, Requests, pytest-html, Git y GitHub Actions.

| Ruta | Responsabilidad |
|---|---|
| `pages/sauce.py` | Page Objects de login, inventario, carrito y checkout |
| `tests/test_saucedemo.py` | Flujos UI y aserciones independientes |
| `tests_api/test_posts.py` | Contratos API y escenarios de error |
| `data/` | CSV de credenciales públicas de demo y JSON de checkout ficticio |
| `conftest.py` | Fixture de navegador, capturas y extensión del reporte |
| `pytest.ini` | Selección de pruebas, marcadores, reportes y logs |
| `.github/workflows/qa.yml` | Ejecución automatizada y artefactos |
| `reports/` | Evidencias de ejecución |

## Instalación y ejecución

Requisitos: Python 3.12, Chrome actualizado, conexión a las aplicaciones demo. Selenium Manager administra el WebDriver compatible.

Windows (PowerShell):

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest
```

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
HEADLESS=1 python -m pytest
```

Para ejecutar solo una capa: `python -m pytest -m ui` o `python -m pytest -m api`. Se puede establecer `CHROME_BINARY` para indicar la ruta local de Chromium/Chrome. Cada prueba de interfaz usa una sesión aislada.

## Inventario de casos

| ID | Caso | Resultado esperado |
|---|---|---|
| UI-01 | Login válido | Acceso a Products |
| UI-02 | Contraseña inválida | Error y acceso denegado |
| UI-03 | Usuario bloqueado | Error de usuario bloqueado |
| UI-04 | Catálogo | Productos, nombres y precios válidos |
| UI-05 | Orden ascendente | Precios de menor a mayor |
| UI-06 | Orden descendente | Precios de mayor a menor |
| UI-07 | Añadir producto | Badge 1 y producto correcto en carrito |
| UI-08 | Retirar producto | Carrito vacío sin badge |
| UI-09 | Checkout completo | Confirmación de compra de demo |
| API-01 | GET post existente | 200 y contrato JSON válido |
| API-02 | POST post | 201, identificador y payload devuelto |
| API-03 | DELETE simulado | 200 y objeto vacío |
| API-04 | GET post inexistente | 404 y objeto vacío |

JSONPlaceholder simula escrituras: POST y DELETE no persisten cambios reales. No se afirma persistencia ni encadenamiento CRUD real. Los datos de checkout no pertenecen a personas reales; las credenciales de SauceDemo son las públicas de práctica.

## Evidencia y CI

Al ejecutar, abrir `reports/reporte.html` en un navegador: el reporte muestra resultado, duración, detalles de fallos y capturas UI integradas. `reports/ejecucion.log` registra pasos clave y respuestas HTTP. Los screenshots se guardan en `reports/screenshots/` con fecha UTC y nombre de la prueba. Una falla de API no puede generar captura de navegador. Los errores de infraestructura se distinguen de defectos funcionales.

GitHub Actions ejecuta la suite al publicar cambios y al abrir un PR; los artefactos `qa-results` se cargan incluso si fallan pruebas. Descargar el reporte desde la ejecución concreta para consultar evidencia actual. Las evidencias antiguas de pre-entrega no representan el estado de la suite final.
