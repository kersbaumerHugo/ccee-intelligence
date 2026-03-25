# CLAUDE.md — ccee-intelligence

Instruções e decisões de arquitetura para o projeto. Lido automaticamente em toda sessão.

---

## Sobre o projeto

**Nome:** ccee-intelligence
**Objetivo:** Plataforma de dados do mercado elétrico brasileiro — dashboard interativo + API REST.
**Problema resolvido:** Dados públicos do ONS/CCEE/ANEEL são dispersos, em formatos inconsistentes e sem API. Este produto os consolida em um único lugar acessível.
**Autor:** Hugo Kersbaumer Knupp

---

## Estrutura de pastas (decisão registrada em 2026-03-25)

```
ccee-intelligence/
├── src/
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py          # URLs base, timeouts, constantes — fonte única de verdade
│   ├── data/
│   │   ├── __init__.py
│   │   ├── collectors/
│   │   │   ├── __init__.py
│   │   │   ├── base.py          # BaseCollector ABC
│   │   │   └── ons.py           # ONSCollector (implementação concreta)
│   │   └── models/
│   │       ├── __init__.py
│   │       └── energy.py        # dataclasses dos datasets (tipagem forte)
│   └── utils/
│       ├── __init__.py
│       └── logger.py
├── tests/
│   ├── __init__.py
│   └── data/
│       └── collectors/
│           └── test_ons_collector.py
├── CLAUDE.md       ← este arquivo
├── PROJETO.md      ← pitch e plano de negócio
├── SCRAPERS.md     ← mapa técnico de fontes e URLs
└── pyproject.toml
```

---

## Princípios de arquitetura

- **SRP** — cada classe tem uma responsabilidade. Coletor só coleta, não persiste.
- **OCP** — novos coletores (CCEECollector, ANEELCollector) herdam BaseCollector sem modificar código existente.
- **DIP** — código de alto nível depende de BaseCollector ABC, nunca de ONSCollector diretamente.
- **Fonte única de verdade** — todas as URLs e constantes ficam em `src/config/settings.py`.

---

## Convenções de código

- Type hints em tudo
- Docstrings nos métodos públicos
- Testes espelham a estrutura de `src/` (ex: `tests/data/collectors/test_ons_collector.py`)
- Nomes: `{Fonte}Collector` para coletores concretos (ONSCollector, CCEECollector)

---

## Fontes de dados

### ONS (dados.ons.org.br) — IMPLEMENTADO
Dados em AWS S3 com URLs determinísticas. Não requer scraping de HTML.
- Separador CSV: `;` | Decimal: `.` | Encoding: UTF-8
- Atualização: diária às 12h e 19h BRT
- Detalhes completos: ver SCRAPERS.md

### CCEE — PENDENTE
Site retorna HTTP 403 para acesso automatizado (WAF).
Estratégia para MVP: usar CMO Semanal do ONS como proxy do PLD (correlação >95%).
Estratégia V2: Playwright para simular browser e contornar o bloqueio.

### ANEEL — PENDENTE
Site retorna HTTP 403. Dados de capacidade instalada já cobertos pelo ONS.
Para dados complementares: dados.gov.br/dados/organizacoes/visualizar/aneel

---

## Stack definida

| Camada | Tecnologia |
|--------|-----------|
| Coleta | Python + requests |
| Armazenamento | PostgreSQL + TimescaleDB |
| Backend | FastAPI |
| Frontend MVP | Streamlit |
| Auth | Supabase |
| Pagamento | Stripe |
| Hosting | Railway |

---

## Status dos escopos

- [x] Pitch e plano de negócio (PROJETO.md)
- [x] Mapa de scrapers e fontes (SCRAPERS.md)
- [x] Estrutura de pastas e arquitetura definidas
- [ ] BaseCollector ABC + ONSCollector implementados
- [ ] Testes do coletor ONS
- [ ] Settings centralizados
- [ ] Schema do banco (TimescaleDB)
- [ ] Dashboard MVP (Streamlit)
- [ ] Auth + plano free
- [ ] API REST (FastAPI)
- [ ] Alertas por email
- [ ] Plano pago (Stripe)
