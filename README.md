# TES
Total Environment Surveillance

This uses a [[README Dash Framework|dash framework]].

## Install the environment in other ways

### Using pip

```bash
python3 -mvenv .venv
. .venv/bin/activate
pip install -r requirements
```

### Using pipenv

Pipenv is useful as it deals with dependencies well.

```bash
python3 -mvenv .venv
. .venv/bin/activate
pip install pipenv
pipenv install --dev
```

You can and should still update the `requirements.txt` file with the pip command.

## settings
Settings for the app can be in environment variables or a `settings.ini` file. To update
the settings either set an environment variable, put the settings in a `.env` file or copy
the `settings_example.ini` file to `settings.ini` and edit that.
