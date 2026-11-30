# Projeto 4 — People Analytics & Departamento Pessoal

Solução completa de **People Analytics e Fechamento Mensal de DP** para a empresa fictícia **Horizonte Facilities** (2 empresas, 6 filiais, 36 centros de custo, ~1.213 colaboradores ativos em 12/2025; período 2024–2025, dados **100% sintéticos** com semente `20251231`). Tema claro com identidade violeta (`#6B4FC8`).

![Preview Visão de pessoas — Protótipo](../_brief/prototipo/png/pessoas/Vis%C3%A3o%20de%20pessoas%20-%20Aberto.png)

## Módulos e entregáveis

| Pasta / Arquivo | Conteúdo | Documentação |
|---|---|---|
| [`dados/`](dados/README.md) | Gerador determinístico (`gerar_dados_pessoas.py`), 16 CSVs, `base_pessoas.xlsx` (`4,35 MB`), `gabarito.json` e `validar_dados.py` (`53/53` checagens OK) | [`dados/README.md`](dados/README.md) |
| [`powerbi/`](powerbi/README.md) | `PeopleAnalytics.pbip`: modelo estrela em TMDL (16 tabelas, **68 medidas DAX**, **RLS por Centro de Custo**) + relatório PBIR de 3 páginas (cards HTML, gráficos Deneb/Vega-Lite, barra retrátil) | [`powerbi/README.md`](powerbi/README.md) · [`docs/powerbi_dax_measures.md`](docs/powerbi_dax_measures.md) |
| [`excel/`](excel/README.md) | Pacote mensal `Fechamento_DP_2025-12.xlsx` (12 abas estruturadas) com reconciliação automática na aba **Conferência** (`12/12` controles `"OK"`, `0` erros de fórmula e prévias PNG homologadas) | [`excel/README.md`](excel/README.md) |
| [`../HOMOLOGACAO_VISUAL.md`](../HOMOLOGACAO_VISUAL.md) | Evidências visuais (Excel COM → PDF → PNG), auditoria PBIR/Deneb (`155` visuais, `0` sobreposições) e checklist opcional de conferência no UI do Desktop | [`../HOMOLOGACAO_VISUAL.md`](../HOMOLOGACAO_VISUAL.md) |
| [`../_brief/p4-people-analytics-spec.md`](../_brief/p4-people-analytics-spec.md) | Especificação aprovada, decisões de escopo e protótipo FigCraft | [`../_brief/p4-people-analytics-spec.md`](../_brief/p4-people-analytics-spec.md) |

## As 6 histórias de negócio nos dados

1. **Queda de turnover em Campinas (`CC009`):** turnover mensal médio caiu de `5,76%` (2024) para `2,14%` (2025) após mudança de liderança.
2. **Pico de horas extras em Recife (dez/2025):** custo de HE atingiu `R$ 27.548,40` em dez/2025 contra média de `R$ 13.393,58` em jan–nov/2025 (`2,06×`).
3. **Sazonalidade de absenteísmo no Sul (jun–ago/2025):** média de `5,45%` nos meses de inverno contra `2,50%` nos demais meses de 2025.
4. **Férias vencidas concentradas no `CC007`:** `22` das `32` férias vencidas (`68,75%`) estavam acumuladas em um único contrato.
5. **Coorte de exames ocupacionais em mar/2026:** `54` renovações programadas para março/2026 em decorrência das admissões de março/2025.
6. **Gargalo de SLA na etapa do gestor:** das `6.000` solicitações de ponto (`73,60%` no prazo), `1.584` estouraram o SLA — `70,9%` (`1.123`) concentradas na etapa do gestor, com atraso maior em *Abono* (`38,71%`) do que em *Inclusão de marcação* (`17,43%`).

## Números principais validados (`2025` / `2025-12`)

- **Quadro ativo (31/12/2025):** `1.213` colaboradores (`1.211` início + `27` admissões − `25` desligamentos em dez/2025; no ano: `364` admissões, `293` desligamentos).
- **Indicadores 2025:** turnover mensal médio `2,30%` (acumulado 12M `27,55%`), absenteísmo `2,60%`, HE `2,90%`, custo HE ano `R$ 1.382.349,37`.
- **Fechamento dez/2025:** custo total de folha `R$ 5.584.881,78`, custo de HE `R$ 131.730,62`, `32` férias vencidas, `25` exames vencidos e `12/12` controles `"OK"` no Excel e no Power BI.
- **RLS:** validado via consultas DAX para o perfil completo (`RH Central`, 36 centros) e dois gestores sintéticos (`281` e `216` ativos), com paridade integral ao `gabarito.json`.
