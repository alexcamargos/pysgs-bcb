#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: test_network.py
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

"""Unit tests for the sgs.network module."""

import tempfile
from enum import IntEnum
from pathlib import Path

import pytest
from grabharvester import DownloadManager, DownloadService

from sgs.exceptions import SGSConnectionError
from sgs.models import SGSCode
from sgs.network import (
    _get_payload_and_url,
    get_download_service,
    get_manager,
    get_temp_file_path,
    retrieve_time_series_batch,
    retrieve_time_series_data,
)


class DummySeriesEnum(IntEnum):
    """Dummy enum for network tests."""

    TEST_SERIES = 999


class TestNetwork:
    """Tests for the sgs.network module."""

    @pytest.fixture
    def test_data(self):
        """Fixture providing common test data."""

        return {'code': 42, 'start_date': '01/01/2025', 'end_date': '31/12/2025', 'last': 10}

    def test_get_payload_and_url_default(self, test_data):
        """Tests URL and payload generation for default query (by period)."""

        test_data['last'] = 0

        result = _get_payload_and_url(**test_data)
        payload = result['payload']

        assert isinstance(payload, dict)
        assert result['url'] == 'https://api.bcb.gov.br/dados/serie/bcdata.sgs.42/dados'
        assert payload['format'] == 'json'
        assert payload['dataInicial'] == '01/01/2025'
        assert payload['dataFinal'] == '31/12/2025'

    def test_get_payload_and_url_last_n_items(self, test_data):
        """Tests URL generation when the 'last' parameter is used."""

        last = test_data['last']

        result = _get_payload_and_url(test_data['code'], None, None, last)

        expected_url = f'https://api.bcb.gov.br/dados/serie/bcdata.sgs.{test_data["code"]}/dados/ultimos/{last}'

        assert result['url'] == expected_url
        assert result['payload'] == {'format': 'json'}

    def test_get_payload_and_url_missing_end_date(self, test_data, mocker):
        """Tests that end_date defaults to 'today' if start_date is provided but end_date is not."""

        mock_format = mocker.patch('sgs.network.format_date_parameter')
        mock_format.side_effect = lambda x: 'TODAY' if x == 'today' else '01/01/2023'

        result = _get_payload_and_url(test_data['code'], test_data['start_date'], None, 0)
        payload = result['payload']

        assert isinstance(payload, dict)
        assert payload['dataFinal'] == 'TODAY'

    def test_get_payload_and_url_no_dates(self, test_data):
        """Tests payload when no dates are provided (should return all data)."""

        result = _get_payload_and_url(test_data['code'], None, None, 0)
        payload = result['payload']

        assert isinstance(payload, dict)
        assert 'dataInicial' not in payload
        assert 'dataFinal' not in payload

    def test_get_payload_and_url_last_overrides_dates(self, test_data):
        """Tests that 'last' parameter takes precedence over start/end dates."""

        result = _get_payload_and_url(
            test_data['code'], test_data['start_date'], test_data['end_date'], test_data['last']
        )
        payload = result['payload']

        assert isinstance(payload, dict)
        assert 'ultimos/10' in result['url']
        assert 'dataInicial' not in payload

    def test_get_payload_and_url_last_greater_than_20(self):
        """Tests URL generation when 'last' parameter is greater than 20 without dates."""

        result = _get_payload_and_url(42, None, None, 50)
        payload = result['payload']

        assert result['url'] == 'https://api.bcb.gov.br/dados/serie/bcdata.sgs.42/dados'
        assert payload['format'] == 'json'
        assert 'dataInicial' in payload
        assert 'dataFinal' in payload

    def test_get_payload_and_url_with_enum(self):
        """Tests payload and URL generation when code is an Enum."""

        result = _get_payload_and_url(DummySeriesEnum.TEST_SERIES, None, None, 0)

        assert 'bcdata.sgs.999' in result['url']


class TestNetworkUtils:
    """Tests for utility functions in sgs.network."""

    def test_get_temp_file_path(self):
        """Tests if the temporary file path is generated correctly."""

        path = get_temp_file_path('123')

        assert isinstance(path, Path)
        assert path.name == 'sgs_123.json'
        assert path.parent == Path(tempfile.gettempdir())

    def test_get_temp_file_path_custom_prefix(self):
        """Tests custom prefix for temp file path."""

        path = get_temp_file_path('123', prefix='test_')

        assert isinstance(path, Path)
        assert path.name == 'test_123.json'

    def test_get_temp_file_path_uses_system_temp_dir(self, mocker):
        """Tests if the path is constructed using the system's temp directory."""

        mock_temp_dir = str(Path('tmp', 'mock'))
        mocker.patch('sgs.network.tempfile.gettempdir', return_value=mock_temp_dir)

        path = get_temp_file_path('123')

        assert path == Path(mock_temp_dir) / 'sgs_123.json'

    def test_get_temp_file_path_empty_code(self):
        """Tests behavior with empty code string."""

        path = get_temp_file_path('')

        assert path.name == 'sgs_.json'


class TestDownloadInfrastructure:
    """Tests for the download infrastructure (Service and Manager) functions."""

    def test_get_download_service(self):
        """Tests if the download service is a singleton and correct instance."""

        service1 = get_download_service()
        service2 = get_download_service()

        assert isinstance(service1, DownloadService)
        assert service1 is service2

    def test_get_manager(self):
        """Tests if the download manager is a singleton and correct instance."""

        manager1 = get_manager()
        manager2 = get_manager()

        assert isinstance(manager1, DownloadManager)
        assert manager1 is manager2


class TestRetrieveTimeSeriesData:
    """Tests for the retrieve_time_series_data function."""

    @pytest.fixture
    def mock_get_manager(self, mocker):
        """Fixture to mock get_manager with default success configuration."""

        mock = mocker.patch('sgs.network.get_manager')
        mock_manager = mock.return_value
        mock_results = mock_manager.run.return_value
        mock_results.failures = []

        return mock

    def test_retrieve_success(self, mock_get_manager):
        """Tests successful retrieval of data."""

        code = 123
        expected_path = get_temp_file_path(str(code))
        result_path = retrieve_time_series_data(code)

        assert result_path == expected_path
        mock_get_manager.return_value.run.assert_called_once()

    def test_retrieve_failure(self, mock_get_manager):
        """Tests behavior when download fails."""

        mock_results = mock_get_manager.return_value.run.return_value
        failure_mock = type('Failure', (), {'url': 'http://test.com'})()
        mock_results.failures = [failure_mock]

        with pytest.raises(SGSConnectionError, match='Failed to download series'):
            retrieve_time_series_data(123)

    def test_retrieve_exception(self, mock_get_manager):
        """Tests behavior when manager.run raises an unexpected exception."""

        mock_get_manager.return_value.run.side_effect = RuntimeError('Connection failed')

        with pytest.raises(SGSConnectionError, match='Failed to download series'):
            retrieve_time_series_data(123)

    def test_retrieve_with_sgscode_object(self, mock_get_manager):
        """Tests retrieval using an SGSCode object."""

        sgs_code = SGSCode(code=456, name='Test')
        expected_path = get_temp_file_path('456')
        result_path = retrieve_time_series_data(sgs_code)

        assert result_path == expected_path
        mock_get_manager.return_value.run.assert_called_once()

    def test_retrieve_with_enum(self, mock_get_manager):
        """Tests retrieval using an Enum object."""

        expected_path = get_temp_file_path('999')
        result_path = retrieve_time_series_data(DummySeriesEnum.TEST_SERIES)

        assert result_path == expected_path
        mock_get_manager.return_value.run.assert_called_once()

    def test_retrieve_passes_parameters_correctly(self, mock_get_manager, mocker):
        """Tests if parameters are correctly passed to helper functions."""

        mock_get_payload = mocker.patch(
            'sgs.network._get_payload_and_url',
            return_value={'url': 'http://mock-url', 'payload': {}},
        )

        code = '123'
        start_date = '01/01/2023'
        end_date = '31/01/2023'
        last = 5

        retrieve_time_series_data(code, start_date, end_date, last)

        mock_get_payload.assert_called_once_with(code, start_date, end_date, last)
        mock_get_manager.assert_called_with(max_threads=3)

        task_arguments, _ = mock_get_manager.return_value.run.call_args
        tasks = task_arguments[0]

        assert len(tasks) == 1
        assert tasks[0].url == 'http://mock-url'
        assert tasks[0].destination_path == get_temp_file_path(code)


class TestRetrieveTimeSeriesBatch:
    """Tests for retrieve_time_series_batch function."""

    def test_retrieve_batch_empty(self):
        """Tests retrieve_time_series_batch with empty list."""

        assert not retrieve_time_series_batch([])

    def test_retrieve_batch_success(self, mocker):
        """Tests retrieve_time_series_batch concurrent execution."""

        mock = mocker.patch('sgs.network.get_manager')
        mock_manager = mock.return_value
        mock_results = mock_manager.run.return_value
        mock_results.failures = []

        result = retrieve_time_series_batch([11, '12', SGSCode(432, 'Selic Meta'), DummySeriesEnum.TEST_SERIES])

        assert len(result) == 4
        assert '11' in result
        assert '12' in result
        assert '432' in result
        assert '999' in result
        assert mock_manager.run.call_count == 1

        tasks = mock_manager.run.call_args[0][0]
        assert len(tasks) == 4

    def test_retrieve_batch_failure(self, mocker):
        """Tests retrieve_time_series_batch with failure."""

        mock = mocker.patch('sgs.network.get_manager')
        mock_manager = mock.return_value
        mock_results = mock_manager.run.return_value
        failure_mock = type('Failure', (), {'url': 'http://test.com/fail'})()
        mock_results.failures = [failure_mock]

        with pytest.raises(SGSConnectionError, match='Failed to download series'):
            retrieve_time_series_batch([11, 12])

    def test_retrieve_batch_exception(self, mocker):
        """Tests retrieve_time_series_batch when manager.run raises an unexpected exception."""

        mock = mocker.patch('sgs.network.get_manager')
        mock_manager = mock.return_value
        mock_manager.run.side_effect = RuntimeError('Batch download failed')

        with pytest.raises(SGSConnectionError, match='Failed to download batch series'):
            retrieve_time_series_batch([11, 12])
