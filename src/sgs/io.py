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

from .exceptions import SGSSeriesNotFoundError


def load_json_data(file_path: Path) -> Any:
    """Load retrieved time series data from the SGS API as JSON data.

    Args:
        file_path (Path): Path to the JSON file to load.

    Returns:
        Any: Decoded JSON data structure.

    Raises:
        FileNotFoundError: If the file does not exist.
        json.JSONDecodeError: If the file content is not valid JSON.
        SGSSeriesNotFoundError: If the API returned an error response instead of data.
    """

    with open(file_path, 'r', encoding='utf-8') as json_file:
        data = json.load(json_file)

    if isinstance(data, dict) and ('error' in data or 'erro' in data):
        error_msg = data.get('error') or data.get('erro')
        code = file_path.stem.replace('sgs_', '')
        raise SGSSeriesNotFoundError(code, message=str(error_msg))

    return data


def load_as_dataframe(file_path: Path) -> pl.DataFrame:
    """Load retrieved time series data from the SGS API as a Polars DataFrame.

    Converts 'data' column into pl.Date and 'valor' column into pl.Float64,
    sorted in chronological order.

    Args:
        file_path (Path): Path to the JSON file to load.

    Returns:
        pl.DataFrame: A Polars DataFrame containing the typed time series.

    Raises:
        SGSSeriesNotFoundError: If the API returned an error response instead of data.
    """

    df = pl.read_json(file_path)

    if 'error' in df.columns:
        error_val = df.get_column('error').item(0)
        code = file_path.stem.replace('sgs_', '')
        raise SGSSeriesNotFoundError(code, message=str(error_val))

    if 'erro' in df.columns:
        error_val = df.get_column('erro').item(0)
        code = file_path.stem.replace('sgs_', '')
        raise SGSSeriesNotFoundError(code, message=str(error_val))

    if df.is_empty() or 'data' not in df.columns:
        return df

    exprs = []

    # Parse date column into Date type, supporting both DD/MM/YYYY and ISO formats
    if df['data'].dtype == pl.String:
        exprs.append(
            pl.coalesce(
                pl.col('data').str.to_date('%d/%m/%Y', strict=False),
                pl.col('data').str.to_date('%Y-%m-%d', strict=False),
                pl.col('data').str.to_date(strict=False),
            ).alias('data')
        )

    # Cast valor column to Float64, replacing decimal commas if string
    if 'valor' in df.columns and df['valor'].dtype == pl.String:
        exprs.append(pl.col('valor').str.replace(',', '.').cast(pl.Float64, strict=False).alias('valor'))
    elif 'valor' in df.columns and df['valor'].dtype != pl.Float64:
        exprs.append(pl.col('valor').cast(pl.Float64, strict=False).alias('valor'))

    if exprs:
        df = df.with_columns(exprs)

    if 'data' in df.columns and df['data'].dtype == pl.Date:
        df = df.sort('data')

    return df


def load_as_csv_string(file_path: Path) -> str:
    """Load retrieved time series data from the SGS API as a CSV string.

    Args:
        file_path (Path): Path to the JSON file to load.

    Returns:
        str: CSV representation of the time series data.
    """

    return load_as_dataframe(file_path).write_csv()


def apply_frequency(df: pl.DataFrame, frequency: str) -> pl.DataFrame:
    """Resample or aggregate a time series DataFrame to a specified frequency.

    Args:
        df (pl.DataFrame): Input DataFrame with a 'data' (pl.Date) column.
        frequency (str): Target frequency ('D', 'W', 'M', 'Q', 'Y', 'A' or Polars interval).

    Returns:
        pl.DataFrame: Aggregated DataFrame resampled to the desired frequency.
    """

    if df.is_empty() or 'data' not in df.columns:
        return df

    freq_map = {
        'D': '1d',
        'W': '1w',
        'M': '1mo',
        'Q': '1q',
        'Y': '1y',
        'A': '1y',
    }
    interval = freq_map.get(frequency.upper(), frequency.lower())

    val_cols = [col for col in df.columns if col != 'data']
    if not val_cols:
        return df

    # Ensure data is Date type and sorted
    if df['data'].dtype != pl.Date and df['data'].dtype == pl.String:
        df = df.with_columns(
            pl.coalesce(
                pl.col('data').str.to_date('%d/%m/%Y', strict=False),
                pl.col('data').str.to_date('%Y-%m-%d', strict=False),
            ).alias('data')
        )

    resampled = (
        df.sort('data')
        .group_by_dynamic('data', every=interval)
        .agg([pl.col(col).drop_nulls().last().alias(col) for col in val_cols])
    )

    return resampled


FORMAT_CONVERTERS: Dict[str, Callable[[Path], Any]] = {
    'csv': load_as_csv_string,
    'json': load_json_data,
    'dataframe': load_as_dataframe,
}


def merge_time_series(results: List[Any], names: List[str]) -> pl.DataFrame:
    """Merges a list of DataFrames into a single multivariate DataFrame.

    Args:
        results (List[Any]): List of DataFrames to merge.
        names (List[str]): List of column names for the series values.

    Returns:
        pl.DataFrame: The merged multivariate DataFrame sorted by date.
    """

    dataframes = []
    for result, name in zip(results, names):
        if isinstance(result, pl.DataFrame):
            if 'valor' in result.columns:
                result = result.rename({'valor': name})
            dataframes.append(result)

    if not dataframes:
        return pl.DataFrame()

    merged = reduce(
        lambda left, right: left.join(right, on='data', how='full', coalesce=True),
        dataframes,
    )

    if 'data' in merged.columns and merged['data'].dtype == pl.Date:
        merged = merged.sort('data')

    return merged
