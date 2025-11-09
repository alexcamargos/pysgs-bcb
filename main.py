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

import pytest


def main():
    """Executa a suíte de testes do projeto usando pytest."""

    print("Executando a suíte de testes com pytest...")

    # Executa o pytest e sai com o código de status retornado por ele.
    sys.exit(pytest.main())


if __name__ == "__main__":
    main()
