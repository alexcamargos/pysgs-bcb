# pySGS-Bcb

[![Python](https://img.shields.io/badge/Python-3.11%2B-blue?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](LICENSE)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json&style=for-the-badge)](https://github.com/astral-sh/ruff)
[![Coverage: 100%](https://img.shields.io/badge/Coverage-100%25-brightgreen.svg?style=for-the-badge)](https://github.com/alexcamargos/pysgs-bcb)

**pySGS-Bcb** é uma biblioteca Python moderna, assíncrona e de alto desempenho projetada para simplificar o acesso aos dados de séries temporais do **Banco Central do Brasil (BCB)** via **API do SGS (Sistema Gerenciador de Séries Temporais)**.

Construída sobre o **Polars** e **grab-harvester**, a biblioteca oferece download em lote concorrente, tipagem estrita de datas e valores numéricos, reamostragem de periodicidade temporal e um catálogo integrado dos principais indicadores macroeconômicos brasileiros.

---

## 🚀 Principais Funcionalidades

*   **API Fluida e Despacho Dinâmico**: Recupere dados com chamadas intuitivas via `functools.singledispatch` para escalares, listas, tuplas, dicionários ou enums.
*   **Catálogo Integrado de Indicadores (`SGS`)**: Acesso facilitado com autocomplete às séries mais comuns (ex: `SGS.SELIC_META`, `SGS.IPCA_12M`, `SGS.DOLAR_VENDA`, `SGS.IBC_BR`, `SGS.PIB_MENSAL`).
*   **Múltiplos Formatos de Saída**: Suporte para `Polars DataFrame` (padrão tipado com `pl.Date` e `pl.Float64`), `JSON` e `CSV`.
*   **Download Concorrente em Lote**: Download paralelo automático de múltiplas séries via `grab-harvester`.
*   **Reamostragem de Frequência Temporal**: Agrupamento temporal automático (`'D'`, `'W'`, `'M'`, `'Q'`, `'Y'`) utilizando agregações nativas e eficientes do Polars.
*   **Hierarquia de Exceções Customizadas**: Classes de exceção semânticas (`SGSError`, `SGSConnectionError`, `SGSInvalidDateError`, `SGSSeriesNotFoundError`).
*   **100% Cobertura de Testes**: Suíte de testes rigorosa com `pytest` e `pytest-mock`.

---

## 📦 Instalação

### Usando uv (Recomendado)

```bash
uv add pysgs-bcb
```

### Usando pip

```bash
pip install pysgs-bcb
```

---

## 💡 Exemplos de Uso

### 1. Consulta Básica com o Catálogo de Séries

```python
from sgs import SGS, fetch_series

# Consulta a Meta Selic usando o enum de séries
df_selic = fetch_series(SGS.SELIC_META, last=10)
print(df_selic)
```

**Saída:**
```text
shape: (10, 2)
┌────────────┬───────┐
│ data       ┆ valor │
│ ---        ┆ ---   │
│ date       ┆ f64   │
╞════════════╪═══════╡
│ 2024-01-01 ┆ 11.25 │
│ ...        ┆ ...   │
└────────────┴───────┘
```

---

### 2. Download Multivariado Concorrente

Baixe múltiplas séries em paralelo e unifique-as em um único DataFrame alinhado por data (outer join):

```python
from sgs import SGS, fetch_series

indicadores = {
    SGS.SELIC_META: "Meta_Selic",
    SGS.IPCA_12M: "IPCA_12M",
    SGS.DOLAR_VENDA: "USD_BRL",
}

df_multivariado = fetch_series(
    indicadores,
    start_date="01/01/2023",
    as_multivariate=True,
)
print(df_multivariado)
```

---

### 3. Reamostragem de Frequência Temporal

Reamostre dados diários para mensais (`'M'`), trimestrais (`'Q'`) ou anuais (`'Y'`):

```python
from sgs import SGS, fetch_series

# Obtém a cotação do dólar reamostrada mensalmente (último valor do período)
df_mensal = fetch_series(SGS.DOLAR_VENDA, start_date="01/01/2023", frequency="M")
print(df_mensal)
```

---

### 4. Formatos Alternativos (JSON e CSV)

```python
from sgs import SGS, fetch_series

# Exportação para JSON
json_data = fetch_series(SGS.IPCA_MENSAL, last=5, output_format="json")

# Exportação para string CSV formatada
csv_data = fetch_series(SGS.IPCA_MENSAL, last=5, output_format="csv")
```

---

### 5. Tratamento Robusto de Exceções

```python
from sgs import SGS, fetch_series, SGSError, SGSConnectionError

try:
    df = fetch_series(SGS.SELIC_META, start_date="data_invalida")
except SGSError as exc:
    print(f"Erro ao processar requisição: {exc}")
```

---

## 🏛️ Catálogo de Indicadores Disponíveis

O enum `sgs.catalog.SGS` oferece atalhos para os principais códigos do Banco Central:

| Identificador | Código SGS | Descrição |
|---|---|---|
| `SGS.DOLAR_VENDA` | `1` | Taxa de câmbio - Dólar americano (venda) |
| `SGS.DOLAR_COMPRA` | `10813` | Taxa de câmbio - Dólar americano (compra) |
| `SGS.EURO_VENDA` | `21619` | Taxa de câmbio - Euro (venda) |
| `SGS.EURO_COMPRA` | `21620` | Taxa de câmbio - Euro (compra) |
| `SGS.SELIC_DIARIA` | `11` | Taxa de juros - Selic diária |
| `SGS.CDI_DIARIA` | `12` | Taxa de juros - CDI diária |
| `SGS.SELIC_META` | `432` | Taxa de juros - Meta Selic definida pelo Copom |
| `SGS.SELIC_ANUALIZADA_BASE_252` | `1178` | Taxa de juros - Selic anualizada base 252 |
| `SGS.TR` | `226` | Taxa Referencial (TR) |
| `SGS.IPCA_MENSAL` | `433` | IPCA - Variação mensal |
| `SGS.IPCA_12M` | `13522` | IPCA - Acumulado em 12 meses |
| `SGS.IPCA_META` | `13521` | Meta para a inflação (IPCA) fixada pelo CMN |
| `SGS.INPC_MENSAL` | `188` | INPC - Variação mensal |
| `SGS.IGPM_MENSAL` | `189` | IGP-M - Variação mensal |
| `SGS.IBC_BR` | `24363` | Índice de Atividade Econômica do Banco Central (IBC-Br) |
| `SGS.PIB_MENSAL` | `4380` | PIB mensal - Valores correntes (R$ milhões) |
| `SGS.PIB_ACUMULADO_12M` | `4382` | PIB acumulado 12 meses - Valores correntes |
| `SGS.TAXA_DESEMPREGO_PNADC` | `24369` | Taxa de desocupação contínua (PNADC) |

---

## 🛠️ Qualidade e Desenvolvimento

O projeto conta com automação de testes, checagem estática e formatação:

```bash
# Executar suíte de testes com cobertura
uv run pytest

# Executar linter Ruff
uv run ruff check .

# Executar verificador de tipos / linter Pylint
uv run pylint src/
```

---

## 👤 Autor

Feito com :heart: por **Alexsander Lopes Camargos**.

* [![GitHub](https://img.shields.io/badge/-AlexCamargos-1ca0f1?style=flat-square&labelColor=1ca0f1&logo=github&logoColor=white)](https://github.com/alexcamargos)
* [![LinkedIn](https://img.shields.io/badge/-alexcamargos-1ca0f1?style=flat-square&logo=Linkedin&logoColor=white)](https://www.linkedin.com/in/alexcamargos/)
* [![Twitter](https://img.shields.io/badge/-@alcamargos-1ca0f1?style=flat-square&labelColor=1ca0f1&logo=twitter&logoColor=white)](https://twitter.com/alcamargos)
* [![Email](https://img.shields.io/badge/-alcamargos@vivaldi.net-1ca0f1?style=flat-square&labelColor=1ca0f1&logo=Gmail&logoColor=white)](mailto:alcamargos@vivaldi.net)

---

## 📄 Licença

Este projeto está licenciado sob os termos da [Licença MIT](LICENSE).
