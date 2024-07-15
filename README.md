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

## Forking the Framework

This framework has two branches: "framework" and "framework_dev". An application that is built from this framework should use a different development branch. To set up a repository for your project team to develop an application from this framework:

* Fork the framework in Bitbucket and give your fork an appropriate name that is not the default framework name (e.g. my_app) and enable branch syncing
* Create a "main" (or alternative) branch is in your forked repo off the "framework_dev" branch
* In the repository settings, set the default branch to this "main" branch
* In the repository settings, set branch permission restrictions to prevent any change to the "framework" branch
* In the repository settings, set branch permission restrictions to limit any change to the "framework_dev" branch to named framework developers only
* Your project team will build your application in the new main branch of the project repository (making development branches off it as required)
* Changes to the framework made by the project team (with framework development permissions) should be made in the framework_dev branch - a pull request can be made to the fork origin to implement the changes in the framework_dev branch
* These changes that are made to the "framework_dev" branch can be merged back into the main branch of your application
* Changes made by other members of the framework developer team that have been merged into the "framework" and "framework_dev" branches will auto sync to these branches of your fork and can be pulled and merged into the project

## Environment Setup

### Create

The environment for the dash framework is created using python version 3.10.9. so as to be compatible with CSIRO's Posit Connect server for hosting applications.

If you are cloning the repository for the purposes of developing this framework, create a conda environment specifically for this purpose:
```
conda create --yes -n framework_dash python=3.10.9.
```

If instead you are forking the framework to use for the purposes of developing your own app, create a conda environment for that purpose and give it a different name, e.g. `myapp_dash`.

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

## Application Development

### Global settings

In the `scope` directory, there is a `global_vars.py` file in which global variables are declared, including:

* `APP_NAME`: The name of the application
* `SIDEBAR_WIDTH`: The width of page sidebars
* `CSIRO_PAL`: A CSIRO branded colour palette

There is also example data read in this global scope that is used for the example plot - this line can be commented out / deleted.

Global variables can be added to this file under `# 2.4. User defined global vars -------------`.

### Adding application pages

All pages are defined in the `pages` directory of the app. To remove the example pages and add a new page to your application:

* Comment out the lines that declare the `dash.register_page()` function in each of the example page files (`example_home.py`, `example_page.py`, `example_last_page.py`)
* Create a copy of the example home page and give it a name, e.g. `my_first_page.py`.
* Edit the `layout` of the page using standard [Dash](https://dash.plotly.com/) elements.
* Optionally, a `sidebar` can be defined by creating a file with the same name as your page file but prefixed with `sidebar_`, e.g. `sidebar_my_first_page.py`. If `sidebar_rep` is set to the name of an existing page that has a sidebar, the sidebar for that page will be replicated for this new page. Note that checks aren't yet in place to test for the existence and correct declaration of the page and its replicated sidebar.
* Make sure the `dash.register_page()` function is declared at the top of the page file and that the `path` to the page has been set and optionally an `order` and a `name` have been defined, e.g. `dash.register_page(__name__, title = gv.APP_NAME, path='/', name = "Home", order = 3)`. Note that:
  * There has to be a page (and only one page) with `path='/'` for the app to load from the base url.
  * The `name` argument is not set, the name of the file becomes the page name (with spaces substituting underscores).

### Adding callbacks

Callbacks reside in the `callbacks` directory and are declared in exactly the same way as in standard Dash apps, except we have defined a `CallbackManager` class in `callback_manager.py` to enable the components of an app to be modularised. To use the callback manager:

* At the top of your callback file (e.g. `my_callbacks.py`), add the following lines of code:

```
from callbacks.callback_manager import CallbackManager
cbmanager = CallbackManager()
```

* You can then define your callback using `@cbmanager.callback()` instead of Dash's `@callback()` function.
* In section 2.4. of `app.py` ("Attach callbacks to app"), add your callback to the app:

```
from callbacks.my_callbacks import cbmanager as my_cbmanager
my_cbmanager.attach_to_app(app)
```

### Stylesheets

By default, Dash is unstyled. You can add cascading stylesheets (CSS) to your dash apps. There are two CSS files included in the framework that are in the `assets` directory:

* `1-base-styles.css`: This is [custom Dash CSS](https://codepen.io/chriddyp/pen/bWLwgP.css) shared on [CODEPEN](https://codepen.io) by [Chris P](https://codepen.io/chriddyp). This is used as the base style.
* `2-csiro-styles.css`: This is additional CSS that styles elements of the application according to the [CSIRO Web Style Guide](https://content.csiro.au/Styleguide/style-uat.csiro.au/CSIROau/Get-started/How-to-use.html)

Do not edit the above files or changes you make will conflict with any changes made to the framework.

If you would like to additionally style your application, add another CSS file to your `assets` directory and name it, e.g., `3-myapp-styles.css`.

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





