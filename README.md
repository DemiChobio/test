# Dash Framework

## Introduction

This repository contains a Dash framework template to assist developers in developing web applications with consistent CSIRO branding and styles.

The framework is to be used in conjunction with CSIRO general web style guide.

## Attribution

Authors:
- Louise Ord <louise.ord@csiro.au>
- Magda Guglielmo <magda.guglielmo@csiro.au>
- Ali Begg <ali.begg@csiro.au>

Created: 2024-02-24
Last edited: 2024-02-24

License:

The code for the CSIRO Shiny Template has not been licensed for use outside the organisation.

All Rights (including copyright) CSIRO 2024.

## Environment setup

### Create

This creates the environment for the dash framework using python version 3.12.3.:
```
conda create --yes -n framework_dash python=3.12.3.
```

### Activate

Activate the environment:

```
conda activate framework_dash
```

### Install packages

The required packages are in `requirements.txt`:

```
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
```

### Add new packages

Install the package using `python3 -m pip install <module>` and then add the packages to `requirements.txt` with:

```
pip freeze > requirements.txt
```

## Posit Connect Deployment

### Account setup

Request an account on Posit Connect from `schelp@csiro.au`. Please note that accounts are limited as licenses come at cost.

Once you have an account, add an API key to your profile.

### Install `rsconnect-python`

Install the `rsconnect-python` command line interface on the computer from which you are deploying your application:

```
python3 -m pip install rsconnect-python
```

For documentation see: https://pypi.org/project/rsconnect-python/

### Add server

To add the Connect server for deployment, you will need: 

- Your server URL (`--server/-s`) 
- Your API key (`--api-key/-k`) 
- A nickname for the server that you provide (`--name/-n`)

```
rsconnect add --server https://rconnect.it.csiro.au/ --name rconnect --api-key $CONNECT_API_KEY
```

If you receive an error like:

"failed to verify as RStudio Connect (Exception trying to connect to https://rconnect.it.csiro.au/ - [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate" 

Then you may need to include the `--insecure` flag in the command above.

Once the server is added, `rsconnect deploy` commands can reference that server by using the `-n` or `--name` flag, followed by the nickname.

### Deploy application

Run the following code to deploy the application:

```
rsconnect deploy dash -n rconnect --entrypoint app:app ../<app-directory> 
```

The name of the deployed app will be derived from the directory name by default. Use the `-t` flag to explicitly specify the name of the app if it is different from the directory name, e.g. `-t dash-framework`

The entire contents of the directory specified will be bundled and deployed to the server. Use the `--exclude` option to specify files or directories to exclude. The `--exclude` option may be repeated, and may include a glob pattern. You should always quote a glob pattern.

For example:

```
rsconnect deploy dash -n rconnect --entrypoint app:app ../<app-directory>  \
  --exclude .git --exclude secrets/ --exclude '*docker*'
```

### Deploy using manifest

You can build a manifest:

```
rsconnect write-manifest dash --entrypoint app:app ../<app-directory> --exclude .git \
  --exclude .idea --exclude docs
```

Examine the manifest file generated and edit it if needed. Then you can use this to deploy:

```
rsconnect deploy manifest manifest.json --name rconnect --title dash-framework
```

You can use most of the same flags for the deploy dash command and the deploy manifest command.

Options:
  -n, --name TEXT         The nickname of the Posit Connect server to deploy
                          to.
  -s, --server TEXT       The URL for the Posit Connect server to deploy to.
  -k, --api-key TEXT      The API key to use to authenticate with Posit
                          Connect.
  -i, --insecure          Disable TLS certification/host validation.
  -c, --cacert FILENAME   The path to trusted TLS CA certificates.
  -v, --verbose           Print detailed messages.
  -N, --new               Force a new deployment, even if there is saved
                          metadata from a previous deployment. Cannot be used
                          with --app-id.
  -a, --app-id TEXT       Existing app ID or GUID to replace. Cannot be used
                          with --new.
  -t, --title TEXT        Title of the content (default is the same as the
                          filename).
  -E, --environment TEXT  Set an environment variable. Specify a value with
                          NAME=VALUE, or just NAME to use the value from the
                          local environment. May be specified multiple times.
                          [v1.8.6+]

Refer to the documentation for confirmation.

### Updating deployments

If the rsconnect directory containing the saved deployment data file exists, this will used by `rsconnect deploy` going forwards.

If you want to update an existing deployment but don't have the saved deployment data, you need to provide the app's numeric ID or GUID on the command line. You need to be the owner or a collaborater for this to work, e.g.

```
rsconnect deploy dash -n rconnect --entrypoint app:app ../<app-directory> \
  --app-id 378f4600-69a9-4911-9f29-35b02de84220
```





