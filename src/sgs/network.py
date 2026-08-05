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
from datetime import datetime, timedelta
from enum import Enum
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple, TypedDict, Union
from urllib.parse import urlencode

from grabharvester import DownloadManager, DownloadService, DownloadTask

from .exceptions import SGSConnectionError
from .models import SGSCode
from .utils import DEFAULT_DATE_FORMAT, DEFAULT_LAST, DateInput, format_date_parameter


class SGSRequestData(TypedDict):
    """TypedDict for SGS API request data."""

    url: str
    payload: Dict[str, Union[str, int]]


def _get_payload_and_url(
    code: Union[int, str, Enum],
    start_date: Optional[DateInput],
    end_date: Optional[DateInput],
    last: int,
) -> SGSRequestData:
    """Helper function to construct payload and URL for SGS API requests.

    Args:
        code (Union[int, str, Enum]): The SGS series code.
        start_date (Optional[DateInput]): The start date for the query.
        end_date (Optional[DateInput]): The end date for the query.
        last (int): Number of most recent data points to fetch.

    Returns:
        SGSRequestData: A dictionary containing the target URL and query payload.
    """

    code_str = str(code.value if isinstance(code, Enum) else code).strip()
    payload: Dict[str, Union[str, int]] = {'format': 'json'}

    if 0 < last <= 20:
        url = f'https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code_str}/dados/ultimos/{last}'
    else:
        url = f'https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code_str}/dados'
        if start_date:
            payload['dataInicial'] = format_date_parameter(start_date)
            payload['dataFinal'] = format_date_parameter(end_date if end_date else 'today')
        elif last > 20:
            ten_years_ago = (datetime.today() - timedelta(days=3650)).strftime(DEFAULT_DATE_FORMAT)
            payload['dataInicial'] = ten_years_ago
            payload['dataFinal'] = format_date_parameter('today')

    return {'payload': payload, 'url': url}


@lru_cache(maxsize=1)
def get_download_service() -> DownloadService:
    """Get a singleton instance of DownloadService.

    Returns:
        DownloadService: The singleton download service.
    """

    return DownloadService()


@lru_cache(maxsize=1)
def get_manager(max_threads: int = 3) -> DownloadManager:
    """Get a singleton instance of DownloadManager.

    Args:
        max_threads (int): Maximum concurrent worker threads.

    Returns:
        DownloadManager: The singleton download manager.
    """

    service = get_download_service()

    return DownloadManager(service, max_threads=max_threads)


def get_temp_file_path(code: str, prefix: str = 'sgs_') -> Path:
    """Generate a deterministic temporary file path based on the code.

    Args:
        code (str): The series code identifier.
        prefix (str): Prefix for the temporary file name.

    Returns:
        Path: Path object for the temporary file.
    """

    return Path(tempfile.gettempdir()) / f'{prefix}{code}.json'


def retrieve_time_series_data(
    code: Union[int, str, Enum, SGSCode],
    start_date: Optional[DateInput] = None,
    end_date: Optional[DateInput] = None,
    last: int = DEFAULT_LAST,
) -> Path:
    """Retrieves time series data from the SGS API and returns the path to the downloaded file.

    Args:
        code (Union[int, str, Enum, SGSCode]): The SGS series code.
        start_date (Optional[DateInput]): The start date for the data retrieval.
        end_date (Optional[DateInput]): The end date for the data retrieval.
        last (int): Number of most recent data points to retrieve.
                    If greater than 0, dates are ignored and only the last 'n' points are fetched.
                    Default is 0.

    Returns:
        Path: The path to the downloaded file.

    Raises:
        SGSConnectionError: If downloading the time series data fails.
    """

    code_val = code.code if isinstance(code, SGSCode) else code
    if isinstance(code_val, Enum):
        code_val = code_val.value

    payload_and_url = _get_payload_and_url(code_val, start_date, end_date, last)
    payload = payload_and_url['payload']
    url = f'{payload_and_url["url"]}?{urlencode(payload)}' if payload else payload_and_url['url']

    temp_path = get_temp_file_path(str(code_val))
    manager = get_manager(max_threads=3)

    task = DownloadTask(url=url, destination_path=temp_path)
    try:
        results = manager.run([task])
    except Exception as error:
        raise SGSConnectionError(f'Failed to download series {code_val} from {url}: {error}', url=url) from error

    if results.failures:
        failure = results.failures[0]
        raise SGSConnectionError(f'Failed to download series {code_val} from {failure.url}', url=str(failure.url))

    return temp_path


def _build_task_for_code(
    item: Union[int, str, Enum, SGSCode],
    start_date: Optional[DateInput],
    end_date: Optional[DateInput],
    last: int,
) -> Tuple[str, Path, DownloadTask]:
    """Builds a download task and destination path for a given code.

    Args:
        item (Union[int, str, Enum, SGSCode]): Code or SGSCode instance.
        start_date (Optional[DateInput]): Start date.
        end_date (Optional[DateInput]): End date.
        last (int): Number of points.

    Returns:
        Tuple[str, Path, DownloadTask]: Code string, file path, and download task.
    """

    code_val = item.code if isinstance(item, SGSCode) else item
    if isinstance(code_val, Enum):
        code_val = code_val.value
    code_str = str(code_val).strip()

    data = _get_payload_and_url(code_val, start_date, end_date, last)
    payload = data['payload']
    url = f'{data["url"]}?{urlencode(payload)}' if payload else data['url']
    temp_path = get_temp_file_path(code_str)

    return code_str, temp_path, DownloadTask(url=url, destination_path=temp_path)


def retrieve_time_series_batch(
    codes: Sequence[Union[int, str, Enum, SGSCode]],
    start_date: Optional[DateInput] = None,
    end_date: Optional[DateInput] = None,
    last: int = DEFAULT_LAST,
) -> Dict[str, Path]:
    """Retrieves multiple time series from the SGS API concurrently.

    Args:
        codes (Sequence[Union[int, str, Enum, SGSCode]]): Sequence of SGS series codes.
        start_date (Optional[DateInput]): The start date for the data retrieval.
        end_date (Optional[DateInput]): The end date for the data retrieval.
        last (int): Number of most recent data points to retrieve.

    Returns:
        Dict[str, Path]: Mapping of series code string to the downloaded file Path.

    Raises:
        SGSConnectionError: If any series download fails.
    """

    if not codes:
        return {}

    tasks: List[DownloadTask] = []
    code_path_map: Dict[str, Path] = {}

    for item in codes:
        code_str, temp_path, task = _build_task_for_code(item, start_date, end_date, last)
        code_path_map[code_str] = temp_path
        tasks.append(task)

    manager = get_manager(max_threads=min(len(tasks), 10))
    try:
        results = manager.run(tasks)
    except Exception as error:
        raise SGSConnectionError(f'Failed to download batch series: {error}') from error

    if results.failures:
        failure = results.failures[0]
        raise SGSConnectionError(f'Failed to download series from {failure.url}', url=str(failure.url))

    return code_path_map
