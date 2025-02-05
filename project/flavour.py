# pylint: disable=too-few-public-methods
"""define how an instance of the app behaves"""

import os


class Flavour:
    """define how an instance of the app behaves"""

    using_authentication = True
    demo_page_name = "Demo"
    demo_header = "TES demonstration data"
    show_samples = True
    show_disclaimer = True

class DebugFlavour(Flavour):
    """define how the app behaves in a debugging environment"""

    using_authentication = False


class DemoPeelFlavour(DebugFlavour):
    """define version of the app just showing the demo data for the Peel River."""

    demo_page_name = "Samples"
    demo_header = "TES Peel River demonstration data"
    show_disclaimer = False
    show_samples = False

# decide on flavour
if os.getenv("DEMO_PEEL", "false") != "false":
    flavour = DemoPeelFlavour()
elif os.getenv("DEBUG", "false") != "false":
    flavour = DebugFlavour()
else:
    flavour = Flavour()
