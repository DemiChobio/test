# pylint: disable=redefined-outer-name
"""define some tests for the TES app"""
import os
import sys

import pytest

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from app import app as test_app


@pytest.fixture
def test_server(dash_duo):
    """create a test server to be used in other tests"""
    dash_duo.start_server(test_app)
    return dash_duo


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
