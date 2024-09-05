import platform

def sys_path(bowen_drive) -> str:
    """define the path to find data"""
    if platform.system() == "Darwin":
        SYS_PATH = ('/Volumes/{{' + f'{bowen_drive}' + '}}').format()
    elif platform.system() == "Windows":
        SYS_PATH = ('\\\\fs1-cbr.nexus.csiro.au\\{{' + f'{bowen_drive}' + '}}').format()
    elif platform.system() == "Linux":
        SYS_PATH = f"/datasets/work/{bowen_drive}"

    return SYS_PATH
