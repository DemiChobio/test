"""! @brief handle authorisation for the app. The list of authorised addresses or domains
is kept in a file called authorised.txt in the root of the project.
@file authorise.py
@section authorised_libs Libraries/Modules
- os
@section authorise_authors Author(s)
- Created by Steve McMahon on 16/05/2025 .
"""

import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

authorised_addresses = []
authorised_domains = []


def build_authorised_addresses():
    """!
    @brief build the lists of authorised addresses and domains
    """
    with open(f"{BASE_DIR}/authorised.txt", encoding="utf-8") as f:
        authorised = f.read().splitlines()

    for entry in authorised:
        if entry[0] == "#":
            continue
        if "@" in entry:
            authorised_addresses.append(entry)
        else:
            authorised_domains.append(entry)


def is_authorised(user: str) -> bool:
    """!
    @brief check whether a user is authorised by checking if they are in the list of
        authorised users or the domain of their email address is in the list of
        authorised domains.

    Parameters:
        user => the user being checked
    Returns:
        bool => whether the user is authorised
    """
    if len(authorised_addresses) == 0 and len(authorised_domains) == 0:
        build_authorised_addresses()

    if user in authorised_addresses:
        return True

    parts = user.split("@")
    if len(parts) != 2:
        return False

    return parts[1] in authorised_domains
