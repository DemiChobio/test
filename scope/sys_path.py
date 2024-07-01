import platform

def sys_path(bowen_drive):

    if platform.system() == "Darwin":
        SYS_PATH = ('/Volumes/{{' + f'{bowen_drive}' + '}}').format()
    elif platform.system() == "Windows":
        SYS_PATH = ('\\\\fs1-cbr.nexus.csiro.au\{{' + f'{bowen_drive}' + '}}').format()
    elif platform.system() == "Linux": #This may not be the right way of picking up system...
        SYS_PATH = f"/datasets/work/{bowen_drive}"

    return SYS_PATH