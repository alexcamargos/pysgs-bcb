#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: demo_global.py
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

Scenario: Selic Target query in different formats: DataFrame, JSON, and CSV.
"""

import sys
from pathlib import Path

# Adiciona o diretório 'src' ao sys.path para permitir a importação do pacote 'sgs'
# caso ele não esteja instalado no ambiente.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / 'src'))

from sgs import fetch_series


def main():
    """Demonstrates the basic functionality of pySGS-Bcb.

    Query for series 432 - Interest rate - Selic Target defined by Copom,
    in the three supported formats: DataFrame, JSON, and CSV.
    """

    print('--- Demonstração pySGS-Bcb: Meta Selic definida pelo Copom (Código 432) ---\n')
    print('Observação: Mostra apenas 5 amostras de cada formato para brevidade.\n')

    # Código 432 - Taxa de juros - Meta Selic definida pelo Copom.
    code = 432
    # Limitamos a 20 registros para visualização.
    last_n = 20

    # Formato DataFrame (Padrão)
    print(f'1. Buscando últimos {last_n} registros como DataFrame (Padrão):')

    df_output = fetch_series(code, last=last_n, output_format='dataframe')
    print(df_output.sample(n=5))  # Mostra apenas 5 amostras para brevidade
    print('\n' + '-' * 50 + '\n')

    # Formato JSON
    print(f'2. Buscando últimos {last_n} registros como JSON:')
    json_output = fetch_series(code, last=last_n, output_format='json')
    for entry in json_output[:5]:  # Mostra apenas 5 amostras para brevidade
        print(entry)
    print('\n' + '-' * 50 + '\n')

    # Formato CSV
    print(f'3. Buscando últimos {last_n} registros como CSV:')
    csv_output = fetch_series(code, last=last_n, output_format='csv')
    print('\n'.join(csv_output.split('\n')[:5]))  # Mostra apenas 5 linhas do CSV para brevidade


if __name__ == '__main__':
    main()
