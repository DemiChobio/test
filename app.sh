#!/bin/bash
# app.sh
# run the app in a shell so that cron can start it
SCRIPT_DIR=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )
cd "$SCRIPT_DIR" || exit

.venv/bin/pipenv run python app.py >> app.log 2>&1 &
