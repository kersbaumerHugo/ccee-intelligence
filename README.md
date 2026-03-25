# ccee-intelligence

Dados do mercado elétrico brasileiro — limpos, consolidados e acessíveis.

Dashboard interativo + API REST cobrindo os principais indicadores do Sistema Interligado Nacional (SIN): carga, reservatórios, geração por fonte e custo marginal de operação.

**Status:** em desenvolvimento (MVP)

---

## Fontes de dados

| Fonte | Status | Dados |
|-------|--------|-------|
| ONS (dados.ons.org.br) | ✅ Implementado | Carga, EAR, Geração, CMO, Intercâmbio |
| CCEE | 🔜 V2 | PLD por submercado |
| ANEEL | 🔜 V2 | Capacidade instalada complementar |

---

## Instalação

```bash
git clone https://github.com/kersbaumerHugo/ccee-intelligence.git
cd ccee-intelligence
pip install -e ".[dev]"
```

## Uso rápido

```python
from src.data.collectors.ons import ONSCollector

collector = ONSCollector()

# Carga diária por subsistema
df = collector.carga_diaria(2025)

# Energia armazenada nos reservatórios
df = collector.ear_subsistema(2025)

# Geração por usina (horária) — mensal a partir de 2022
df = collector.geracao_usina(2025, month=3)

# CMO semanal (proxy do PLD, correlação >95%)
df = collector.cmo_semanal(2025)
```

## Testes

```bash
pytest
pytest --cov=src --cov-report=term-missing
```

---

## Arquitetura

Ver [CLAUDE.md](CLAUDE.md) para decisões de arquitetura e [SCRAPERS.md](SCRAPERS.md) para mapeamento técnico das fontes.
