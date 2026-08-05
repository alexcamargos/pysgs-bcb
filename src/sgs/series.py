#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: series.py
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
# pylint: disable=too-many-arguments, too-many-positional-arguments

"""SGS series retrieval orchestration."""

from enum import Enum
from functools import singledispatch
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import polars as pl

from .io import FORMAT_CONVERTERS, apply_frequency, merge_time_series
from .models import SGSCode, SGSCodeInput, sgs_code_factory
from .network import retrieve_time_series_batch, retrieve_time_series_data
from .utils import DEFAULT_LAST, DEFAULT_OUTPUT_FORMAT, DateInput


def _process_file(
    file_path: Path,
    output_format: str = DEFAULT_OUTPUT_FORMAT,
    frequency: Optional[str] = None,
    last: int = DEFAULT_LAST,
) -> Any:
    """Helper to convert a downloaded file into the requested format and apply frequency/last.

    Args:
        file_path (Path): Path to the downloaded file.
        output_format (str): Desired output format ('dataframe', 'json', 'csv'). Defaults to 'dataframe'.
        frequency (Optional[str]): Target frequency for resampling. Defaults to None.
        last (int): Number of most recent observations to retain. Defaults to 0.

    Returns:
        Any: Processed time series data in the specified format.

    Raises:
        ValueError: If output_format is not supported.
    """

    try:
        converter = FORMAT_CONVERTERS[output_format]
        result = converter(file_path)

        if last > 0:
            if isinstance(result, pl.DataFrame) and result.height > last:
                result = result.tail(last)
            elif isinstance(result, list) and len(result) > last:
                result = result[-last:]

        if frequency and output_format == 'dataframe' and isinstance(result, pl.DataFrame):
            result = apply_frequency(result, frequency)

        return result

    except KeyError as error:
        raise ValueError(f'Unsupported output format: {output_format}') from error


@singledispatch
def fetch_series(
    code: SGSCodeInput,
    start_date: Optional[DateInput] = None,
    end_date: Optional[DateInput] = None,
    last: int = DEFAULT_LAST,
    as_multivariate: bool = False,
    frequency: Optional[str] = None,
    output_format: str = DEFAULT_OUTPUT_FORMAT,
) -> Any:
    """Fetches time series data from the SGS API.

    Args:
        code (SGSCodeInput): The SGS code (int, str, Enum, SGSCode, tuple, list, or dict).
        start_date (Optional[DateInput]): Start date for data retrieval (e.g. '01/01/2020').
        end_date (Optional[DateInput]): End date for data retrieval.
        last (int): Number of most recent observations to retrieve. Defaults to 0 (all/by date).
        as_multivariate (bool): If True and multiple series are requested, merges them into
            a single multivariate DataFrame. Defaults to False.
        frequency (Optional[str]): Target frequency for resampling ('D', 'W', 'M', 'Q', 'Y', 'A').
        output_format (str): Desired output format ('dataframe', 'json', 'csv').
            Defaults to 'dataframe'.

    Returns:
        Any: Time series data in the specified output format.

    Raises:
        TypeError: If the input code type is unsupported.
        ValueError: If output_format is not supported.
    """

    raise TypeError(f'Unsupported type for code: {type(code).__name__}')


@fetch_series.register(int)
@fetch_series.register(str)
@fetch_series.register(SGSCode)
def _(
    code: Union[int, str, SGSCode],
    start_date: Optional[DateInput] = None,
    end_date: Optional[DateInput] = None,
    last: int = DEFAULT_LAST,
    as_multivariate: bool = False,
    frequency: Optional[str] = None,
    output_format: str = DEFAULT_OUTPUT_FORMAT,
) -> Any:
    """Fetches time series data for scalar codes."""

    file_path = retrieve_time_series_data(code, start_date, end_date, last)
    return _process_file(file_path, output_format, frequency, last)


@fetch_series.register(Enum)
def _(
    code: Enum,
    start_date: Optional[DateInput] = None,
    end_date: Optional[DateInput] = None,
    last: int = DEFAULT_LAST,
    as_multivariate: bool = False,
    frequency: Optional[str] = None,
    output_format: str = DEFAULT_OUTPUT_FORMAT,
) -> Any:
    """Fetches time series data for an Enum/IntEnum code."""

    return fetch_series(code.value, start_date, end_date, last, as_multivariate, frequency, output_format)


@fetch_series.register(tuple)
def _(
    code: Tuple[Union[int, str], Optional[str]],
    start_date: Optional[DateInput] = None,
    end_date: Optional[DateInput] = None,
    last: int = DEFAULT_LAST,
    as_multivariate: bool = False,
    frequency: Optional[str] = None,
    output_format: str = DEFAULT_OUTPUT_FORMAT,
) -> Any:
    """Fetches time series data for a tuple (code, name)."""

    return fetch_series(code[0], start_date, end_date, last, as_multivariate, frequency, output_format)


def _fetch_series_collection(
    code: Union[List[SGSCodeInput], Dict[Union[int, str, Enum], Optional[str]]],
    start_date: Optional[DateInput] = None,
    end_date: Optional[DateInput] = None,
    last: int = DEFAULT_LAST,
    as_multivariate: bool = False,
    frequency: Optional[str] = None,
    output_format: str = DEFAULT_OUTPUT_FORMAT,
) -> Union[List[Any], Any]:
    """Helper to fetch series for a collection (list or dict) of codes.

    Args:
        code (Union[List[SGSCodeInput], Dict[Union[int, str, Enum], Optional[str]]]): Collection of codes.
        start_date (Optional[DateInput]): Start date for data retrieval.
        end_date (Optional[DateInput]): End date for data retrieval.
        last (int): Number of most recent observations to retrieve.
        as_multivariate (bool): Whether to merge into a single multivariate DataFrame.
        frequency (Optional[str]): Target frequency for resampling.
        output_format (str): Desired output format.

    Returns:
        Union[List[Any], Any]: Processed time series results or merged DataFrame.
    """

    sgs_codes = list(sgs_code_factory(code))
    if not sgs_codes:
        return []

    if len(sgs_codes) > 1:
        code_path_map = retrieve_time_series_batch(sgs_codes, start_date, end_date, last)
    else:
        file_path = retrieve_time_series_data(sgs_codes[0], start_date, end_date, last)
        code_path_map = {str(sgs_codes[0].code): file_path}

    results = [_process_file(code_path_map[str(item.code)], output_format, frequency, last) for item in sgs_codes]
    names = [item.name if item.name else str(item.code) for item in sgs_codes]

    if as_multivariate and output_format == 'dataframe':
        merged = merge_time_series(results, names)
        if frequency:
            merged = apply_frequency(merged, frequency)
        return merged

    return results


@fetch_series.register(list)
def _(
    code: List[SGSCodeInput],
    start_date: Optional[DateInput] = None,
    end_date: Optional[DateInput] = None,
    last: int = DEFAULT_LAST,
    as_multivariate: bool = False,
    frequency: Optional[str] = None,
    output_format: str = DEFAULT_OUTPUT_FORMAT,
) -> Union[List[Any], Any]:
    """Fetches time series data for a list of codes."""

    return _fetch_series_collection(
        code=code,
        start_date=start_date,
        end_date=end_date,
        last=last,
        as_multivariate=as_multivariate,
        frequency=frequency,
        output_format=output_format,
    )


@fetch_series.register(dict)
def _(
    code: Dict[Union[int, str, Enum], Optional[str]],
    start_date: Optional[DateInput] = None,
    end_date: Optional[DateInput] = None,
    last: int = DEFAULT_LAST,
    as_multivariate: bool = False,
    frequency: Optional[str] = None,
    output_format: str = DEFAULT_OUTPUT_FORMAT,
) -> Union[List[Any], Any]:
    """Fetches time series data for a dictionary of {code: name}."""

    return _fetch_series_collection(
        code=code,
        start_date=start_date,
        end_date=end_date,
        last=last,
        as_multivariate=as_multivariate,
        frequency=frequency,
        output_format=output_format,
    )
