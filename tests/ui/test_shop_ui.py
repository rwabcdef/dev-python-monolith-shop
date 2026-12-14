"""Selenium browser tests for the React UI (testing stack).

Needs Google Chrome installed; Selenium Manager fetches a matching driver.
Set SHOP_UI_HEADLESS=0 to watch the browser.
"""
import os

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from tests.conftest import BASE_URL, USERS

pytestmark = pytest.mark.ui
TIMEOUT = 20


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    if os.getenv("SHOP_UI_HEADLESS", "1") != "0":
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1400,1000")
    # Chrome's "password found in a data breach" popup swallows real clicks
    # after logging in with the dev passwords, so switch password checks off.
    options.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    })
    options.add_argument("--disable-features=PasswordLeakDetection")
    drv = webdriver.Chrome(options=options)
    yield drv
    drv.quit()


def tid(value: str) -> tuple[str, str]:
    return By.CSS_SELECTOR, f'[data-testid="{value}"]'


def wait(drv: WebDriver):
    return WebDriverWait(drv, TIMEOUT)


def open_shop(drv: WebDriver, path: str = "/") -> None:
    drv.get(BASE_URL + path)
    wait(drv).until(EC.presence_of_element_located(tid("nav-home")))


def login(drv: WebDriver, user: str) -> None:
    username, password = USERS[user]
    open_shop(drv)
    wait(drv).until(EC.element_to_be_clickable(tid("nav-login"))).click()
    wait(drv).until(EC.presence_of_element_located((By.ID, "username"))).send_keys(username)
    drv.find_element(By.ID, "password").send_keys(password)
    drv.find_element(By.ID, "kc-login").click()
    # MUI buttons are text-transform: uppercase, and .text reflects that.
    wait(drv).until(lambda d: d.find_elements(*tid("nav-user"))
                    and d.find_element(*tid("nav-user")).text.lower() == username)


def cart_count(drv: WebDriver) -> str:
    return drv.find_element(*tid("cart-count")).text


# -------------------------------------------------------------------- tests
def test_home_lists_products(driver):

    # wait for shop page to load (i.e. be rendered)
    open_shop(driver)

    # wait for html element, with id result-count to be rendered and for it to contain '23 products'.
    # <p ... data-testid="result-count">23 products</p>
    #
    # tid("result-count")
    # → ("css selector", '[data-testid="result-count"]')
    #
    # EC.text_to_be_present_in_element(...) returns a predicate
    # (a function that returns True or False (or something truthy or falsy)).
    #
    # wait(driver).until() calls it every 0.5S until a true or false is returned or timeout
    wait(driver).until(EC.text_to_be_present_in_element(tid("result-count"), "23 products"))


    #driver.find_elements(*tid("product-card"))
    # same as:
    # driver.find_elements("css selector", '[data-testid="product-card"]')
    assert len(driver.find_elements(*tid("product-card"))) == 12  # first page


def test_category_filter_and_search(driver):
    open_shop(driver)
    wait(driver).until(EC.element_to_be_clickable(tid("category-2"))).click()  # Books
    wait(driver).until(EC.text_to_be_present_in_element(tid("result-count"), "5 products"))

    driver.find_element(*tid("category-all")).click()
    driver.find_element(*tid("search-input")).send_keys("puzzle")
    wait(driver).until(EC.text_to_be_present_in_element(tid("result-count"), "1 products"))
    assert driver.find_element(*tid("product-name")).text == "1000 Piece Puzzle"


def test_product_detail_page(driver):
    open_shop(driver, "/products/3")
    title = wait(driver).until(EC.visibility_of_element_located(tid("product-title")))
    assert title.text == "Mechanical Keyboard"
    assert "in stock" in driver.find_element(*tid("product-stock")).text


def test_add_to_cart_and_remove(driver):
    open_shop(driver)
    wait(driver).until(EC.element_to_be_clickable(tid("add-to-cart"))).click()
    wait(driver).until(lambda d: cart_count(d) == "1")

    driver.find_element(*tid("nav-cart")).click()
    rows = wait(driver).until(EC.presence_of_all_elements_located(tid("cart-row")))
    assert len(rows) == 1
    assert driver.find_elements(*tid("checkout-login"))  # anonymous: must sign in

    driver.find_element(*tid("cart-remove")).click()
    wait(driver).until(EC.presence_of_element_located(tid("cart-empty")))


def test_customer_checkout_and_pay(driver):
    login(driver, "customer1")
    assert not driver.find_elements(*tid("nav-admin"))

    open_shop(driver, "/products/13")  # French Press, plenty of stock
    wait(driver).until(EC.element_to_be_clickable(tid("detail-add-to-cart"))).click()
    driver.find_element(*tid("nav-cart")).click()

    address = wait(driver).until(EC.presence_of_element_located(tid("ship-address")))
    wait(driver).until(lambda d: address.get_attribute("value"))  # prefilled from profile
    driver.find_element(*tid("place-order")).click()

    order_number = wait(driver).until(EC.visibility_of_element_located(tid("order-number"))).text
    assert order_number.startswith("ORD-")
    assert driver.find_element(*tid("order-status")).text == "Pending"
    assert cart_count(driver) == "0"

    driver.find_element(*tid("pay-order")).click()
    wait(driver).until(EC.text_to_be_present_in_element(tid("order-status"), "Paid"))

    driver.find_element(*tid("nav-orders")).click()
    table = wait(driver).until(EC.presence_of_element_located(tid("orders-table")))
    assert order_number in table.text
    assert "ORD-SEED-0001" in table.text  # seeded history is linked to this login
    assert "ORD-SEED-0003" not in table.text  # customer2's order


def test_admin_sees_admin_pages(driver):
    login(driver, "admin")
    wait(driver).until(EC.element_to_be_clickable(tid("nav-admin"))).click()
    wait(driver).until(EC.text_to_be_present_in_element(tid("admin-products-table"), "1000 Piece Puzzle"))
    table = driver.find_element(*tid("admin-products-table"))
    assert len(table.find_elements(By.CSS_SELECTOR, "tbody tr")) == 10  # first page

    driver.find_element(*tid("admin-tab-orders")).click()
    wait(driver).until(EC.text_to_be_present_in_element((By.TAG_NAME, "main"), "ORD-SEED-0003"))
