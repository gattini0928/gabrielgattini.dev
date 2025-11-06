from selenium import webdriver
from selenium.webdriver.chrome.options import Options
# from selenium.webdriver.common.by import By
# from selenium.webdriver.common.keys import Keys
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# from selenium.webdriver.chrome.service import Service

def make_browser(*options):
    chrome_options = Options()
    if options is not None:
        for option in options:
            chrome_options.add_argument(option)
    browser = webdriver.Chrome(options=chrome_options)
    return browser

if __name__ == "__main__":
    ...

