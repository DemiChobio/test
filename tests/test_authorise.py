"""test the is_authorised function"""
import os
import sys
from project.authorise import is_authorised

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

def test_is_authorised():
    """test the is_authorised function"""
    assert is_authorised("steve.mcmahon@csiro.au")
    assert is_authorised("blah@example.com")
    assert not is_authorised("blah@anotherdomain.com")
