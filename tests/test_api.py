"""test the API endpoint. A test instance must be running at the base url."""

import requests


def test_initial_api(base_url):
    """do an initial test of the api"""
    response = requests.get(base_url, timeout=10)
    assert response.status_code == 200

def test_get_demo_samples(base_url):
    """test the demo samples endpoint"""
    response = requests.get(f"{base_url}/demo_samples", timeout=10)

    # Verify status code
    assert response.status_code == 200 

    # this is a work in progress

    # # Verify content-type
    # assert response.headers["Content-Type"] == "application/json; charset=UTF-8"

    # # Verify response structure (Assuming a book object with 'id', 'title', and 'author')
    # data = response.json()  
    # assert isinstance(data, dict)
    # assert "Sample ID" in data
    # assert "SEQID" in data
    # assert "Latitude" in data
