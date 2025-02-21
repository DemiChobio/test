"""test if there any errors from the point of view of Dash"""

from selenium.webdriver.common.by import By


def test_no_errors(test_server, url):
    """test the demo page"""
    test_server.driver.get(f"{url}/")
    # look for an error
    els = test_server.driver.find_elements(By.CLASS_NAME, "dash-fe-error__title")
    assert len(els) == 0
