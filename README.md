# TES Application
Total Environment Surveillance

This uses a [dash framework](README_Dash_Framework.md).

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

### Clone the repository

On Windows 
```bash
git clone https://bitbucket.csiro.au/scm/appliedgenomicsinitiative/tes.git
```

For convenience if you set up ssh keys with bitbucket you could instead use ...

```bash
git clone ssh://git@bitbucket.csiro.au:7999/appliedgenomicsinitiative/tes.git
```

### Set up the environment

```bash
cd tes
uv sync
```

## Adding packages

```bash
uv add package
```

## Run the application in DEBUG mode

The application is set to run in a [Docker](https://www.docker.com/) container and
deployed on [Kubernetes](https://kubernetes.io/).

You can run the application without Docker and Kubernetes from Python by setting the
`DEBUG` environment variable. see [settings](#settings)

### On Mac or Linux

```bash
export DEBUG=true
uv run python app.py
```

### In Powershell on Windows

```
$env:DEBUG = "true"
uv run python app.py
```

### In command prompt on Windows

```
set DEBUG=true
uv run python app.py
```

## Settings {#settings}
Settings for the app can be in environment variables or a `settings.ini` file. To update
the settings either set an environment variable, put the settings in a `.env` file or copy
the `settings_example.ini` file to `settings.ini` and edit that.

## Developing and debugging under vscode

The repository includes settings and extensions recommendations for developing under
vscode.

## Running tests

Currently testing can be done using docker containers on the system `ag.it.csiro.au`.
From within the directory where the software is do

```bash
make test
```

The Peel River flavour of the app behaves a little differently so the test environment
needs to be set up accordingly. Do

```bash
make test-peel
```

## Interacting with Kubernetes on Nectar

The app is being deployed in the [Kubernetes](https://kubernetes.io/) container
orchestration environment on the
[Nectar](https://dashboard.rc.nectar.org.au/dashboard_home/) cloud.

### Project membership

The app is deployed in the UOM Genetic Adaptation Project. You will need to have access
to this project to proceed.  Management of this project is out of scope of this
documentation.

### Access to openstack on Nectar

Openstack is used to setup the Kubernetes environment. You first need to setup access
to openstack.  To do this follow the instructions at
<https://tutorials.rc.nectar.org.au/openstack-cli/04-credentials>.

### Setup the Kubernetes environment

```bash
uv run openstack coe cluster config tes-cluster
export KUBECONFIG=<path to file>/config
```

You can verify that you have access to the Kubernetes cluster by doing

```bash
kubectl get all
```

### Authenticate to docker repository

This is needed to push new container images ready to be deployed.

*This step needs to be updated with the right repository. The repository used during
development is now not available. The image address in the files
- `kubernetes/base/tes-deployment.yaml`
- `docker-compose.yml`
- `docker-compose-prod.yml`
needs to be updated.*

```bash
docker login <repository address>
```

### Deploying a new version of the app on Nectar

The app is encapsulated in a container. It has a version number and needs to be built.

#### Update the version of the app

Make sure any changes with the git repository are checked in.  The following uses
`bumpversion` tool. This takes as an argument the kind of change being made - major, minor
or patch. e.g. if a small fix is made then the kind of change would be "patch".

```bash
uv run bumpversion patch
git push
```

#### Build step

This should be done whenever the version is updated and ready to be tested.

```bash
make build
```

#### Test step

There are some built in tests to make sure some key things are working. Execute the
tests by doing.

```bash
make test
```

#### Push the image

Once the app has passed tests and is ready to be deployed on Nectar the new container
version needs to be pushed to the server where it will run from.

```bash
make push
```

#### Deploy the image to the development instance

The development instance is for development and should be the place to deploy to after
any changes to the app.

```bash
make deploy
```

After this is done the the app can be accessed at
<https://tes-dev.appliedgenomics.it.csiro.au/>.

#### Deploy the image to the test instance

Once you are happy that changes to the app are ready for others to look at you can
deploy the app to the test environment.  This is done by doing

```bash
make deploy-test
```

At this stage others should be invited to make sure the changes are OK and are ready
to be deployed to the production instance.

This instance can be accessed at <https://tes-test.appliedgenomics.it.csiro.au/>.

#### Deploy the image to production

The production instance is meant to be best latest version of the app and is used by
the end users.  Changes to this instance should only be done when stakeholders are ready.

This can be accessed at <https://tes.appliedgenomics.csiro.au/>.

```bash
make deploy-prod
```

#### Deploy the Peel River demonstration flavour of the app

```bash
make deploy-peel
```

This can be accessed at <https://tes-peel.appliedgenomics.it.csiro.au/>.

## Technical documentation

The app uses Doxygen and content in the source files to generate a set of technical
documents.

### Generate or update the documentation

This relies on the application "doxygen" being installed. Do

```bash
make docs
```

### Access the documentation from the app

The documentation is available in html format. Though no page link is provided in the app
at the moment (May 2025) the documentation can be accessed via the app with
`/docs/index.html` added to the base URL.