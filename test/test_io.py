#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: test_io.py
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
# pylint: disable=too-many-public-methods

"""Unit tests for the IO module."""

import datetime
import json

import polars as pl
import pytest

from sgs.exceptions import SGSSeriesNotFoundError
from sgs.io import (
    apply_frequency,
    load_as_csv_string,
    load_as_dataframe,
    load_json_data,
    merge_time_series,
)


class TestIO:
    """Tests for the sgs.io module."""

    @pytest.fixture
    def simple_df(self):
        """Fixture providing a simple DataFrame for merge tests."""

        return pl.DataFrame({'data': [datetime.date(2025, 1, 1)], 'valor': [1.0]})

    @pytest.fixture
    def valid_json_file(self, tmp_path):
        """Fixture providing a valid JSON file."""

        file = tmp_path / 'test.json'
        file.write_text('[{"data": "01/01/2025", "valor": 10.0}]', encoding='utf-8')

        return file

    @pytest.fixture
    def valid_json_file_with_comma(self, tmp_path):
        """Fixture providing a valid JSON file with string comma decimals."""

        file = tmp_path / 'test_comma.json'
        file.write_text('[{"data": "01/01/2025", "valor": "10,50"}]', encoding='utf-8')

        return file

    @pytest.fixture
    def empty_records_file(self, tmp_path):
        """Fixture providing an empty JSON list."""

        file = tmp_path / 'empty_records.json'
        file.write_text('[]', encoding='utf-8')

        return file

    @pytest.fixture
    def invalid_json_file(self, tmp_path):
        """Fixture providing an invalid JSON file."""

        file = tmp_path / 'bad.json'
        file.write_text('{invalid json', encoding='utf-8')

        return file

    @pytest.fixture
    def empty_json_file(self, tmp_path):
        """Fixture providing an empty JSON file."""

        file = tmp_path / 'empty.json'
        file.write_text('', encoding='utf-8')

        return file

    @pytest.fixture
    def non_utf8_file(self, tmp_path):
        """Fixture providing a non-UTF-8 file."""

        file = tmp_path / 'non_utf8.json'
        file.write_bytes(b'\x80\x81\x82')

        return file

    @pytest.fixture
    def non_existent_file(self, tmp_path):
        """Fixture providing a path to a non-existent file."""

        return tmp_path / 'ghost.json'

    def test_merge_time_series_empty(self):
        """Ensures that merging empty lists returns an empty DataFrame."""

        assert merge_time_series([], []).is_empty()

    def test_merge_time_series_all_invalid(self):
        """Returns an empty DataFrame if no input is valid."""

        invalid_input = {'data': 'invalid'}

        assert merge_time_series([invalid_input], ['S1']).is_empty()

    def test_merge_time_series_single_dataframe(self):
        """Tests merging when there is only one DataFrame in the list."""

        df = pl.DataFrame({'data': [datetime.date(2025, 1, 1), datetime.date(2025, 1, 2)], 'valor': [1.0, 2.0]})

        merged = merge_time_series([df], ['S1'])

        assert merged.columns == ['data', 'S1']
        assert merged.height == 2
        assert merged['S1'].to_list() == [1.0, 2.0]

    def test_merge_time_series(self):
        """Tests the time series merge function."""

        df1 = pl.DataFrame({'data': [datetime.date(2025, 1, 1), datetime.date(2025, 1, 2)], 'valor': [1.0, 2.0]})
        df2 = pl.DataFrame({'data': [datetime.date(2025, 1, 1), datetime.date(2025, 1, 3)], 'valor': [10.0, 30.0]})

        merged = merge_time_series([df1, df2], ['S1', 'S2'])

        assert merged.columns == ['data', 'S1', 'S2']
        assert merged.height == 3

        # Checks alignment (outer join) of dates.
        assert merged.filter(pl.col('data') == datetime.date(2025, 1, 2))['S1'][0] == 2.0
        assert merged.filter(pl.col('data') == datetime.date(2025, 1, 2))['S2'][0] is None

    def test_merge_time_series_ignores_non_dataframes(self, simple_df):
        """Ensures that non-DataFrame inputs are ignored."""

        invalid_input = {'data': 'invalid'}

        merged = merge_time_series([simple_df, invalid_input], ['S1', 'S2'])

        assert merged.columns == ['data', 'S1']
        assert merged.height == 1

    def test_merge_time_series_missing_valor_column(self, simple_df):
        """Ensures that DataFrames without the 'valor' column are not incorrectly renamed."""

        df2 = pl.DataFrame({'data': [datetime.date(2025, 1, 1)], 'other': [2.0]})

        merged = merge_time_series([simple_df, df2], ['S1', 'S2'])

        assert 'S1' in merged.columns
        assert 'other' in merged.columns
        assert 'S2' not in merged.columns

    def test_merge_time_series_mismatched_lengths(self, simple_df):
        """Tests behavior when result and name lists have different lengths."""

        # Case 1: More names than DataFrames
        merged_1 = merge_time_series([simple_df], ['S1', 'S2'])
        assert merged_1.columns == ['data', 'S1']

        # Case 2: More DataFrames than names
        df2 = pl.DataFrame({'data': [datetime.date(2025, 1, 1)], 'valor': [2.0]})
        merged_2 = merge_time_series([simple_df, df2], ['S1'])
        assert merged_2.columns == ['data', 'S1']

    def test_merge_time_series_missing_data_column_error(self, simple_df):
        """Tests if the correct error is raised when the 'data' column is missing during merge."""

        df2 = pl.DataFrame({'valor': [2.0]})

        with pytest.raises(pl.exceptions.ColumnNotFoundError):
            merge_time_series([simple_df, df2], ['S1', 'S2'])

    def test_load_json_data(self, valid_json_file):
        """Tests loading data as JSON."""

        assert load_json_data(valid_json_file) == [{'data': '01/01/2025', 'valor': 10.0}]

    def test_load_as_dataframe(self, valid_json_file):
        """Tests loading data as a Polars DataFrame with proper types."""

        df = load_as_dataframe(valid_json_file)

        assert isinstance(df, pl.DataFrame)
        assert df['data'].dtype == pl.Date
        assert df['valor'].dtype == pl.Float64
        assert df.item(0, 'valor') == 10.0
        assert df.item(0, 'data') == datetime.date(2025, 1, 1)

    def test_load_as_dataframe_comma_decimal(self, valid_json_file_with_comma):
        """Tests loading data with comma decimals."""

        df = load_as_dataframe(valid_json_file_with_comma)

        assert df['valor'].dtype == pl.Float64
        assert df.item(0, 'valor') == 10.5

    def test_load_as_dataframe_empty_records(self, empty_records_file):
        """Tests loading empty JSON list."""

        df = load_as_dataframe(empty_records_file)
        assert df.is_empty()

    def test_load_as_csv_string(self, valid_json_file):
        """Tests loading data as a CSV string."""

        csv_str = load_as_csv_string(valid_json_file)

        assert 'data,valor' in csv_str
        assert '2025-01-01,10.0' in csv_str

    def test_apply_frequency(self):
        """Tests resampling time series to different frequencies."""

        df = pl.DataFrame(
            {
                'data': [
                    datetime.date(2024, 1, 10),
                    datetime.date(2024, 1, 20),
                    datetime.date(2024, 2, 15),
                    datetime.date(2024, 3, 10),
                ],
                'valor': [10.0, 20.0, 30.0, 40.0],
            }
        )

        # Resample monthly
        monthly = apply_frequency(df, 'M')
        assert isinstance(monthly, pl.DataFrame)
        assert monthly.height == 3
        assert monthly.filter(pl.col('data') == datetime.date(2024, 1, 1))['valor'][0] == 20.0

        # Resample quarterly
        quarterly = apply_frequency(df, 'Q')
        assert quarterly.height == 1
        assert quarterly['valor'][0] == 40.0

        # Resample annual
        annual = apply_frequency(df, 'Y')
        assert annual.height == 1
        assert annual['valor'][0] == 40.0

    def test_apply_frequency_empty_and_no_data(self):
        """Tests apply_frequency with empty DataFrame or missing data column."""

        empty_df = pl.DataFrame()
        assert apply_frequency(empty_df, 'M').is_empty()

        no_val_df = pl.DataFrame({'data': [datetime.date(2024, 1, 1)]})
        assert apply_frequency(no_val_df, 'M').shape == (1, 1)

    def test_apply_frequency_string_dates(self):
        """Tests apply_frequency when dates are strings."""

        df = pl.DataFrame({'data': ['01/01/2024', '15/01/2024'], 'valor': [1.0, 2.0]})
        res = apply_frequency(df, 'M')
        assert res.height == 1
        assert res['valor'][0] == 2.0

    @pytest.mark.parametrize(
        'fixture_name, expected_exception',
        [
            ('non_existent_file', FileNotFoundError),
            ('invalid_json_file', json.JSONDecodeError),
            ('empty_json_file', json.JSONDecodeError),
            ('non_utf8_file', UnicodeDecodeError),
        ],
    )
    def test_load_json_data_errors(self, fixture_name, expected_exception, request):
        """Tests if load_json_data raises correct errors for invalid inputs."""

        file_path = request.getfixturevalue(fixture_name)

        with pytest.raises(expected_exception):
            load_json_data(file_path)

    @pytest.mark.parametrize(
        'fixture_name',
        ['invalid_json_file', 'empty_json_file', 'non_utf8_file'],
    )
    def test_load_as_dataframe_errors(self, fixture_name, request):
        """Tests if Polars raises ComputeError for invalid inputs when loading DataFrame."""

        file_path = request.getfixturevalue(fixture_name)

        with pytest.raises(pl.exceptions.ComputeError):
            load_as_dataframe(file_path)

    @pytest.mark.parametrize(
        'fixture_name',
        ['invalid_json_file', 'empty_json_file', 'non_utf8_file'],
    )
    def test_load_as_csv_string_errors(self, fixture_name, request):
        """Tests if Polars raises ComputeError for invalid inputs when loading CSV string."""

        file_path = request.getfixturevalue(fixture_name)

        with pytest.raises(pl.exceptions.ComputeError):
            load_as_csv_string(file_path)

    def test_load_json_data_api_error_response(self, tmp_path):
        """Tests that load_json_data raises SGSSeriesNotFoundError when JSON payload is an error."""

        file_path = tmp_path / 'sgs_999999.json'
        file_path.write_text('{"error": "Série 999999 não encontrada"}', encoding='utf-8')

        with pytest.raises(SGSSeriesNotFoundError, match='999999'):
            load_json_data(file_path)

    def test_load_as_dataframe_api_error_response(self, tmp_path):
        """Tests that load_as_dataframe raises SGSSeriesNotFoundError when JSON payload is an error."""

        file_path = tmp_path / 'sgs_888888.json'
        file_path.write_text('{"erro": "Série 888888 inválida"}', encoding='utf-8')

        with pytest.raises(SGSSeriesNotFoundError, match='888888'):
            load_as_dataframe(file_path)

        file_path_alt = tmp_path / 'sgs_777777.json'
        file_path_alt.write_text('{"error": "Série 777777 não encontrada"}', encoding='utf-8')

        with pytest.raises(SGSSeriesNotFoundError, match='777777'):
            load_as_dataframe(file_path_alt)
