# CCEE Energy Intelligence

> Dados do mercado elétrico brasileiro limpos, consolidados e acessíveis via dashboard e API.

---

## O Problema

Traders de energia, gestores de consumidores livres e consultorias precisam acompanhar
o mercado elétrico todo dia. Os dados existem e são públicos — mas estão espalhados em
4 sites diferentes, em Excel/XML com formatos que mudam sem aviso, sem histórico
consolidado, sem API. Hoje eles fazem isso no braço: baixam arquivo, colam no Excel,
atualizam o gráfico manualmente.

---

## O Produto

Plataforma que agrega, limpa e entrega os principais indicadores do mercado elétrico
brasileiro em um único lugar — dashboard interativo + API REST.

### Dados entregues no MVP

| Dado | Fonte | Frequência |
|------|-------|------------|
| PLD por submercado (SE/CO, S, NE, N) | CCEE | Semanal |
| EAR — Energia Armazenada nos Reservatórios | ONS | Diária |
| Carga do sistema (MWmed) | ONS | Horária |
| Geração por fonte (hidro, eólica, solar, térmica) | ONS | Horária |
| Capacidade instalada por usina | ANEEL | Mensal |
| Previsão de carga | ONS | Diária |

### Funcionalidades do MVP

1. Dashboard de PLD — histórico completo, sazonalidade, volatilidade por submercado
2. Painel de reservatórios (EAR) — nível atual vs. média histórica + correlação com PLD
3. Mix de geração em tempo real — quanto vem de cada fonte
4. Alertas configuráveis — email quando PLD cruza threshold definido pelo usuário
5. API REST — para integração com sistemas próprios

---

## Stack

```
Coleta:     Python scrapers + APScheduler (cron)
Banco:      PostgreSQL + TimescaleDB (séries temporais)
Backend:    FastAPI
Frontend:   Streamlit (MVP) → React se tiver tração
Auth:       Supabase
Pagamento:  Stripe
Hosting:    Railway (~R$50/mês no MVP)
```

---

## Monetização

| Plano | Preço | O que inclui |
|-------|-------|--------------|
| Free | R$ 0 | 30 dias de histórico, sem API |
| Analista | R$ 299/mês | Histórico completo, alertas, export CSV |
| API | R$ 799/mês | Tudo + REST, 10k calls/mês |
| Empresa | R$ 2.000+/mês | Multi-usuário, SLA, dados customizados |

Referência: ferramentas equivalentes no mercado cobram R$ 5.000–15.000/mês.
Entramos como a opção acessível para o mercado do meio.

---

## Marketing

O produto vira o conteúdo. Toda semana: um insight gerado pelos próprios dados no LinkedIn.

> *"Reservatórios do Sudeste encerraram a semana em 42% — menor nível para esse período
> desde 2021. O PLD já responde: +18% nos últimos 30 dias."* + gráfico limpo

Isso demonstra que o produto existe, educa o mercado e atrai exatamente quem vai pagar.

**Canais:**
- LinkedIn (conteúdo semanal baseado nos dados)
- Newsletter Substack (briefing do mercado, gratuita)
- Grupos de WhatsApp do setor elétrico

**Não fazer no início:** Google Ads, SEO, cold email em massa.
Nicho B2B pequeno se vende por credibilidade, não por volume.

---

## Linha do Tempo

| Semana | Entrega |
|--------|---------|
| 1–2 | Scrapers estáveis: PLD + EAR + geração. BD com histórico de 2 anos |
| 3–4 | Dashboard Streamlit + deploy + domínio |
| 5 | Auth + plano free + primeiro post no LinkedIn com o produto |
| 6–8 | Alertas por email + plano pago + Stripe |
| Mês 3 | Feedback dos primeiros usuários → decidir o que construir a seguir |

---

## Risco Principal

Não é técnico. É distribuição.

Os scrapers são trabalhosos mas resolvíveis. O risco real é conseguir 2–3 pessoas
do setor (ex-TechnipFMC, Infotec, rede UFRJ) que usem e falem do produto.
Esses são os primeiros usuários — e a primeira prova social.

---

## Próximos Passos

- [ ] Mapear e testar todos os scrapers necessários (CCEE, ONS, ANEEL)
- [ ] Definir schema do banco de dados (TimescaleDB)
- [ ] MVP do dashboard com dados históricos reais
- [ ] Definir persona primária: trader vs. gestor de consumidor livre
