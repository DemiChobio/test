# pylint: disable=redefined-outer-name
"""define some tests for the TES app. These tests assume the app is running in the current
container on the default port."""


def test_001_demo_page(test_server, url, test_flavour):
    """test the demo page"""
    test_server.driver.get(f"{url}/")
    test_server.wait_for_element("h3")
    assert test_server.find_element("h3").text == test_flavour.demo_header


def test_002_samples_page(test_server, url, test_flavour):
    """test the samples page"""
    if not test_flavour.show_samples:
        assert True
    else:
        test_server.driver.get(f"{url}/samples")
        test_server.wait_for_element("h3")
        assert test_server.find_element("h3").text == "Samples data"


def test_003_species_page(test_server, url, test_flavour):
    """test the species page"""
    test_server.driver.get(f"{url}/species")
    test_server.wait_for_element("h3")
    assert test_server.find_element("h3").text == test_flavour.species_header
