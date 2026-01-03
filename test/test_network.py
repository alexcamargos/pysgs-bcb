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

"""Unit tests for the sgs.network module."""

import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest
from grabharvester import DownloadManager, DownloadService

from sgs.models import SGSCode
from sgs.network import (
    _get_payload_and_url,
    get_download_service,
    get_manager,
    get_temp_file_path,
    retrieve_time_series_data,
)


class TestNetwork:
    """Tests for the sgs.network module."""

    @pytest.fixture
    def test_data(self):
        """Fixture providing common test data."""

        return {'code': 42, 'start_date': '01/01/2025', 'end_date': '31/12/2025', 'last': 10}

    def test_get_payload_and_url_default(self, test_data):
        """Tests URL and payload generation for default query (by period)."""

        # Override last to 0 to test date-based query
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

        # When 'last' > 0, dates are ignored and the URL changes
        result = _get_payload_and_url(test_data['code'], None, None, last)

        expected_url = f'https://api.bcb.gov.br/dados/serie/bcdata.sgs.{test_data["code"]}/dados/ultimos/{last}'

        assert result['url'] == expected_url
        assert result['payload'] == {'format': 'json'}

    def test_get_payload_and_url_missing_end_date(self, test_data):
        """Tests that end_date defaults to 'today' if start_date is provided but end_date is not."""

        # Mock format_date_parameter to avoid date dependency and verify logic
        with patch('sgs.network.format_date_parameter') as mock_format:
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


class TestNetworkUtils:
    """Tests for utility functions in sgs.network."""

    def test_get_temp_file_path(self):
        """Tests if the temporary file path is generated correctly."""

        path = get_temp_file_path('123')

        assert isinstance(path, Path)
        assert path.name == 'sgs_123.json'
        assert path.parent == Path(tempfile.gettempdir())

    def test_get_temp_file_path_custom_prefix(self):
        """Tests custom prefix (although the function uses default, it is good to ensure flexibility)."""

        path = get_temp_file_path('123', prefix='test_')

        assert isinstance(path, Path)
        assert path.name == 'test_123.json'

    @patch('sgs.network.tempfile.gettempdir')
    def test_get_temp_file_path_uses_system_temp_dir(self, mock_gettempdir):
        """Tests if the path is constructed using the system's temp directory."""

        # Use a platform-independent path representation for the mock.
        mock_temp_dir = str(Path('tmp', 'mock'))
        mock_gettempdir.return_value = mock_temp_dir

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
    def mock_get_manager(self):
        """Fixture to mock get_manager with default success configuration."""

        with patch('sgs.network.get_manager') as mock:
            mock_manager = mock.return_value
            mock_results = mock_manager.run.return_value
            mock_results.failures = []

            yield mock

    def test_retrieve_success(self, mock_get_manager):
        """Tests successful retrieval of data."""

        code = 123
        expected_path = get_temp_file_path(str(code))
        result_path = retrieve_time_series_data(code)

        assert result_path == expected_path
        mock_get_manager.return_value.run.assert_called_once()

    def test_retrieve_failure(self, mock_get_manager):
        """Tests behavior when download fails."""

        # Access the mock setup by the fixture to inject failure.
        mock_results = mock_get_manager.return_value.run.return_value

        # Simulate failure in downloads.
        failure_mock = type('Failure', (), {'url': 'http://test.com'})()
        mock_results.failures = [failure_mock]

        with pytest.raises(RuntimeError, match='Failed to download series'):
            retrieve_time_series_data(123)

    def test_retrieve_with_sgscode_object(self, mock_get_manager):
        """Tests retrieval using an SGSCode object."""

        sgs_code = SGSCode(code=456, name='Test')
        expected_path = get_temp_file_path('456')
        result_path = retrieve_time_series_data(sgs_code)

        assert result_path == expected_path
        mock_get_manager.return_value.run.assert_called_once()

    @patch('sgs.network._get_payload_and_url')
    def test_retrieve_passes_parameters_correctly(self, mock_get_payload, mock_get_manager):
        """Tests if parameters are correctly passed to helper functions."""

        # Mock the helper to return a specific URL, ensuring we can verify it later.
        mock_get_payload.return_value = {'url': 'http://mock-url', 'payload': {}}

        code = '123'  # Test with string input
        start_date = '01/01/2023'
        end_date = '31/01/2023'
        last = 5

        retrieve_time_series_data(code, start_date, end_date, last)

        # Verify arguments passed to _get_payload_and_url.
        mock_get_payload.assert_called_once_with(code, start_date, end_date, last)

        # Verify get_manager called with correct max_threads configuration.
        mock_get_manager.assert_called_with(max_threads=3)

        # Verify task created with correct URL (integration check).
        task_arguments, _ = mock_get_manager.return_value.run.call_args
        tasks = task_arguments[0]

        assert len(tasks) == 1
        assert tasks[0].url == 'http://mock-url'
        assert tasks[0].destination_path == get_temp_file_path(code)
