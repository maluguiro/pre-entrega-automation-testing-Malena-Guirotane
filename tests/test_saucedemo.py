"""Independent functional UI cases using Page Objects and external data."""
import csv
import json
from pathlib import Path
import pytest
from pages.sauce import LoginPage, InventoryPage

DATA = Path(__file__).resolve().parents[1] / "data"
with (DATA / "login.csv").open(encoding="utf-8", newline="") as file:
    LOGIN_CASES = list(csv.DictReader(file))


@pytest.fixture
def inventory(driver):
    case = LOGIN_CASES[0]
    LoginPage(driver).login(case["user"], case["password"])
    page = InventoryPage(driver)
    assert page.title() == "Products"
    return page


@pytest.mark.ui
@pytest.mark.parametrize("case", LOGIN_CASES, ids=[c["case"] for c in LOGIN_CASES])
def test_login(driver, case):
    login = LoginPage(driver).login(case["user"], case["password"])
    if case["expected_error"]:
        assert case["expected_error"] in login.error()
        assert "/inventory.html" not in driver.current_url
    else:
        assert InventoryPage(driver).title() == "Products"
        assert "/inventory.html" in driver.current_url
        assert driver.title == "Swag Labs"


@pytest.mark.ui
def test_catalog(inventory):
    names = inventory.names()
    prices = inventory.prices()
    assert names and all(names)
    assert len(names) == len(prices)
    assert all(price > 0 for price in prices)


@pytest.mark.ui
@pytest.mark.parametrize("order,reverse", [("lohi", False), ("hilo", True)])
def test_sort_prices(inventory, order, reverse):
    inventory.sort(order)
    prices = inventory.prices()
    assert len(prices) > 1
    assert prices == sorted(prices, reverse=reverse)


@pytest.mark.ui
def test_add_to_cart(inventory):
    name = inventory.add_first()
    assert inventory.badge() == "1"
    assert inventory.open_cart().names() == [name]


@pytest.mark.ui
def test_remove_from_cart(inventory):
    name = inventory.add_first()
    cart = inventory.open_cart()
    assert cart.names() == [name]
    cart.remove_first()
    assert cart.names() == []
    assert not cart.badge_present()


@pytest.mark.ui
def test_complete_checkout(inventory):
    data = json.loads((DATA / "checkout.json").read_text(encoding="utf-8"))
    name = inventory.add_first()
    cart = inventory.open_cart()
    assert cart.names() == [name]
    overview = cart.checkout().continue_with(**data)
    assert overview.product_name() == name
    assert overview.total().startswith("Total: $")
    assert overview.finish().confirmation() == "Thank you for your order!"
