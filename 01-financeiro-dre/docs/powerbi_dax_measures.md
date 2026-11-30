# Modelo e medidas DAX — Projeto 1 (Financeiro e DRE)

> Gerado automaticamente por `powerbi/tools/gerar_doc_medidas.py` a partir do modelo TMDL. Empresa fictícia, dados sintéticos.

## Como usar

1. Abra `powerbi/FinanceiroDRE.pbip` no Power BI Desktop.
2. Se a pasta do projeto for outra, ajuste o parâmetro `pPastaDados` (Transformar dados > Editar parâmetros) para a pasta `dados/csv`.
3. Clique em Atualizar. Use `dCalendario[Ano]` como filtro de página (padrão 2025): as medidas de ano anterior e de recebíveis dependem do contexto de datas.

## Modelo estrela

```text
dCalendario ──< fLancamentos >── dPlanoContas        fTitulos  (sem relacionamento: recebíveis por data de referência)
dCalendario ──< fOrcamento   >── dPlanoContas        dDRE      (linhas da matriz da DRE, desconectada)
dCentroCusto ─< fLancamentos / fOrcamento           dAging    (faixas de atraso, desconectada)
```

| Tabela | Tipo | Colunas |
|---|---|---|
| `dAging` | Apoio (desconectada) | `Faixa`, `Ordem`, `Dias Mín`, `Dias Máx` |
| `dCalendario` | Dimensão | `Data`, `Ano`, `Trimestre`, `Mês Número`, `Mês`, `Ano-Mês`, `Dia da Semana` |
| `dCentroCusto` | Dimensão | `Centro de Custo` |
| `dDRE` | Apoio (desconectada) | `Linha DRE`, `Ordem`, `Tipo` |
| `dPlanoContas` | Dimensão | `Conta`, `Grupo DRE`, `Linha DRE`, `Ordem`, `Natureza` |
| `fLancamentos` | Fato | `ID Lançamento`, `Data`, `Valor`, `Histórico`, `Documento` |
| `fOrcamento` | Fato | `Ano-Mês`, `Valor Orçado`, `Data` |
| `fTitulos` | Fato | `ID Título`, `Tipo`, `Parceiro`, `Emissão`, `Vencimento`, `Pagamento`, `Valor`, `Status` |

Relacionamentos (muitos para um, filtro em uma direção):

- `fLancamentos.ID Conta` → `dPlanoContas.ID Conta`
- `fLancamentos.ID CC` → `dCentroCusto.ID CC`
- `fLancamentos.Data` → `dCalendario.Data`
- `fOrcamento.ID Conta` → `dPlanoContas.ID Conta`
- `fOrcamento.ID CC` → `dCentroCusto.ID CC`
- `fOrcamento.Data` → `dCalendario.Data`

Convenção de sinal: receitas positivas; deduções, custos e despesas **negativos** em `fLancamentos[Valor]` e `fOrcamento[Valor Orçado]`. Desvios: favorável = positivo, `(real − orçado) / ABS(orçado)`.

## Medidas (69)

### 1 Resultado

#### Receita Bruta

Faturamento bruto operacional das vendas

```dax
Receita Bruta =
CALCULATE(SUM(fLancamentos[Valor]), dPlanoContas[Linha DRE] = "Receita Bruta")
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Deduções

Deduções sobre a receita bruta (impostos sobre vendas e devoluções)

```dax
Deduções =
CALCULATE(SUM(fLancamentos[Valor]), dPlanoContas[Linha DRE] = "(−) Deduções")
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Receita Líquida

Receita líquida de vendas (Receita Bruta + Deduções)

```dax
Receita Líquida =
[Receita Bruta] + [Deduções]
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### CMV

Custo das mercadorias vendidas (matéria-prima, embalagem, mão de obra e custos fabris)

```dax
CMV =
CALCULATE(SUM(fLancamentos[Valor]), dPlanoContas[Linha DRE] = "(−) CMV")
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Lucro Bruto

Lucro bruto operacional (Receita Líquida + CMV)

```dax
Lucro Bruto =
[Receita Líquida] + [CMV]
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Despesas de Venda

Despesas variáveis de venda (fretes, comissões e verbas comerciais)

```dax
Despesas de Venda =
CALCULATE(SUM(fLancamentos[Valor]), dPlanoContas[Linha DRE] = "(−) Despesas de Venda")
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Margem de Contribuição

Margem de contribuição (Lucro Bruto + Despesas de Venda)

```dax
Margem de Contribuição =
[Lucro Bruto] + [Despesas de Venda]
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Despesas Fixas

Despesas fixas e operacionais por centro de custo

```dax
Despesas Fixas =
CALCULATE(SUM(fLancamentos[Valor]), dPlanoContas[Linha DRE] = "(−) Despesas Fixas")
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### EBITDA

Lucro antes de juros, impostos, depreciação e amortização

```dax
EBITDA =
[Lucro Bruto] + [Despesas de Venda] + [Despesas Fixas]
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Depreciação e Financeiro

Resultado financeiro líquido e quota de depreciação

```dax
Depreciação e Financeiro =
CALCULATE(SUM(fLancamentos[Valor]), dPlanoContas[Linha DRE] = "(−) Depreciação e Financeiro")
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### IR/CSLL

Provisão de tributos sobre o lucro (IRPJ e CSLL)

```dax
IR/CSLL =
CALCULATE(SUM(fLancamentos[Valor]), dPlanoContas[Linha DRE] = "(−) IR/CSLL")
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Lucro Líquido

Lucro líquido do exercício (EBITDA + Depreciação e Financeiro + IR/CSLL)

```dax
Lucro Líquido =
[EBITDA] + [Depreciação e Financeiro] + [IR/CSLL]
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Despesa Total

Total de custos e despesas do período em valor positivo

```dax
Despesa Total =
-([CMV] + [Despesas de Venda] + [Despesas Fixas] + [Depreciação e Financeiro] + [IR/CSLL])
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Despesas Operacionais

Total de despesas comerciais e fixas em valor positivo

```dax
Despesas Operacionais =
-([Despesas de Venda] + [Despesas Fixas])
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

### 2 Margens

#### Margem Bruta %

Margem bruta percentual sobre a Receita Líquida

```dax
Margem Bruta % =
DIVIDE([Lucro Bruto], [Receita Líquida])
```

Formato: `0.0%;-0.0%;0.0%`

#### EBITDA %

Margem EBITDA percentual sobre a Receita Líquida

```dax
EBITDA % =
DIVIDE([EBITDA], [Receita Líquida])
```

Formato: `0.0%;-0.0%;0.0%`

#### Margem Líquida %

Margem líquida percentual sobre a Receita Líquida

```dax
Margem Líquida % =
DIVIDE([Lucro Líquido], [Receita Líquida])
```

Formato: `0.0%;-0.0%;0.0%`

### 3 Orçado

#### Receita Bruta Orçada

Faturamento bruto orçado

```dax
Receita Bruta Orçada =
CALCULATE(SUM(fOrcamento[Valor Orçado]), dPlanoContas[Linha DRE] = "Receita Bruta")
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Deduções Orçadas

Deduções sobre vendas orçadas (impostos e devoluções)

```dax
Deduções Orçadas =
CALCULATE(SUM(fOrcamento[Valor Orçado]), dPlanoContas[Linha DRE] = "(−) Deduções")
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Receita Líquida Orçada

Receita líquida orçada (Receita Bruta Orçada + Deduções Orçadas)

```dax
Receita Líquida Orçada =
[Receita Bruta Orçada] + [Deduções Orçadas]
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### CMV Orçado

Custo das mercadorias vendidas orçado

```dax
CMV Orçado =
CALCULATE(SUM(fOrcamento[Valor Orçado]), dPlanoContas[Linha DRE] = "(−) CMV")
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Lucro Bruto Orçado

Lucro bruto orçado (Receita Líquida Orçada + CMV Orçado)

```dax
Lucro Bruto Orçado =
[Receita Líquida Orçada] + [CMV Orçado]
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Despesas de Venda Orçadas

Despesas variáveis de venda orçadas

```dax
Despesas de Venda Orçadas =
CALCULATE(SUM(fOrcamento[Valor Orçado]), dPlanoContas[Linha DRE] = "(−) Despesas de Venda")
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Despesas Fixas Orçadas

Despesas fixas e operacionais orçadas

```dax
Despesas Fixas Orçadas =
CALCULATE(SUM(fOrcamento[Valor Orçado]), dPlanoContas[Linha DRE] = "(−) Despesas Fixas")
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### EBITDA Orçado

EBITDA orçado (Lucro Bruto + Despesas Venda + Despesas Fixas orçados)

```dax
EBITDA Orçado =
[Lucro Bruto Orçado] + [Despesas de Venda Orçadas] + [Despesas Fixas Orçadas]
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Depreciação e Financeiro Orçados

Resultado financeiro líquido e depreciação orçados

```dax
Depreciação e Financeiro Orçados =
CALCULATE(SUM(fOrcamento[Valor Orçado]), dPlanoContas[Linha DRE] = "(−) Depreciação e Financeiro")
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### IR/CSLL Orçado

Provisão de IRPJ e CSLL orçada

```dax
IR/CSLL Orçado =
CALCULATE(SUM(fOrcamento[Valor Orçado]), dPlanoContas[Linha DRE] = "(−) IR/CSLL")
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Lucro Líquido Orçado

Lucro líquido orçado final do período

```dax
Lucro Líquido Orçado =
[EBITDA Orçado] + [Depreciação e Financeiro Orçados] + [IR/CSLL Orçado]
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Receita Líquida vs Orçado %

Desvio percentual da Receita Líquida em relação à meta orçada

```dax
Receita Líquida vs Orçado % =
DIVIDE([Receita Líquida] - [Receita Líquida Orçada], ABS([Receita Líquida Orçada]))
```

Formato: `0.0%;-0.0%;0.0%`

### 4 Tempo

#### Receita Líquida Ano Anterior

Receita líquida realizada no mesmo período do ano anterior

```dax
Receita Líquida Ano Anterior =
CALCULATE([Receita Líquida], SAMEPERIODLASTYEAR(dCalendario[Data]))
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Receita Líquida YoY %

Variação percentual anual (YoY) da Receita Líquida

```dax
Receita Líquida YoY % =
DIVIDE([Receita Líquida] - [Receita Líquida Ano Anterior], ABS([Receita Líquida Ano Anterior]))
```

Formato: `0.0%;-0.0%;0.0%`

#### Receita Líquida Mês Anterior

Receita líquida realizada no mês imediatamente anterior

```dax
Receita Líquida Mês Anterior =
CALCULATE([Receita Líquida], DATEADD(dCalendario[Data], -1, MONTH))
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Receita Líquida MoM %

Variação percentual mensal (MoM) da Receita Líquida

```dax
Receita Líquida MoM % =
DIVIDE([Receita Líquida] - [Receita Líquida Mês Anterior], ABS([Receita Líquida Mês Anterior]))
```

Formato: `0.0%;-0.0%;0.0%`

#### Receita Líquida YTD

Receita líquida acumulada no ano até a data (YTD)

```dax
Receita Líquida YTD =
TOTALYTD([Receita Líquida], dCalendario[Data])
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### EBITDA Ano Anterior

EBITDA realizado no mesmo período do ano anterior

```dax
EBITDA Ano Anterior =
CALCULATE([EBITDA], SAMEPERIODLASTYEAR(dCalendario[Data]))
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### EBITDA YoY %

Variação percentual anual (YoY) do EBITDA

```dax
EBITDA YoY % =
DIVIDE([EBITDA] - [EBITDA Ano Anterior], ABS([EBITDA Ano Anterior]))
```

Formato: `0.0%;-0.0%;0.0%`

#### Lucro Líquido Ano Anterior

Lucro líquido realizado no mesmo período do ano anterior

```dax
Lucro Líquido Ano Anterior =
CALCULATE([Lucro Líquido], SAMEPERIODLASTYEAR(dCalendario[Data]))
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Lucro Líquido YoY %

Variação percentual anual (YoY) do Lucro Líquido

```dax
Lucro Líquido YoY % =
DIVIDE([Lucro Líquido] - [Lucro Líquido Ano Anterior], ABS([Lucro Líquido Ano Anterior]))
```

Formato: `0.0%;-0.0%;0.0%`

#### Margem Bruta Ano Anterior

Margem bruta percentual no mesmo período do ano anterior

```dax
Margem Bruta Ano Anterior =
DIVIDE(CALCULATE([Lucro Bruto], SAMEPERIODLASTYEAR(dCalendario[Data])), [Receita Líquida Ano Anterior])
```

Formato: `0.0%;-0.0%;0.0%`

#### Margem Bruta Var p.p.

Variação da margem bruta em pontos percentuais contra o ano anterior

```dax
Margem Bruta Var p.p. =
([Margem Bruta %] - [Margem Bruta Ano Anterior]) * 100
```

Formato: `+0.0" p.p.";-0.0" p.p.";0.0" p.p."`

### 5 DRE

#### Valor DRE

Valor realizado dinâmico conforme a linha da estrutura DRE selecionada

```dax
Valor DRE =
VAR Linha = SELECTEDVALUE(dDRE[Linha DRE])
RETURN
	SWITCH(
		Linha,
		"Receita Bruta", [Receita Bruta],
		"(−) Deduções", [Deduções],
		"Receita Líquida", [Receita Líquida],
		"(−) CMV", [CMV],
		"Lucro Bruto", [Lucro Bruto],
		"(−) Despesas de Venda", [Despesas de Venda],
		"(−) Despesas Fixas", [Despesas Fixas],
		"EBITDA", [EBITDA],
		"(−) Depreciação e Financeiro", [Depreciação e Financeiro],
		"(−) IR/CSLL", [IR/CSLL],
		"Lucro Líquido", [Lucro Líquido],
		[Receita Líquida]
	)
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Valor DRE Orçado

Valor orçado dinâmico conforme a linha da estrutura DRE selecionada

```dax
Valor DRE Orçado =
VAR Linha = SELECTEDVALUE(dDRE[Linha DRE])
RETURN
	SWITCH(
		Linha,
		"Receita Bruta", [Receita Bruta Orçada],
		"(−) Deduções", [Deduções Orçadas],
		"Receita Líquida", [Receita Líquida Orçada],
		"(−) CMV", [CMV Orçado],
		"Lucro Bruto", [Lucro Bruto Orçado],
		"(−) Despesas de Venda", [Despesas de Venda Orçadas],
		"(−) Despesas Fixas", [Despesas Fixas Orçadas],
		"EBITDA", [EBITDA Orçado],
		"(−) Depreciação e Financeiro", [Depreciação e Financeiro Orçados],
		"(−) IR/CSLL", [IR/CSLL Orçado],
		"Lucro Líquido", [Lucro Líquido Orçado],
		[Receita Líquida Orçada]
	)
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Valor DRE Ano Anterior

Valor dinâmico da DRE no mesmo período do ano anterior

```dax
Valor DRE Ano Anterior =
CALCULATE([Valor DRE], SAMEPERIODLASTYEAR(dCalendario[Data]))
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### % AV

Análise vertical (percentual sobre a Receita Líquida)

```dax
% AV =
DIVIDE(ABS([Valor DRE]), [Receita Líquida])
```

Formato: `0.0%;-0.0%;0.0%`

#### Desvio R$

Desvio em valor absoluto entre o realizado e o orçado

```dax
Desvio R$ =
[Valor DRE] - [Valor DRE Orçado]
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Desvio %

Desvio percentual sobre o orçado (positivo indica resultado favorável)

```dax
Desvio % =
DIVIDE([Desvio R$], ABS([Valor DRE Orçado]))
```

Formato: `0.0%;-0.0%;0.0%`

#### % AH

Análise horizontal (variação percentual contra o mesmo período do ano anterior)

```dax
% AH =
DIVIDE([Valor DRE] - [Valor DRE Ano Anterior], ABS([Valor DRE Ano Anterior]))
```

Formato: `0.0%;-0.0%;0.0%`

### 6 Recebíveis

#### Data de Referência

Data limite de apuração conforme o contexto do calendário

```dax
Data de Referência =
MAX(dCalendario[Data])
```

Formato: `dd/mm/yyyy`

#### Carteira a Receber

Saldo total da carteira de títulos a receber em aberto na data de referência

```dax
Carteira a Receber =
VAR DataRef = [Data de Referência]
RETURN
	CALCULATE(
		SUM(fTitulos[Valor]),
		FILTER(
			fTitulos,
			fTitulos[Tipo] = "Receber" &&
			fTitulos[Emissão] <= DataRef &&
			(ISBLANK(fTitulos[Pagamento]) || fTitulos[Pagamento] > DataRef)
		)
	)
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Recebíveis Vencidos +30d

Saldo de títulos a receber vencidos há mais de 30 dias na data de referência

```dax
Recebíveis Vencidos +30d =
VAR DataRef = [Data de Referência]
RETURN
	CALCULATE(
		SUM(fTitulos[Valor]),
		FILTER(
			fTitulos,
			fTitulos[Tipo] = "Receber" &&
			fTitulos[Emissão] <= DataRef &&
			(ISBLANK(fTitulos[Pagamento]) || fTitulos[Pagamento] > DataRef) &&
			fTitulos[Vencimento] < DataRef - 30
		)
	)
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Inadimplência %

Taxa de inadimplência da carteira (títulos vencidos há +30 dias ÷ carteira)

```dax
Inadimplência % =
DIVIDE([Recebíveis Vencidos +30d], [Carteira a Receber])
```

Formato: `0.0%;-0.0%;0.0%`

#### Inadimplência % Ano Anterior

Taxa de inadimplência apurada na data de referência 12 meses antes

```dax
Inadimplência % Ano Anterior =
VAR DataRef = EDATE([Data de Referência], -12)
VAR CarteiraAA =
	CALCULATE(
		SUM(fTitulos[Valor]),
		FILTER(
			fTitulos,
			fTitulos[Tipo] = "Receber" &&
			fTitulos[Emissão] <= DataRef &&
			(ISBLANK(fTitulos[Pagamento]) || fTitulos[Pagamento] > DataRef)
		)
	)
VAR VencidosAA =
	CALCULATE(
		SUM(fTitulos[Valor]),
		FILTER(
			fTitulos,
			fTitulos[Tipo] = "Receber" &&
			fTitulos[Emissão] <= DataRef &&
			(ISBLANK(fTitulos[Pagamento]) || fTitulos[Pagamento] > DataRef) &&
			fTitulos[Vencimento] < DataRef - 30
		)
	)
RETURN
	DIVIDE(VencidosAA, CarteiraAA)
```

Formato: `0.0%;-0.0%;0.0%`

#### Inadimplência Var p.p.

Variação da taxa de inadimplência em pontos percentuais (atual − ano anterior)

```dax
Inadimplência Var p.p. =
([Inadimplência %] - [Inadimplência % Ano Anterior]) * 100
```

Formato: `+0.0" p.p.";-0.0" p.p.";0.0" p.p."`

#### Recebíveis por Faixa

Saldo de títulos a receber filtrados pela faixa de vencimento selecionada

```dax
Recebíveis por Faixa =
VAR DataRef = [Data de Referência]
VAR MinDias = SELECTEDVALUE(dAging[Dias Mín], -99999)
VAR MaxDias = SELECTEDVALUE(dAging[Dias Máx], 99999)
RETURN
	CALCULATE(
		SUM(fTitulos[Valor]),
		FILTER(
			fTitulos,
			fTitulos[Tipo] = "Receber" &&
			fTitulos[Emissão] <= DataRef &&
			(ISBLANK(fTitulos[Pagamento]) || fTitulos[Pagamento] > DataRef) &&
			(DataRef - fTitulos[Vencimento]) >= MinDias &&
			(DataRef - fTitulos[Vencimento]) <= MaxDias
		)
	)
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

### 7 Textos

#### Título Dashboard

Título executivo resumindo ano, receita líquida, EBITDA e margem EBITDA

```dax
Título Dashboard =
VAR AnoSel = SELECTEDVALUE(dCalendario[Ano], "2024–2025")
VAR RLMi = FORMAT(DIVIDE([Receita Líquida], 1000000), "0.0")
VAR EBITDAMi = FORMAT(DIVIDE([EBITDA], 1000000), "0.0")
VAR MargemEBITDA = FORMAT([EBITDA %], "0.0%")
RETURN
	AnoSel & " — receita líquida de R$ " & RLMi & " mi e EBITDA de R$ " & EBITDAMi & " mi (" & MargemEBITDA & ")"
```

#### Data Atualização

Texto informando a data máxima da base de dados no contexto atual

```dax
Data Atualização =
"Dados até " & FORMAT([Data de Referência], "dd/mm/yyyy")
```

#### Título DRE

Título da página DRE com o ano selecionado

```dax
Título DRE =
"DRE gerencial " & SELECTEDVALUE(dCalendario[Ano], "2024–2025") & " — realizado, orçado e ano anterior"
```

### 8 HTML

#### Card Receita Líquida

Card HTML de KPI da Receita Líquida com valor, chip de variação, minigráfico e alertas

```dax
Card Receita Líquida =
VAR BaseVal = [Receita Líquida]
VAR VAbs = ABS(BaseVal)
VAR ValorFmt =
	SWITCH(
		TRUE(),
		ISBLANK(BaseVal), "—",
		VAbs >= 1000000, "R$ " & FORMAT(DIVIDE(BaseVal, 1000000), "#,0.0") & " mi",
		VAbs >= 1000, "R$ " & FORMAT(DIVIDE(BaseVal, 1000), "#,0.0") & " mil",
		IF(BaseVal < 0, "−R$ " & FORMAT(VAbs, "#,0"), "R$ " & FORMAT(BaseVal, "#,0"))
	)
VAR VarYoY = [Receita Líquida YoY %]
VAR ChipClasse = IF(VarYoY >= 0, "kpi-chip kpi-bom", "kpi-chip kpi-ruim")
VAR ChipSinal = IF(VarYoY >= 0, "▲ ", "▼ ")
VAR ChipTexto = IF(ISBLANK(VarYoY), "—", ChipSinal & FORMAT(ABS(VarYoY), "0.0%"))
VAR AnoSel = SELECTEDVALUE(dCalendario[Ano])
VAR ChipLab = IF(ISBLANK(AnoSel), "vs ano anterior", "vs " & (AnoSel - 1))
VAR Meses = SELECTCOLUMNS({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "M", [Value])
VAR TabelaValores =
	ADDCOLUMNS(
		Meses,
		"Val",
		VAR MesNum = [M]
		RETURN
			CALCULATE(
				[Receita Líquida],
				ALL(dCalendario[Mês], dCalendario[Mês Número], dCalendario[Ano-Mês], dCalendario[Trimestre], dCalendario[Data]),
				dCalendario[Mês Número] = MesNum
			)
	)
VAR MaxVal = MAXX(TabelaValores, [Val])
VAR MaxValSeguro = IF(ISBLANK(MaxVal) || MaxVal <= 0, 1, MaxVal)
VAR MiniHtml =
	CONCATENATEX(
		TabelaValores,
		VAR V = [Val]
		VAR H = IF(ISBLANK(V) || V <= 0, 2, MAX(2, ROUND(28 * V / MaxValSeguro, 0)))
		RETURN "<span class='kpi-bar' style='height:" & H & "px'></span>",
		"",
		[M],
		ASC
	)
VAR RLOrc = [Receita Líquida Orçada]
VAR RLOrcAbs = ABS(RLOrc)
VAR RLOrcFmt =
	SWITCH(
		TRUE(),
		ISBLANK(RLOrc), "—",
		RLOrcAbs >= 1000000, "R$ " & FORMAT(DIVIDE(RLOrc, 1000000), "#,0.0") & " mi",
		RLOrcAbs >= 1000, "R$ " & FORMAT(DIVIDE(RLOrc, 1000), "#,0.0") & " mil",
		"R$ " & FORMAT(RLOrc, "#,0")
	)
VAR DesvioOrc = [Receita Líquida vs Orçado %]
VAR DesvioOrcTxt =
	IF(
		ISBLANK(DesvioOrc),
		"",
		IF(DesvioOrc >= 0, "+" & FORMAT(DesvioOrc, "0.0%"), "−" & FORMAT(ABS(DesvioOrc), "0.0%"))
	)
VAR ContextoTxt = "orçado " & RLOrcFmt & " · " & DesvioOrcTxt
VAR AlertaHtml =
	SWITCH(
		TRUE(),
		ISBLANK(DesvioOrc), "<div class='kpi-alerta-texto kpi-aviso-neutro'>■ sem meta no filtro</div>",
		DesvioOrc < 0, "<div class='kpi-alerta-texto kpi-aviso-warn'>! " & FORMAT(ABS(DesvioOrc), "0.0%") & " abaixo do orçado no ano</div>",
		"<div class='kpi-alerta-texto kpi-aviso-good'>■ no orçado ou acima</div>"
	)
RETURN
	IF(
		ISBLANK(BaseVal),
		"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>1</span></div><span class='kpi-titulo'>RECEITA LÍQUIDA</span></div><span class='kpi-origem'>ERP</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
		"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>1</span></div><span class='kpi-titulo'>RECEITA LÍQUIDA</span></div><span class='kpi-origem'>ERP</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValorFmt & "</div><div class='kpi-linha-chip'><span class='" & ChipClasse & "'>" & ChipTexto & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & ContextoTxt & "</div>" & AlertaHtml & "</div>"
	)
```

#### Card Margem Bruta

Card HTML de KPI da Margem Bruta com valor percentual, chip em p.p., minigráfico e alertas

```dax
Card Margem Bruta =
VAR BaseVal = [Margem Bruta %]
VAR ValorFmt = IF(ISBLANK(BaseVal), "—", FORMAT(BaseVal, "0.0%"))
VAR VarPP = [Margem Bruta Var p.p.]
VAR ChipClasse = IF(VarPP >= 0, "kpi-chip kpi-bom", "kpi-chip kpi-ruim")
VAR ChipSinal = IF(VarPP >= 0, "▲ ", "▼ ")
VAR ChipTexto = IF(ISBLANK(VarPP), "—", ChipSinal & FORMAT(ABS(VarPP), "0.0") & " p.p.")
VAR AnoSel = SELECTEDVALUE(dCalendario[Ano])
VAR ChipLab = IF(ISBLANK(AnoSel), "vs ano anterior", "vs " & (AnoSel - 1))
VAR Meses = SELECTCOLUMNS({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "M", [Value])
VAR TabelaValores =
	ADDCOLUMNS(
		Meses,
		"Val",
		VAR MesNum = [M]
		RETURN
			CALCULATE(
				[Margem Bruta %],
				ALL(dCalendario[Mês], dCalendario[Mês Número], dCalendario[Ano-Mês], dCalendario[Trimestre], dCalendario[Data]),
				dCalendario[Mês Número] = MesNum
			)
	)
VAR MaxVal = MAXX(TabelaValores, [Val])
VAR MaxValSeguro = IF(ISBLANK(MaxVal) || MaxVal <= 0, 1, MaxVal)
VAR MiniHtml =
	CONCATENATEX(
		TabelaValores,
		VAR V = [Val]
		VAR H = IF(ISBLANK(V) || V <= 0, 2, MAX(2, ROUND(28 * V / MaxValSeguro, 0)))
		RETURN "<span class='kpi-bar' style='height:" & H & "px'></span>",
		"",
		[M],
		ASC
	)
VAR LB = [Lucro Bruto]
VAR LBAbs = ABS(LB)
VAR LBFmt =
	SWITCH(
		TRUE(),
		ISBLANK(LB), "—",
		LBAbs >= 1000000, "R$ " & FORMAT(DIVIDE(LB, 1000000), "#,0.0") & " mi",
		LBAbs >= 1000, "R$ " & FORMAT(DIVIDE(LB, 1000), "#,0.0") & " mil",
		"R$ " & FORMAT(LB, "#,0")
	)
VAR ContextoTxt = "lucro bruto " & LBFmt
VAR AlertaHtml =
	SWITCH(
		TRUE(),
		ISBLANK(VarPP), "<div class='kpi-alerta-texto kpi-aviso-neutro'>■ sem base comparativa</div>",
		VarPP >= 0, "<div class='kpi-alerta-texto kpi-aviso-good'>■ margem em alta vs ano anterior</div>",
		"<div class='kpi-alerta-texto kpi-aviso-warn'>■ margem em queda vs ano anterior</div>"
	)
RETURN
	IF(
		ISBLANK(BaseVal),
		"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>2</span></div><span class='kpi-titulo'>MARGEM BRUTA</span></div><span class='kpi-origem'>ERP</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
		"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>2</span></div><span class='kpi-titulo'>MARGEM BRUTA</span></div><span class='kpi-origem'>ERP</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValorFmt & "</div><div class='kpi-linha-chip'><span class='" & ChipClasse & "'>" & ChipTexto & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & ContextoTxt & "</div>" & AlertaHtml & "</div>"
	)
```

#### Card EBITDA

Card HTML de KPI do EBITDA com valor, chip de variação, minigráfico e alertas

```dax
Card EBITDA =
VAR BaseVal = [EBITDA]
VAR VAbs = ABS(BaseVal)
VAR ValorFmt =
	SWITCH(
		TRUE(),
		ISBLANK(BaseVal), "—",
		VAbs >= 1000000, "R$ " & FORMAT(DIVIDE(BaseVal, 1000000), "#,0.0") & " mi",
		VAbs >= 1000, "R$ " & FORMAT(DIVIDE(BaseVal, 1000), "#,0.0") & " mil",
		IF(BaseVal < 0, "−R$ " & FORMAT(VAbs, "#,0"), "R$ " & FORMAT(BaseVal, "#,0"))
	)
VAR VarYoY = [EBITDA YoY %]
VAR ChipClasse = IF(VarYoY >= 0, "kpi-chip kpi-bom", "kpi-chip kpi-ruim")
VAR ChipSinal = IF(VarYoY >= 0, "▲ ", "▼ ")
VAR ChipTexto = IF(ISBLANK(VarYoY), "—", ChipSinal & FORMAT(ABS(VarYoY), "0.0%"))
VAR AnoSel = SELECTEDVALUE(dCalendario[Ano])
VAR ChipLab = IF(ISBLANK(AnoSel), "vs ano anterior", "vs " & (AnoSel - 1))
VAR Meses = SELECTCOLUMNS({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "M", [Value])
VAR TabelaValores =
	ADDCOLUMNS(
		Meses,
		"Val",
		VAR MesNum = [M]
		RETURN
			CALCULATE(
				[EBITDA],
				ALL(dCalendario[Mês], dCalendario[Mês Número], dCalendario[Ano-Mês], dCalendario[Trimestre], dCalendario[Data]),
				dCalendario[Mês Número] = MesNum
			)
	)
VAR MaxVal = MAXX(TabelaValores, [Val])
VAR MaxValSeguro = IF(ISBLANK(MaxVal) || MaxVal <= 0, 1, MaxVal)
VAR MiniHtml =
	CONCATENATEX(
		TabelaValores,
		VAR V = [Val]
		VAR H = IF(ISBLANK(V) || V <= 0, 2, MAX(2, ROUND(28 * V / MaxValSeguro, 0)))
		RETURN "<span class='kpi-bar' style='height:" & H & "px'></span>",
		"",
		[M],
		ASC
	)
VAR MargemEBITDA = [EBITDA %]
VAR ContextoTxt = "margem EBITDA " & FORMAT(MargemEBITDA, "0.0%")
VAR EBITDAOrc = [EBITDA Orçado]
VAR DesvioEBITDA = DIVIDE([EBITDA] - EBITDAOrc, ABS(EBITDAOrc))
VAR AlertaHtml =
	SWITCH(
		TRUE(),
		ISBLANK(EBITDAOrc), "<div class='kpi-alerta-texto kpi-aviso-neutro'>■ sem meta no filtro</div>",
		[EBITDA] < EBITDAOrc, "<div class='kpi-alerta-texto kpi-aviso-neg'>▼ " & FORMAT(ABS(DesvioEBITDA), "0.0%") & " abaixo do orçado</div>",
		"<div class='kpi-alerta-texto kpi-aviso-good'>■ no orçado ou acima</div>"
	)
RETURN
	IF(
		ISBLANK(BaseVal),
		"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>3</span></div><span class='kpi-titulo'>EBITDA</span></div><span class='kpi-origem'>ERP</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
		"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>3</span></div><span class='kpi-titulo'>EBITDA</span></div><span class='kpi-origem'>ERP</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValorFmt & "</div><div class='kpi-linha-chip'><span class='" & ChipClasse & "'>" & ChipTexto & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & ContextoTxt & "</div>" & AlertaHtml & "</div>"
	)
```

#### Card Lucro Líquido

Card HTML de KPI do Lucro Líquido com valor, chip de variação, minigráfico e alertas

```dax
Card Lucro Líquido =
VAR BaseVal = [Lucro Líquido]
VAR VAbs = ABS(BaseVal)
VAR ValorFmt =
	SWITCH(
		TRUE(),
		ISBLANK(BaseVal), "—",
		VAbs >= 1000000, "R$ " & FORMAT(DIVIDE(BaseVal, 1000000), "#,0.0") & " mi",
		VAbs >= 1000, "R$ " & FORMAT(DIVIDE(BaseVal, 1000), "#,0.0") & " mil",
		IF(BaseVal < 0, "−R$ " & FORMAT(VAbs, "#,0"), "R$ " & FORMAT(BaseVal, "#,0"))
	)
VAR VarYoY = [Lucro Líquido YoY %]
VAR ChipClasse = IF(VarYoY >= 0, "kpi-chip kpi-bom", "kpi-chip kpi-ruim")
VAR ChipSinal = IF(VarYoY >= 0, "▲ ", "▼ ")
VAR ChipTexto = IF(ISBLANK(VarYoY), "—", ChipSinal & FORMAT(ABS(VarYoY), "0.0%"))
VAR AnoSel = SELECTEDVALUE(dCalendario[Ano])
VAR ChipLab = IF(ISBLANK(AnoSel), "vs ano anterior", "vs " & (AnoSel - 1))
VAR Meses = SELECTCOLUMNS({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "M", [Value])
VAR TabelaValores =
	ADDCOLUMNS(
		Meses,
		"Val",
		VAR MesNum = [M]
		RETURN
			CALCULATE(
				[Lucro Líquido],
				ALL(dCalendario[Mês], dCalendario[Mês Número], dCalendario[Ano-Mês], dCalendario[Trimestre], dCalendario[Data]),
				dCalendario[Mês Número] = MesNum
			)
	)
VAR MaxVal = MAXX(TabelaValores, [Val])
VAR MaxValSeguro = IF(ISBLANK(MaxVal) || MaxVal <= 0, 1, MaxVal)
VAR MiniHtml =
	CONCATENATEX(
		TabelaValores,
		VAR V = [Val]
		VAR H = IF(ISBLANK(V) || V <= 0, 2, MAX(2, ROUND(28 * V / MaxValSeguro, 0)))
		RETURN "<span class='kpi-bar' style='height:" & H & "px'></span>",
		"",
		[M],
		ASC
	)
VAR MargemLiq = [Margem Líquida %]
VAR ContextoTxt = "margem líquida " & FORMAT(MargemLiq, "0.0%")
VAR LLOrc = [Lucro Líquido Orçado]
VAR DesvioLL = DIVIDE([Lucro Líquido] - LLOrc, ABS(LLOrc))
VAR AlertaHtml =
	SWITCH(
		TRUE(),
		ISBLANK(LLOrc), "<div class='kpi-alerta-texto kpi-aviso-neutro'>■ sem meta no filtro</div>",
		[Lucro Líquido] < LLOrc, "<div class='kpi-alerta-texto kpi-aviso-neg'>▼ " & FORMAT(ABS(DesvioLL), "0.0%") & " abaixo do orçado</div>",
		"<div class='kpi-alerta-texto kpi-aviso-good'>■ no orçado ou acima</div>"
	)
RETURN
	IF(
		ISBLANK(BaseVal),
		"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>4</span></div><span class='kpi-titulo'>LUCRO LÍQUIDO</span></div><span class='kpi-origem'>ERP</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
		"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>4</span></div><span class='kpi-titulo'>LUCRO LÍQUIDO</span></div><span class='kpi-origem'>ERP</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValorFmt & "</div><div class='kpi-linha-chip'><span class='" & ChipClasse & "'>" & ChipTexto & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & ContextoTxt & "</div>" & AlertaHtml & "</div>"
	)
```

#### Card Inadimplência

Card HTML de KPI da Inadimplência com taxa, chip em p.p., régua em alerta, minigráfico e alertas

```dax
Card Inadimplência =
VAR BaseVal = [Inadimplência %]
VAR ValorFmt = IF(ISBLANK(BaseVal), "—", FORMAT(BaseVal, "0.0%"))
VAR VarPP = [Inadimplência Var p.p.]
VAR ChipClasse = IF(VarPP > 0, "kpi-chip kpi-ruim", "kpi-chip kpi-bom")
VAR ChipSinal = IF(VarPP > 0, "▲ ", "▼ ")
VAR ChipTexto = IF(ISBLANK(VarPP), "—", ChipSinal & FORMAT(ABS(VarPP), "0.0") & " p.p.")
VAR AnoSel = SELECTEDVALUE(dCalendario[Ano])
VAR ChipLab = IF(ISBLANK(AnoSel), "vs ano anterior", "vs " & (AnoSel - 1))
VAR Meses = SELECTCOLUMNS({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "M", [Value])
VAR TabelaValores =
	ADDCOLUMNS(
		Meses,
		"Val",
		VAR MesNum = [M]
		RETURN
			CALCULATE(
				[Inadimplência %],
				ALL(dCalendario[Mês], dCalendario[Mês Número], dCalendario[Ano-Mês], dCalendario[Trimestre], dCalendario[Data]),
				dCalendario[Mês Número] = MesNum
			)
	)
VAR MaxVal = MAXX(TabelaValores, [Val])
VAR MaxValSeguro = IF(ISBLANK(MaxVal) || MaxVal <= 0, 1, MaxVal)
VAR MiniHtml =
	CONCATENATEX(
		TabelaValores,
		VAR V = [Val]
		VAR H = IF(ISBLANK(V) || V <= 0, 2, MAX(2, ROUND(28 * V / MaxValSeguro, 0)))
		RETURN "<span class='kpi-bar' style='height:" & H & "px'></span>",
		"",
		[M],
		ASC
	)
VAR Venc = [Recebíveis Vencidos +30d]
VAR VencAbs = ABS(Venc)
VAR VencFmt =
	SWITCH(
		TRUE(),
		ISBLANK(Venc), "R$ 0,00",
		VencAbs >= 1000000, "R$ " & FORMAT(DIVIDE(Venc, 1000000), "#,0.00") & " mi",
		VencAbs >= 1000, "R$ " & FORMAT(DIVIDE(Venc, 1000), "#,0.0") & " mil",
		"R$ " & FORMAT(Venc, "#,0")
	)
VAR ContextoTxt = VencFmt & " vencidos há +30 dias"
VAR AlertaHtml =
	SWITCH(
		TRUE(),
		ISBLANK(VarPP), "<div class='kpi-alerta-texto kpi-aviso-neutro'>■ sem base comparativa</div>",
		VarPP > 0, "<div class='kpi-alerta-texto kpi-aviso-neg'>! acima do ano anterior</div>",
		"<div class='kpi-alerta-texto kpi-aviso-good'>■ estável ou em queda vs ano anterior</div>"
	)
RETURN
	IF(
		ISBLANK(BaseVal),
		"<div class='kpi kpi-alerta'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>5</span></div><span class='kpi-titulo'>INADIMPLÊNCIA</span></div><span class='kpi-origem'>Títulos</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
		"<div class='kpi kpi-alerta'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>5</span></div><span class='kpi-titulo'>INADIMPLÊNCIA</span></div><span class='kpi-origem'>Títulos</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValorFmt & "</div><div class='kpi-linha-chip'><span class='" & ChipClasse & "'>" & ChipTexto & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & ContextoTxt & "</div>" & AlertaHtml & "</div>"
	)
```

#### Barra Lateral HTML

Barra lateral completa em HTML Content (272x1080 px) com logo, navegação de páginas (página 1 ativa), seções e rodapé

```dax
Barra Lateral HTML =
VAR DataTexto = [Data Atualização]
RETURN
	"<div class='sidebar-container'><div class='side-logo'><div class='side-logo-icon'>N</div><div class='side-logo-text'><span class='side-logo-nome'>Norte Embalagens</span><span class='side-logo-sub'>Empresa fictícia</span></div></div><div class='side-btn-recolher'><div class='side-btn-icon'><div class='side-btn-div'></div><span class='side-btn-arrow'>‹</span></div></div><div class='side-sec-paginas'>PÁGINAS</div><div class='side-item side-item-ativo' style='top:116px;'><div class='side-icon-grade'><span></span><span></span><span></span><span></span></div><span class='side-item-label'>Visão executiva</span></div><div class='side-item' style='top:164px;'><div class='side-icon-linhas'><span></span><span></span><span></span></div><span class='side-item-label'>DRE e Orçado × Realizado</span></div><div class='side-sec-filtros'>FILTROS</div><div class='side-label-filtro' style='top:258px;'>ANO</div><div class='side-label-filtro' style='top:332px;'>MÊS</div><div class='side-label-filtro' style='top:406px;'>CENTRO DE CUSTO</div><div class='side-btn-limpar'><span class='side-icon-limpar'>⟲</span><span class='side-label-limpar'>Limpar filtros</span></div><div class='side-rodape'><div class='side-rodape-data'>" & DataTexto & "</div><div class='side-rodape-sub'>Empresa fictícia · dados sintéticos</div><div class='side-rodape-assina'>Henry Santos | Power BI & Data Design</div></div></div>"
```

#### Barra Lateral HTML Pág2

Barra lateral completa em HTML Content (272x1080 px) com página 2 ativa (DRE e Orçado x Realizado)

```dax
Barra Lateral HTML Pág2 =
VAR DataTexto = [Data Atualização]
RETURN
	"<div class='sidebar-container'><div class='side-logo'><div class='side-logo-icon'>N</div><div class='side-logo-text'><span class='side-logo-nome'>Norte Embalagens</span><span class='side-logo-sub'>Empresa fictícia</span></div></div><div class='side-btn-recolher'><div class='side-btn-icon'><div class='side-btn-div'></div><span class='side-btn-arrow'>‹</span></div></div><div class='side-sec-paginas'>PÁGINAS</div><div class='side-item' style='top:116px;'><div class='side-icon-grade'><span></span><span></span><span></span><span></span></div><span class='side-item-label'>Visão executiva</span></div><div class='side-item side-item-ativo' style='top:164px;'><div class='side-icon-linhas'><span></span><span></span><span></span></div><span class='side-item-label'>DRE e Orçado × Realizado</span></div><div class='side-sec-filtros'>FILTROS</div><div class='side-label-filtro' style='top:258px;'>ANO</div><div class='side-label-filtro' style='top:332px;'>MÊS</div><div class='side-label-filtro' style='top:406px;'>CENTRO DE CUSTO</div><div class='side-btn-limpar'><span class='side-icon-limpar'>⟲</span><span class='side-label-limpar'>Limpar filtros</span></div><div class='side-rodape'><div class='side-rodape-data'>" & DataTexto & "</div><div class='side-rodape-sub'>Empresa fictícia · dados sintéticos</div><div class='side-rodape-assina'>Henry Santos | Power BI & Data Design</div></div></div>"
```

#### Trilho HTML

Trilho estreito retrátil em HTML Content (64x1080 px) com botão expandir, ícones de páginas e contador de filtros ativos

```dax
Trilho HTML =
VAR F_Ano = IF(ISFILTERED(dCalendario[Ano]), 1, 0)
VAR F_Mes = IF(ISFILTERED(dCalendario[Mês]) || ISFILTERED(dCalendario[Mês Número]), 1, 0)
VAR F_CC = IF(ISFILTERED(dCentroCusto[Centro de Custo]), 1, 0)
VAR QtdFiltros = F_Ano + F_Mes + F_CC
VAR BadgeHtml = IF(QtdFiltros > 0, "<span class='trilho-badge'>" & QtdFiltros & "</span>", "")
RETURN
	"<div class='trilho-container'><div class='trilho-btn-expandir'><div class='side-btn-icon'><div class='side-btn-div-dir'></div><span class='side-btn-arrow-dir'>›</span></div></div><div class='trilho-item trilho-item-ativo' style='top:116px;'><div class='side-icon-grade'><span></span><span></span><span></span><span></span></div></div><div class='trilho-item' style='top:164px;'><div class='side-icon-linhas'><span></span><span></span><span></span></div></div><div class='trilho-item' style='top:228px;'><div class='trilho-icon-funil'><span class='funil-l1'></span><span class='funil-l2'></span><span class='funil-l3'></span></div>" & BadgeHtml & "</div><div class='trilho-item trilho-btn-limpar' style='top:280px;'><span class='trilho-icon-limpar'>⟲</span></div></div>"
```

#### Cabeçalho HTML

Cabeçalho superior fino em HTML Content (1856x60 px) para estado recolhido, com logo e chips dinâmicos de filtros

```dax
Cabeçalho HTML =
VAR AnoSel = SELECTEDVALUE(dCalendario[Ano])
VAR AnoAtivo = NOT ISBLANK(AnoSel)
VAR AnoTxt = IF(AnoAtivo, "Ano: " & AnoSel, "Ano: todos")
VAR AnoClasse = IF(AnoAtivo, "header-chip header-chip-ativo", "header-chip")
VAR MesSel = SELECTEDVALUE(dCalendario[Mês])
VAR MesAtivo = NOT ISBLANK(MesSel)
VAR MesTxt = IF(MesAtivo, "Mês: " & MesSel, "Mês: todos")
VAR MesClasse = IF(MesAtivo, "header-chip header-chip-ativo", "header-chip")
VAR CCSel = SELECTEDVALUE(dCentroCusto[Centro de Custo])
VAR CCAtivo = NOT ISBLANK(CCSel)
VAR CCTxt = IF(CCAtivo, "Centro de custo: " & CCSel, "Centro de custo: todos")
VAR CCClasse = IF(CCAtivo, "header-chip header-chip-ativo", "header-chip")
VAR DataTexto = [Data Atualização]
RETURN
	"<div class='header-container'><div class='header-logo'><div class='header-logo-icon'>N</div><div class='header-logo-text'><span class='header-logo-nome'>Norte Embalagens</span><span class='header-logo-sub'>Empresa fictícia</span></div></div><div class='header-espaco-vazio'></div><div class='header-chips'><span class='" & AnoClasse & "'>" & AnoTxt & "</span><span class='" & MesClasse & "'>" & MesTxt & "</span><span class='" & CCClasse & "'>" & CCTxt & "</span><span class='header-data'>" & DataTexto & "</span></div></div>"
```

### 9 Apoio

#### Real Conta

Total realizado por conta contábil

```dax
Real Conta =
SUM(fLancamentos[Valor])
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Orçado Conta

Total orçado por conta contábil

```dax
Orçado Conta =
SUM(fOrcamento[Valor Orçado])
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Desvio Conta

Desvio entre o realizado e o orçado por conta contábil (favorável = positivo)

```dax
Desvio Conta =
[Real Conta] - [Orçado Conta]
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`
