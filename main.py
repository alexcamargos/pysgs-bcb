#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: main.py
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

"""Run the test suite using pytest."""

import sys
from pathlib import Path

import pytest


def main():
    """Executa a suíte de testes do projeto usando pytest."""

    # Adiciona o diretório 'src' ao sys.path para que os testes encontrem o pacote 'sgs'.
    sys.path.insert(0, str(Path(__file__).parent / 'src'))

    print('Executando a suíte de testes com pytest...')

    # Argumentos para uma execução robusta dos testes.
    args = ['-vv', '--cov=sgs', '--cov-report=term-missing', '--cov-report=html']

    # Executa o pytest e sai com o código de status retornado por ele.
    sys.exit(pytest.main(args))


if __name__ == '__main__':
    main()
