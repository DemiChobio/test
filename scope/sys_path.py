import platform

if platform.system() == "Darwin":
    SYS_PATH = "smb://fs1-cbr.nexus.csiro.au"
elif platform.system() == "Linux":
    SYS_PATH = "\\fs1-cbr.nexus.csiro.au"
elif platform.system() == "Windows":
    SYS_PATH = "/datasets/work"