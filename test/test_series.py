#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: test_series.py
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

import datetime
from enum import Enum, IntEnum

import polars as pl
import pytest

from sgs.catalog import SGS
from sgs.models import SGSCode
from sgs.series import fetch_series


class DummyTestEnum(IntEnum):
    """Dummy Enum for testing."""

    CUSTOM_SERIES = 432


class PlainStrEnum(Enum):
    """Plain Enum for testing."""

    DOLAR = '1'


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

        def mock_retrieve(*args, **kwargs):
            calls.append((args, kwargs))
            return dummy_series_file

        monkeypatch.setattr('sgs.series.retrieve_time_series_data', mock_retrieve)

        df = fetch_series(11)

        assert isinstance(df, pl.DataFrame)
        assert df['valor'][0] == 10.5
        assert len(calls) == 1

    def test_fetch_series_plain_enum(self, monkeypatch, dummy_series_file):
        """Tests fetching series with a plain non-int Enum."""

        monkeypatch.setattr('sgs.series.retrieve_time_series_data', lambda *_, **__: dummy_series_file)

        df = fetch_series(PlainStrEnum.DOLAR)

        assert isinstance(df, pl.DataFrame)
        assert df['valor'][0] == 10.5

    def test_fetch_series_with_frequency(self, monkeypatch, tmp_path):
        """Tests fetching a single series with frequency resampling."""

        file_path = tmp_path / 'daily.json'
        file_path.write_text(
            '[{"data": "01/01/2023", "valor": 10.0}, {"data": "15/01/2023", "valor": 15.0}]',
            encoding='utf-8',
        )

        monkeypatch.setattr('sgs.series.retrieve_time_series_data', lambda *_, **__: file_path)

        df = fetch_series(11, frequency='M')

        assert isinstance(df, pl.DataFrame)
        assert df.height == 1
        assert df['valor'][0] == 15.0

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

    def test_fetch_series_enum_scalar(self, monkeypatch, dummy_series_file):
        """Tests fetching series with an Enum / SGS catalog item."""

        monkeypatch.setattr('sgs.series.retrieve_time_series_data', lambda *_, **__: dummy_series_file)

        df = fetch_series(SGS.SELIC_DIARIA)

        assert isinstance(df, pl.DataFrame)
        assert df['valor'][0] == 10.5

    def test_fetch_series_list_multivariate(self, monkeypatch, tmp_path):
        """Tests fetching a list of codes returning a multivariate DataFrame."""

        def side_effect(code, *_, **__):
            code_value = code.code if isinstance(code, SGSCode) else code
            file = tmp_path / f'{code_value}.json'
            file.write_text(f'[{{"data": "01/01/2023", "valor": {code_value}}}]', encoding='utf-8')
            return file

        def batch_side_effect(codes, *_, **__):
            return {str(item.code if isinstance(item, SGSCode) else item): side_effect(item) for item in codes}

        monkeypatch.setattr('sgs.series.retrieve_time_series_batch', batch_side_effect)
        monkeypatch.setattr('sgs.series.retrieve_time_series_data', side_effect)

        codes = [SGSCode(11, 'Selic'), 12, DummyTestEnum.CUSTOM_SERIES]
        df = fetch_series(codes, as_multivariate=True)

        assert isinstance(df, pl.DataFrame)
        assert 'Selic' in df.columns
        assert '12' in df.columns
        assert 'CUSTOM_SERIES' in df.columns
        assert df.filter(pl.col('data') == datetime.date(2023, 1, 1))['Selic'][0] == 11
        assert df.filter(pl.col('data') == datetime.date(2023, 1, 1))['12'][0] == 12

    def test_fetch_series_list_multivariate_with_frequency(self, monkeypatch, tmp_path):
        """Tests fetching a list of codes returning a multivariate DataFrame with frequency resampling."""

        def side_effect(code, *_, **__):
            code_value = code.code if isinstance(code, SGSCode) else code
            file = tmp_path / f'{code_value}.json'
            file.write_text(
                '[{"data": "01/01/2023", "valor": 10}, {"data": "15/01/2023", "valor": 20}]',
                encoding='utf-8',
            )
            return file

        def batch_side_effect(codes, *_, **__):
            return {str(item.code if isinstance(item, SGSCode) else item): side_effect(item) for item in codes}

        monkeypatch.setattr('sgs.series.retrieve_time_series_batch', batch_side_effect)
        monkeypatch.setattr('sgs.series.retrieve_time_series_data', side_effect)

        df = fetch_series([11, 12], as_multivariate=True, frequency='M')

        assert isinstance(df, pl.DataFrame)
        assert df.height == 1
        assert df['11'][0] == 20

    def test_fetch_series_dict_multivariate(self, monkeypatch, tmp_path):
        """Tests fetching a dictionary of codes returning a multivariate DataFrame."""

        def side_effect(code, *_, **__):
            code_value = code.code if isinstance(code, SGSCode) else code
            file = tmp_path / f'{code_value}.json'
            file.write_text(f'[{{"data": "01/01/2023", "valor": {code_value}}}]', encoding='utf-8')
            return file

        def batch_side_effect(codes, *_, **__):
            return {str(item.code if isinstance(item, SGSCode) else item): side_effect(item) for item in codes}

        monkeypatch.setattr('sgs.series.retrieve_time_series_batch', batch_side_effect)
        monkeypatch.setattr('sgs.series.retrieve_time_series_data', side_effect)

        codes = {11: 'Selic', 12: 'CDI', DummyTestEnum.CUSTOM_SERIES: None}
        df = fetch_series(codes, as_multivariate=True)

        assert 'Selic' in df.columns
        assert 'CDI' in df.columns
        assert 'CUSTOM_SERIES' in df.columns
        assert df.height == 1

    def test_fetch_series_dict_multivariate_with_frequency(self, monkeypatch, tmp_path):
        """Tests fetching a dictionary of codes with frequency resampling."""

        def side_effect(code, *_, **__):
            code_value = code.code if isinstance(code, SGSCode) else code
            file = tmp_path / f'{code_value}.json'
            file.write_text(
                '[{"data": "01/01/2023", "valor": 10}, {"data": "15/01/2023", "valor": 25}]',
                encoding='utf-8',
            )
            return file

        def batch_side_effect(codes, *_, **__):
            return {str(item.code if isinstance(item, SGSCode) else item): side_effect(item) for item in codes}

        monkeypatch.setattr('sgs.series.retrieve_time_series_batch', batch_side_effect)
        monkeypatch.setattr('sgs.series.retrieve_time_series_data', side_effect)

        codes = {11: 'Selic'}
        df = fetch_series(codes, as_multivariate=True, frequency='M')

        assert df.height == 1
        assert df['Selic'][0] == 25

    def test_fetch_series_dict_univariate(self, monkeypatch, tmp_path):
        """Tests fetching a dictionary of codes returning a list (univariate/not merged)."""

        def side_effect(code, *_, **__):
            code_value = code.code if isinstance(code, SGSCode) else code
            file = tmp_path / f'{code_value}.json'
            file.write_text(f'[{{"data": "01/01/2023", "valor": {code_value}}}]', encoding='utf-8')
            return file

        def batch_side_effect(codes, *_, **__):
            return {str(item.code if isinstance(item, SGSCode) else item): side_effect(item) for item in codes}

        monkeypatch.setattr('sgs.series.retrieve_time_series_batch', batch_side_effect)
        monkeypatch.setattr('sgs.series.retrieve_time_series_data', side_effect)

        codes = {11: 'Selic', 12: 'CDI'}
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

        df = fetch_series((11, 'Selic'))

        assert isinstance(df, pl.DataFrame)
        assert df['valor'][0] == 10.5

    def test_fetch_series_list_univariate(self, monkeypatch, tmp_path):
        """Tests fetching a list of codes returning a list of DataFrames (not merged)."""

        def side_effect(code, *_, **__):
            code_value = code.code if isinstance(code, SGSCode) else code
            file = tmp_path / f'{code_value}.json'
            file.write_text(f'[{{"data": "01/01/2023", "valor": {code_value}}}]', encoding='utf-8')
            return file

        def batch_side_effect(codes, *_, **__):
            return {str(item.code if isinstance(item, SGSCode) else item): side_effect(item) for item in codes}

        monkeypatch.setattr('sgs.series.retrieve_time_series_batch', batch_side_effect)
        monkeypatch.setattr('sgs.series.retrieve_time_series_data', side_effect)

        codes = [11, 12]
        results = fetch_series(codes, as_multivariate=False)

        assert isinstance(results, list)
        assert len(results) == 2
        assert isinstance(results[0], pl.DataFrame)
        assert results[0]['valor'][0] == 11

    def test_fetch_series_list_json_format(self, monkeypatch, dummy_series_file):
        """Tests fetching a list with json output format (should not merge)."""

        monkeypatch.setattr('sgs.series.retrieve_time_series_batch', lambda *_, **__: {'11': dummy_series_file})
        monkeypatch.setattr('sgs.series.retrieve_time_series_data', lambda *_, **__: dummy_series_file)

        results = fetch_series([11], output_format='json', as_multivariate=True)

        assert isinstance(results, list)
        assert isinstance(results[0], list)
        assert results[0][0]['valor'] == 10.5

    def test_fetch_series_empty_list_and_dict(self):
        """Tests fetching empty list or empty dict returns empty list."""

        assert fetch_series([]) == []
        assert fetch_series({}) == []

    def test_fetch_series_last_truncation(self, monkeypatch, tmp_path):
        """Tests that 'last' parameter truncates the dataframe or json results."""

        file_path = tmp_path / 'sgs_11.json'
        file_path.write_text(
            '[{"data": "01/01/2023", "valor": 1.0}, '
            '{"data": "02/01/2023", "valor": 2.0}, '
            '{"data": "03/01/2023", "valor": 3.0}]',
            encoding='utf-8',
        )

        monkeypatch.setattr('sgs.series.retrieve_time_series_data', lambda *_, **__: file_path)

        df = fetch_series(11, last=2)
        assert isinstance(df, pl.DataFrame)
        assert df.height == 2
        assert df['valor'].to_list() == [2.0, 3.0]

        json_data = fetch_series(11, last=2, output_format='json')
        assert len(json_data) == 2
        assert json_data[-1]['valor'] == 3.0

    def test_fetch_series_batch_no_scalar_download_calls(self, monkeypatch, tmp_path):
        """Verifies that batch fetching only calls retrieve_time_series_batch and NOT retrieve_time_series_data."""

        def side_effect(code, *_, **__):
            code_value = code.code if isinstance(code, SGSCode) else code
            file = tmp_path / f'{code_value}.json'
            file.write_text(f'[{{"data": "01/01/2023", "valor": {code_value}}}]', encoding='utf-8')
            return file

        batch_called = []
        data_called = []

        def mock_batch(codes, *_, **__):
            batch_called.append(codes)
            return {str(item.code if isinstance(item, SGSCode) else item): side_effect(item) for item in codes}

        def mock_data(code, *_, **__):
            data_called.append(code)
            return side_effect(code)

        monkeypatch.setattr('sgs.series.retrieve_time_series_batch', mock_batch)
        monkeypatch.setattr('sgs.series.retrieve_time_series_data', mock_data)

        fetch_series([11, 12, 432], as_multivariate=True)

        assert len(batch_called) == 1
        assert len(data_called) == 0
