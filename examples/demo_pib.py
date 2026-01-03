#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: demo_pib.py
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

Scenario: GDP query returning JSON.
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

    Query for series 4382 - GDP accumulated over the last 12 months - Current values (R$ million),
    in JSON format.
    """

    print(
        '--- Demonstração pySGS-Bcb: PIB acumulado dos últimos 12 meses - Valores'
        ' correntes (R$ milhões) (Código 4382) ---\n'
    )
    print('--- Cenário 2: PIB Acumulado (JSON) ---\n')

    # Código 4382 - PIB acumulado dos últimos 12 meses - Valores correntes (R$ milhões)
    code = 4382

    # 1. Últimos 10 registros
    print('1. Buscando últimos 10 registros (JSON):')
    json_last = fetch_series(code, last=10, output_format='json')
    for entry in json_last[:5]:  # Mostra apenas 5 amostras para brevidade
        print(entry)
    print('\n' + '-' * 50 + '\n')

    # 2. Registros do último ano
    print('2. Buscando registros do último ano (Amostra JSON):')
    start_date = (datetime.now() - timedelta(days=365)).strftime('%d/%m/%Y')
    json_year = fetch_series(code, start_date=start_date, output_format='json')
    for entry in json_year[:5]:  # Mostra apenas 5 amostras para brevidade
        print(entry)


if __name__ == '__main__':
    main()
