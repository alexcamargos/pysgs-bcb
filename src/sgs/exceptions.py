#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: exceptions.py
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

"""Custom exceptions for pySGS-Bcb."""


class SGSError(Exception):
    """Base exception for all pySGS-Bcb errors."""


class SGSSeriesNotFoundError(SGSError):
    """Exception raised when a requested series is not found or returns empty data.

    Attributes:
        code (str | int): The series code that was not found.
        message (str): Explanation of the error.
    """

    def __init__(self, code: str | int, message: str | None = None) -> None:
        """Initializes SGSSeriesNotFoundError.

        Args:
            code (str | int): The series code that was not found.
            message (str | None): Optional custom error message.
        """

        self.code = code
        self.message = message or f'Series {code} was not found or returned no data.'
        super().__init__(self.message)


class SGSConnectionError(SGSError, RuntimeError):
    """Exception raised when network or HTTP requests to the SGS API fail.

    Attributes:
        url (str | None): The URL that failed.
        message (str): Explanation of the error.
    """

    def __init__(self, message: str, url: str | None = None) -> None:
        """Initializes SGSConnectionError.

        Args:
            message (str): Explanation of the network failure.
            url (str | None): The URL that failed, if available.
        """

        self.url = url
        self.message = message
        super().__init__(self.message)


class SGSInvalidDateError(SGSError):
    """Exception raised when invalid dates or date ranges are provided.

    Attributes:
        message (str): Explanation of the date validation error.
    """

    def __init__(self, message: str) -> None:
        """Initializes SGSInvalidDateError.

        Args:
            message (str): Explanation of the date validation error.
        """

        self.message = message
        super().__init__(self.message)
