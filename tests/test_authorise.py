"""test the is_authorised function"""

import sys

from project.authorise import is_authorised

sys.path.insert(0, "/app")


def test_is_authorised():
    """test the is_authorised function"""
    assert is_authorised("steve.mcmahon@csiro.au")
    assert is_authorised("blah@example.com")
    assert not is_authorised("blah@anotherdomain.com")
