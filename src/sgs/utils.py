#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: utils.py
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

"""Utility functions for pySGS-Bcb."""

from datetime import date, datetime
from functools import singledispatch
from typing import TypeAlias, Union

# Type alias for accepted date input formats.
DateInput: TypeAlias = Union[str, datetime, date]

# Default date format for the BCB API.
DEFAULT_DATE_FORMAT: str = '%d/%m/%Y'

# Default value for the 'last' parameter (0 means fetch all data by date).
DEFAULT_LAST: int = 0

# Default output format for series data.
DEFAULT_OUTPUT_FORMAT: str = 'dataframe'


@singledispatch
def format_date_parameter(value: DateInput, fmt: str = DEFAULT_DATE_FORMAT) -> str:
    """Helper to format dates for the BCB API.

    Args:
        value (DateInput): The date value to format.
        fmt (str, optional): The date format string. Defaults to DEFAULT_DATE_FORMAT.

    Returns:
        str: The formatted date string.

    Raises:
        ValueError: If the input type is unsupported.
    """

    raise ValueError(f'Unsupported type for Date: {type(value).__name__}')


@format_date_parameter.register
def _(value: str, fmt: str = DEFAULT_DATE_FORMAT) -> str:
    """Handles string date inputs, including 'now' and 'today'."""

    if value in ('now', 'today'):
        return datetime.today().strftime(fmt)

    return datetime.strptime(value, fmt).strftime(fmt)


@format_date_parameter.register
def _(value: date, fmt: str = DEFAULT_DATE_FORMAT) -> str:
    """Handles date object inputs."""

    return value.strftime(fmt)
