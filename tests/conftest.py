# pylint: disable=redefined-outer-name
"""initialise fixtures for testing"""

import pytest
from selenium.webdriver.chrome.options import Options

from project.flavour import get_flavour
from project.server import get_port

BASE_URL = f"http://tes:{get_port()}"

def pytest_setup_options():
    """setup the web driver options"""
    options = Options()
    options.add_argument("--dns-prefetch-disable")
    return options


@pytest.fixture
def base_url():
    """return the base url for testing"""
    return BASE_URL


@pytest.fixture
def test_server(dash_br, base_url):
    """create a test server to be used in other tests"""
    dash_br.server_url = base_url
    return dash_br


@pytest.fixture
def url(test_server):
    """get the url of the test server"""
    return test_server.server_url


@pytest.fixture
def test_flavour():
    """set the flavour for tests"""
    # os.environ["DEBUG_DEMO_PEEL"] = "true"
    return get_flavour()
