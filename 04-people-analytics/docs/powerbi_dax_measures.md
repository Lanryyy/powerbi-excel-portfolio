# Modelo e medidas DAX — Projeto 4 (People Analytics & DP)

> Gerado automaticamente por `powerbi/tools/gerar_doc_medidas.py` a partir do modelo TMDL. Empresa fictícia (**Horizonte Facilities**), dados sintéticos.

## Como usar

1. Abra `powerbi/PeopleAnalytics.pbip` no Power BI Desktop.
2. Se a pasta do projeto for outra, ajuste o parâmetro `pPastaDados` (Transformar dados > Editar parâmetros) para a pasta `dados/csv`.
3. Clique em Atualizar. Use `dCompetencia[Ano]` (padrão 2025) e `dCompetencia[Ano-Mês]` para filtrar o período.

## Modelo estrela e RLS

```text
dEmpresa ─< dCentroCusto >─ dFilial
                 │
                 ├──< fQuadroMensal / fMovimentos / fJornadaMensal / fAusencias
                 ├──< fFolha / fFerias / fExames / fSolicitacoes
                 │
dCompetencia ────┴──< fQuadroMensal / fMovimentos / fJornadaMensal / fAusencias / fFolha / fSolicitacoes
dCargo ─< dColaboradores ──< todas as tabelas fato (sem vínculo direto com dCentroCusto para evitar ambiguidade)
dAcessoRLS (oculta, consultada pela regra RLS em dCentroCusto)
```

- **Segurança por linha (RLS):** função `Gestor por Centro de Custo` filtra `dCentroCusto[ID Centro Custo]` via `USERPRINCIPALNAME()` na tabela oculta `dAcessoRLS`; função `RH Central` libera todos os 36 centros de custo.

| Tabela | Tipo | Colunas visíveis |
|---|---|---|
| `dAcessoRLS` | Segurança (oculta) | `Email`, `Perfil`, `ID Centro Custo` |
| `dCalendario` | Dimensão | `Data`, `Ano`, `Trimestre`, `Mês Número`, `Mês`, `Ano-Mês`, `Competência`, `Dia da Semana`, `Dia Útil` |
| `dCargo` | Dimensão | `Cargo`, `Família`, `Salário Referência`, `Insalubre` |
| `dCentroCusto` | Dimensão | `ID Centro Custo`, `Centro de Custo`, `Tipo de Centro`, `Gestor` |
| `dColaboradores` | Dimensão | `Matrícula`, `Colaborador`, `Sexo`, `Faixa Etária`, `Escolaridade`, `Data Admissão`, `Data Desligamento`, `Tipo Desligamento`, `Motivo Desligamento`, `PCD`, `Turno` |
| `dCompetencia` | Dimensão | `Competência`, `Ano`, `Mês`, `Ano-Mês`, `Dias Úteis`, `Período Ponto` |
| `dEmpresa` | Dimensão | `Empresa` |
| `dFilial` | Dimensão | `Filial`, `UF`, `Região` |
| `fAusencias` | Fato | `Data Início`, `Data Fim`, `Tipo Ausência`, `Dias`, `Horas` |
| `fExames` | Fato | `Tipo Exame`, `Data Exame`, `Data Validade`, `Situação` |
| `fFerias` | Fato | `Início Aquisitivo`, `Fim Aquisitivo`, `Limite Concessão`, `Data Gozo`, `Situação` |
| `fFolha` | Fato | `Salário Base`, `HE 50`, `HE 100`, `Adicional Noturno`, `Insalubridade`, `Descontos`, `INSS Patronal`, `FGTS`, `Provisão Férias`, `Provisão 13º`, `Custo Total` |
| `fJornadaMensal` | Fato | `Horas Previstas`, `Horas Trabalhadas`, `Horas Extras`, `Horas Atraso`, `Horas Faltas`, `Horas Ausentes`, `Saldo Banco Horas` |
| `fMovimentos` | Fato | `Data`, `Tipo Movimento`, `Motivo`, `Salário Anterior`, `Salário Novo` |
| `fQuadroMensal` | Fato | `Ativo Início`, `Ativo Fim`, `Salário Base`, `Tempo Casa (meses)` |
| `fSolicitacoes` | Fato | `ID Solicitação`, `Data Abertura`, `Tipo`, `Dias Úteis Gestor`, `Dias Úteis RH`, `Situação`, `No Prazo`, `Etapa Atraso`, `Motivo Reprovação` |

Relacionamentos (muitos para um, filtro em uma direção):

- `dCentroCusto.ID Empresa` → `dEmpresa.ID Empresa`
- `dCentroCusto.ID Filial` → `dFilial.ID Filial`
- `dColaboradores.ID Cargo` → `dCargo.ID Cargo`
- `fQuadroMensal.Competência` → `dCompetencia.Competência`
- `fMovimentos.Competência` → `dCompetencia.Competência`
- `fJornadaMensal.Competência` → `dCompetencia.Competência`
- `fAusencias.Competência` → `dCompetencia.Competência`
- `fFolha.Competência` → `dCompetencia.Competência`
- `fSolicitacoes.Competência` → `dCompetencia.Competência`
- `fQuadroMensal.ID Centro Custo` → `dCentroCusto.ID Centro Custo`
- `fQuadroMensal.ID Colaborador` → `dColaboradores.ID Colaborador`
- `fMovimentos.ID Centro Custo` → `dCentroCusto.ID Centro Custo`
- `fMovimentos.ID Colaborador` → `dColaboradores.ID Colaborador`
- `fJornadaMensal.ID Centro Custo` → `dCentroCusto.ID Centro Custo`
- `fJornadaMensal.ID Colaborador` → `dColaboradores.ID Colaborador`
- `fAusencias.ID Centro Custo` → `dCentroCusto.ID Centro Custo`
- `fAusencias.ID Colaborador` → `dColaboradores.ID Colaborador`
- `fFolha.ID Centro Custo` → `dCentroCusto.ID Centro Custo`
- `fFolha.ID Colaborador` → `dColaboradores.ID Colaborador`
- `fFerias.ID Centro Custo` → `dCentroCusto.ID Centro Custo`
- `fFerias.ID Colaborador` → `dColaboradores.ID Colaborador`
- `fExames.ID Centro Custo` → `dCentroCusto.ID Centro Custo`
- `fExames.ID Colaborador` → `dColaboradores.ID Colaborador`
- `fSolicitacoes.ID Centro Custo` → `dCentroCusto.ID Centro Custo`
- `fSolicitacoes.ID Colaborador` → `dColaboradores.ID Colaborador`

## Medidas (68)

### 1 Quadro e Turnover

#### Quadro Ativo

Colaboradores ativos ao final da última competência no filtro ativo

```dax
Quadro Ativo =
VAR UltComp = MAX(dCompetencia[Competência])
RETURN
CALCULATE(SUM(fQuadroMensal[Ativo Fim]), dCompetencia[Competência] = UltComp)
```

Formato: `#,0`

#### Quadro Fim Mês

Soma de colaboradores ativos ao final de cada competência (uso em gráficos mensais)

```dax
Quadro Fim Mês =
SUM(fQuadroMensal[Ativo Fim])
```

Formato: `#,0`

#### Quadro Início

Colaboradores ativos no início da primeira competência no filtro ativo

```dax
Quadro Início =
VAR PrimComp = MIN(dCompetencia[Competência])
RETURN
CALCULATE(SUM(fQuadroMensal[Ativo Início]), dCompetencia[Competência] = PrimComp)
```

Formato: `#,0`

#### Admissões

Quantidade de admissões registradas no período

```dax
Admissões =
CALCULATE(COUNTROWS(fMovimentos), fMovimentos[Tipo Movimento] = "Admissão") + 0
```

Formato: `#,0`

#### Desligamentos

Total de desligamentos (voluntários e involuntários) no período

```dax
Desligamentos =
CALCULATE(COUNTROWS(fMovimentos), fMovimentos[Tipo Movimento] IN {"Desligamento voluntário", "Desligamento involuntário"}) + 0
```

Formato: `#,0`

#### Desligamentos Voluntários

Desligamentos por iniciativa do colaborador

```dax
Desligamentos Voluntários =
CALCULATE(COUNTROWS(fMovimentos), fMovimentos[Tipo Movimento] = "Desligamento voluntário") + 0
```

Formato: `#,0`

#### Desligamentos Involuntários

Desligamentos por iniciativa da empresa

```dax
Desligamentos Involuntários =
CALCULATE(COUNTROWS(fMovimentos), fMovimentos[Tipo Movimento] = "Desligamento involuntário") + 0
```

Formato: `#,0`

#### Turnover Mensal %

Taxa mensal ((admissões + desligamentos) ÷ 2) ÷ quadro no início do mês

```dax
Turnover Mensal % =
AVERAGEX(
VALUES(dCompetencia[Competência]),
VAR QI = CALCULATE(SUM(fQuadroMensal[Ativo Início]))
VAR Adm = [Admissões]
VAR Desl = [Desligamentos]
RETURN DIVIDE((Adm + Desl) / 2, QI)
)
```

Formato: `0.00%`

#### Turnover 12M %

Turnover acumulado dos últimos 12 meses até a competência selecionada

```dax
Turnover 12M % =
VAR Ult = MAX(dCompetencia[Competência])
VAR UltAno = VALUE(LEFT(Ult, 4))
VAR UltMes = VALUE(RIGHT(Ult, 2))
VAR UltIdx = UltAno * 12 + UltMes
VAR Comps12 =
FILTER(
ALL(dCompetencia),
(dCompetencia[Ano] * 12 + dCompetencia[Mês Número]) > (UltIdx - 12)
&& (dCompetencia[Ano] * 12 + dCompetencia[Mês Número]) <= UltIdx
)
RETURN
SUMX(Comps12, [Turnover Mensal %])
```

Formato: `0.0%`

#### Tempo Médio de Casa

Tempo médio de empresa (em meses) na última competência do filtro

```dax
Tempo Médio de Casa =
VAR UltComp = MAX(dCompetencia[Competência])
RETURN
CALCULATE(AVERAGE(fQuadroMensal[Tempo Casa (meses)]), dCompetencia[Competência] = UltComp, fQuadroMensal[Ativo Fim] = 1)
```

Formato: `0.0`

#### Quadro Pirâmide Fem %

Participação feminina (%) no quadro ativo por faixa etária

```dax
Quadro Pirâmide Fem % =
VAR BaseTot = CALCULATE([Quadro Ativo], ALLSELECTED(dColaboradores[Faixa Etária]), ALLSELECTED(dColaboradores[Sexo]))
VAR Fem = CALCULATE([Quadro Ativo], dColaboradores[Sexo] = "F")
RETURN -DIVIDE(Fem, BaseTot)
```

Formato: `0.0%`

#### Quadro Pirâmide Masc %

Participação masculina (%) no quadro ativo por faixa etária

```dax
Quadro Pirâmide Masc % =
VAR BaseTot = CALCULATE([Quadro Ativo], ALLSELECTED(dColaboradores[Faixa Etária]), ALLSELECTED(dColaboradores[Sexo]))
VAR Masc = CALCULATE([Quadro Ativo], dColaboradores[Sexo] = "M")
RETURN DIVIDE(Masc, BaseTot)
```

Formato: `0.0%`

### 2 Jornada e Absenteísmo

#### Horas Previstas

Total de horas previstas na jornada (dias úteis do quadro ativo)

```dax
Horas Previstas =
SUM(fJornadaMensal[Horas Previstas])
```

Formato: `#,0.0`

#### Horas Trabalhadas

Total de horas efetivamente trabalhadas no período

```dax
Horas Trabalhadas =
SUM(fJornadaMensal[Horas Trabalhadas])
```

Formato: `#,0.0`

#### Horas Ausentes

Total de horas ausentes (atestados, faltas e licenças)

```dax
Horas Ausentes =
SUM(fJornadaMensal[Horas Ausentes])
```

Formato: `#,0.0`

#### Absenteísmo %

Percentual de horas ausentes sobre as horas previstas

```dax
Absenteísmo % =
DIVIDE([Horas Ausentes], [Horas Previstas])
```

Formato: `0.00%`

#### Horas Extras

Total de horas extras (50% e 100%) realizadas

```dax
Horas Extras =
SUM(fJornadaMensal[Horas Extras])
```

Formato: `#,0.0`

#### HE %

Percentual de horas extras sobre as horas trabalhadas

```dax
HE % =
DIVIDE([Horas Extras], [Horas Trabalhadas])
```

Formato: `0.00%`

#### Horas Ausência Eventos

Soma de horas registradas nos eventos detalhados de ausência

```dax
Horas Ausência Eventos =
SUM(fAusencias[Horas])
```

Formato: `#,0.0`

### 3 Folha e Custos

#### Custo HE

Custo total com horas extras (HE 50% + HE 100%)

```dax
Custo HE =
SUM(fFolha[HE 50]) + SUM(fFolha[HE 100])
```

Formato: `"R$"\ #,0.00`

#### Custo de Folha

Custo total da folha (salários, adicionais, encargos e provisões)

```dax
Custo de Folha =
SUM(fFolha[Custo Total])
```

Formato: `"R$"\ #,0.00`

#### Encargos

Soma de INSS patronal e FGTS no período

```dax
Encargos =
SUM(fFolha[INSS Patronal]) + SUM(fFolha[FGTS])
```

Formato: `"R$"\ #,0.00`

#### Provisões

Soma das provisões de férias e 13º salário

```dax
Provisões =
SUM(fFolha[Provisão Férias]) + SUM(fFolha[Provisão 13º])
```

Formato: `"R$"\ #,0.00`

#### Custo por Colaborador

Custo médio mensal da folha por colaborador ativo

```dax
Custo por Colaborador =
DIVIDE([Custo de Folha], SUM(fQuadroMensal[Ativo Fim]))
```

Formato: `"R$"\ #,0.00`

### 4 Conformidade

#### Férias Vencidas

Quantidade de períodos aquisitivos vencidos em 31/12/2025 sem gozo

```dax
Férias Vencidas =
CALCULATE(COUNTROWS(fFerias), fFerias[Situação] = "Vencida") + 0
```

Formato: `#,0`

#### Férias a Vencer

Quantidade de férias com limite de concessão nos próximos 60 dias

```dax
Férias a Vencer =
CALCULATE(COUNTROWS(fFerias), fFerias[Situação] = "A vencer 60d") + 0
```

Formato: `#,0`

#### Férias Em Dia

Quantidade de colaboradores com férias regulares

```dax
Férias Em Dia =
CALCULATE(COUNTROWS(fFerias), fFerias[Situação] = "Em dia") + 0
```

Formato: `#,0`

#### Exames Vencidos

Quantidade de exames ocupacionais com validade expirada

```dax
Exames Vencidos =
CALCULATE(COUNTROWS(fExames), fExames[Situação] = "Vencido") + 0
```

Formato: `#,0`

#### Exames a Vencer

Quantidade de exames ocupacionais vencendo em até 90 dias

```dax
Exames a Vencer =
CALCULATE(COUNTROWS(fExames), fExames[Situação] = "A vencer 90d") + 0
```

Formato: `#,0`

#### Exames Em Dia

Quantidade de colaboradores com exame ocupacional regular

```dax
Exames Em Dia =
CALCULATE(COUNTROWS(fExames), fExames[Situação] = "Em dia") + 0
```

Formato: `#,0`

#### Exames Mar/2026

Exames ocupacionais vencendo em março/2026 (coorte de mar/2025)

```dax
Exames Mar/2026 =
CALCULATE(COUNTROWS(fExames), YEAR(fExames[Data Validade]) = 2026, MONTH(fExames[Data Validade]) = 3) + 0
```

Formato: `#,0`

#### Pendências Críticas

Indicador para tabela de pendências (1 = férias/exame vencido ou a vencer)

```dax
Pendências Críticas =
VAR FV = CALCULATE(COUNTROWS(fFerias), fFerias[Situação] IN {"Vencida", "A vencer 60d"})
VAR EX = CALCULATE(COUNTROWS(fExames), fExames[Situação] IN {"Vencido", "A vencer 90d"})
RETURN IF(FV + EX > 0, FV + EX, BLANK())
```

Formato: `#,0`

#### Tipo Pendência

Descrição da pendência crítica do colaborador

```dax
Tipo Pendência =
VAR F_V = CALCULATE(COUNTROWS(fFerias), fFerias[Situação] = "Vencida")
VAR F_AV = CALCULATE(COUNTROWS(fFerias), fFerias[Situação] = "A vencer 60d")
VAR E_V = CALCULATE(COUNTROWS(fExames), fExames[Situação] = "Vencido")
VAR E_AV = CALCULATE(COUNTROWS(fExames), fExames[Situação] = "A vencer 90d")
RETURN
SWITCH(
TRUE(),
F_V > 0, "Férias vencidas",
E_V > 0, "Exame vencido",
E_AV > 0, "Exame a vencer",
F_AV > 0, "Férias 60d",
BLANK()
)
```

#### Prazo Limite Pendência

Data limite ou validade da pendência crítica do colaborador

```dax
Prazo Limite Pendência =
VAR F_V = CALCULATE(MIN(fFerias[Limite Concessão]), fFerias[Situação] IN {"Vencida", "A vencer 60d"})
VAR E_V = CALCULATE(MIN(fExames[Data Validade]), fExames[Situação] IN {"Vencido", "A vencer 90d"})
RETURN COALESCE(F_V, E_V)
```

Formato: `dd/mm/yyyy`

### 5 Solicitações e SLA

#### Solicitações

Quantidade total de solicitações de ponto

```dax
Solicitações =
COUNTROWS(fSolicitacoes) + 0
```

Formato: `#,0`

#### Pendentes Gestor

Solicitações atualmente paradas aguardando aprovação do gestor

```dax
Pendentes Gestor =
CALCULATE(COUNTROWS(fSolicitacoes), fSolicitacoes[Situação] = "Pendente gestor") + 0
```

Formato: `#,0`

#### Pendentes RH

Solicitações atualmente paradas aguardando aprovação do RH

```dax
Pendentes RH =
CALCULATE(COUNTROWS(fSolicitacoes), fSolicitacoes[Situação] = "Pendente RH") + 0
```

Formato: `#,0`

#### Aprovadas

Solicitações aprovadas no fluxo

```dax
Aprovadas =
CALCULATE(COUNTROWS(fSolicitacoes), fSolicitacoes[Situação] = "Aprovada") + 0
```

Formato: `#,0`

#### Reprovadas

Solicitações reprovadas no fluxo

```dax
Reprovadas =
CALCULATE(COUNTROWS(fSolicitacoes), fSolicitacoes[Situação] = "Reprovada") + 0
```

Formato: `#,0`

#### % no Prazo

Percentual de solicitações concluídas/tratadas dentro do SLA (≤ 2 d gestor e ≤ 2 d RH)

```dax
% no Prazo =
DIVIDE(CALCULATE(COUNTROWS(fSolicitacoes), fSolicitacoes[No Prazo] = "sim"), [Solicitações])
```

Formato: `0.0%`

#### Solicitações Fora SLA

Quantidade de solicitações com estouro de SLA

```dax
Solicitações Fora SLA =
CALCULATE(COUNTROWS(fSolicitacoes), fSolicitacoes[No Prazo] = "não") + 0
```

Formato: `#,0`

#### Tempo Médio Gestor

Média de dias úteis na etapa do gestor

```dax
Tempo Médio Gestor =
AVERAGE(fSolicitacoes[Dias Úteis Gestor])
```

Formato: `0.0`

#### Tempo Médio RH

Média de dias úteis na etapa do RH

```dax
Tempo Médio RH =
AVERAGE(fSolicitacoes[Dias Úteis RH])
```

Formato: `0.0`

#### Tempo Médio por Etapa

Soma dos tempos médios (gestor + RH) em dias úteis

```dax
Tempo Médio por Etapa =
[Tempo Médio Gestor] + [Tempo Médio RH]
```

Formato: `0.0`

#### Fila Aberta Flag

Flag para filtrar apenas solicitações em aberto na tabela de fila atual

```dax
Fila Aberta Flag =
IF(SELECTEDVALUE(fSolicitacoes[Situação]) IN {"Pendente gestor", "Pendente RH"}, 1, BLANK())
```

Formato: `0`

### 6 Textos

#### Título Pessoas

Título dinâmico da página Visão de pessoas

```dax
Título Pessoas =
VAR AnoSel = SELECTEDVALUE(dCompetencia[Ano])
VAR AnoTxt = IF(ISBLANK(AnoSel), "2024–2025", FORMAT(AnoSel, "0"))
VAR Q = [Quadro Ativo]
VAR T = [Turnover Mensal %]
VAR F = [Custo de Folha]
RETURN
AnoTxt & " — " & FORMAT(Q, "#,0") & " ativos, turnover " & FORMAT(T, "0.0%") & "/mês e folha de R$ " & FORMAT(DIVIDE(F, 1000000), "#,0.0") & " mi"
```

#### Título Jornada

Título dinâmico da página Jornada e conformidade

```dax
Título Jornada =
"Jornada e conformidade — HE " & FORMAT([HE %], "0.0%") & ", " & FORMAT([Férias Vencidas], "#,0") & " férias e " & FORMAT([Exames Vencidos], "#,0") & " exames vencidos"
```

#### Título Solicitações

Título dinâmico da página Solicitações e SLA

```dax
Título Solicitações =
"Solicitações e SLA — " & FORMAT([% no Prazo], "0.0%") & " no prazo · " & FORMAT([Pendentes Gestor] + [Pendentes RH], "#,0") & " pendentes em aberto"
```

#### Data Atualização

Texto de competência e nota sintética do rodapé

```dax
Data Atualização =
"Competência até 12/2025 · Empresa fictícia, dados sintéticos"
```

### 7 HTML

#### Card Quadro

Card HTML de KPI do Quadro Ativo

```dax
Card Quadro =
VAR ValStr = IF(ISBLANK([Quadro Ativo]), "", FORMAT([Quadro Ativo], "#,0"))
VAR ChipCls = "kpi-chip kpi-bom"
VAR ChipTxt = FORMAT([Admissões], "#,0") & " adm"
VAR ChipLab = "vs " & FORMAT([Desligamentos], "#,0") & " desl"
VAR CtxTxt = FORMAT(DISTINCTCOUNT(dCentroCusto[ID Centro Custo]), "#,0") & " centros · " & FORMAT(DISTINCTCOUNT(dFilial[ID Filial]), "#,0") & " filiais"
VAR AlertaHtml = "<div class='kpi-alerta-texto kpi-aviso-neutro'>■ tempo médio de casa: " & FORMAT([Tempo Médio de Casa], "0.0") & " m</div>"
VAR Comps = SELECTCOLUMNS({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "M", [Value])
VAR TabM = ADDCOLUMNS(Comps, "Val", VAR MM = [M] RETURN CALCULATE([Quadro Fim Mês], ALL(dCompetencia[Mês], dCompetencia[Mês Número], dCompetencia[Ano-Mês], dCompetencia[Competência]), dCompetencia[Mês Número] = MM))
VAR Mx = MAX(1, MAXX(TabM, [Val]))
VAR MiniHtml = CONCATENATEX(TabM, VAR V = [Val] VAR H = IF(ISBLANK(V) || V <= 0, 2, MAX(2, ROUND(28 * V / Mx, 0))) RETURN "<span class='kpi-bar' style='height:" & H & "px'></span>", "", [M], ASC)
RETURN
IF(
ISBLANK(ValStr) || ValStr = "",
"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>1</span></div><span class='kpi-titulo'>QUADRO ATIVO</span></div><span class='kpi-origem'>Quadro</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>1</span></div><span class='kpi-titulo'>QUADRO ATIVO</span></div><span class='kpi-origem'>Quadro</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValStr & "</div><div class='kpi-linha-chip'><span class='" & ChipCls & "'>" & ChipTxt & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & CtxTxt & "</div>" & AlertaHtml & "</div>"
)
```

#### Card Turnover

Card HTML de KPI do Turnover Médio Mensal

```dax
Card Turnover =
VAR ValStr = IF(ISBLANK([Turnover Mensal %]), "", FORMAT([Turnover Mensal %], "0.0%"))
VAR ChipCls = IF([Turnover Mensal %] <= 0.025, "kpi-chip kpi-bom", "kpi-chip kpi-warn")
VAR ChipTxt = "12M: " & FORMAT([Turnover 12M %], "0.0%")
VAR ChipLab = "acumulado"
VAR CtxTxt = FORMAT([Desligamentos Voluntários], "#,0") & " vol. · " & FORMAT([Desligamentos Involuntários], "#,0") & " invol."
VAR AlertaHtml = "<div class='kpi-alerta-texto kpi-aviso-good'>■ Campinas: 5,8% (24) → 2,1% (25)</div>"
VAR Comps = SELECTCOLUMNS({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "M", [Value])
VAR TabM = ADDCOLUMNS(Comps, "Val", VAR MM = [M] RETURN CALCULATE([Turnover Mensal %], ALL(dCompetencia[Mês], dCompetencia[Mês Número], dCompetencia[Ano-Mês], dCompetencia[Competência]), dCompetencia[Mês Número] = MM))
VAR Mx = MAX(1, MAXX(TabM, [Val]))
VAR MiniHtml = CONCATENATEX(TabM, VAR V = [Val] VAR H = IF(ISBLANK(V) || V <= 0, 2, MAX(2, ROUND(28 * V / Mx, 0))) RETURN "<span class='kpi-bar' style='height:" & H & "px'></span>", "", [M], ASC)
RETURN
IF(
ISBLANK(ValStr) || ValStr = "",
"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>2</span></div><span class='kpi-titulo'>TURNOVER MENSAL</span></div><span class='kpi-origem'>Movim.</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>2</span></div><span class='kpi-titulo'>TURNOVER MENSAL</span></div><span class='kpi-origem'>Movim.</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValStr & "</div><div class='kpi-linha-chip'><span class='" & ChipCls & "'>" & ChipTxt & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & CtxTxt & "</div>" & AlertaHtml & "</div>"
)
```

#### Card Absenteísmo

Card HTML de KPI do Absenteísmo %

```dax
Card Absenteísmo =
VAR ValStr = IF(ISBLANK([Absenteísmo %]), "", FORMAT([Absenteísmo %], "0.0%"))
VAR ChipCls = IF([Absenteísmo %] <= 0.03, "kpi-chip kpi-bom", "kpi-chip kpi-warn")
VAR ChipTxt = FORMAT([Horas Ausentes], "#,0") & " h"
VAR ChipLab = "ausentes"
VAR CtxTxt = FORMAT([Horas Previstas], "#,0") & " h previstas"
VAR AlertaHtml = "<div class='kpi-alerta-texto kpi-aviso-warn'>! pico jun–ago no Sul (5,5%)</div>"
VAR Comps = SELECTCOLUMNS({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "M", [Value])
VAR TabM = ADDCOLUMNS(Comps, "Val", VAR MM = [M] RETURN CALCULATE([Absenteísmo %], ALL(dCompetencia[Mês], dCompetencia[Mês Número], dCompetencia[Ano-Mês], dCompetencia[Competência]), dCompetencia[Mês Número] = MM))
VAR Mx = MAX(1, MAXX(TabM, [Val]))
VAR MiniHtml = CONCATENATEX(TabM, VAR V = [Val] VAR H = IF(ISBLANK(V) || V <= 0, 2, MAX(2, ROUND(28 * V / Mx, 0))) RETURN "<span class='kpi-bar' style='height:" & H & "px'></span>", "", [M], ASC)
RETURN
IF(
ISBLANK(ValStr) || ValStr = "",
"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>3</span></div><span class='kpi-titulo'>ABSENTEÍSMO</span></div><span class='kpi-origem'>Ponto</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>3</span></div><span class='kpi-titulo'>ABSENTEÍSMO</span></div><span class='kpi-origem'>Ponto</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValStr & "</div><div class='kpi-linha-chip'><span class='" & ChipCls & "'>" & ChipTxt & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & CtxTxt & "</div>" & AlertaHtml & "</div>"
)
```

#### Card Custo HE

Card HTML de KPI do Custo de Horas Extras

```dax
Card Custo HE =
VAR ValStr = VAR C = [Custo HE] RETURN IF(ISBLANK(C), "", IF(C >= 1000000, "R$ " & FORMAT(DIVIDE(C, 1000000), "#,0.00") & " mi", "R$ " & FORMAT(DIVIDE(C, 1000), "#,0") & " mil"))
VAR ChipCls = IF([HE %] > 0.035, "kpi-chip kpi-ruim", "kpi-chip kpi-warn")
VAR ChipTxt = FORMAT([HE %], "0.0%") & " h"
VAR ChipLab = "s/ trabalhadas"
VAR CtxTxt = FORMAT([Horas Extras], "#,0") & " horas extras no filtro"
VAR AlertaHtml = "<div class='kpi-alerta-texto kpi-aviso-neg'>! dez/25 em Recife: 2,06× a média</div>"
VAR Comps = SELECTCOLUMNS({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "M", [Value])
VAR TabM = ADDCOLUMNS(Comps, "Val", VAR MM = [M] RETURN CALCULATE([Custo HE], ALL(dCompetencia[Mês], dCompetencia[Mês Número], dCompetencia[Ano-Mês], dCompetencia[Competência]), dCompetencia[Mês Número] = MM))
VAR Mx = MAX(1, MAXX(TabM, [Val]))
VAR MiniHtml = CONCATENATEX(TabM, VAR V = [Val] VAR H = IF(ISBLANK(V) || V <= 0, 2, MAX(2, ROUND(28 * V / Mx, 0))) RETURN "<span class='kpi-bar' style='height:" & H & "px'></span>", "", [M], ASC)
RETURN
IF(
ISBLANK(ValStr) || ValStr = "",
"<div class='kpi kpi-alerta'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>4</span></div><span class='kpi-titulo'>CUSTO DE HE / HE %</span></div><span class='kpi-origem'>Folha</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
"<div class='kpi kpi-alerta'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>4</span></div><span class='kpi-titulo'>CUSTO DE HE / HE %</span></div><span class='kpi-origem'>Folha</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValStr & "</div><div class='kpi-linha-chip'><span class='" & ChipCls & "'>" & ChipTxt & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & CtxTxt & "</div>" & AlertaHtml & "</div>"
)
```

#### Card Folha

Card HTML de KPI do Custo de Folha

```dax
Card Folha =
VAR ValStr = VAR F = [Custo de Folha] RETURN IF(ISBLANK(F), "", IF(F >= 1000000, "R$ " & FORMAT(DIVIDE(F, 1000000), "#,0.00") & " mi", "R$ " & FORMAT(DIVIDE(F, 1000), "#,0") & " mil"))
VAR ChipCls = "kpi-chip kpi-neutro"
VAR ChipTxt = "R$ " & FORMAT([Custo por Colaborador], "#,0")
VAR ChipLab = "por colaborador"
VAR CtxTxt = "encargos R$ " & FORMAT(DIVIDE([Encargos], 1000000), "#,0.0") & " mi"
VAR AlertaHtml = "<div class='kpi-alerta-texto kpi-aviso-neutro'>■ provisões de férias e 13º inclusas</div>"
VAR Comps = SELECTCOLUMNS({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "M", [Value])
VAR TabM = ADDCOLUMNS(Comps, "Val", VAR MM = [M] RETURN CALCULATE([Custo de Folha], ALL(dCompetencia[Mês], dCompetencia[Mês Número], dCompetencia[Ano-Mês], dCompetencia[Competência]), dCompetencia[Mês Número] = MM))
VAR Mx = MAX(1, MAXX(TabM, [Val]))
VAR MiniHtml = CONCATENATEX(TabM, VAR V = [Val] VAR H = IF(ISBLANK(V) || V <= 0, 2, MAX(2, ROUND(28 * V / Mx, 0))) RETURN "<span class='kpi-bar' style='height:" & H & "px'></span>", "", [M], ASC)
RETURN
IF(
ISBLANK(ValStr) || ValStr = "",
"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>5</span></div><span class='kpi-titulo'>CUSTO DE FOLHA</span></div><span class='kpi-origem'>Folha</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>5</span></div><span class='kpi-titulo'>CUSTO DE FOLHA</span></div><span class='kpi-origem'>Folha</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValStr & "</div><div class='kpi-linha-chip'><span class='" & ChipCls & "'>" & ChipTxt & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & CtxTxt & "</div>" & AlertaHtml & "</div>"
)
```

#### Card HE Pct

Card HTML de KPI de Horas Extras % (Pág. 2)

```dax
Card HE Pct =
VAR ValStr = IF(ISBLANK([HE %]), "", FORMAT([HE %], "0.0%"))
VAR ChipCls = IF([HE %] > 0.035, "kpi-chip kpi-ruim", "kpi-chip kpi-warn")
VAR ChipTxt = FORMAT([Horas Extras], "#,0") & " h"
VAR ChipLab = "extras"
VAR CtxTxt = "custo HE: R$ " & FORMAT(DIVIDE([Custo HE], 1000), "#,0") & " mil"
VAR AlertaHtml = "<div class='kpi-alerta-texto kpi-aviso-neg'>! pico dez em Recife (~2,06× média)</div>"
VAR Comps = SELECTCOLUMNS({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "M", [Value])
VAR TabM = ADDCOLUMNS(Comps, "Val", VAR MM = [M] RETURN CALCULATE([HE %], ALL(dCompetencia[Mês], dCompetencia[Mês Número], dCompetencia[Ano-Mês], dCompetencia[Competência]), dCompetencia[Mês Número] = MM))
VAR Mx = MAX(1, MAXX(TabM, [Val]))
VAR MiniHtml = CONCATENATEX(TabM, VAR V = [Val] VAR H = IF(ISBLANK(V) || V <= 0, 2, MAX(2, ROUND(28 * V / Mx, 0))) RETURN "<span class='kpi-bar' style='height:" & H & "px'></span>", "", [M], ASC)
RETURN
IF(
ISBLANK(ValStr) || ValStr = "",
"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>1</span></div><span class='kpi-titulo'>HORAS EXTRAS %</span></div><span class='kpi-origem'>Ponto</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>1</span></div><span class='kpi-titulo'>HORAS EXTRAS %</span></div><span class='kpi-origem'>Ponto</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValStr & "</div><div class='kpi-linha-chip'><span class='" & ChipCls & "'>" & ChipTxt & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & CtxTxt & "</div>" & AlertaHtml & "</div>"
)
```

#### Card Absenteísmo P2

Card HTML de KPI de Absenteísmo % (Pág. 2)

```dax
Card Absenteísmo P2 =
VAR ValStr = IF(ISBLANK([Absenteísmo %]), "", FORMAT([Absenteísmo %], "0.0%"))
VAR ChipCls = IF([Absenteísmo %] <= 0.03, "kpi-chip kpi-bom", "kpi-chip kpi-warn")
VAR ChipTxt = FORMAT([Horas Ausentes], "#,0") & " h"
VAR ChipLab = "ausentes"
VAR CtxTxt = FORMAT([Horas Ausência Eventos], "#,0") & " h em eventos"
VAR AlertaHtml = "<div class='kpi-alerta-texto kpi-aviso-warn'>! atestados de inverno no Sul</div>"
VAR Comps = SELECTCOLUMNS({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "M", [Value])
VAR TabM = ADDCOLUMNS(Comps, "Val", VAR MM = [M] RETURN CALCULATE([Absenteísmo %], ALL(dCompetencia[Mês], dCompetencia[Mês Número], dCompetencia[Ano-Mês], dCompetencia[Competência]), dCompetencia[Mês Número] = MM))
VAR Mx = MAX(1, MAXX(TabM, [Val]))
VAR MiniHtml = CONCATENATEX(TabM, VAR V = [Val] VAR H = IF(ISBLANK(V) || V <= 0, 2, MAX(2, ROUND(28 * V / Mx, 0))) RETURN "<span class='kpi-bar' style='height:" & H & "px'></span>", "", [M], ASC)
RETURN
IF(
ISBLANK(ValStr) || ValStr = "",
"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>2</span></div><span class='kpi-titulo'>ABSENTEÍSMO</span></div><span class='kpi-origem'>Ponto</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>2</span></div><span class='kpi-titulo'>ABSENTEÍSMO</span></div><span class='kpi-origem'>Ponto</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValStr & "</div><div class='kpi-linha-chip'><span class='" & ChipCls & "'>" & ChipTxt & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & CtxTxt & "</div>" & AlertaHtml & "</div>"
)
```

#### Card Férias Vencidas

Card HTML de KPI de Férias Vencidas (Pág. 2)

```dax
Card Férias Vencidas =
VAR ValStr = FORMAT([Férias Vencidas], "#,0") & " pend."
VAR ChipCls = "kpi-chip kpi-ruim"
VAR ChipTxt = FORMAT([Férias a Vencer], "#,0") & " a vencer"
VAR ChipLab = "em 60 dias"
VAR CtxTxt = FORMAT([Férias Em Dia], "#,0") & " colaboradores em dia"
VAR AlertaHtml = "<div class='kpi-alerta-texto kpi-aviso-neg'>! maioria em Manutenção Industrial</div>"
VAR Comps = SELECTCOLUMNS({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "M", [Value])
VAR TabM = ADDCOLUMNS(Comps, "Val", VAR MM = [M] RETURN CALCULATE([Quadro Fim Mês], ALL(dCompetencia[Mês], dCompetencia[Mês Número], dCompetencia[Ano-Mês], dCompetencia[Competência]), dCompetencia[Mês Número] = MM))
VAR Mx = MAX(1, MAXX(TabM, [Val]))
VAR MiniHtml = CONCATENATEX(TabM, VAR V = [Val] VAR H = IF(ISBLANK(V) || V <= 0, 2, MAX(2, ROUND(28 * V / Mx, 0))) RETURN "<span class='kpi-bar' style='height:" & H & "px'></span>", "", [M], ASC)
RETURN
IF(
ISBLANK(ValStr) || ValStr = "",
"<div class='kpi kpi-alerta'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>3</span></div><span class='kpi-titulo'>FÉRIAS VENCIDAS</span></div><span class='kpi-origem'>DP</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
"<div class='kpi kpi-alerta'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>3</span></div><span class='kpi-titulo'>FÉRIAS VENCIDAS</span></div><span class='kpi-origem'>DP</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValStr & "</div><div class='kpi-linha-chip'><span class='" & ChipCls & "'>" & ChipTxt & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & CtxTxt & "</div>" & AlertaHtml & "</div>"
)
```

#### Card Exames

Card HTML de KPI de Exames Ocupacionais (Pág. 2)

```dax
Card Exames =
VAR ValStr = FORMAT([Exames Vencidos], "#,0") & " venc."
VAR ChipCls = "kpi-chip kpi-warn"
VAR ChipTxt = FORMAT([Exames a Vencer], "#,0") & " a vencer"
VAR ChipLab = "em 90 dias"
VAR CtxTxt = FORMAT([Exames Mar/2026], "#,0") & " vencem em mar/2026"
VAR AlertaHtml = "<div class='kpi-alerta-texto kpi-aviso-warn'>! bloco de admissões mar/2025</div>"
VAR Comps = SELECTCOLUMNS({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "M", [Value])
VAR TabM = ADDCOLUMNS(Comps, "Val", VAR MM = [M] RETURN CALCULATE([Quadro Fim Mês], ALL(dCompetencia[Mês], dCompetencia[Mês Número], dCompetencia[Ano-Mês], dCompetencia[Competência]), dCompetencia[Mês Número] = MM))
VAR Mx = MAX(1, MAXX(TabM, [Val]))
VAR MiniHtml = CONCATENATEX(TabM, VAR V = [Val] VAR H = IF(ISBLANK(V) || V <= 0, 2, MAX(2, ROUND(28 * V / Mx, 0))) RETURN "<span class='kpi-bar' style='height:" & H & "px'></span>", "", [M], ASC)
RETURN
IF(
ISBLANK(ValStr) || ValStr = "",
"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>4</span></div><span class='kpi-titulo'>EXAMES OCUPACIONAIS</span></div><span class='kpi-origem'>SESMT</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>4</span></div><span class='kpi-titulo'>EXAMES OCUPACIONAIS</span></div><span class='kpi-origem'>SESMT</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValStr & "</div><div class='kpi-linha-chip'><span class='" & ChipCls & "'>" & ChipTxt & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & CtxTxt & "</div>" & AlertaHtml & "</div>"
)
```

#### Card Solicitações

Card HTML de KPI Total de Solicitações (Pág. 3)

```dax
Card Solicitações =
VAR ValStr = FORMAT([Solicitações], "#,0")
VAR ChipCls = "kpi-chip kpi-neutro"
VAR ChipTxt = FORMAT([Pendentes Gestor] + [Pendentes RH], "#,0") & " abertas"
VAR ChipLab = "agora"
VAR CtxTxt = FORMAT([Aprovadas], "#,0") & " aprov. · " & FORMAT([Reprovadas], "#,0") & " reprov."
VAR AlertaHtml = "<div class='kpi-alerta-texto kpi-aviso-neutro'>■ marcações e abonos 2024–2025</div>"
VAR Comps = SELECTCOLUMNS({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "M", [Value])
VAR TabM = ADDCOLUMNS(Comps, "Val", VAR MM = [M] RETURN CALCULATE([Solicitações], ALL(dCompetencia[Mês], dCompetencia[Mês Número], dCompetencia[Ano-Mês], dCompetencia[Competência]), dCompetencia[Mês Número] = MM))
VAR Mx = MAX(1, MAXX(TabM, [Val]))
VAR MiniHtml = CONCATENATEX(TabM, VAR V = [Val] VAR H = IF(ISBLANK(V) || V <= 0, 2, MAX(2, ROUND(28 * V / Mx, 0))) RETURN "<span class='kpi-bar' style='height:" & H & "px'></span>", "", [M], ASC)
RETURN
IF(
ISBLANK(ValStr) || ValStr = "",
"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>1</span></div><span class='kpi-titulo'>SOLICITAÇÕES</span></div><span class='kpi-origem'>Ponto</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>1</span></div><span class='kpi-titulo'>SOLICITAÇÕES</span></div><span class='kpi-origem'>Ponto</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValStr & "</div><div class='kpi-linha-chip'><span class='" & ChipCls & "'>" & ChipTxt & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & CtxTxt & "</div>" & AlertaHtml & "</div>"
)
```

#### Card Pendente Gestor

Card HTML de KPI Pendentes do Gestor (Pág. 3)

```dax
Card Pendente Gestor =
VAR ValStr = FORMAT([Pendentes Gestor], "#,0")
VAR ChipCls = "kpi-chip kpi-ruim"
VAR ChipTxt = FORMAT(DIVIDE([Pendentes Gestor], [Pendentes Gestor] + [Pendentes RH]), "0%")
VAR ChipLab = "da fila aberta"
VAR CtxTxt = "tempo médio gestor: " & FORMAT([Tempo Médio Gestor], "0.0") & " d"
VAR AlertaHtml = "<div class='kpi-alerta-texto kpi-aviso-neg'>! ~71% dos atrasos nesta etapa</div>"
VAR Comps = SELECTCOLUMNS({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "M", [Value])
VAR TabM = ADDCOLUMNS(Comps, "Val", VAR MM = [M] RETURN CALCULATE([Pendentes Gestor], ALL(dCompetencia[Mês], dCompetencia[Mês Número], dCompetencia[Ano-Mês], dCompetencia[Competência]), dCompetencia[Mês Número] = MM))
VAR Mx = MAX(1, MAXX(TabM, [Val]))
VAR MiniHtml = CONCATENATEX(TabM, VAR V = [Val] VAR H = IF(ISBLANK(V) || V <= 0, 2, MAX(2, ROUND(28 * V / Mx, 0))) RETURN "<span class='kpi-bar' style='height:" & H & "px'></span>", "", [M], ASC)
RETURN
IF(
ISBLANK(ValStr) || ValStr = "",
"<div class='kpi kpi-alerta'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>2</span></div><span class='kpi-titulo'>PENDENTE GESTOR</span></div><span class='kpi-origem'>Fila</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
"<div class='kpi kpi-alerta'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>2</span></div><span class='kpi-titulo'>PENDENTE GESTOR</span></div><span class='kpi-origem'>Fila</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValStr & "</div><div class='kpi-linha-chip'><span class='" & ChipCls & "'>" & ChipTxt & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & CtxTxt & "</div>" & AlertaHtml & "</div>"
)
```

#### Card Pendente RH

Card HTML de KPI Pendentes do RH (Pág. 3)

```dax
Card Pendente RH =
VAR ValStr = FORMAT([Pendentes RH], "#,0")
VAR ChipCls = "kpi-chip kpi-bom"
VAR ChipTxt = FORMAT(DIVIDE([Pendentes RH], [Pendentes Gestor] + [Pendentes RH]), "0%")
VAR ChipLab = "da fila aberta"
VAR CtxTxt = "tempo médio RH: " & FORMAT([Tempo Médio RH], "0.0") & " d"
VAR AlertaHtml = "<div class='kpi-alerta-texto kpi-aviso-good'>■ etapa dentro do SLA (≤ 2 d)</div>"
VAR Comps = SELECTCOLUMNS({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "M", [Value])
VAR TabM = ADDCOLUMNS(Comps, "Val", VAR MM = [M] RETURN CALCULATE([Pendentes RH], ALL(dCompetencia[Mês], dCompetencia[Mês Número], dCompetencia[Ano-Mês], dCompetencia[Competência]), dCompetencia[Mês Número] = MM))
VAR Mx = MAX(1, MAXX(TabM, [Val]))
VAR MiniHtml = CONCATENATEX(TabM, VAR V = [Val] VAR H = IF(ISBLANK(V) || V <= 0, 2, MAX(2, ROUND(28 * V / Mx, 0))) RETURN "<span class='kpi-bar' style='height:" & H & "px'></span>", "", [M], ASC)
RETURN
IF(
ISBLANK(ValStr) || ValStr = "",
"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>3</span></div><span class='kpi-titulo'>PENDENTE RH</span></div><span class='kpi-origem'>Fila</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>3</span></div><span class='kpi-titulo'>PENDENTE RH</span></div><span class='kpi-origem'>Fila</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValStr & "</div><div class='kpi-linha-chip'><span class='" & ChipCls & "'>" & ChipTxt & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & CtxTxt & "</div>" & AlertaHtml & "</div>"
)
```

#### Card SLA

Card HTML de KPI % no Prazo (Pág. 3)

```dax
Card SLA =
VAR ValStr = IF(ISBLANK([% no Prazo]), "", FORMAT([% no Prazo], "0.0%"))
VAR ChipCls = IF([% no Prazo] >= 0.85, "kpi-chip kpi-bom", "kpi-chip kpi-warn")
VAR ChipTxt = FORMAT([Solicitações Fora SLA], "#,0") & " fora"
VAR ChipLab = "do SLA"
VAR CtxTxt = "SLA: 2 d úteis gestor + 2 d RH"
VAR AlertaHtml = "<div class='kpi-alerta-texto kpi-aviso-warn'>! abonos atrasam 2× mais</div>"
VAR Comps = SELECTCOLUMNS({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "M", [Value])
VAR TabM = ADDCOLUMNS(Comps, "Val", VAR MM = [M] RETURN CALCULATE([% no Prazo], ALL(dCompetencia[Mês], dCompetencia[Mês Número], dCompetencia[Ano-Mês], dCompetencia[Competência]), dCompetencia[Mês Número] = MM))
VAR Mx = MAX(1, MAXX(TabM, [Val]))
VAR MiniHtml = CONCATENATEX(TabM, VAR V = [Val] VAR H = IF(ISBLANK(V) || V <= 0, 2, MAX(2, ROUND(28 * V / Mx, 0))) RETURN "<span class='kpi-bar' style='height:" & H & "px'></span>", "", [M], ASC)
RETURN
IF(
ISBLANK(ValStr) || ValStr = "",
"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>4</span></div><span class='kpi-titulo'>% NO PRAZO (SLA)</span></div><span class='kpi-origem'>SLA</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>4</span></div><span class='kpi-titulo'>% NO PRAZO (SLA)</span></div><span class='kpi-origem'>SLA</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValStr & "</div><div class='kpi-linha-chip'><span class='" & ChipCls & "'>" & ChipTxt & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & CtxTxt & "</div>" & AlertaHtml & "</div>"
)
```

#### Card Aprovadas

Card HTML de KPI Taxa de Aprovação (Pág. 3)

```dax
Card Aprovadas =
VAR ValStr = VAR Fin = [Aprovadas] + [Reprovadas] RETURN IF(Fin = 0, "", FORMAT(DIVIDE([Aprovadas], Fin), "0.0%"))
VAR ChipCls = "kpi-chip kpi-bom"
VAR ChipTxt = FORMAT([Aprovadas], "#,0") & " ok"
VAR ChipLab = "aprovadas"
VAR CtxTxt = FORMAT([Reprovadas], "#,0") & " reprovadas no filtro"
VAR AlertaHtml = "<div class='kpi-alerta-texto kpi-aviso-neutro'>■ líder reprov.: sem comprovante</div>"
VAR Comps = SELECTCOLUMNS({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "M", [Value])
VAR TabM = ADDCOLUMNS(Comps, "Val", VAR MM = [M] RETURN CALCULATE([Aprovadas], ALL(dCompetencia[Mês], dCompetencia[Mês Número], dCompetencia[Ano-Mês], dCompetencia[Competência]), dCompetencia[Mês Número] = MM))
VAR Mx = MAX(1, MAXX(TabM, [Val]))
VAR MiniHtml = CONCATENATEX(TabM, VAR V = [Val] VAR H = IF(ISBLANK(V) || V <= 0, 2, MAX(2, ROUND(28 * V / Mx, 0))) RETURN "<span class='kpi-bar' style='height:" & H & "px'></span>", "", [M], ASC)
RETURN
IF(
ISBLANK(ValStr) || ValStr = "",
"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>5</span></div><span class='kpi-titulo'>TAXA DE APROVAÇÃO</span></div><span class='kpi-origem'>SLA</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>5</span></div><span class='kpi-titulo'>TAXA DE APROVAÇÃO</span></div><span class='kpi-origem'>SLA</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValStr & "</div><div class='kpi-linha-chip'><span class='" & ChipCls & "'>" & ChipTxt & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & CtxTxt & "</div>" & AlertaHtml & "</div>"
)
```

#### Barra Lateral HTML Pág1

Barra lateral 272×1080 com Página 1 ativa

```dax
Barra Lateral HTML Pág1 =
VAR DataTexto = [Data Atualização]
RETURN
"<div class='sidebar-container'><div class='side-logo'><div class='side-logo-icon'>H</div><div class='side-logo-text'><span class='side-logo-nome'>Horizonte</span><span class='side-logo-sub'>Facilities · fictícia</span></div></div><div class='side-btn-recolher'><div class='side-btn-icon'><div class='side-btn-div'></div><span class='side-btn-arrow'>‹</span></div></div><div class='side-sec-paginas'>PÁGINAS</div><div class='side-item side-item-ativo' style='top:114px;'><div class='side-icon-grade'><span></span><span></span><span></span><span></span></div><span class='side-item-label'>Visão de pessoas</span></div><div class='side-item' style='top:160px;'><div class='side-icon-linhas'><span></span><span></span><span></span></div><span class='side-item-label'>Jornada e conformidade</span></div><div class='side-item' style='top:206px;'><div class='side-icon-linhas'><span></span><span></span><span></span></div><span class='side-item-label'>Solicitações e SLA</span></div><div class='side-sec-filtros' style='top:270px;'>FILTROS</div><div class='side-label-filtro' style='top:296px;'>ANO</div><div class='side-label-filtro' style='top:366px;'>COMPETÊNCIA</div><div class='side-label-filtro' style='top:436px;'>EMPRESA</div><div class='side-label-filtro' style='top:506px;'>FILIAL</div><div class='side-label-filtro' style='top:576px;'>CENTRO DE CUSTO</div><div class='side-btn-limpar' style='top:656px;'><span class='side-icon-limpar'>⟲</span><span class='side-label-limpar'>Limpar filtros</span></div><div class='side-rodape'><div class='side-rodape-data'>" & DataTexto & "</div><div class='side-rodape-sub'>Horizonte Facilities · fictícia</div><div class='side-rodape-assina'>Henry Santos | Power BI & Data Design</div></div></div>"
```

#### Barra Lateral HTML Pág2

Barra lateral 272×1080 com Página 2 ativa

```dax
Barra Lateral HTML Pág2 =
VAR DataTexto = [Data Atualização]
RETURN
"<div class='sidebar-container'><div class='side-logo'><div class='side-logo-icon'>H</div><div class='side-logo-text'><span class='side-logo-nome'>Horizonte</span><span class='side-logo-sub'>Facilities · fictícia</span></div></div><div class='side-btn-recolher'><div class='side-btn-icon'><div class='side-btn-div'></div><span class='side-btn-arrow'>‹</span></div></div><div class='side-sec-paginas'>PÁGINAS</div><div class='side-item' style='top:114px;'><div class='side-icon-grade'><span></span><span></span><span></span><span></span></div><span class='side-item-label'>Visão de pessoas</span></div><div class='side-item side-item-ativo' style='top:160px;'><div class='side-icon-linhas'><span></span><span></span><span></span></div><span class='side-item-label'>Jornada e conformidade</span></div><div class='side-item' style='top:206px;'><div class='side-icon-linhas'><span></span><span></span><span></span></div><span class='side-item-label'>Solicitações e SLA</span></div><div class='side-sec-filtros' style='top:270px;'>FILTROS</div><div class='side-label-filtro' style='top:296px;'>ANO</div><div class='side-label-filtro' style='top:366px;'>COMPETÊNCIA</div><div class='side-label-filtro' style='top:436px;'>EMPRESA</div><div class='side-label-filtro' style='top:506px;'>FILIAL</div><div class='side-label-filtro' style='top:576px;'>CENTRO DE CUSTO</div><div class='side-btn-limpar' style='top:656px;'><span class='side-icon-limpar'>⟲</span><span class='side-label-limpar'>Limpar filtros</span></div><div class='side-rodape'><div class='side-rodape-data'>" & DataTexto & "</div><div class='side-rodape-sub'>Horizonte Facilities · fictícia</div><div class='side-rodape-assina'>Henry Santos | Power BI & Data Design</div></div></div>"
```

#### Barra Lateral HTML Pág3

Barra lateral 272×1080 com Página 3 ativa

```dax
Barra Lateral HTML Pág3 =
VAR DataTexto = [Data Atualização]
RETURN
"<div class='sidebar-container'><div class='side-logo'><div class='side-logo-icon'>H</div><div class='side-logo-text'><span class='side-logo-nome'>Horizonte</span><span class='side-logo-sub'>Facilities · fictícia</span></div></div><div class='side-btn-recolher'><div class='side-btn-icon'><div class='side-btn-div'></div><span class='side-btn-arrow'>‹</span></div></div><div class='side-sec-paginas'>PÁGINAS</div><div class='side-item' style='top:114px;'><div class='side-icon-grade'><span></span><span></span><span></span><span></span></div><span class='side-item-label'>Visão de pessoas</span></div><div class='side-item' style='top:160px;'><div class='side-icon-linhas'><span></span><span></span><span></span></div><span class='side-item-label'>Jornada e conformidade</span></div><div class='side-item side-item-ativo' style='top:206px;'><div class='side-icon-linhas'><span></span><span></span><span></span></div><span class='side-item-label'>Solicitações e SLA</span></div><div class='side-sec-filtros' style='top:270px;'>FILTROS</div><div class='side-label-filtro' style='top:296px;'>ANO</div><div class='side-label-filtro' style='top:366px;'>COMPETÊNCIA</div><div class='side-label-filtro' style='top:436px;'>EMPRESA</div><div class='side-label-filtro' style='top:506px;'>FILIAL</div><div class='side-label-filtro' style='top:576px;'>CENTRO DE CUSTO</div><div class='side-btn-limpar' style='top:656px;'><span class='side-icon-limpar'>⟲</span><span class='side-label-limpar'>Limpar filtros</span></div><div class='side-rodape'><div class='side-rodape-data'>" & DataTexto & "</div><div class='side-rodape-sub'>Horizonte Facilities · fictícia</div><div class='side-rodape-assina'>Henry Santos | Power BI & Data Design</div></div></div>"
```

#### Trilho HTML

Trilho estreito retrátil 64×1080

```dax
Trilho HTML =
VAR F_Ano = IF(ISFILTERED(dCompetencia[Ano]), 1, 0)
VAR F_Comp = IF(ISFILTERED(dCompetencia[Ano-Mês]) || ISFILTERED(dCompetencia[Competência]), 1, 0)
VAR F_Emp = IF(ISFILTERED(dEmpresa[Empresa]), 1, 0)
VAR F_Fil = IF(ISFILTERED(dFilial[Filial]), 1, 0)
VAR F_CC = IF(ISFILTERED(dCentroCusto[Centro de Custo]), 1, 0)
VAR QtdFiltros = F_Ano + F_Comp + F_Emp + F_Fil + F_CC
VAR BadgeHtml = IF(QtdFiltros > 0, "<span class='trilho-badge'>" & QtdFiltros & "</span>", "")
RETURN
"<div class='trilho-container'><div class='trilho-btn-expandir'><div class='side-btn-icon'><div class='side-btn-div-dir'></div><span class='side-btn-arrow-dir'>›</span></div></div><div class='trilho-item trilho-item-ativo' style='top:114px;'><div class='side-icon-grade'><span></span><span></span><span></span><span></span></div></div><div class='trilho-item' style='top:160px;'><div class='side-icon-linhas'><span></span><span></span><span></span></div></div><div class='trilho-item' style='top:206px;'><div class='side-icon-linhas'><span></span><span></span><span></span></div></div><div class='trilho-item' style='top:266px;'><div class='trilho-icon-funil'><span class='funil-l1'></span><span class='funil-l2'></span><span class='funil-l3'></span></div>" & BadgeHtml & "</div><div class='trilho-item trilho-btn-limpar' style='top:318px;'><span class='trilho-icon-limpar'>⟲</span></div></div>"
```

#### Cabeçalho HTML

Cabeçalho superior fino 1856×60 para estado recolhido

```dax
Cabeçalho HTML =
VAR AnoSel = SELECTEDVALUE(dCompetencia[Ano])
VAR AnoTxt = IF(NOT ISBLANK(AnoSel), "Ano: " & AnoSel, "Ano: todos")
VAR AnoCls = IF(NOT ISBLANK(AnoSel), "header-chip header-chip-ativo", "header-chip")
VAR CompSel = SELECTEDVALUE(dCompetencia[Ano-Mês])
VAR CompTxt = IF(NOT ISBLANK(CompSel), "Comp.: " & CompSel, "Comp.: todas")
VAR CompCls = IF(NOT ISBLANK(CompSel), "header-chip header-chip-ativo", "header-chip")
VAR EmpSel = SELECTEDVALUE(dEmpresa[Empresa])
VAR EmpTxt = IF(NOT ISBLANK(EmpSel), "Empresa: " & EmpSel, "Empresa: todas")
VAR EmpCls = IF(NOT ISBLANK(EmpSel), "header-chip header-chip-ativo", "header-chip")
VAR FilSel = SELECTEDVALUE(dFilial[Filial])
VAR FilTxt = IF(NOT ISBLANK(FilSel), "Filial: " & FilSel, "Filial: todas")
VAR FilCls = IF(NOT ISBLANK(FilSel), "header-chip header-chip-ativo", "header-chip")
VAR DataTexto = [Data Atualização]
RETURN
"<div class='header-container'><div class='header-logo'><div class='header-logo-icon'>H</div><div class='header-logo-text'><span class='header-logo-nome'>Horizonte</span><span class='header-logo-sub'>Facilities · fictícia</span></div></div><div class='header-espaco-vazio'></div><div class='header-chips'><span class='" & AnoCls & "'>" & AnoTxt & "</span><span class='" & CompCls & "'>" & CompTxt & "</span><span class='" & EmpCls & "'>" & EmpTxt & "</span><span class='" & FilCls & "'>" & FilTxt & "</span><span class='header-data'>" & DataTexto & "</span></div></div>"
```
