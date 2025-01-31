# TES
Total Environment Surveillance

This uses a [[README Dash Framework|dash framework]].

## Important Disclaimer

CSIRO advises that the information contained in this data is incomplete and comprises
general statements based on scientific research. The reader is advised and needs to be
aware that such information may be incomplete or unable to be used in any specific
situation. No reliance or actions must therefore be made on that information without
seeking prior expert professional, scientific and technical advice. To the extent
permitted by law, CSIRO (including its employees and consultants) excludes all liability
to any person for any consequences, including but not limited to all losses, damages,
costs, expenses and any other compensation, arising directly or indirectly from using this
publication (in part or in whole) and any information or material contained in it.

## Install the environment for development

### Dependencies

The following dependencies are required.

- [git](https://git-scm.com/downloads)
- [python >= 3.12](https://www.python.org/downloads/)
- [uv](https://docs.astral.sh/uv/getting -started/installation/)

### clone the repository

On Windows 
```bash
git clone https://bitbucket.csiro.au/scm/appliedgenomicsinitiative/tes.git
```

For convenience if you set up ssh keys with bitbucket you could instead use ...

```bash
git clone ssh://git@bitbucket.csiro.au:7999/appliedgenomicsinitiative/tes.git
```

### set up the environment

```bash
cd tes
uv sync
```

## adding packages

```bash
uv add package
```

## run the application in DEBUG mode

The application is set to run in a [Docker](https://www.docker.com/) container and
deployed on [Kubernetes](https://kubernetes.io/).

You can run the application without Docker and Kubernetes from Python by setting the
`DEBUG` environment variable. see [[#settings]]

### On Mac or Linux

```bash
export DEBUG=true
uv run python app.py
```

### in Powershell on Windows

```
$env:DEBUG = "true"
uv run python app.py
```

### in command prompt on Windows

```
set DEBUG=true
uv run python app.py
```

## settings
Settings for the app can be in environment variables or a `settings.ini` file. To update
the settings either set an environment variable, put the settings in a `.env` file or copy
the `settings_example.ini` file to `settings.ini` and edit that.

## Developing and debugging under vscode

The repository includes settings and extensions recommendations for developing under
vscode.