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

"""Tests for the sgs.series module (Orchestration)."""

import polars as pl
import pytest

from sgs.models import SGSCode
from sgs.series import fetch_series


class TestSeries:
    """Tests for the sgs.series module (Orchestration)."""

    @pytest.fixture
    def dummy_series_file(self, tmp_path):
        """Fixture creating a dummy JSON series file."""

        file_path = tmp_path / '11.json'
        file_path.write_text('[{"data": "01/01/2023", "valor": 10.5}]', encoding='utf-8')

        return file_path

    def test_fetch_series_scalar_dataframe(self, monkeypatch, dummy_series_file):
        """Tests fetching a single series returning a DataFrame."""

        calls = []

        # Mock retrieve_time_series_data to track calls and return dummy file.
        def mock_retrieve(*args, **kwargs):
            calls.append((args, kwargs))

            return dummy_series_file

        monkeypatch.setattr('sgs.series.retrieve_time_series_data', mock_retrieve)

        df = fetch_series(11)

        assert isinstance(df, pl.DataFrame)
        assert df['valor'][0] == 10.5
        assert len(calls) == 1

    def test_fetch_series_scalar_json(self, monkeypatch, dummy_series_file):
        """Tests fetching a single series returning JSON (list of dicts)."""

        monkeypatch.setattr('sgs.series.retrieve_time_series_data', lambda *_, **__: dummy_series_file)

        data = fetch_series(11, output_format='json')

        assert isinstance(data, list)
        assert data[0]['valor'] == 10.5

    def test_fetch_series_invalid_format(self, monkeypatch, tmp_path):
        """Tests error when requesting unsupported format."""

        monkeypatch.setattr('sgs.series.retrieve_time_series_data', lambda *_, **__: tmp_path / 'dummy.json')

        with pytest.raises(ValueError, match='Unsupported output format'):
            fetch_series(11, output_format='xml')

    def test_fetch_series_list_multivariate(self, monkeypatch, tmp_path):
        """Tests fetching a list of codes returning a multivariate DataFrame."""

        # Side effect to create different files based on code input.
        def side_effect(code, *_, **__):
            code_value = code.code if isinstance(code, SGSCode) else code
            file = tmp_path / f'{code_value}.json'
            # Creates dummy data where value equals code to facilitate verification.
            file.write_text(f'[{"{"}"data": "01/01/2023", "valor": {code_value}{"}"}]', encoding='utf-8')

            return file

        monkeypatch.setattr('sgs.series.retrieve_time_series_data', side_effect)

        codes = [SGSCode(11, 'Selic'), 12]
        df = fetch_series(codes, as_multivariate=True)

        assert isinstance(df, pl.DataFrame)
        assert 'Selic' in df.columns
        assert '12' in df.columns
        assert df.filter(pl.col('data') == '01/01/2023')['Selic'][0] == 11
        assert df.filter(pl.col('data') == '01/01/2023')['12'][0] == 12

    def test_fetch_series_dict_multivariate(self, monkeypatch, tmp_path):
        """Tests fetching a dictionary of codes returning a multivariate DataFrame."""

        # Side effect to create different files based on code input.
        def side_effect(code, *_, **__):
            file = tmp_path / f'{code}.json'
            file.write_text(f'[{"{"}"data": "01/01/2023", "valor": {code}{"}"}]', encoding='utf-8')

            return file

        monkeypatch.setattr('sgs.series.retrieve_time_series_data', side_effect)

        codes = {11: 'Selic', 12: 'CDI'}
        df = fetch_series(codes, as_multivariate=True)

        assert 'Selic' in df.columns
        assert 'CDI' in df.columns
        assert df.height == 1

    def test_fetch_series_dict_univariate(self, monkeypatch, tmp_path):
        """Tests fetching a dictionary of codes returning a list (univariate/not merged)."""

        # Side effect to create different files based on code input.
        def side_effect(code, *_, **__):
            file = tmp_path / f'{code}.json'
            file.write_text(f'[{"{"}"data": "01/01/2023", "valor": {code}{"}"}]', encoding='utf-8')

            return file

        monkeypatch.setattr('sgs.series.retrieve_time_series_data', side_effect)

        codes = {11: 'Selic', 12: 'CDI'}
        # as_multivariate defaults to False, skipping the merge block and hitting the final return.
        results = fetch_series(codes)

        assert isinstance(results, list)
        assert len(results) == 2

    def test_fetch_series_unsupported_type(self):
        """Tests error when passing unsupported type to fetch_series."""

        with pytest.raises(TypeError, match='Unsupported type for code'):
            fetch_series(None)

    def test_fetch_series_tuple(self, monkeypatch, dummy_series_file):
        """Tests fetching a series defined as a tuple (code, name)."""

        monkeypatch.setattr('sgs.series.retrieve_time_series_data', lambda *_, **__: dummy_series_file)

        # Tuple input: (code, name).
        df = fetch_series((11, 'Selic'))

        assert isinstance(df, pl.DataFrame)
        assert df['valor'][0] == 10.5

    def test_fetch_series_list_univariate(self, monkeypatch, tmp_path):
        """Tests fetching a list of codes returning a list of DataFrames (not merged)."""

        # Side effect to create different files based on code input.
        def side_effect(code, *_, **__):
            file = tmp_path / f'{code}.json'
            file.write_text(f'[{"{"}"data": "01/01/2023", "valor": {code}{"}"}]', encoding='utf-8')

            return file

        monkeypatch.setattr('sgs.series.retrieve_time_series_data', side_effect)

        codes = [11, 12]
        results = fetch_series(codes, as_multivariate=False)

        assert isinstance(results, list)
        assert len(results) == 2
        assert isinstance(results[0], pl.DataFrame)
        assert results[0]['valor'][0] == 11

    def test_fetch_series_list_json_format(self, monkeypatch, dummy_series_file):
        """Tests fetching a list with json output format (should not merge)."""

        monkeypatch.setattr('sgs.series.retrieve_time_series_data', lambda *_, **__: dummy_series_file)

        # Even if as_multivariate is True, json format prevents merging in current logic.
        results = fetch_series([11], output_format='json', as_multivariate=True)

        assert isinstance(results, list)
        assert isinstance(results[0], list)
        assert results[0][0]['valor'] == 10.5
