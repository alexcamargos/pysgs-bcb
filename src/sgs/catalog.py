#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: catalog.py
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

"""Predefined catalog of popular Central Bank of Brazil (BCB) SGS series."""

from enum import IntEnum


class SGS(IntEnum):
    """Catalog of common SGS series codes from the Central Bank of Brazil.

    Attributes:
        DOLAR_VENDA: US Dollar exchange rate (selling) - Daily (1).
        DOLAR_COMPRA: US Dollar exchange rate (buying) - Daily (10813).
        EURO_VENDA: Euro exchange rate (selling) - Daily (21619).
        EURO_COMPRA: Euro exchange rate (buying) - Daily (21620).
        SELIC_DIARIA: Daily Selic interest rate (11).
        CDI_DIARIA: Daily CDI interest rate (12).
        SELIC_META: Selic target interest rate defined by COPOM (432).
        SELIC_ANUALIZADA_BASE_252: Annualized Selic rate base 252 (1178).
        TR: Referential Rate (TR) (226).
        TJLP: Long Term Interest Rate (TJLP) (256).
        TLP: Long Term Rate (TLP) (27574).
        IPCA_MENSAL: Broad National Consumer Price Index (IPCA) monthly (433).
        IPCA_12M: IPCA accumulated over the last 12 months (13522).
        IPCA_ACUMULADO_ANO: IPCA accumulated in the current year (4449).
        IPCA_META: IPCA annual target defined by CMN (13521).
        INPC_MENSAL: National Consumer Price Index (INPC) monthly (188).
        IGPM_MENSAL: General Market Price Index (IGP-M) monthly (189).
        IGP_DI: General Price Index - Internal Availability (IGP-DI) (190).
        IPC_FIPE: Consumer Price Index (IPC-Fipe) monthly (74).
        IBC_BR: Central Bank Economic Activity Index (IBC-Br) (24363).
        PIB_MENSAL: Monthly GDP estimate in current values (4380).
        PIB_ACUMULADO_12M: GDP accumulated in the last 12 months in R$ million (4382).
        TAXA_DESEMPREGO_PNADC: Unemployment rate from PNAD Contínua (24369).
    """

    # Exchange Rates
    DOLAR_VENDA = 1
    DOLAR_COMPRA = 10813
    EURO_VENDA = 21619
    EURO_COMPRA = 21620

    # Interest Rates
    SELIC_DIARIA = 11
    CDI_DIARIA = 12
    SELIC_META = 432
    SELIC_ANUALIZADA_BASE_252 = 1178
    TR = 226
    TJLP = 256
    TLP = 27574

    # Inflation & Price Indices
    IPCA_MENSAL = 433
    IPCA_12M = 13522
    IPCA_ACUMULADO_ANO = 4449
    IPCA_META = 13521
    INPC_MENSAL = 188
    IGPM_MENSAL = 189
    IGP_DI = 190
    IPC_FIPE = 74

    # Economic Activity & Employment
    IBC_BR = 24363
    PIB_MENSAL = 4380
    PIB_ACUMULADO_12M = 4382
    TAXA_DESEMPREGO_PNADC = 24369
