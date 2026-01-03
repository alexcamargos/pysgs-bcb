#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: io.py
#  Version: 0.0.1
#
#  Summary: pySGS-Bcb
#           Biblioteca Python para consulta de séries temporais da API SGS
#           do Banco Central do Brasil.
#
#  Author: Alexsander Lopes Camargos
#  Author-email: alcamargos@vivaldi.net
#
#  License: MIT
# ------------------------------------------------------------------------------

"""Input/Output operations for pySGS-Bcb."""

import json
from functools import reduce
from pathlib import Path
from typing import Any, Callable, Dict, List

import polars as pl


def load_json_data(file_path: Path) -> Any:
    """Load retrieved time series data from the SGS API as JSON data."""

    with open(file_path, 'r', encoding='utf-8') as json_file:
        return json.load(json_file)


def load_as_dataframe(file_path: Path) -> pl.DataFrame:
    """Load retrieved time series data from the SGS API as a Polars DataFrame."""

    return pl.read_json(file_path)


def load_as_csv_string(file_path: Path) -> str:
    """Load retrieved time series data from the SGS API as a CSV string."""

    return pl.read_json(file_path).write_csv()


FORMAT_CONVERTERS: Dict[str, Callable[[Path], Any]] = {
    'csv': load_as_csv_string,
    'json': load_json_data,
    'dataframe': load_as_dataframe,
}


def merge_time_series(results: List[Any], names: List[str]) -> pl.DataFrame:
    """Merges a list of DataFrames into a single DataFrame.

    Arguments:
        results(List[Any]): The list of DataFrames to merge.
        names(List[str]): The list of names for the series.

    Returns:
        pl.DataFrame: The merged DataFrame.
    """

    dataframes = []
    for result, name in zip(results, names):
        if isinstance(result, pl.DataFrame):
            if 'valor' in result.columns:
                result = result.rename({'valor': name})
            dataframes.append(result)

    if not dataframes:
        return pl.DataFrame()

    return reduce(
        lambda left, right: left.join(right, on='data', how='full', coalesce=True),
        dataframes,
    )
