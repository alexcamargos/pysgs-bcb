#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: test_catalog.py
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

"""Unit tests for the sgs.catalog module."""

from sgs.catalog import SGS


def test_sgs_catalog_members():
    """Tests that key economic indicators exist in the SGS catalog."""

    assert SGS.DOLAR_VENDA == 1
    assert SGS.DOLAR_COMPRA == 10813
    assert SGS.EURO_VENDA == 21619
    assert SGS.EURO_COMPRA == 21620
    assert SGS.SELIC_DIARIA == 11
    assert SGS.CDI_DIARIA == 12
    assert SGS.SELIC_META == 432
    assert SGS.SELIC_ANUALIZADA_BASE_252 == 1178
    assert SGS.TR == 226
    assert SGS.TJLP == 256
    assert SGS.TLP == 27574
    assert SGS.IPCA_MENSAL == 433
    assert SGS.IPCA_12M == 13522
    assert SGS.IPCA_ACUMULADO_ANO == 4449
    assert SGS.IPCA_META == 13521
    assert SGS.INPC_MENSAL == 188
    assert SGS.IGPM_MENSAL == 189
    assert SGS.IGP_DI == 190
    assert SGS.IPC_FIPE == 74
    assert SGS.IBC_BR == 24363
    assert SGS.PIB_MENSAL == 4380
    assert SGS.PIB_ACUMULADO_12M == 4382
    assert SGS.TAXA_DESEMPREGO_PNADC == 24369


def test_sgs_catalog_is_int():
    """Tests that SGS enum members are ints and have string representations."""

    assert isinstance(SGS.SELIC_META.value, int)
    assert int(SGS.SELIC_META) == 432
    assert SGS.SELIC_META.name == 'SELIC_META'
