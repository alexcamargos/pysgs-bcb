#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: __init__.py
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

"""pySGS-Bcb package initialization."""

from .catalog import SGS
from .exceptions import (
    SGSConnectionError,
    SGSError,
    SGSInvalidDateError,
    SGSSeriesNotFoundError,
)
from .models import SGSCode
from .series import fetch_series

__all__ = [
    'SGS',
    'SGSCode',
    'SGSConnectionError',
    'SGSError',
    'SGSInvalidDateError',
    'SGSSeriesNotFoundError',
    'fetch_series',
]
