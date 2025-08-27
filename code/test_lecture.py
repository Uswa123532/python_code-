import pytest
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, StaleElementReferenceException


# ---------- Base Page (Encapsulation & Inheritance) ----------
class BasePage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 15)

    def click(self, locator):
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def type_text(self, locator, text):
        self.wait.until(EC.visibility_of_element_located(locator)).send_keys(text)

    def wait_for_element(self, locator):
        return self.wait.until(EC.presence_of_element_located(locator))


# ---------- Login Page ----------
class LoginPage(BasePage):
    EMAIL_INPUT = (By.ID, "email")
    PASSWORD_INPUT = (By.ID, "pass")
    SIGN_IN_BTN = (By.ID, "send2")

    def login(self, email, password):
        self.type_text(self.EMAIL_INPUT, email)
        self.type_text(self.PASSWORD_INPUT, password + Keys.RETURN)


# ---------- Home Page ----------
class HomePage(BasePage):
    def navigate_to_category(self, category_name):
        """Polymorphism: Works for any category name, not just Women"""
        for attempt in range(3):
            try:
                self.click((By.LINK_TEXT, category_name))
                print(f"Clicked '{category_name}'.")
                break
            except StaleElementReferenceException:
                print(f"Retrying click on {category_name}...")
                time.sleep(1)


# ---------- Product Page ----------
class ProductPage(BasePage):
    FIRST_PRODUCT = (By.CSS_SELECTOR, "li.product-item a.product-item-link")
    SIZE_OPTION = (By.CSS_SELECTOR, "div.swatch-attribute.size div.swatch-option")
    COLOR_OPTION = (By.CSS_SELECTOR, "div.swatch-attribute.color div.swatch-option")
    ADD_TO_CART_BTN = (By.ID, "product-addtocart-button")
    CART_ICON = (By.CSS_SELECTOR, "a.showcart")

    def select_first_product(self):
        product = self.wait.until(EC.element_to_be_clickable(self.FIRST_PRODUCT))
        print("First product found:", product.text)
        product.click()

    def add_to_cart(self):
        try:
            self.click(self.SIZE_OPTION)
            self.click(self.COLOR_OPTION)
            self.wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, "div.loading-mask")))
            self.click(self.ADD_TO_CART_BTN)
            self.wait.until(EC.text_to_be_present_in_element((By.CSS_SELECTOR, "span.counter-number"), "1"))
            print("Product added to cart!")
        except TimeoutException:
            print("Add to cart failed - maybe out of stock.")

    def open_cart(self):
        self.click(self.CART_ICON)
        print("Opened mini cart.")


# ---------- Pytest Fixture ----------
@pytest.fixture(scope="session")
def driver():
    driver = webdriver.Chrome()
    driver.maximize_window()
    yield driver
    driver.quit()


# ---------- Test Case (with Annotation) ----------
@pytest.mark.order(1)
def test_magento_checkout(driver):
    driver.get("https://magento2demo.firebearstudio.com/")

    # Sign In
    driver.find_element(By.LINK_TEXT, "Sign In").click()
    login_page = LoginPage(driver)
    login_page.login("roni_cost@example.com", "Uswa@123")

    # Navigate → Women → Tops
    home = HomePage(driver)
    home.navigate_to_category("Women")
    home.navigate_to_category("Tops")

    # Select product & add to cart
    product_page = ProductPage(driver)
    product_page.select_first_product()
    product_page.add_to_cart()
    product_page.open_cart()

    time.sleep(3)  # visual confirmation

