# pylint: disable=redefined-outer-name
"""define some tests for the TES app. These tests assume the app is running in the current
container on the default port."""
import os
import sys

import pytest
from selenium.webdriver.chrome.options import Options

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)


def pytest_setup_options():
    """setup the web driver options"""
    options = Options()
    options.add_argument("--dns-prefetch-disable")
    return options


@pytest.fixture
def test_server(dash_br):
    """create a test server to be used in other tests"""
    dash_br.server_url = "http://tes:8050"
    return dash_br


@pytest.fixture
def url(test_server):
    """get the url of the test server"""
    return test_server.server_url


def test_001_demo_page(test_server, url):
    """test the demo page"""
    test_server.driver.get(f"{url}/")
    test_server.wait_for_element("h3")
    assert test_server.find_element("h3").text == "TES demonstration data"


def test_002_samples_page(test_server, url):
    """test the samples page"""
    test_server.driver.get(f"{url}/samples")
    test_server.wait_for_element("h3")
    assert test_server.find_element("h3").text == "Samples data"


def test_003_species_page(test_server, url):
    """test the species page"""
    test_server.driver.get(f"{url}/species")
    test_server.wait_for_element("h3")
    assert test_server.find_element("h3").text == "Species data"
