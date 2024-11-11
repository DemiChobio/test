#!/bin/bash
# app.sh
# run the app in a shell so that cron can start it

SCRIPT_DIR=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )

VIRTUAL_ENV=${SCRIPT_DIR}/.venv
LOG_FILE=${SCRIPT_DIR}/app.log

if [ ! -d "$VIRTUAL_ENV" ]; then
    echo "Expected virtual env at $VIRTUAL_ENV" >> "$LOG_FILE"
    exit 1
fi

"$VIRTUAL_ENV"/bin/pipenv run python "$VIRTUAL_ENV"/app.py >> "$LOG_FILE"
