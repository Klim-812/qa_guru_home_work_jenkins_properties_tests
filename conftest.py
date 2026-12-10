import os
import pytest
from dotenv import load_dotenv
from selenium import webdriver
from pages.text_box_page import TextBoxForm
from utils import attach

load_dotenv(override=True)


def pytest_addoption(parser):
    parser.addoption(
        "--headless",
        default="True",
        choices=("True", "False", "true", "false"),  # Jenkins только строчные понимает для Bool
        help="Headless mode"
    )
    parser.addoption(
        "--window_size",
        default="1920,1080",
        help="Window size (e.g. 1920,1080)"
    )
    parser.addoption(
        "--browser",
        default="chrome",
        choices=("chrome", "mozilla", "safari", "opera", "edge"),
        help="Browser to use"
    )
    parser.addoption(
        "--browser_version",
        default="128.0",
        help="Browser version to use"
    )
    parser.addoption(
        "--base_url",
        default="https://qa-guru.github.io/one-page-form/text-box.html",
        help="Site URL"
    )
    parser.addoption(
        "--remote_url",
        default="",
        help="Selenoid URL (without auth)"
    )


@pytest.fixture(scope="function")
def driver(request):
    # Достаем значения из командной строки
    browser = request.config.getoption("--browser")
    browser_version = request.config.getoption("--browser_version")
    headless = request.config.getoption("--headless").lower() == "true"
    window_size = request.config.getoption("--window_size")
    base_url = request.config.getoption("--base_url")
    remote_url = request.config.getoption("--remote_url")

    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument("--headless")
    options.add_argument(f"--window-size={window_size}")

    if remote_url:
        # Берем логин и пароль (локально из .env, в Jenkins - из переменных окружения)
        login = os.getenv("LOGIN")
        password = os.getenv("PASSWORD")
        print(f"\nDEBUG: LOGIN={login}, PASSWORD={password}\n")

        # Собираем URL
        auth_url = f"https://{login}:{password}@{remote_url}"

        # Для видео в jenkins
        selenoid_capabilities = {
            "browserName": browser,
            "selenoid:options": {
                "enableVNC": True,
                "enableVideo": True
            }
        }
        if browser_version:
            selenoid_capabilities["browserVersion"] = browser_version

        options.capabilities.update(selenoid_capabilities)

        drv = webdriver.Remote(command_executor=auth_url, options=options)
    else:
        drv = webdriver.Chrome(options=options)

    # Открываем сайт (чтобы не хардкодить в Page Object)
    drv.get(base_url)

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
