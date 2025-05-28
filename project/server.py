"""! @brief Module to define server parameters used in development
@file server.py
@section server_libs Libraries/Modules
- platform
- typing
- decouple
@section server_authors Author(s)
- Created by Steve McMahon on 28/05/2025 .
"""

import platform
from typing import Any, Union

from decouple import config


def get_host() -> Union[str, Any]:
    """!
    @brief Determine the host string to use for the development server.

    The default is 127.0.0.1 but it could be ag.it.csiro.au or another specific server.

    Returns:
        str: host string
    """
    hostname = platform.node()
    if hostname == "ag":
        return "ag.it.csiro.au"
    return config("SERVER_HOST", "127.0.0.1")


def get_port() -> Union[str, Any]:
    """!
    @brief Determine the port to be used for the development server.

    The default is 5001.  It is necessary to use a port that is already not being used.
    The value for the port is taken from the SERVER_PORT setting which is either in an
    environment variable or a settings.ini file

    Returns :
        @return Union[str, Any] => server port
    """
    return config("SERVER_PORT", default="5001")


def get_debug() -> bool:
    """!
    @brief get a value for debug from the environment or settings

    Returns :
        @return bool => whether to run the server in debug mode or not
    """
    return config("DASH_DEBUG", default=False, cast=bool)
