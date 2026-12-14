
import requests
import pandas as pd
import time

BASE_URL = "https://publicplansdata.org/api/"

def _request(params):
    """Send a request to the PPD API and return a DataFrame."""

    for attempt in range(3):
        response = requests.get(BASE_URL, params=params, timeout=30)

        if response.status_code != 429:
            break

        if attempt < 2:
            time.sleep(2 ** attempt)

    response.raise_for_status()
    data = response.json()

    if not data:
        raise ValueError("Empty API response.")

    if data[0]["status"] != "OK":
        raise ValueError(f"PPD API error: {data[1:]}")

    return pd.DataFrame(data[1:])

def list_variables():
    """
    Retrieve all available variables from the PPD API.
    Returns a table containing variable names, descriptions,
    data types, and associated datasets.
    """
    params = {"q": "ListVariables", "format": "json"}
    return _request(params)


def list_datasets():
    """
    Retrieve all available datasets from the PPD API.
    Returns a table containing dataset IDs, table names,
    and display names.
    """
    params = {"q": "ListDataSets", "format": "json"}
    return _request(params)


def last_update():
    """
    Retrieve the latest data update information from the PPD API.
    Returns information about when the data was last updated.
    """
    params = {"q": "LastUpdate", "format": "json"}
    return _request(params)

def clean_numeric(df, metadata):
    """
    Convert numeric strings to numeric types based on
    variable metadata while preserving text columns.
    """
    df = df.copy()
    numeric_types = ["int", "bigint", "smallint", "tinyint","decimal", "float", "numeric", "double", "real"]

    for col in df.columns:
        field_types = metadata.loc[
            metadata["FieldName"] == col,
            "FieldType"].dropna().str.strip().str.lower()

        if not field_types.empty and field_types.isin(numeric_types).all():
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df

def get_variables(variables, start_year, end_year,
                  clean=True, plan_ids=None):
    """
    Retrieve selected variables from the PPD API.

    Parameters
    ----------
    variables : str - Comma-separated variable names to retrieve.
    start_year : int - Starting fiscal year.
    end_year : int - Ending fiscal year.
    clean : bool, optional - Whether to convert numeric strings to numeric types.(Defaults to True.)
    plan_ids : list, optional - List of pension plan IDs to filter by.(If None, no plan ID filter is applied.)

    Returns
    -------
    pandas.DataFrame
        Pension data containing the selected variables for the specified fiscal years and pension plans.

    Raises
    ------
    ValueError
       If start_year is greater than end_year or an empty list of plan IDs is provided.
    """

    if start_year > end_year:
        raise ValueError("start_year cannot be greater than end_year.")

    params = {
        "q": "QVariables",
        "variables": variables,
        "filterfystart": start_year,
        "filterfyend": end_year,
        "format": "json"}

    if plan_ids is not None:
        if len(plan_ids) == 0:
            raise ValueError("No plan IDs provided.")
        params["filterppdid"] = ",".join(map(str, plan_ids))
    df = _request(params)

    if clean:
        df = clean_numeric(df, list_variables())

    return df

def get_dataset(dataset, clean=True, plan_ids=None):
    """
    Retrieve a complete dataset from the PPD API.

    Parameters
    ----------
    dataset : str - Name of the dataset to retrieve.
    clean : bool, optional - Whether to convert numeric strings to numeric types.(Defaults to True.)
    plan_ids : list, optional - List of pension plan IDs to filter by

    Returns
    -------
    pandas.DataFrame
        A DataFrame containing all variables and records from the selected dataset.
    """

    params = {
        "q": "QDataSet",
        "dataset": dataset,
        "format": "json"}
    if plan_ids is not None:
        if len(plan_ids) == 0:
            raise ValueError("No plan IDs provided.")
        params["filterppdid"] = ",".join(map(str, plan_ids))

    df = _request(params)

    if clean:
        df = clean_numeric(df, list_variables())

    return df

def search_plans(name=None, state=None):
    """Search pension plans by name or state."""

    df = get_dataset("pensionplanbasics")
    df = df[["ppd_id", "PlanName", "PlanFullName",
         "StateAbbrev", "StateName"]]
    if name is not None:
        df = df[
            df["PlanName"].str.contains(name, case=False, na=False, regex=False)
            |
            df["PlanFullName"].str.contains(name, case=False, na=False, regex=False)]

    if state is not None:
        df = df[(df["StateName"].str.lower() == state.strip().lower())
            |
            (df["StateAbbrev"].str.lower() == state.strip().lower())]

    return df.reset_index(drop=True)

def get_investment_returns(start_year, end_year,
                           name=None, state=None):
    """
    Retrieve five-year investment returns for public pension plans.

    Parameters
    ----------
    start_year : int - Starting fiscal year.
    end_year : int - Ending fiscal year.
    name : str, optional - Full or partial pension plan name.
    state : str, optional - State name or abbreviation.

    Returns
    -------
    pandas.DataFrame
        Five-year investment return data for the
        selected pension plans and fiscal years.

    Raises
    ------
    ValueError
        If no matching pension plans are found.
    """

    variables = "ppd_id,fy,PlanName,InvestmentReturn_5yr"

    plan_ids = None
    if name is not None or state is not None:
        plans = search_plans(name=name, state=state)
        if plans.empty:
            raise ValueError("No matching pension plans found.")
        plan_ids = plans["ppd_id"].unique().tolist()

    return get_variables(variables,start_year,end_year,plan_ids=plan_ids)

def get_funding(start_year, end_year, name=None, state=None):
    """
    Retrieve pension funding data from the PPD API.

    Parameters
    ----------
    start_year : int - Starting fiscal year.
    end_year : int - Ending fiscal year.
    name : str, optional - Full or partial pension plan name.
    state : str, optional - State name or abbreviation.

    Returns
    -------
    pandas.DataFrame
        A table containing actuarial assets, actuarial liabilities, and funded ratios for selected pension plans and fiscal years.

    Raises
    ------
    ValueError
        If no matching pension plans are found.
    """

    variables = ("ppd_id,fy,PlanName,ActAssets_GASB," "ActLiabilities_GASB,ActFundedRatio_GASB")

    plan_ids = None

    if name is not None or state is not None:
        plans = search_plans(name=name, state=state)

        if plans.empty:
            raise ValueError("No matching pension plans found.")

        plan_ids = plans["ppd_id"].unique().tolist()

    return get_variables(variables,start_year,end_year,plan_ids=plan_ids)
