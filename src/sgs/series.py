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

"""SGSCode class and factory function."""

from functools import singledispatch
from typing import Any, Dict, List, Optional, Tuple, Union

from .io import FORMAT_CONVERTERS, merge_time_series
from .models import SGSCode, SGSCodeInput
from .network import retrieve_time_series_data
from .utils import DEFAULT_LAST, DEFAULT_OUTPUT_FORMAT, DateInput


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

    Arguments:
        code(SGSCodeInput): The SGS code.
        start_date(Optional[DateInput]): The start date for the data retrieval (optional).
        end_date(Optional[DateInput]): The end date for the data retrieval (optional).
        last(int): The number of most recent observations to retrieve (optional).
        multiple(bool): when more than one series is requested, define if series
                        is multivariate or univariate (default is False).
        frequency(Optional[str]): The frequency of the data (optional).
        output_format(str): The desired output format ('json' or 'dataframe').

    Returns:
        Any: The time series data in the specified format.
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

    try:
        converter = FORMAT_CONVERTERS[output_format]

        return converter(file_path)

    except KeyError as error:
        raise ValueError(f'Unsupported output format: {output_format}') from error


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

    results = [fetch_series(item, start_date, end_date, last, False, frequency, output_format) for item in code]

    if as_multivariate and output_format == 'dataframe':
        names = []
        for item in code:
            if isinstance(item, SGSCode):
                names.append(item.name if item.name else str(item.code))
            else:
                names.append(str(item))

        return merge_time_series(results, names)

    return results


@fetch_series.register(dict)
def _(
    code: Dict[Union[int, str], Optional[str]],
    start_date: Optional[DateInput] = None,
    end_date: Optional[DateInput] = None,
    last: int = DEFAULT_LAST,
    as_multivariate: bool = False,
    frequency: Optional[str] = None,
    output_format: str = DEFAULT_OUTPUT_FORMAT,
) -> Union[List[Any], Any]:
    """Fetches time series data for a dictionary of {code: name}."""

    keys = list(code.keys())
    results = [fetch_series(key, start_date, end_date, last, False, frequency, output_format) for key in keys]

    if as_multivariate and output_format == 'dataframe':
        names = [code[key] or str(key) for key in keys]

        return merge_time_series(results, names)

    return results
