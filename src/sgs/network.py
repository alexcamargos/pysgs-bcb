#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: network.py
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

"""Network interactions for pySGS-Bcb."""

import tempfile
from functools import lru_cache
from pathlib import Path
from typing import Dict, Optional, TypedDict, Union
from urllib.parse import urlencode

from grabharvester import DownloadManager, DownloadService, DownloadTask

from .models import SGSCode
from .utils import DEFAULT_LAST, DateInput, format_date_parameter


class SGSRequestData(TypedDict):
    """TypedDict for SGS API request data."""

    url: str
    payload: Dict[str, Union[str, int]]


def _get_payload_and_url(
    code: Union[int, str], start_date: Optional[DateInput], end_date: Optional[DateInput], last: int
) -> SGSRequestData:
    """Helper function to construct payload and URL for SGS API requests."""

    payload: Dict[str, Union[str, int]] = {'format': 'json'}

    if last == 0:
        url = f'https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados'
        if start_date:
            payload['dataInicial'] = format_date_parameter(start_date)
            payload['dataFinal'] = format_date_parameter(end_date if end_date else 'today')
    else:
        url = f'https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados/ultimos/{last}'

    return {'payload': payload, 'url': url}


@lru_cache(maxsize=1)
def get_download_service() -> DownloadService:
    """Get a singleton instance of DownloadService."""

    return DownloadService()


@lru_cache(maxsize=1)
def get_manager(max_threads: int = 3) -> DownloadManager:
    """Get a singleton instance of DownloadManager."""

    service = get_download_service()

    return DownloadManager(service, max_threads=max_threads)


def get_temp_file_path(code: str, prefix: str = 'sgs_') -> Path:
    """Generate a deterministic temporary file path based on the code."""

    return Path(tempfile.gettempdir()) / f'{prefix}{code}.json'


def retrieve_time_series_data(
    code: Union[int, str, SGSCode],
    start_date: Optional[DateInput] = None,
    end_date: Optional[DateInput] = None,
    last: int = DEFAULT_LAST,
) -> Path:
    """Retrieves time series data from the SGS API and returns the path to the downloaded file.

    Args:
        code (Union[int, str, SGSCode]): The SGS series code.
        start_date (Optional[DateInput]): The start date for the data retrieval.
        end_date (Optional[DateInput]): The end date for the data retrieval.
        last (int): Number of most recent data points to retrieve.
                    If greater than 0, dates are ignored and only the last 'n' points are fetched.
                    Default is 0.

    Returns:
        Path: The path to the downloaded file.
    """

    # If code is SGSCode object, extract .code attribute.
    code_val = code.code if isinstance(code, SGSCode) else code
    # Generate payload and URL for the request.
    payload_and_url = _get_payload_and_url(code_val, start_date, end_date, last)

    # Construct full URL with query parameters.
    payload = payload_and_url['payload']
    url = f'{payload_and_url["url"]}?{urlencode(payload)}' if payload else payload_and_url['url']

    # Prepare download task and manager.
    temp_path = get_temp_file_path(str(code_val))
    manager = get_manager(max_threads=3)

    # Create download task for the series data.
    task = DownloadTask(url=url, destination_path=temp_path)

    # Run the download task.
    results = manager.run([task])

    # Check for failures in the download results.
    if results.failures:
        failure = results.failures[0]
        raise RuntimeError(f'Failed to download series {code_val} from {failure.url}')

    return temp_path
