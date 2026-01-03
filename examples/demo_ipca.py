#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: demo_ipca.py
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

Scenario: Query for the Extended National Consumer Price Index (IPCA) in CSV format.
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

    Query for series 13522 - Extended National Consumer Price Index (IPCA),
    in CSV format.
    """

    print('--- Demonstração pySGS-Bcb: Índice Nacional de Preços ao Consumidor - Amplo (IPCA) (Código 13522) ---\n')
    print('--- Cenário 3: IPCA 12 Meses (CSV) ---\n')

    # Código 13522 - Índice nacional de preços ao consumidor - amplo (IPCA)
    code = 13522

    # Últimos 10 registros
    print('1. Buscando últimos 10 registros (CSV):')
    csv_last = fetch_series(code, last=10, output_format='csv')
    print(csv_last)
    print('\n' + '-' * 50 + '\n')

    # Registros do último ano
    print('2. Buscando registros do último ano (Amostra CSV):')
    start_date = (datetime.now() - timedelta(days=365)).strftime('%d/%m/%Y')
    csv_year = fetch_series(code, start_date=start_date, output_format='csv')
    # Mostra apenas as primeiras 5 linhas como sample.
    print('\n'.join(csv_year.strip().split('\n')[:5]))


if __name__ == '__main__':
    main()
