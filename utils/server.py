"""Module to define server parameters used in development"""

import platform
from decouple import config
from numpy import cast

def get_host() -> str:
    """Determine the host string to use for the development server. The default is
    127.0.0.1 but it could be ag.it.csiro.au or another specific server.

    Returns:
        str: host string
    """
    hostname = platform.node()
    if hostname == "ag":
        return "ag.it.csiro.au"
    return config("SERVER_HOST")

def get_port() -> int:
    """Determine the port to be used for the development server. The default is 5001.  It
    is necessary to use a port that is already not being used.  The value for the port is
    taken from the SERVER_PORT setting which is either in an environment variable or a
    settings.ini file

    Returns:
        int: server port
"""
    return config("SERVER_PORT", default=5001)

def get_debug() -> bool:
    """get a value for debug from the environment or settings"""
    return config("DASH_DEBUG", default=False, cast=bool)
