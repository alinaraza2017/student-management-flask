import os
import uuid
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By


@pytest.fixture
def browser():
    options = webdriver.ChromeOptions()
    options.binary_location = '/usr/bin/chromium'
    for flag in ['--headless', '--no-sandbox', '--disable-dev-shm-usage']:
        options.add_argument(flag)
    driver = webdriver.Chrome(service=Service('/usr/bin/chromedriver'),
                              options=options)
    driver.get(os.environ['APP_URL'])
    yield driver
    driver.quit()


def add(browser):
    name = 'Test-' + uuid.uuid4().hex[:10]
    browser.find_element(By.ID, 'name').send_keys(name)
    browser.find_element(By.ID, 'add').click()
    return name


def test_add_record(browser):
    """TC01: a new student appears in the list after clicking Add."""
    name = add(browser)
    assert name in browser.find_element(By.ID, 'records').text


def test_record_persists(browser):
    """TC02: the student is still listed after a page refresh (read from MySQL)."""
    name = add(browser)
    browser.refresh()
    assert name in browser.find_element(By.ID, 'records').text
