
from importlib.metadata import version
__version__ = version("ppdclient")

from .ppdclient import (
    list_variables,
    list_datasets,
    last_update,
    clean_numeric,
    get_variables,
    get_dataset,
    search_plans,
    get_investment_returns,
    get_funding,
)
