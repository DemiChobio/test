"""handle authorisation for the app. The list of authorised addresses or domains is
kept in a file called authorised.txt in the root of the project."""

import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

authorised_addresses = []
authorised_domains = []


def build_authorised_addresses():
    """build the lists of authorised addresses and domains"""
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
    """separate out the work so that this function can be tested"""
    if len(authorised_addresses) == 0 and len(authorised_domains) == 0:
        build_authorised_addresses()

    if user in authorised_addresses:
        return True

    parts = user.split("@")
    if len(parts) != 2:
        return False

    return parts[1] in authorised_domains
