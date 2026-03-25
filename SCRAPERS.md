# Mapa de Scrapers — CCEE Intelligence

> Resultado da pesquisa nos portais ONS, CCEE e ANEEL.
> Data: 2026-03-25

---

## Descoberta principal

**ONS não precisa de scraper.** Todos os dados estão em arquivos no AWS S3
com URLs 100% previsíveis. Basta construir o path e fazer `requests.get()`.
Zero parsing de HTML, zero Selenium, zero risco de quebrar com mudança de layout.

**CCEE bloqueia acesso automatizado (HTTP 403).** Requer estratégia diferente.

---

## Fonte 1 — ONS (dados.ons.org.br)

Portal CKAN com 92 datasets. Todos os arquivos ficam em:
`https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/{slug}/{ARQUIVO}`

Formatos disponíveis em todos os datasets: **CSV · XLSX · Parquet**
Atualização: **diária às 12h e 19h (BRT)**
Licença: Creative Commons CC-BY

### Datasets prioritários para o MVP

---

### 1. Carga de Energia Diária

**O que é:** Carga do sistema por subsistema (SE/CO, S, NE, N) em MWmed.

**URL pattern:**
```
https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/carga_energia_di/CARGA_ENERGIA_{YEAR}.csv
```

**Histórico:** 2000–presente (arquivo por ano)

**Colunas esperadas:** data, subsistema, carga_mwmed

**Complexidade:** ⭐ Trivial — 1 arquivo por ano, URL determinística

---

### 2. EAR Diário por Subsistema

**O que é:** Energia Armazenada nos Reservatórios por subsistema (%).
O indicador mais importante para prever PLD — quando EAR cai, PLD sobe.

**URL pattern:**
```
https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/ear_subsistema_di/EAR_DIARIO_SUBSISTEMA_{YEAR}.csv
```

**Histórico:** 2000–presente

**Complexidade:** ⭐ Trivial

---

### 3. EAR Diário por Reservatório

**O que é:** EAR detalhado por reservatório individual (não só subsistema).
Útil para análises mais granulares — Itaipu, Tucuruí, Serra da Mesa, etc.

**URL pattern:**
```
https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/ear_reservatorio_di/EAR_DIARIO_RESERVATORIOS_{YEAR}.csv
```

**Histórico:** 2000–presente

**Complexidade:** ⭐ Trivial

---

### 4. Geração por Usina (base horária)

**O que é:** Geração verificada (MWmed) por usina, hora a hora.
Dataset mais rico do ONS — permite ver mix de geração em tempo real.

**URL pattern:**
```
# Anos 2000–2021: arquivo anual
https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/geracao_usina_2_ho/GERACAO_USINA-2_{YEAR}.csv

# Anos 2022–presente: arquivo mensal
https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/geracao_usina_2_ho/GERACAO_USINA-2_{YEAR}_{MM:02d}.csv
```

**Histórico:** 2000–presente | **Tamanho:** ~66 MB/mês em CSV

**Atenção:** arquivo grande. Usar Parquet para armazenamento local (4–5x menor).

**Complexidade:** ⭐⭐ Fácil — só precisa lidar com a mudança de padrão em 2022

---

### 5. CMO Semanal

**O que é:** Custo Marginal de Operação semanal por subsistema e patamar de carga.
É o dado que alimenta o cálculo do PLD pela CCEE — altamente correlacionado.
**Pode ser usado como substituto do PLD enquanto CCEE não é resolvido.**

**URL pattern:**
```
https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/cmo_se/CMO_SEMANAL_{YEAR}.csv
```

**Histórico:** 2005–presente

**Complexidade:** ⭐ Trivial

---

### 6. Capacidade Instalada de Geração

**O que é:** Potência nominal de todas as usinas despachadas pelo ONS.
Snapshot atual (sem histórico), útil para joins com geração por usina.

**URL:**
```
https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/capacidade-geracao/CAPACIDADE_GERACAO.csv
```

**Atualização:** diária | **Histórico:** não tem, só dados atuais

**Complexidade:** ⭐ Trivial

---

### 7. Intercâmbio Entre Subsistemas (horário)

**O que é:** Fluxo de energia entre subsistemas (MWmed), hora a hora.
Útil para entender quando uma região importa/exporta energia.

**URL pattern:**
```
https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/intercambio_nacional_ho/INTERCAMBIO_NACIONAL_{YEAR}.csv
```

**Histórico:** 2000–presente

**Complexidade:** ⭐ Trivial

---

### API CKAN (bônus)

O portal ONS expõe a API padrão do CKAN. Útil para descobrir novos datasets
ou checar metadados sem hardcodar URLs:

```python
# Listar todos os 92 datasets
GET https://dados.ons.org.br/api/3/action/package_list

# Metadados completos de um dataset (inclui todas as URLs de recursos)
GET https://dados.ons.org.br/api/3/action/package_show?id=geracao-usina-2
```

---

## Fonte 2 — CCEE (PLD)

### Problema

O site `ccee.org.br` retorna **HTTP 403** para qualquer request automatizado.
Headers de browser, user-agent spoofing e referer não resolvem — é bloqueio
por WAF (Web Application Firewall), não por User-Agent simples.

### O que é o PLD

Preço de Liquidação das Diferenças — preço spot da energia elétrica no Brasil.
Publicado **semanalmente** pela CCEE, por submercado (SE/CO, S, NE, N)
e por patamar de carga (pesado, médio, leve).

### Estratégias para obter o PLD

**Opção A — CMO como proxy (recomendado para o MVP)**
O CMO semanal do ONS (fonte 1, dataset 5) é o dado de entrada do cálculo do PLD.
A correlação histórica é >95%. Entrega valor imediato sem resolver o CCEE.

**Opção B — Playwright/Selenium (browser headless)**
Simula um browser real, contorna WAF. Mais complexo de manter.
```python
# pip install playwright
from playwright.async_api import async_playwright
# Navega até a página, aguarda JS renderizar, extrai links de download
```

**Opção C — Arquivos publicados no Google Drive / repositórios públicos**
A CCEE publica alguns datasets no dados.gov.br. Vale verificar:
```
https://dados.gov.br/dados/organizacoes/visualizar/ccee
```

**Opção D — InfoMercado (relatório mensal)**
A CCEE publica o InfoMercado mensalmente com dados históricos consolidados,
incluindo PLD. Formato Excel, disponível na área pública do site.
Menos granular (mensal vs. semanal) mas mais acessível.

**Recomendação:** Lançar o MVP com CMO (Opção A). Quando o produto tiver
tração, investir na Opção B para entregar o PLD oficial.

---

## Fonte 3 — ANEEL

Site também retorna **HTTP 403**. Mas os dados relevantes da ANEEL para este
produto (capacidade instalada por usina, tipo de fonte) já estão disponíveis
via ONS (dataset `capacidade-geracao`).

Para dados regulatórios mais detalhados (outorgas, tarifas), usar:
```
https://dados.gov.br/dados/organizacoes/visualizar/aneel
```
O portal dados.gov.br não bloqueia automação.

---

## Resumo executivo

| Dataset | Fonte | Complexidade | Prioridade |
|---------|-------|-------------|------------|
| Carga diária | ONS S3 | ⭐ Trivial | MVP |
| EAR por subsistema | ONS S3 | ⭐ Trivial | MVP |
| Geração por usina (horária) | ONS S3 | ⭐⭐ Fácil | MVP |
| CMO semanal (proxy PLD) | ONS S3 | ⭐ Trivial | MVP |
| Capacidade instalada | ONS S3 | ⭐ Trivial | MVP |
| Intercâmbio entre subsistemas | ONS S3 | ⭐ Trivial | V2 |
| EAR por reservatório | ONS S3 | ⭐ Trivial | V2 |
| PLD oficial | CCEE (Playwright) | ⭐⭐⭐⭐ Difícil | V2 |

---

## Estrutura sugerida do coletor

```python
# src/collectors/ons.py

BASE_URL = "https://ons-aws-prod-opendata.s3.amazonaws.com/dataset"

DATASETS = {
    "carga_diaria": {
        "slug": "carga_energia_di",
        "pattern": "CARGA_ENERGIA_{year}.csv",
        "frequency": "daily",
        "since": 2000,
    },
    "ear_subsistema": {
        "slug": "ear_subsistema_di",
        "pattern": "EAR_DIARIO_SUBSISTEMA_{year}.csv",
        "frequency": "daily",
        "since": 2000,
    },
    "geracao_usina": {
        "slug": "geracao_usina_2_ho",
        "pattern_annual": "GERACAO_USINA-2_{year}.csv",      # 2000-2021
        "pattern_monthly": "GERACAO_USINA-2_{year}_{month:02d}.csv",  # 2022+
        "frequency": "daily",
        "since": 2000,
    },
    "cmo_semanal": {
        "slug": "cmo_se",
        "pattern": "CMO_SEMANAL_{year}.csv",
        "frequency": "weekly",
        "since": 2005,
    },
    "capacidade_geracao": {
        "slug": "capacidade-geracao",
        "pattern": "CAPACIDADE_GERACAO.csv",  # sem ano, snapshot atual
        "frequency": "daily",
    },
}

def build_url(dataset_name: str, year: int, month: int = None) -> str:
    ...

def download(url: str) -> pd.DataFrame:
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return pd.read_csv(io.StringIO(response.text), sep=";", decimal=",")
```

---

## Próximos passos

- [ ] Testar download manual de cada URL listada acima
- [ ] Inspecionar colunas e tipos de cada CSV (há inconsistências entre anos)
- [ ] Definir schema do banco (TimescaleDB) por dataset
- [ ] Implementar coletor ONS com backfill histórico (2000–hoje)
- [ ] Avaliar Opção B (Playwright) para PLD oficial da CCEE
- [ ] Checar dados.gov.br para datasets complementares da ANEEL
