#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: demo_advanced.py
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

"""Demonstrates advanced features of pySGS-Bcb.

Scenarios:
- Using the predefined SGS catalog of economic indicators.
- Multivariate concurrent batch download.
- Temporal frequency resampling (Polars).
- Robust exception handling.
"""

import sys
from pathlib import Path

# Adds 'src' to sys.path if running standalone.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / 'src'))

from sgs import SGS, SGSError, fetch_series


def main():
    """Demonstrates advanced pySGS-Bcb capabilities."""

    print('=== pySGS-Bcb: Demonstração de Recursos Avançados ===\n')

    # 1. Consulta com Enum do Catálogo de Indicadores
    print('1. Consultando Meta Selic e IPCA usando o catálogo SGS:')
    df_selic = fetch_series(SGS.SELIC_META, last=5)
    print(df_selic)
    print('\n' + '-' * 60 + '\n')

    # 2. Download em Lote Concorrente e DataFrame Multivariado
    print('2. Download em Lote (Multivariado Concorrente):')
    series_batch = {
        SGS.SELIC_META: 'Meta_Selic',
        SGS.IPCA_12M: 'IPCA_12M',
        SGS.DOLAR_VENDA: 'USD_BRL',
    }
    df_multi = fetch_series(series_batch, last=10, as_multivariate=True)
    print(df_multi)
    print('\n' + '-' * 60 + '\n')

    # 3. Reamostragem de Frequência Temporal (Ex: Mensal)
    print('3. Reamostragem de Frequência Mensal (frequency="M"):')
    df_monthly = fetch_series(SGS.DOLAR_VENDA, last=60, frequency='M')
    print(df_monthly.tail(5))
    print('\n' + '-' * 60 + '\n')

    # 4. Tratamento de Exceções Customizadas
    print('4. Tratamento de Erros Robusto (SGSError):')
    try:
        # Consulta de série inválida/inexistente
        fetch_series(99999999, last=5)
    except SGSError as exc:
        print(f'Exceção capturada com sucesso: {type(exc).__name__} -> {exc}')


if __name__ == '__main__':
    main()
