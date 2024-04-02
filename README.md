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

This creates the environment for the dash framework using python version 3.10.9:
```
conda create --yes -n framework_dash python=3.10.9.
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



