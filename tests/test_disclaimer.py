# pylint: disable=redefined-outer-name
"""define some tests for the TES app. These tests assume the app is running in the current
container on the default port."""

from selenium.webdriver.common.by import By


def test_copyright(test_server, url):
    """make sure there is a copyright symbol in the footer"""
    test_server.driver.get(f"{url}/")
    test_server.wait_for_element("footer")
    # //*[@id="_pages_content"]/div/div[9]/footer/ul[2]/li[1]/p
    els = test_server.driver.find_elements(By.XPATH, "//footer/ul[2]/li[1]/p")
    assert len(els) == 1
    assert "\u00A9" in els[0].text


def test_disclaimer_page(test_server, url, test_flavour):
    """test the species page"""
    if not test_flavour.show_disclaimer:
        assert True
    else:
        test_server.driver.get(f"{url}/disclaimer")
        test_server.wait_for_element("p")
        # //*[@id="_pages_content"]/div/div[1]/div/div/div/p
        els = test_server.driver.find_elements(
            By.XPATH, "//div[contains(@class, 'card-body')]/p"
        )
        assert len(els) == 1
        assert "CSIRO advises" in els[0].text
