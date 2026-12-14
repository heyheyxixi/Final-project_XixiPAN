
import ppdclient
import pandas as pd
import pytest


def test_version_is_defined():
    assert isinstance(ppdclient.__version__, str)


def test_list_datasets(mocker):
    mock_response = mocker.Mock()
    mock_response.json.return_value = [
        {"status": "OK"},
        {"id": "3", "table_name": "pensiongasbschedules"}
    ]

    mocker.patch(
        "ppdclient.ppdclient.requests.get",
        return_value=mock_response
    )

    df = ppdclient.list_datasets()

    assert isinstance(df, pd.DataFrame)
    assert len(df) == 1
    assert df.iloc[0]["table_name"] == "pensiongasbschedules"


def test_clean_numeric():
    df = pd.DataFrame({
        "fy": ["2015", "2020"],
        "PlanName": ["Plan A", "Plan B"],
        "InvestmentReturn_5yr": ["0.08", "0.10"]
    })

    metadata = pd.DataFrame({
        "FieldName": ["fy", "PlanName", "InvestmentReturn_5yr"],
        "FieldType": ["int ", "varchar", "decimal"]
    })

    result = ppdclient.clean_numeric(df, metadata)

    assert result["fy"].tolist() == [2015, 2020]
    assert result["InvestmentReturn_5yr"].tolist() == [0.08, 0.10]
    assert result["PlanName"].tolist() == ["Plan A", "Plan B"]


def test_invalid_year_range():
    with pytest.raises(ValueError):
        ppdclient.get_variables("fy,PlanName", 2020, 2015)


def test_empty_plan_ids():
    with pytest.raises(ValueError):
        ppdclient.get_variables(
            "fy,PlanName", 2015, 2020, plan_ids=[]
        )


def test_search_plans(mocker):
    data = pd.DataFrame({
        "ppd_id": [1, 2, 3],
        "PlanName": ["Teachers", "Police", "Teachers"],
        "PlanFullName": ["Teachers Plan", "Police Plan", "Teachers Plan"],
        "StateAbbrev": ["NY", "NY", "CA"],
        "StateName": ["New York", "New York", "California"]
    })

    mocker.patch(
        "ppdclient.ppdclient.get_dataset",
        return_value=data
    )

    result = ppdclient.search_plans(name="Teachers", state="NY")

    assert len(result) == 1
    assert result["ppd_id"].tolist() == [1]


def test_get_investment_returns(mocker):
    mock_query = mocker.patch(
        "ppdclient.ppdclient.get_variables",
        return_value=pd.DataFrame()
    )

    ppdclient.get_investment_returns(2015, 2020)

    mock_query.assert_called_once_with(
        "ppd_id,fy,PlanName,InvestmentReturn_5yr",
        2015, 2020, plan_ids=None
    )


def test_get_funding(mocker):
    mock_query = mocker.patch(
        "ppdclient.ppdclient.get_variables",
        return_value=pd.DataFrame()
    )

    ppdclient.get_funding(2015, 2020)

    mock_query.assert_called_once_with(
        "ppd_id,fy,PlanName,ActAssets_GASB,"
        "ActLiabilities_GASB,ActFundedRatio_GASB",
        2015, 2020, plan_ids=None
    )


def test_api_error(mocker):
    mock_response = mocker.Mock(status_code=200)

    mock_response.json.return_value = [
        {"status": "ERROR"}
    ]

    mocker.patch(
        "ppdclient.ppdclient.requests.get",
        return_value=mock_response
    )

    with pytest.raises(ValueError, match="PPD API error"):
        ppdclient.list_datasets()


def test_rate_limit(mocker):
    limited_response = mocker.Mock(status_code=429)
    success_response = mocker.Mock(status_code=200)

    success_response.json.return_value = [
        {"status": "OK"},
        {"id": "3", "table_name": "pensiongasbschedules"}
    ]

    mock_get = mocker.patch(
        "ppdclient.ppdclient.requests.get",
        side_effect=[limited_response, success_response]
    )

    mock_sleep = mocker.patch(
        "ppdclient.ppdclient.time.sleep"
    )

    result = ppdclient.list_datasets()

    assert mock_get.call_count == 2
    mock_sleep.assert_called_once_with(1)
    assert len(result) == 1
