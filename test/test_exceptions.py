#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: test_exceptions.py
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

"""Unit tests for the custom exceptions module."""

from sgs.exceptions import (
    SGSConnectionError,
    SGSError,
    SGSInvalidDateError,
    SGSSeriesNotFoundError,
)


def test_sgs_error_is_base_exception():
    """Should verify SGSError is an Exception."""

    error = SGSError('Base error')

    assert isinstance(error, Exception)
    assert str(error) == 'Base error'


def test_series_not_found_error_default_message():
    """Should construct default message for SGSSeriesNotFoundError."""

    error = SGSSeriesNotFoundError(code=432)

    assert isinstance(error, SGSError)
    assert error.code == 432
    assert error.message == 'Series 432 was not found or returned no data.'
    assert str(error) == 'Series 432 was not found or returned no data.'


def test_series_not_found_error_custom_message():
    """Should allow custom message for SGSSeriesNotFoundError."""

    error = SGSSeriesNotFoundError(code='11', message='Custom not found message')

    assert error.code == '11'
    assert error.message == 'Custom not found message'
    assert str(error) == 'Custom not found message'


def test_connection_error():
    """Should initialize SGSConnectionError with message and url."""

    error = SGSConnectionError(message='Failed to reach API', url='https://api.bcb.gov.br')

    assert isinstance(error, SGSError)
    assert error.url == 'https://api.bcb.gov.br'
    assert error.message == 'Failed to reach API'
    assert str(error) == 'Failed to reach API'


def test_invalid_date_error():
    """Should initialize SGSInvalidDateError with message."""

    error = SGSInvalidDateError(message='Start date cannot be after end date')

    assert isinstance(error, SGSError)
    assert error.message == 'Start date cannot be after end date'
    assert str(error) == 'Start date cannot be after end date'
