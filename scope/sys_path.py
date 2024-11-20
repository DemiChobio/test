import platform

def sys_path(bowen_drive):
    """define the system path to be used to access storage"""
    SYS_PATH = None
    if platform.system() == "Darwin":
        SYS_PATH = ('/Volumes/{{' + f'{bowen_drive}' + '}}').format()
    elif platform.system() == "Windows":
        SYS_PATH = ('\\\\fs1-cbr.nexus.csiro.au\\{{' + f'{bowen_drive}' + '}}').format()
    elif platform.system() == "Linux":
        SYS_PATH = f"/datasets/work/{bowen_drive}"

    return SYS_PATH
