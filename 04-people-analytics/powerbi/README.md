# Power BI — Projeto 4 (People Analytics & Departamento Pessoal)

Projeto PBIP com modelo semântico em TMDL (`PeopleAnalytics.SemanticModel`) e relatório em PBIR (`PeopleAnalytics.Report`), tema claro (paleta violeta `#6B4FC8`). Empresa fictícia (**Horizonte Facilities**), dados 100% sintéticos.

## Situação

| Parte | Situação |
|---|---|
| Modelo semântico (16 tabelas de dados/apoio, 68 medidas DAX, 2 funções RLS) | Pronto; validado via DAX e RLS no Desktop (`Turnover Mensal %` ajustado e revalidado) |
| Relatório: 3 páginas (Visão de pessoas com barra aberta/recolhida, Jornada e conformidade, Solicitações e SLA), cards HTML e Deneb | Gerado por script e validado estruturalmente (`pbi_report_validate`: 165 arquivos, 0 erros); conferência visual interativa opcional no Desktop |

## Abrir

1. Gere os dados, se ainda não existirem: `python -I -B ..\dados\gerar_dados_pessoas.py`.
2. Abra `PeopleAnalytics.pbip` no Power BI Desktop.
3. O parâmetro `pPastaDados` aponta para `..\dados\csv` (caminho completo desta máquina definido em `expressions.tmdl`). Em outro local, ajuste-o em **Transformar dados > Editar parâmetros** e atualize o modelo.

## Atualizar e documentação

- A documentação completa das tabelas e das 68 medidas fica em [`../docs/powerbi_dax_measures.md`](../docs/powerbi_dax_measures.md), gerada a partir do TMDL: `python -I -B -X utf8 tools\gerar_doc_medidas.py`.
- Mantenha o Power BI Desktop **fechado** durante edições externas de TMDL ou PBIR.

## Regerar o modelo e o relatório

Com o Power BI Desktop **fechado**:

```bash
python -I -B -X utf8 tools/gerar_modelo.py
python -I -B -X utf8 tools/gerar_doc_medidas.py
node tools/gerar_relatorio.mjs
```

Não salve pelo Desktop sem revisar o diff, pois a serialização automática altera `lineageTag` e fins de linha.

## Validação feita

- **Validação estrutural PBIR (`pbi_report_validate`):** 165 arquivos conferidos, 0 erros; 167 arquivos JSON/PBIR validados em UTF-8 sem BOM e com 100% das medidas referenciadas presentes em `Medidas.tmdl`.
- **Auditoria geométrica, Deneb e bookmarks (`30/11/2026`):** `3` páginas (`1920×1080`), `155` visuais (`24` HTML, `16` Deneb/Vega-Lite) e `3` bookmarks (`suppressData: true`); `0` visuais fora da tela, `0` sobreposições (> 2 px), `0` erros de JSON/Vega-Lite e `0` alvos quebrados (ver [`../../HOMOLOGACAO_VISUAL.md`](../../HOMOLOGACAO_VISUAL.md)).
- **Carregamento e contagem de linhas no Desktop (16/16 tabelas idênticas ao `gabarito.json`):**
  `dEmpresa` (2), `dFilial` (6), `dCentroCusto` (36), `dCargo` (20), `dAcessoRLS` (48), `dCalendario` (731), `dCompetencia` (24), `dColaboradores` (1.841), `fQuadroMensal` (28.648), `fMovimentos` (1.975), `fJornadaMensal` (28.020), `fAusencias` (9.842), `fFolha` (28.020), `fFerias` (1.213), `fExames` (1.213) e `fSolicitacoes` (6.000).
- **Validação DAX no modelo carregado no Desktop (`2025` e competência `202512`):**
  - Quadro e movimentação: Quadro Ativo `1.213` (início `202512`: `1.211`), Admissões `364`, Desligamentos `293`, Turnover Mensal médio `2,30%` (acumulado 12M `27,55%`).
  - Jornada e custos: Absenteísmo `2,60%`, HE % `2,90%`, Custo HE 2025 `R$ 1.382.349,37` (`R$ 131.730,62` em `202512`), Custo de Folha em `202512` `R$ 5.584.881,78`.
  - Conformidade e solicitações: Férias vencidas `32`, Férias a vencer 60d `68`, Exames vencidos `25`, Exames em dia `1.088`, Exames vencendo em mar/2026 `54`, Solicitações `6.000`, `% no Prazo` `73,60%`, Pendentes gestor `91`, Pendentes RH `33`.
  - Histórias de negócio: `CC009` Turnover `5,76%` (2024) → `2,14%` (2025); Recife HE dez/2025 `R$ 27.548,40` vs média jan–nov `R$ 13.393,58` (`2,06×`); Sul absenteísmo jun–ago/2025 `5,45%` vs demais meses `2,50%`; `CC007` concentra `22` de `32` férias vencidas (`68,75%`); SLA com `1.584` atrasos (`1.123` / `70,9%` na etapa do gestor; Abono `61,29%` no prazo = `38,71%` em atraso vs Inclusão de marcação `82,57%` no prazo = `17,43%` em atraso).
- **Validação de RLS no Desktop (`dAcessoRLS` filtrado por perfil):**
  - Função `Gestor por Centro de Custo`: usa `USERPRINCIPALNAME()` para restringir `dCentroCusto` aos centros vinculados ao gestor em `dAcessoRLS`.
  - Função `RH Central`: acesso corporativo completo a todos os 36 centros de custo.
  - Simulação DAX dos perfis sintéticos de gestor: **Gestor 01** (`281` ativos, `84` admissões, `67` desligamentos, `2,28%` turnover, Custo HE 2025 `R$ 306.144,57`, Folha `202512` `R$ 1.143.341,38`, `5` férias vencidas, `4` exames vencidos, `1.392` solicitações, `19` pendentes gestor, `5` pendentes RH); **Gestor 02** (`216` ativos, `74` admissões, `61` desligamentos, `2,67%` turnover, Custo HE 2025 `R$ 264.168,81`, Folha `202512` `R$ 999.683,27`, `0` férias vencidas, `5` exames vencidos, `1.036` solicitações, `16` pendentes gestor, `6` pendentes RH) — 100% idêntico ao `gabarito.json`.
- Teste interativo no Desktop feito em 01/12/2026 (hover, clique com filtro cruzado, barra retrátil); resultado e correções em [`HOMOLOGACAO_VISUAL.md`](../../HOMOLOGACAO_VISUAL.md), seção 3.

## Relatório (3 páginas)

1. **Visão de pessoas:** barra lateral retrátil (indicadores com preservação de filtros para Ano, Mês, Empresa, Filial e Centro de Custo), 5 cards HTML (Quadro Ativo, Turnover Mensal, Absenteísmo, Custo de HE / HE %, Custo de Folha) e 5 gráficos Deneb (Quadro × Turnover, Admissões × Desligamentos, Motivos de desligamento, Quadro por filial e Pirâmide etária × sexo).
2. **Jornada e conformidade:** 4 cards HTML (HE %, Absenteísmo, Férias vencidas, Exames ocupacionais), série mensal de Custo HE (destaque dez/2025), série de Absenteísmo % (inverno jun–ago no Sul), barras de situação de férias/exames e tabela de pendências críticas ordenável por prazo.
3. **Solicitações e SLA:** 5 cards HTML (Solicitações, Pendentes Gestor, Pendentes RH, % no Prazo, Aprovadas), tempo médio por etapa e tipo (com linha SLA de 2,0 dias úteis), atrasos por centro de custo, Abonos × Inclusões de marcação e tabela da fila atual em aberto.
