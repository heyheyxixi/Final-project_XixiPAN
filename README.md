# ppdclient

[![ci](https://github.com/heyheyxixi/Final-project_XixiPAN/actions/workflows/ci.yml/badge.svg)](https://github.com/heyheyxixi/Final-project_XixiPAN/actions/workflows/ci.yml)

A Python client for the Public Plans Database (PPD) API.

## Overview

ppdclient simplifies access to public pension data by
providing convenient API query functions, automatic numeric
type conversion, and pension plan lookup by name or state.

The package returns pandas DataFrames that can be directly
used for data analysis and visualization.

## Features

- Access all five PPD API query types.
- Retrieve available variables and datasets.
- Query pension data by fiscal year and plan ID.
- Automatically convert numeric strings into numeric types.
- Search pension plans by name or state.
- Retrieve pension funding and investment return data.
- Handle invalid inputs, API errors, and rate limits.

## Installation

To install the package locally, run the following command
from the project directory:

```bash
uv sync
```

## Usage

### Import the package

```python
import ppdclient
```

### Explore available data

```python
ppdclient.list_variables()
ppdclient.list_datasets()
ppdclient.last_update()
```

### Retrieve selected variables

```python
ppdclient.get_variables(
    "fy,PlanName,InvestmentReturn_5yr",
    2015, 2020
)
```

### Retrieve a dataset

```python
ppdclient.get_dataset("pensionplanbasics")
```

### Search pension plans

```python
ppdclient.search_plans(name="Teachers")
ppdclient.search_plans(state="NY")
```

### Retrieve investment returns

```python
ppdclient.get_investment_returns(
    2015, 2020, state="NY"
)
```

### Retrieve pension funding data

```python
ppdclient.get_funding(
    2015, 2020, state="NY"
)
```

## Testing

The package uses pytest and mocked API responses for
offline testing.

```bash
uv run pytest -v
```

To check code coverage:

```bash
uv run pytest --cov=ppdclient --cov-report=term-missing
```

## Limitations

The package depends on the availability of the PPD API.
Missing values are not imputed, and automatic data cleaning
primarily focuses on numeric type conversion.

Not all available API filtering options are currently
supported.

## Data Source

- [Public Plans Database](https://publicplansdata.org/)
- [API Documentation](https://publicplansdata.org/public-plans-database/api/)

## Author

Xixi Pan

Developed as a final project for QMSS G5072:
Modern Data Structures, Columbia University.

## Install from TestPyPI

Requires Python 3.13 or later.

    pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ ppdclient==0.1.0

## Online Documentation

https://heyheyxixi.github.io/Final-project_XixiPAN/
