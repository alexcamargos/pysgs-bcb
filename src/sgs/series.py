#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: series.py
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

"""SGSCode class and factory function."""

from typing import Dict, Generator, List, Optional, Tuple, Union


# Type alias for accepted input formats for SGS codes.
SGSCodeInput = Union[int,
                     str,
                     'SGSCode',
                     Tuple[Union[int, str], Optional[str]],
                     Dict[Union[int, str], Optional[str]],
                     List['SGSCodeInput']]


class SGSCode:
    """SGSCode class.

    Attributes:
        code (str): The SGS code.
        name (Optional[str]): The name associated with the SGS code.

    Methods:
        __init__: GSCode constructor.
        __repr__: Returns the official string representation of the object.
        __str__:  Returns the user-friendly string representation of the object.
        code: Returns the SGS code.
        name: Returns the name associated with the SGS code.
    """

    def __init__(self, code: Union[int, str], name: Optional[str] = None) -> None:
        """
        SGSCode constructor.

        Arguments:
            code: The SGS code (str or int).
            name: The name associated with the SGS code (optional).
        """

        if not isinstance(code, (str, int)):
            raise TypeError(f'code must be of type str or int, not {type(code).__name__}')

        code_str = str(code).strip()
        if not code_str:
            raise ValueError('code cannot be empty or contain only whitespace')

        self._code = code_str
        self._name = name

    def __repr__(self) -> str:
        """Returns the official string representation of the object."""
        return f'SGSCode(code="{self.code}", name="{self.name}")'

    def __str__(self) -> str:
        """Returns the user-friendly string representation of the object."""
        return f'{self.code} - {self.name}' if self.name else self.code

    @property
    def code(self) -> str:
        """Returns the SGS code."""
        return self._code

    @property
    def name(self) -> Optional[str]:
        """Returns the name associated with the SGS code."""
        return self._name


def sgs_code_factory(data: SGSCodeInput) -> Generator[SGSCode, None, None]:
    """
    A factory generator that processes various input formats and yields SGSCode instances.

    Arguments:
        data: The input data, which can be a single code (int, str),
              an SGSCode instance, a tuple (code, name), a list of inputs,
              or a dictionary {code: name}.

    Returns:
        A generator that yields SGSCode instances.

    Raises:
        TypeError: If the input data type is not supported.
    """

    if isinstance(data, (int, str)):
        yield SGSCode(code=data)
    elif isinstance(data, SGSCode):
        yield data
    elif isinstance(data, tuple):
        yield SGSCode(code=data[0], name=data[1])
    elif isinstance(data, dict):
        for key, value in data.items():
            yield SGSCode(code=key, name=value)
    elif isinstance(data, list):
        for item in data:
            yield from sgs_code_factory(item)
    else:
        raise TypeError(
            f'Unsupported type for SGSCode factory: {type(data).__name__}')
