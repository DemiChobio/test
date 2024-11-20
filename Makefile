# update the requirements file
requirements.txt:
	pip freeze > $@
