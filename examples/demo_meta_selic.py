#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: demo_meta_selic.py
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
# pylint: disable=wrong-import-position

"""Demonstrates the basic functionality of pySGS-Bcb.

Scenario: Selic Target query returning DataFrame.
"""

import sys
from datetime import datetime, timedelta
from pathlib import Path

# Adiciona o diretório 'src' ao sys.path para permitir a importação do pacote 'sgs'
# caso ele não esteja instalado no ambiente.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / 'src'))

from sgs import fetch_series


def main():
    """Demonstrates the basic functionality of pySGS-Bcb.

    Query for series 432 - Interest rate - Selic Target defined by Copom,
    in DataFrame format.
    """

    print('--- Demonstração pySGS-Bcb: Meta Selic definida pelo Copom (Código 432) ---\n')
    print('--- Cenário 1: Meta Selic (DataFrame) ---\n')

    # Código 432: Meta Selic definida pelo Copom
    code = 432

    # Últimos 10 registros
    print('1. Buscando últimos 10 registros:')
    df_last = fetch_series(code, last=10, output_format='dataframe')
    print(df_last.sample(n=5))  # Mostra apenas 5 amostras para brevidade
    print('\n' + '-' * 50 + '\n')

    # Registros do último ano (Amostra)
    print('2. Buscando registros do último ano (Amostra):')
    start_date = (datetime.now() - timedelta(days=365)).strftime('%d/%m/%Y')
    df_year = fetch_series(code, start_date=start_date, output_format='dataframe')
    print(df_year.sample(n=5))  # Mostra apenas 5 amostras para brevidade


if __name__ == '__main__':
    main()
