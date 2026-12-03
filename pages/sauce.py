"""Page objects for the public SauceDemo training application."""
import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC


class BasePage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    def visible(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def click(self, locator):
        self.wait.until(EC.element_to_be_clickable(locator)).click()
        logging.info("Clicked %s", locator)

    def text(self, locator):
        return self.visible(locator).text

    def fill(self, locator, value):
        self.visible(locator).send_keys(value)


class LoginPage(BasePage):
    _USER = (By.ID, "user-name")
    _PASSWORD = (By.ID, "password")
    _SUBMIT = (By.ID, "login-button")
    _ERROR = (By.CSS_SELECTOR, "[data-test='error']")

    def login(self, user, password):
        self.driver.get("https://www.saucedemo.com/")
        self.fill(self._USER, user)
        self.fill(self._PASSWORD, password)
        self.click(self._SUBMIT)
        logging.info("Submitted login form")
        return self

    def error(self):
        return self.text(self._ERROR)


class InventoryPage(BasePage):
    _TITLE = (By.CLASS_NAME, "title")
    _ITEM = (By.CLASS_NAME, "inventory_item")
    _NAME = (By.CLASS_NAME, "inventory_item_name")
    _PRICE = (By.CLASS_NAME, "inventory_item_price")
    _SORT = (By.CLASS_NAME, "product_sort_container")
    _ADD = (By.CSS_SELECTOR, "button[id^='add-to-cart']")
    _BADGE = (By.CLASS_NAME, "shopping_cart_badge")
    _CART = (By.CLASS_NAME, "shopping_cart_link")

    def title(self):
        return self.text(self._TITLE)

    def products(self):
        self.visible(self._ITEM)
        return self.driver.find_elements(*self._ITEM)

    def names(self):
        return [p.find_element(*self._NAME).text for p in self.products()]

    def prices(self):
        return [float(p.find_element(*self._PRICE).text.lstrip('$')) for p in self.products()]

    def sort(self, value):
        Select(self.visible(self._SORT)).select_by_value(value)
        logging.info("Sorted inventory: %s", value)

    def add_first(self):
        first = self.products()[0]
        name = first.find_element(*self._NAME).text
        first.find_element(*self._ADD).click()
        logging.info("Added product: %s", name)
        return name

    def badge(self):
        return self.text(self._BADGE)

    def open_cart(self):
        self.click(self._CART)
        return CartPage(self.driver)


class CartPage(BasePage):
    _TITLE = (By.CLASS_NAME, "title")
    _NAME = (By.CLASS_NAME, "inventory_item_name")
    _REMOVE = (By.CSS_SELECTOR, "button[id^='remove-']")
    _CHECKOUT = (By.ID, "checkout")
    _BADGE = (By.CLASS_NAME, "shopping_cart_badge")

    def names(self):
        self.visible(self._TITLE)
        return [e.text for e in self.driver.find_elements(*self._NAME)]

    def remove_first(self):
        self.click(self._REMOVE)
        self.wait.until(EC.invisibility_of_element_located(self._REMOVE))

    def badge_present(self):
        return bool(self.driver.find_elements(*self._BADGE))

    def checkout(self):
        self.click(self._CHECKOUT)
        return CheckoutInfoPage(self.driver)


class CheckoutInfoPage(BasePage):
    _FIRST = (By.ID, "first-name")
    _LAST = (By.ID, "last-name")
    _ZIP = (By.ID, "postal-code")
    _CONTINUE = (By.ID, "continue")

    def continue_with(self, first, last, postal):
        self.fill(self._FIRST, first)
        self.fill(self._LAST, last)
        self.fill(self._ZIP, postal)
        self.click(self._CONTINUE)
        return CheckoutOverviewPage(self.driver)


class CheckoutOverviewPage(BasePage):
    _NAME = (By.CLASS_NAME, "inventory_item_name")
    _TOTAL = (By.CLASS_NAME, "summary_total_label")
    _FINISH = (By.ID, "finish")

    def product_name(self):
        return self.text(self._NAME)

    def total(self):
        return self.text(self._TOTAL)

    def finish(self):
        self.click(self._FINISH)
        return CheckoutCompletePage(self.driver)


class CheckoutCompletePage(BasePage):
    _CONFIRMATION = (By.CLASS_NAME, "complete-header")

    def confirmation(self):
        return self.text(self._CONFIRMATION)
