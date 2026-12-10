import os
import pytest
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from pages.text_box_page import TextBoxForm
from utils import attach

load_dotenv()

@pytest.fixture(scope="function")
def driver():
    # Создаем объект опций
    options = webdriver.ChromeOptions()
    # Добавляем аргумент для скрытого запуска (без окна)
    options.add_argument("--headless")
    # Окно в fhd, потому что падает на маленьком экране из-за того что кнопку не видит
    options.add_argument("--window-size=1920,1080")

    # Для видео в jenkins
    selenoid_capabilities = {
        "browserName": "chrome",
        #"browserVersion": "latest",
        # падает если указать с версиями selenium.common.exceptions.InvalidArgumentException: Message: Requested environment is not available
        "selenoid:options": {
            "enableVNC": True,
            "enableVideo": True
        }
    }
    options.capabilities.update(selenoid_capabilities)

    # drv = webdriver.Chrome(options=options)
    # тут у нас запуск в селеноиде
    drv = webdriver.Remote(
        command_executor="https://user1:1234@selenoid.qa.guru/wd/hub",
        options=options
    )
    yield drv

    # attach до закрытия окна
    attach.add_screenshot(drv)
    attach.add_page_source(drv)
    attach.add_console_logs(drv)
    attach.add_video(drv)

    drv.quit()


@pytest.fixture(scope="function")
def text_box_page(driver):
    return TextBoxForm(driver).open()
