#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: models.py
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

from dataclasses import dataclass
from enum import Enum, IntEnum
from functools import singledispatch
from typing import Dict, Generator, List, Optional, Tuple, TypeAlias, Union


@dataclass(frozen=True, slots=True)
class SGSCode:
    """SGSCode class.

    Attributes:
        code (str): The SGS code.
        name (Optional[str]): The name associated with the SGS code.
    """

    code: Union[int, str]
    name: Optional[str] = None

    def __post_init__(self):
        """Validate and normalize the SGSCode attributes."""

        object.__setattr__(self, 'code', str(self.code).strip())
        if not self.code:
            raise ValueError('code cannot be empty or contain only whitespace')

    def __str__(self) -> str:
        """Returns the user-friendly string representation of the object."""

        return f'{self.code} - {self.name}' if self.name else str(self.code)


# Type alias for accepted input formats for SGS codes.
SGSCodeInput: TypeAlias = Union[
    int,
    str,
    Enum,
    SGSCode,
    Tuple[Union[int, str], Optional[str]],
    Dict[Union[int, str, Enum], Optional[str]],
    List['SGSCodeInput'],
]


@singledispatch
def sgs_code_factory(data: SGSCodeInput) -> Generator[SGSCode, None, None]:
    """A factory generator that processes various input formats and yields SGSCode instances.

    Transforms different input types into SGSCode instances using singledispatch.

    Args:
        data (SGSCodeInput): The input data which can be of various types.

    Yields:
        SGSCode: An instance of SGSCode for each processed input.

    Raises:
        TypeError: If the input type is unsupported.
    """

    raise TypeError(f'Unsupported type for SGSCode factory: {type(data).__name__}')


@sgs_code_factory.register(int)
@sgs_code_factory.register(str)
def _(data: Union[int, str]) -> Generator[SGSCode, None, None]:
    yield SGSCode(code=data)


@sgs_code_factory.register(IntEnum)
@sgs_code_factory.register(Enum)
def _(data: Enum) -> Generator[SGSCode, None, None]:
    yield SGSCode(code=data.value, name=data.name)


@sgs_code_factory.register(SGSCode)
def _(data: SGSCode) -> Generator[SGSCode, None, None]:
    yield data


@sgs_code_factory.register(tuple)
def _(data: Tuple[Union[int, str], Optional[str]]) -> Generator[SGSCode, None, None]:
    yield SGSCode(code=data[0], name=data[1])


@sgs_code_factory.register(dict)
def _(data: Dict[Union[int, str, Enum], Optional[str]]) -> Generator[SGSCode, None, None]:
    for key, value in data.items():
        if isinstance(key, Enum):
            yield SGSCode(code=key.value, name=value or key.name)
        else:
            yield SGSCode(code=key, name=value)


@sgs_code_factory.register(list)
def _(data: List[SGSCodeInput]) -> Generator[SGSCode, None, None]:
    for item in data:
        yield from sgs_code_factory(item)
