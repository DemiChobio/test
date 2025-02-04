"""initialise fixtures for testing"""

import pytest
from selenium.webdriver.chrome.options import Options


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

# pylint: disable=redefined-outer-name
@pytest.fixture
def url(test_server):
    """get the url of the test server"""
    return test_server.server_url
