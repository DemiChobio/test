"""test that the species page shows whether species are selected OK or not"""

from selenium.webdriver.common.by import By


def test_no_species_selected(test_server, test_flavour):
    """by default there should be no species selected when the species page is visited"""
    if test_flavour.species_data == "species":
        assert True
    else:
        els = test_server.driver.find_elements(
            By.NAME, "row-select-species_species_table"
        )
        assert not any(e.is_selected() for e in els)
