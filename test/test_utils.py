#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: test_utils.py
#  Version: 0.0.1
#
#  Summary: pySGS-Bcb
#           Python library for querying time series from the SGS API
#           of the Central Bank of Brazil.
#
#  Author: Alexsander Lopes Camargos
#  Author-email: alcamargos@vivaldi.net
#
#  License: MIT
# ------------------------------------------------------------------------------

"""Unit tests for the sgs.utils module."""

from datetime import date, datetime

import pytest

from sgs.utils import DEFAULT_DATE_FORMAT, format_date_parameter


class TestUtils:
    """Tests for the sgs.utils module."""

    @pytest.fixture
    def valid_date_str(self):
        """Fixture for a valid date string in default format."""

        return '01/01/2025'

    @pytest.fixture
    def custom_date_fmt(self):
        """Fixture for a custom date format string."""

        return '%Y-%m-%d'

    def test_format_date_parameter_string_valid(self, valid_date_str):
        """Tests formatting with a valid date string."""

        assert format_date_parameter(valid_date_str) == valid_date_str

    def test_format_date_parameter_special_strings(self):
        """Tests formatting with 'now' and 'today'."""

        today_str = datetime.today().strftime(DEFAULT_DATE_FORMAT)

        assert format_date_parameter('now') == today_str
        assert format_date_parameter('today') == today_str

    def test_format_date_parameter_date_object(self, valid_date_str):
        """Tests formatting with a date object."""

        input_date = date(2025, 1, 1)

        assert format_date_parameter(input_date) == valid_date_str

    def test_format_date_parameter_datetime_object(self, valid_date_str):
        """Tests formatting with a datetime object."""

        input_date = datetime(2025, 1, 1, 12, 0, 0)

        assert format_date_parameter(input_date) == valid_date_str

    def test_format_date_parameter_custom_format(self, custom_date_fmt):
        """Tests formatting with a custom format string."""

        input_date = date(2025, 1, 1)

        assert format_date_parameter(input_date, fmt=custom_date_fmt) == '2025-01-01'

    def test_format_date_parameter_string_custom_format(self, custom_date_fmt):
        """Tests formatting a string with custom format."""

        input_str = '2025-01-01'

        assert format_date_parameter(input_str, fmt=custom_date_fmt) == '2025-01-01'

    def test_format_date_parameter_unsupported_type(self):
        """Tests error for unsupported input types."""

        with pytest.raises(ValueError, match='Unsupported type for Date'):
            format_date_parameter(123)

    def test_format_date_parameter_invalid_string_format(self):
        """Tests error for string not matching the expected format."""

        with pytest.raises(ValueError):
            format_date_parameter('2025-01-01')

    def test_format_date_parameter_special_strings_custom_format(self, custom_date_fmt):
        """Tests formatting 'now'/'today' with a custom format."""

        today_str = datetime.today().strftime(custom_date_fmt)

        assert format_date_parameter('now', fmt=custom_date_fmt) == today_str
        assert format_date_parameter('today', fmt=custom_date_fmt) == today_str

    def test_format_date_parameter_datetime_with_time_format(self):
        """Tests formatting a datetime object including time components."""

        input_date = datetime(2025, 1, 1, 15, 30, 45)
        fmt = '%d/%m/%Y %H:%M:%S'

        assert format_date_parameter(input_date, fmt=fmt) == '01/01/2025 15:30:45'

    def test_format_date_parameter_none_input(self):
        """Tests error when input is None."""

        with pytest.raises(ValueError, match='Unsupported type for Date'):
            format_date_parameter(None)
