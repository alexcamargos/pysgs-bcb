#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: io.py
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

"""Unit tests for the IO module."""

import json

import polars as pl
import pytest

from sgs.io import load_as_csv_string, load_as_dataframe, load_json_data, merge_time_series


# pylint: disable=too-many-public-methods
class TestIO:
    """Tests for the sgs.io module."""

    @pytest.fixture
    def simple_df(self):
        """Fixture providing a simple DataFrame for merge tests."""

        return pl.DataFrame({'data': ['2025-01-01'], 'valor': [1.0]})

    @pytest.fixture
    def valid_json_file(self, tmp_path):
        """Fixture providing a valid JSON file."""

        file = tmp_path / 'test.json'
        file.write_text('[{"data": "01/01/2025", "valor": 10.0}]', encoding='utf-8')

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

        df = pl.DataFrame({'data': ['2025-01-01', '2025-01-02'], 'valor': [1.0, 2.0]})

        merged = merge_time_series([df], ['S1'])

        assert merged.columns == ['data', 'S1']
        assert merged.height == 2
        assert merged['S1'].to_list() == [1.0, 2.0]

    def test_merge_time_series(self):
        """Tests the time series merge function."""

        df1 = pl.DataFrame({'data': ['2025-01-01', '2025-01-02'], 'valor': [1.0, 2.0]})
        df2 = pl.DataFrame({'data': ['2025-01-01', '2025-01-03'], 'valor': [10.0, 30.0]})

        merged = merge_time_series([df1, df2], ['S1', 'S2'])

        assert merged.columns == ['data', 'S1', 'S2']
        assert merged.height == 3

        # Checks alignment (outer join) of dates.
        assert merged.filter(pl.col('data') == '2025-01-02')['S1'][0] == 2.0
        assert merged.filter(pl.col('data') == '2025-01-02')['S2'][0] is None

    def test_merge_time_series_ignores_non_dataframes(self, simple_df):
        """Ensures that non-DataFrame inputs are ignored."""

        invalid_input = {'data': 'invalid'}

        merged = merge_time_series([simple_df, invalid_input], ['S1', 'S2'])

        # Only the valid dataframe should be processed, resulting in only S1.
        assert merged.columns == ['data', 'S1']
        assert merged.height == 1

    def test_merge_time_series_missing_valor_column(self, simple_df):
        """Ensures that DataFrames without the 'valor' column are not incorrectly renamed."""

        df2 = pl.DataFrame({'data': ['2025-01-01'], 'other': [2.0]})

        merged = merge_time_series([simple_df, df2], ['S1', 'S2'])

        # 'valor' from df1 becomes 'S1'.
        assert 'S1' in merged.columns
        # 'other' from df2 remains 'other', as there was no 'valor' to rename to 'S2'.
        assert 'other' in merged.columns
        assert 'S2' not in merged.columns

    def test_merge_time_series_mismatched_lengths(self, simple_df):
        """Tests behavior when result and name lists have different lengths."""

        # Case 1: More names than DataFrames (extra names ignored)
        merged_1 = merge_time_series([simple_df], ['S1', 'S2'])

        assert merged_1.columns == ['data', 'S1']

        # Case 2: More DataFrames than names (extra DataFrames ignored)
        df2 = pl.DataFrame({'data': ['2025-01-01'], 'valor': [2.0]})
        merged_2 = merge_time_series([simple_df, df2], ['S1'])

        assert merged_2.columns == ['data', 'S1']

    def test_merge_time_series_missing_data_column_error(self, simple_df):
        """Tests if the correct error is raised when the 'data' column is missing during merge."""

        df2 = pl.DataFrame({'valor': [2.0]})  # Missing 'data' column

        # The join requires the "data" column in both DataFrames.
        with pytest.raises(pl.exceptions.ColumnNotFoundError):
            merge_time_series([simple_df, df2], ['S1', 'S2'])

    def test_load_json_data(self, valid_json_file):
        """Tests loading data as JSON."""

        assert load_json_data(valid_json_file) == [{'data': '01/01/2025', 'valor': 10.0}]

    def test_load_as_dataframe(self, valid_json_file):
        """Tests loading data as a Polars DataFrame."""

        df = load_as_dataframe(valid_json_file)

        assert isinstance(df, pl.DataFrame)
        assert df.item(0, 'valor') == 10.0

    def test_load_as_csv_string(self, valid_json_file):
        """Tests loading data as a CSV string."""

        csv_str = load_as_csv_string(valid_json_file)

        assert 'data,valor' in csv_str
        assert '01/01/2025,10.0' in csv_str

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
