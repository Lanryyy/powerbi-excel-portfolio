# Modelo e medidas DAX — Projeto 2 (Comercial, CRM e Estoque)

> Gerado automaticamente por `powerbi/tools/gerar_doc_medidas.py` a partir do modelo TMDL. Empresa fictícia, dados sintéticos.

## Como usar

1. Abra `powerbi/ComercialCRM.pbip` no Power BI Desktop.
2. Se a pasta do projeto for outra, ajuste o parâmetro `pPastaDados` (Transformar dados > Editar parâmetros) para a pasta `dados/csv`.
3. Clique em Atualizar. Use `dCalendario[Ano]` como filtro de página (padrão 2025): as medidas de comparação anual, Curva ABC e CRM dependem do contexto de datas.

## Modelo estrela

```text
dCalendario ──< fVendas / fMetas / fPipeline / fMarketing
dClientes   ──< fVendas / fPipeline
dVendedores ──< fVendas / fMetas / fPipeline
dProdutos   ──< fVendas / fEstoque
dCanal      ──< fPipeline / fMarketing

Tabelas desconectadas (eixos e apoio visual): dClasse (A/B/C), dEtapa (etapas do funil)
```

| Tabela | Tipo | Colunas |
|---|---|---|
| `dCalendario` | Dimensão | `Data`, `Ano`, `Trimestre`, `Mês Número`, `Mês`, `Ano-Mês`, `Dia da Semana` |
| `dCanal` | Dimensão | `Canal` |
| `dClasse` | Apoio (desconectada) | `Classe` |
| `dClientes` | Dimensão | `Cliente`, `Regional`, `UF`, `Segmento`, `Canal de Origem`, `Primeira Compra` |
| `dEtapa` | Apoio (desconectada) | `Etapa` |
| `dProdutos` | Dimensão | `Produto`, `Categoria`, `Custo Unitário`, `Preço de Tabela` |
| `dVendedores` | Dimensão | `Vendedor`, `Regional` |
| `fEstoque` | Fato | `Saldo`, `Custo Unitário`, `Venda Média Diária`, `Cobertura (dias)`, `Giro Anual`, `Pedido de Compra Aberto` |
| `fMarketing` | Fato | `Ano-Mês`, `Canal de Origem`, `Investimento`, `Data` |
| `fMetas` | Fato | `Ano-Mês`, `Meta`, `Data` |
| `fPipeline` | Fato | `ID Oportunidade`, `Canal de Origem`, `Data Criação`, `Data Qualificação`, `Data Proposta`, `Data Negociação`, `Data Fechamento`, `Resultado`, `Valor`, `Motivo da Perda` |
| `fVendas` | Fato | `ID Item`, `ID Pedido`, `Data`, `Quantidade`, `Preço Unitário`, `Desconto %`, `Valor Líquido`, `Custo Total` |

Relacionamentos (muitos para um, filtro em uma direção):

- `fVendas.Data` → `dCalendario.Data`
- `fVendas.ID Cliente` → `dClientes.ID Cliente`
- `fVendas.ID Vendedor` → `dVendedores.ID Vendedor`
- `fVendas.ID Produto` → `dProdutos.ID Produto`
- `fMetas.Data` → `dCalendario.Data`
- `fMetas.ID Vendedor` → `dVendedores.ID Vendedor`
- `fPipeline.Data Criação` → `dCalendario.Data`
- `fPipeline.ID Vendedor` → `dVendedores.ID Vendedor`
- `fPipeline.ID Cliente` → `dClientes.ID Cliente`
- `fPipeline.Canal de Origem` → `dCanal.Canal`
- `fMarketing.Data` → `dCalendario.Data`
- `fMarketing.Canal de Origem` → `dCanal.Canal`
- `fEstoque.ID Produto` → `dProdutos.ID Produto`

Regras e observações:
- **Regra Curva ABC (Pareto 80/15/5):** ordenado de forma decrescente pelo faturamento no filtro ativo, o item é **A** enquanto o faturamento acumulado *anterior* a ele for < 80% do total, **B** enquanto for < 95%, e **C** no restante.
- **Funil CRM e Marketing:** os dados de `fPipeline` e `fMarketing` cobrem 2025. A métrica `LTV/CAC` existe no modelo, porém nos dados sintéticos o valor resultou artificialmente elevado e não deve ser destacado como indicador principal nos painéis nem no relatório executivo.

## Medidas (82)

### 1 Vendas

#### Faturamento

Faturamento líquido total faturado das vendas

```dax
Faturamento =
SUM(fVendas[Valor Líquido])
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Custo

Custo total das mercadorias vendidas

```dax
Custo =
SUM(fVendas[Custo Total])
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Margem R$

Margem de contribuição bruta em valor monetário

```dax
Margem R$ =
[Faturamento] - [Custo]
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Margem %

Margem de contribuição bruta percentual sobre o faturamento

```dax
Margem % =
DIVIDE([Margem R$], [Faturamento])
```

Formato: `0.0%;-0.0%;0.0%`

#### Desconto %

Percentual médio ponderado de desconto sobre o preço de tabela

```dax
Desconto % =
VAR ValorBruto = SUMX(fVendas, fVendas[Quantidade] * fVendas[Preço Unitário])
RETURN
	IF(
		ISBLANK(ValorBruto) || ValorBruto = 0,
		BLANK(),
		1 - DIVIDE([Faturamento], ValorBruto)
	)
```

Formato: `0.0%;-0.0%;0.0%`

#### Pedidos

Quantidade total de pedidos únicos faturados

```dax
Pedidos =
DISTINCTCOUNT(fVendas[ID Pedido])
```

Formato: `#,0`

#### Ticket Médio

Faturamento médio por pedido realizado

```dax
Ticket Médio =
DIVIDE([Faturamento], [Pedidos])
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Clientes Ativos

Quantidade de clientes distintos com pelo menos uma compra faturada no período

```dax
Clientes Ativos =
DISTINCTCOUNT(fVendas[ID Cliente])
```

Formato: `#,0`

### 2 Metas

#### Meta

Meta de faturamento planejada para os vendedores no período

```dax
Meta =
SUM(fMetas[Meta])
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Atingimento %

Percentual de atingimento do faturamento em relação à meta planejada

```dax
Atingimento % =
DIVIDE([Faturamento], [Meta])
```

Formato: `0.0%;-0.0%;0.0%`

#### Gap vs Meta

Diferença absoluta entre o faturamento realizado e a meta planejada

```dax
Gap vs Meta =
[Faturamento] - [Meta]
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

### 3 Tempo

#### Faturamento Ano Anterior

Faturamento realizado no mesmo período do ano anterior

```dax
Faturamento Ano Anterior =
CALCULATE([Faturamento], SAMEPERIODLASTYEAR(dCalendario[Data]))
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Faturamento YoY %

Variação percentual do faturamento contra o mesmo período do ano anterior

```dax
Faturamento YoY % =
VAR FatAtual = [Faturamento]
VAR FatAnt = [Faturamento Ano Anterior]
RETURN
	DIVIDE(FatAtual - FatAnt, FatAnt)
```

Formato: `0.0%;-0.0%;0.0%`

#### Margem % Ano Anterior

Margem percentual realizada no mesmo período do ano anterior

```dax
Margem % Ano Anterior =
CALCULATE([Margem %], SAMEPERIODLASTYEAR(dCalendario[Data]))
```

Formato: `0.0%;-0.0%;0.0%`

#### Margem Var p.p.

Variação da margem percentual em pontos percentuais contra o ano anterior

```dax
Margem Var p.p. =
([Margem %] - [Margem % Ano Anterior]) * 100
```

Formato: `+0.0" p.p.";-0.0" p.p.";0.0" p.p."`

#### Ticket Médio Ano Anterior

Ticket médio no mesmo período do ano anterior

```dax
Ticket Médio Ano Anterior =
CALCULATE([Ticket Médio], SAMEPERIODLASTYEAR(dCalendario[Data]))
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Ticket Médio Var %

Variação percentual do ticket médio contra o mesmo período do ano anterior

```dax
Ticket Médio Var % =
VAR Atual = [Ticket Médio]
VAR Ant = [Ticket Médio Ano Anterior]
RETURN
	DIVIDE(Atual - Ant, Ant)
```

Formato: `0.0%;-0.0%;0.0%`

#### Atingimento % Ano Anterior

Percentual de atingimento da meta no mesmo período do ano anterior

```dax
Atingimento % Ano Anterior =
CALCULATE([Atingimento %], SAMEPERIODLASTYEAR(dCalendario[Data]))
```

Formato: `0.0%;-0.0%;0.0%`

#### Atingimento Var p.p.

Variação do atingimento da meta em pontos percentuais contra o ano anterior

```dax
Atingimento Var p.p. =
([Atingimento %] - [Atingimento % Ano Anterior]) * 100
```

Formato: `+0.0" p.p.";-0.0" p.p.";0.0" p.p."`

#### Faturamento YTD

Faturamento acumulado do início do ano até a data máxima selecionada

```dax
Faturamento YTD =
TOTALYTD([Faturamento], dCalendario[Data])
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

### 4 CRM

#### Oportunidades

Quantidade total de oportunidades registradas no funil comercial

```dax
Oportunidades =
COUNTROWS(fPipeline)
```

Formato: `#,0`

#### Oportunidades Qualificadas

Quantidade de oportunidades com qualificação concluída

```dax
Oportunidades Qualificadas =
CALCULATE(COUNTROWS(fPipeline), NOT ISBLANK(fPipeline[Data Qualificação]))
```

Formato: `#,0`

#### Oportunidades em Proposta

Quantidade de oportunidades que avançaram para a fase de proposta comercial

```dax
Oportunidades em Proposta =
CALCULATE(COUNTROWS(fPipeline), NOT ISBLANK(fPipeline[Data Proposta]))
```

Formato: `#,0`

#### Oportunidades em Negociação

Quantidade de oportunidades que avançaram para a fase de negociação

```dax
Oportunidades em Negociação =
CALCULATE(COUNTROWS(fPipeline), NOT ISBLANK(fPipeline[Data Negociação]))
```

Formato: `#,0`

#### Oportunidades Ganhas

Quantidade de oportunidades encerradas com venda concretizada

```dax
Oportunidades Ganhas =
CALCULATE(COUNTROWS(fPipeline), fPipeline[Resultado] = "Ganho")
```

Formato: `#,0`

#### Oportunidades Perdidas

Quantidade de oportunidades encerradas sem conversão em venda

```dax
Oportunidades Perdidas =
CALCULATE(COUNTROWS(fPipeline), fPipeline[Resultado] = "Perdido")
```

Formato: `#,0`

#### Oportunidades em Andamento

Quantidade de oportunidades com negociação atualmente ativa

```dax
Oportunidades em Andamento =
CALCULATE(COUNTROWS(fPipeline), fPipeline[Resultado] = "Em andamento")
```

Formato: `#,0`

#### Pipeline Aberto

Valor financeiro das oportunidades em andamento no funil

```dax
Pipeline Aberto =
CALCULATE(SUM(fPipeline[Valor]), fPipeline[Resultado] = "Em andamento")
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Valor Ganho

Valor financeiro total das oportunidades fechadas com ganho

```dax
Valor Ganho =
CALCULATE(SUM(fPipeline[Valor]), fPipeline[Resultado] = "Ganho")
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Taxa de Conversão

Taxa global de conversão de oportunidades em negócios ganhos

```dax
Taxa de Conversão =
DIVIDE([Oportunidades Ganhas], [Oportunidades])
```

Formato: `0.0%;-0.0%;0.0%`

#### Ciclo Médio de Venda

Prazo médio em dias entre a criação da oportunidade e o seu fechamento ganho

```dax
Ciclo Médio de Venda =
CALCULATE(
	AVERAGEX(
		FILTER(fPipeline, NOT ISBLANK(fPipeline[Data Fechamento])),
		DATEDIFF(fPipeline[Data Criação], fPipeline[Data Fechamento], DAY)
	),
	fPipeline[Resultado] = "Ganho"
)
```

Formato: `0.0`

#### Conversão Qualificação

Taxa de avanço de oportunidades da prospecção para a qualificação

```dax
Conversão Qualificação =
DIVIDE([Oportunidades Qualificadas], [Oportunidades])
```

Formato: `0.0%;-0.0%;0.0%`

#### Conversão Proposta

Taxa de avanço de oportunidades da qualificação para a proposta

```dax
Conversão Proposta =
DIVIDE([Oportunidades em Proposta], [Oportunidades Qualificadas])
```

Formato: `0.0%;-0.0%;0.0%`

#### Conversão Negociação

Taxa de avanço de oportunidades da proposta para a negociação

```dax
Conversão Negociação =
DIVIDE([Oportunidades em Negociação], [Oportunidades em Proposta])
```

Formato: `0.0%;-0.0%;0.0%`

#### Conversão Fechamento

Taxa de conversão da negociação para o fechamento ganho

```dax
Conversão Fechamento =
DIVIDE([Oportunidades Ganhas], [Oportunidades em Negociação])
```

Formato: `0.0%;-0.0%;0.0%`

#### Funil Oportunidades

Contagem de oportunidades de acordo com a etapa do funil selecionada

```dax
Funil Oportunidades =
SWITCH(
	SELECTEDVALUE(dEtapa[Etapa]),
	"Prospecção", [Oportunidades],
	"Qualificação", [Oportunidades Qualificadas],
	"Proposta", [Oportunidades em Proposta],
	"Negociação", [Oportunidades em Negociação],
	"Fechado ganho", [Oportunidades Ganhas],
	BLANK()
)
```

Formato: `#,0`

#### Funil % Etapa Anterior

Taxa de retenção de oportunidades em relação à etapa imediatamente anterior do funil

```dax
Funil % Etapa Anterior =
SWITCH(
	SELECTEDVALUE(dEtapa[Etapa]),
	"Prospecção", IF(NOT ISBLANK([Oportunidades]), 1.0),
	"Qualificação", [Conversão Qualificação],
	"Proposta", [Conversão Proposta],
	"Negociação", [Conversão Negociação],
	"Fechado ganho", [Conversão Fechamento],
	BLANK()
)
```

Formato: `0.0%;-0.0%;0.0%`

### 5 Marketing

#### Investimento

Investimento total em verba de marketing e canais de aquisição

```dax
Investimento =
SUM(fMarketing[Investimento])
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### CAC

Custo de aquisição de clientes por canal de origem

```dax
CAC =
VAR AnoSel = SELECTEDVALUE(dCalendario[Ano])
VAR Inv = [Investimento]
VAR Ganhas = [Oportunidades Ganhas]
RETURN
	IF(
		AnoSel = 2024 || ISBLANK(Inv) || Inv = 0,
		BLANK(),
		DIVIDE(Inv, Ganhas)
	)
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### LTV Médio

Lifetime Value médio dos clientes ativos calculado pela margem bruta acumulada de todo o histórico

```dax
LTV Médio =
VAR MargemTotalHistorica =
	CALCULATE(
		[Margem R$],
		ALL(dCalendario)
	)
VAR ClientesHistoricos =
	CALCULATE(
		[Clientes Ativos],
		ALL(dCalendario)
	)
RETURN
	DIVIDE(MargemTotalHistorica, ClientesHistoricos)
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### LTV por Canal

Lifetime Value médio dos clientes associados ao canal de origem via TREATAS

```dax
LTV por Canal =
CALCULATE(
	[LTV Médio],
	TREATAS(VALUES(dCanal[Canal]), dClientes[Canal de Origem])
)
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### LTV/CAC

Relação entre o Lifetime Value médio do canal e o seu respectivo custo de aquisição

```dax
LTV/CAC =
DIVIDE([LTV por Canal], [CAC])
```

Formato: `0.0`

### 6 Curva ABC

#### Participação Produto %

Participação percentual do faturamento do produto no total de produtos do contexto

```dax
Participação Produto % =
DIVIDE([Faturamento], CALCULATE([Faturamento], ALLSELECTED(dProdutos[Produto])))
```

Formato: `0.0%;-0.0%;0.0%`

#### Acumulado Produto %

Percentual acumulado do faturamento dos produtos até o item atual inclusive

```dax
Acumulado Produto % =
VAR FatAtual = [Faturamento]
VAR ProdAtual = SELECTEDVALUE(dProdutos[Produto])
VAR TabelaProdutos =
	ADDCOLUMNS(
		ALLSELECTED(dProdutos[Produto]),
		"Fat", [Faturamento]
	)
VAR TabelaComVenda =
	FILTER(TabelaProdutos, [Fat] > 0)
VAR TotalGeral =
	SUMX(TabelaComVenda, [Fat])
VAR AccIncluso =
	SUMX(
		FILTER(
			TabelaComVenda,
			[Fat] > FatAtual || ([Fat] = FatAtual && dProdutos[Produto] <= ProdAtual)
		),
		[Fat]
	)
RETURN
	IF(
		ISBLANK(FatAtual) || FatAtual <= 0 || ISBLANK(ProdAtual),
		BLANK(),
		DIVIDE(AccIncluso, TotalGeral)
	)
```

Formato: `0.0%;-0.0%;0.0%`

#### Classe ABC Produto

Classificação Pareto do produto (A até 80%, B até 95%, C restante) baseada no faturamento acumulado anterior

```dax
Classe ABC Produto =
VAR FatAtual = [Faturamento]
VAR ProdAtual = SELECTEDVALUE(dProdutos[Produto])
VAR TabelaProdutos =
	ADDCOLUMNS(
		ALLSELECTED(dProdutos[Produto]),
		"Fat", [Faturamento]
	)
VAR TabelaComVenda =
	FILTER(TabelaProdutos, [Fat] > 0)
VAR TotalGeral =
	SUMX(TabelaComVenda, [Fat])
VAR AccAnt =
	SUMX(
		FILTER(
			TabelaComVenda,
			[Fat] > FatAtual || ([Fat] = FatAtual && dProdutos[Produto] < ProdAtual)
		),
		[Fat]
	)
VAR PctAnt =
	DIVIDE(AccAnt, TotalGeral)
RETURN
	IF(
		ISBLANK(FatAtual) || FatAtual <= 0 || ISBLANK(ProdAtual),
		BLANK(),
		IF(PctAnt < 0.80, "A", IF(PctAnt < 0.95, "B", "C"))
	)
```

#### Participação Cliente %

Participação percentual do faturamento do cliente no total faturado do contexto

```dax
Participação Cliente % =
DIVIDE([Faturamento], CALCULATE([Faturamento], ALLSELECTED(dClientes[Cliente])))
```

Formato: `0.0%;-0.0%;0.0%`

#### Acumulado Cliente %

Percentual acumulado do faturamento dos clientes até o item atual inclusive

```dax
Acumulado Cliente % =
VAR FatAtual = [Faturamento]
VAR CliAtual = SELECTEDVALUE(dClientes[Cliente])
VAR TabelaClientes =
	ADDCOLUMNS(
		ALLSELECTED(dClientes[Cliente]),
		"Fat", [Faturamento]
	)
VAR TabelaComVenda =
	FILTER(TabelaClientes, [Fat] > 0)
VAR TotalGeral =
	SUMX(TabelaComVenda, [Fat])
VAR AccIncluso =
	SUMX(
		FILTER(
			TabelaComVenda,
			[Fat] > FatAtual || ([Fat] = FatAtual && dClientes[Cliente] <= CliAtual)
		),
		[Fat]
	)
RETURN
	IF(
		ISBLANK(FatAtual) || FatAtual <= 0 || ISBLANK(CliAtual),
		BLANK(),
		DIVIDE(AccIncluso, TotalGeral)
	)
```

Formato: `0.0%;-0.0%;0.0%`

#### Classe ABC Cliente

Classificação Pareto do cliente (A até 80%, B até 95%, C restante) baseada no faturamento acumulado anterior

```dax
Classe ABC Cliente =
VAR FatAtual = [Faturamento]
VAR CliAtual = SELECTEDVALUE(dClientes[Cliente])
VAR TabelaClientes =
	ADDCOLUMNS(
		ALLSELECTED(dClientes[Cliente]),
		"Fat", [Faturamento]
	)
VAR TabelaComVenda =
	FILTER(TabelaClientes, [Fat] > 0)
VAR TotalGeral =
	SUMX(TabelaComVenda, [Fat])
VAR AccAnt =
	SUMX(
		FILTER(
			TabelaComVenda,
			[Fat] > FatAtual || ([Fat] = FatAtual && dClientes[Cliente] < CliAtual)
		),
		[Fat]
	)
VAR PctAnt =
	DIVIDE(AccAnt, TotalGeral)
RETURN
	IF(
		ISBLANK(FatAtual) || FatAtual <= 0 || ISBLANK(CliAtual),
		BLANK(),
		IF(PctAnt < 0.80, "A", IF(PctAnt < 0.95, "B", "C"))
	)
```

#### Produtos Classe A

Quantidade de produtos classificados na faixa A de faturamento

```dax
Produtos Classe A =
VAR TabelaProdutos =
	ADDCOLUMNS(
		ALLSELECTED(dProdutos[Produto]),
		"Fat", [Faturamento]
	)
VAR TabelaComVenda =
	FILTER(TabelaProdutos, [Fat] > 0)
VAR TotalGeral =
	SUMX(TabelaComVenda, [Fat])
VAR TabelaClassificada =
	ADDCOLUMNS(
		TabelaComVenda,
		"ClasseABC",
		VAR F = [Fat]
		VAR P = dProdutos[Produto]
		VAR AccAnt =
			SUMX(
				FILTER(TabelaComVenda, [Fat] > F || ([Fat] = F && dProdutos[Produto] < P)),
				[Fat]
			)
		VAR PctAnt = DIVIDE(AccAnt, TotalGeral)
		RETURN
			IF(PctAnt < 0.80, "A", IF(PctAnt < 0.95, "B", "C"))
	)
RETURN
	COUNTROWS(FILTER(TabelaClassificada, [ClasseABC] = "A"))
```

Formato: `#,0`

#### Clientes Classe A

Quantidade de clientes classificados na faixa A de faturamento

```dax
Clientes Classe A =
VAR TabelaClientes =
	ADDCOLUMNS(
		ALLSELECTED(dClientes[Cliente]),
		"Fat", [Faturamento]
	)
VAR TabelaComVenda =
	FILTER(TabelaClientes, [Fat] > 0)
VAR TotalGeral =
	SUMX(TabelaComVenda, [Fat])
VAR TabelaClassificada =
	ADDCOLUMNS(
		TabelaComVenda,
		"ClasseABC",
		VAR F = [Fat]
		VAR C = dClientes[Cliente]
		VAR AccAnt =
			SUMX(
				FILTER(TabelaComVenda, [Fat] > F || ([Fat] = F && dClientes[Cliente] < C)),
				[Fat]
			)
		VAR PctAnt = DIVIDE(AccAnt, TotalGeral)
		RETURN
			IF(PctAnt < 0.80, "A", IF(PctAnt < 0.95, "B", "C"))
	)
RETURN
	COUNTROWS(FILTER(TabelaClassificada, [ClasseABC] = "A"))
```

Formato: `#,0`

#### Participação Classe A Produtos %

Concentração percentual do faturamento gerado pelos produtos da classe A

```dax
Participação Classe A Produtos % =
VAR TabelaProdutos =
	ADDCOLUMNS(
		ALLSELECTED(dProdutos[Produto]),
		"Fat", [Faturamento]
	)
VAR TabelaComVenda =
	FILTER(TabelaProdutos, [Fat] > 0)
VAR TotalGeral =
	SUMX(TabelaComVenda, [Fat])
VAR TabelaClassificada =
	ADDCOLUMNS(
		TabelaComVenda,
		"ClasseABC",
		VAR F = [Fat]
		VAR P = dProdutos[Produto]
		VAR AccAnt =
			SUMX(
				FILTER(TabelaComVenda, [Fat] > F || ([Fat] = F && dProdutos[Produto] < P)),
				[Fat]
			)
		VAR PctAnt = DIVIDE(AccAnt, TotalGeral)
		RETURN
			IF(PctAnt < 0.80, "A", IF(PctAnt < 0.95, "B", "C"))
	)
VAR FatA =
	SUMX(FILTER(TabelaClassificada, [ClasseABC] = "A"), [Fat])
RETURN
	DIVIDE(FatA, TotalGeral)
```

Formato: `0.0%;-0.0%;0.0%`

#### Participação Top 5 Clientes %

Percentual do faturamento concentrado nos 5 maiores clientes

```dax
Participação Top 5 Clientes % =
VAR TabelaClientes =
	ADDCOLUMNS(
		ALLSELECTED(dClientes[Cliente]),
		"Fat", [Faturamento]
	)
VAR TabelaComVenda =
	FILTER(TabelaClientes, [Fat] > 0)
VAR TotalGeral =
	SUMX(TabelaComVenda, [Fat])
VAR Top5Fat =
	SUMX(TOPN(5, TabelaComVenda, [Fat], DESC), [Fat])
RETURN
	DIVIDE(Top5Fat, TotalGeral)
```

Formato: `0.0%;-0.0%;0.0%`

#### Qtd Produtos Classe

Quantidade de produtos pertencentes à classe da linha na matriz

```dax
Qtd Produtos Classe =
VAR ClasseSel = SELECTEDVALUE(dClasse[Classe])
VAR TabelaProdutos =
	ADDCOLUMNS(
		ALLSELECTED(dProdutos[Produto]),
		"Fat", [Faturamento]
	)
VAR TabelaComVenda =
	FILTER(TabelaProdutos, [Fat] > 0)
VAR TotalGeral =
	SUMX(TabelaComVenda, [Fat])
VAR TabelaClassificada =
	ADDCOLUMNS(
		TabelaComVenda,
		"ClasseABC",
		VAR F = [Fat]
		VAR P = dProdutos[Produto]
		VAR AccAnt =
			SUMX(
				FILTER(TabelaComVenda, [Fat] > F || ([Fat] = F && dProdutos[Produto] < P)),
				[Fat]
			)
		VAR PctAnt = DIVIDE(AccAnt, TotalGeral)
		RETURN
			IF(PctAnt < 0.80, "A", IF(PctAnt < 0.95, "B", "C"))
	)
RETURN
	IF(
		ISBLANK(ClasseSel),
		BLANK(),
		COUNTROWS(FILTER(TabelaClassificada, [ClasseABC] = ClasseSel))
	)
```

Formato: `#,0`

#### Fat % Classe Produtos

Participação percentual do faturamento da classe de produtos selecionada

```dax
Fat % Classe Produtos =
VAR ClasseSel = SELECTEDVALUE(dClasse[Classe])
VAR TabelaProdutos =
	ADDCOLUMNS(
		ALLSELECTED(dProdutos[Produto]),
		"Fat", [Faturamento]
	)
VAR TabelaComVenda =
	FILTER(TabelaProdutos, [Fat] > 0)
VAR TotalGeral =
	SUMX(TabelaComVenda, [Fat])
VAR TabelaClassificada =
	ADDCOLUMNS(
		TabelaComVenda,
		"ClasseABC",
		VAR F = [Fat]
		VAR P = dProdutos[Produto]
		VAR AccAnt =
			SUMX(
				FILTER(TabelaComVenda, [Fat] > F || ([Fat] = F && dProdutos[Produto] < P)),
				[Fat]
			)
		VAR PctAnt = DIVIDE(AccAnt, TotalGeral)
		RETURN
			IF(PctAnt < 0.80, "A", IF(PctAnt < 0.95, "B", "C"))
	)
VAR FatClasse =
	SUMX(FILTER(TabelaClassificada, [ClasseABC] = ClasseSel), [Fat])
RETURN
	IF(
		ISBLANK(ClasseSel),
		BLANK(),
		DIVIDE(FatClasse, TotalGeral)
	)
```

Formato: `0.0%;-0.0%;0.0%`

#### Qtd Clientes Classe

Quantidade de clientes pertencentes à classe da linha na matriz

```dax
Qtd Clientes Classe =
VAR ClasseSel = SELECTEDVALUE(dClasse[Classe])
VAR TabelaClientes =
	ADDCOLUMNS(
		ALLSELECTED(dClientes[Cliente]),
		"Fat", [Faturamento]
	)
VAR TabelaComVenda =
	FILTER(TabelaClientes, [Fat] > 0)
VAR TotalGeral =
	SUMX(TabelaComVenda, [Fat])
VAR TabelaClassificada =
	ADDCOLUMNS(
		TabelaComVenda,
		"ClasseABC",
		VAR F = [Fat]
		VAR C = dClientes[Cliente]
		VAR AccAnt =
			SUMX(
				FILTER(TabelaComVenda, [Fat] > F || ([Fat] = F && dClientes[Cliente] < C)),
				[Fat]
			)
		VAR PctAnt = DIVIDE(AccAnt, TotalGeral)
		RETURN
			IF(PctAnt < 0.80, "A", IF(PctAnt < 0.95, "B", "C"))
	)
RETURN
	IF(
		ISBLANK(ClasseSel),
		BLANK(),
		COUNTROWS(FILTER(TabelaClassificada, [ClasseABC] = ClasseSel))
	)
```

Formato: `#,0`

#### Fat % Classe Clientes

Participação percentual do faturamento da classe de clientes selecionada

```dax
Fat % Classe Clientes =
VAR ClasseSel = SELECTEDVALUE(dClasse[Classe])
VAR TabelaClientes =
	ADDCOLUMNS(
		ALLSELECTED(dClientes[Cliente]),
		"Fat", [Faturamento]
	)
VAR TabelaComVenda =
	FILTER(TabelaClientes, [Fat] > 0)
VAR TotalGeral =
	SUMX(TabelaComVenda, [Fat])
VAR TabelaClassificada =
	ADDCOLUMNS(
		TabelaComVenda,
		"ClasseABC",
		VAR F = [Fat]
		VAR C = dClientes[Cliente]
		VAR AccAnt =
			SUMX(
				FILTER(TabelaComVenda, [Fat] > F || ([Fat] = F && dClientes[Cliente] < C)),
				[Fat]
			)
		VAR PctAnt = DIVIDE(AccAnt, TotalGeral)
		RETURN
			IF(PctAnt < 0.80, "A", IF(PctAnt < 0.95, "B", "C"))
	)
VAR FatClasse =
	SUMX(FILTER(TabelaClassificada, [ClasseABC] = ClasseSel), [Fat])
RETURN
	IF(
		ISBLANK(ClasseSel),
		BLANK(),
		DIVIDE(FatClasse, TotalGeral)
	)
```

Formato: `0.0%;-0.0%;0.0%`

### 7 Estoque

#### Cobertura Média (dias)

Média simples dos dias de cobertura de estoque para produtos com saldo positivo

```dax
Cobertura Média (dias) =
CALCULATE(
	AVERAGE(fEstoque[Cobertura (dias)]),
	fEstoque[Saldo] > 0
)
```

Formato: `0.0`

#### Giro Médio

Giro médio anual do estoque calculado sobre o mix de produtos

```dax
Giro Médio =
AVERAGE(fEstoque[Giro Anual])
```

Formato: `0.0`

#### Itens em Ruptura

Quantidade de produtos classe A em situação crítica de ruptura com cobertura inferior a 7 dias

```dax
Itens em Ruptura =
VAR Tab =
	ADDCOLUMNS(
		ALLSELECTED(dProdutos[Produto]),
		"Fat", [Faturamento],
		"Cob", CALCULATE(SELECTEDVALUE(fEstoque[Cobertura (dias)])),
		"PC", CALCULATE(SELECTEDVALUE(fEstoque[Pedido de Compra Aberto])),
		"VMD", CALCULATE(SELECTEDVALUE(fEstoque[Venda Média Diária])),
		"Preco", CALCULATE(SELECTEDVALUE(dProdutos[Preço de Tabela]))
	)
VAR TabVenda = FILTER(Tab, [Fat] > 0)
VAR Total = SUMX(TabVenda, [Fat])
VAR TabClasse =
	ADDCOLUMNS(
		TabVenda,
		"Classe",
		VAR F = [Fat]
		VAR P = dProdutos[Produto]
		VAR Acum = SUMX(FILTER(TabVenda, [Fat] > F || ([Fat] = F && dProdutos[Produto] < P)), [Fat])
		RETURN IF(DIVIDE(Acum, Total) < 0.80, "A", IF(DIVIDE(Acum, Total) < 0.95, "B", "C"))
	)
RETURN
	COUNTROWS(FILTER(TabClasse, [Classe] = "A" && NOT ISBLANK([Cob]) && [Cob] < 7))
```

Formato: `#,0`

#### Venda 30d em Risco

Faturamento estimado em risco nos próximos 30 dias para os produtos classe A em ruptura

```dax
Venda 30d em Risco =
VAR Tab =
	ADDCOLUMNS(
		ALLSELECTED(dProdutos[Produto]),
		"Fat", [Faturamento],
		"Cob", CALCULATE(SELECTEDVALUE(fEstoque[Cobertura (dias)])),
		"PC", CALCULATE(SELECTEDVALUE(fEstoque[Pedido de Compra Aberto])),
		"VMD", CALCULATE(SELECTEDVALUE(fEstoque[Venda Média Diária])),
		"Preco", CALCULATE(SELECTEDVALUE(dProdutos[Preço de Tabela]))
	)
VAR TabVenda = FILTER(Tab, [Fat] > 0)
VAR Total = SUMX(TabVenda, [Fat])
VAR TabClasse =
	ADDCOLUMNS(
		TabVenda,
		"Classe",
		VAR F = [Fat]
		VAR P = dProdutos[Produto]
		VAR Acum = SUMX(FILTER(TabVenda, [Fat] > F || ([Fat] = F && dProdutos[Produto] < P)), [Fat])
		RETURN IF(DIVIDE(Acum, Total) < 0.80, "A", IF(DIVIDE(Acum, Total) < 0.95, "B", "C"))
	)
RETURN
	SUMX(FILTER(TabClasse, [Classe] = "A" && NOT ISBLANK([Cob]) && [Cob] < 7), [VMD] * [Preco] * 30)
```

Formato: `"R$"\ #,0.00;-"R$"\ #,0.00;"R$"\ #,0.00`

#### Itens sem Pedido de Compra

Quantidade de produtos classe A em ruptura que não possuem pedido de compra aberto

```dax
Itens sem Pedido de Compra =
VAR Tab =
	ADDCOLUMNS(
		ALLSELECTED(dProdutos[Produto]),
		"Fat", [Faturamento],
		"Cob", CALCULATE(SELECTEDVALUE(fEstoque[Cobertura (dias)])),
		"PC", CALCULATE(SELECTEDVALUE(fEstoque[Pedido de Compra Aberto])),
		"VMD", CALCULATE(SELECTEDVALUE(fEstoque[Venda Média Diária])),
		"Preco", CALCULATE(SELECTEDVALUE(dProdutos[Preço de Tabela]))
	)
VAR TabVenda = FILTER(Tab, [Fat] > 0)
VAR Total = SUMX(TabVenda, [Fat])
VAR TabClasse =
	ADDCOLUMNS(
		TabVenda,
		"Classe",
		VAR F = [Fat]
		VAR P = dProdutos[Produto]
		VAR Acum = SUMX(FILTER(TabVenda, [Fat] > F || ([Fat] = F && dProdutos[Produto] < P)), [Fat])
		RETURN IF(DIVIDE(Acum, Total) < 0.80, "A", IF(DIVIDE(Acum, Total) < 0.95, "B", "C"))
	)
RETURN
	COUNTROWS(FILTER(TabClasse, [Classe] = "A" && NOT ISBLANK([Cob]) && [Cob] < 7 && [PC] = "não"))
```

Formato: `#,0`

#### Itens em Excesso

Quantidade de produtos classe C com estoque excedente acima de 120 dias de cobertura

```dax
Itens em Excesso =
VAR Tab =
	ADDCOLUMNS(
		ALLSELECTED(dProdutos[Produto]),
		"Fat", [Faturamento],
		"Cob", CALCULATE(SELECTEDVALUE(fEstoque[Cobertura (dias)])),
		"PC", CALCULATE(SELECTEDVALUE(fEstoque[Pedido de Compra Aberto])),
		"VMD", CALCULATE(SELECTEDVALUE(fEstoque[Venda Média Diária])),
		"Preco", CALCULATE(SELECTEDVALUE(dProdutos[Preço de Tabela]))
	)
VAR TabVenda = FILTER(Tab, [Fat] > 0)
VAR Total = SUMX(TabVenda, [Fat])
VAR TabClasse =
	ADDCOLUMNS(
		TabVenda,
		"Classe",
		VAR F = [Fat]
		VAR P = dProdutos[Produto]
		VAR Acum = SUMX(FILTER(TabVenda, [Fat] > F || ([Fat] = F && dProdutos[Produto] < P)), [Fat])
		RETURN IF(DIVIDE(Acum, Total) < 0.80, "A", IF(DIVIDE(Acum, Total) < 0.95, "B", "C"))
	)
RETURN
	COUNTROWS(FILTER(TabClasse, [Classe] = "C" && NOT ISBLANK([Cob]) && [Cob] > 120))
```

Formato: `#,0`

#### Alerta Situação

Situação de alerta de estoque do produto (Ruptura para classe A < 7d ou Excesso para classe C > 120d)

```dax
Alerta Situação =
VAR Classe = [Classe ABC Produto]
VAR Cob = CALCULATE(SELECTEDVALUE(fEstoque[Cobertura (dias)]))
RETURN
	SWITCH(
		TRUE(),
		ISBLANK(Cob) || ISBLANK(Classe), BLANK(),
		Classe = "A" && Cob < 7, "Ruptura",
		Classe = "C" && Cob > 120, "Excesso",
		BLANK()
	)
```

#### Alerta Classe

Classe ABC do produto quando em situação de alerta

```dax
Alerta Classe =
VAR Situacao = [Alerta Situação]
RETURN
	IF(NOT ISBLANK(Situacao), [Classe ABC Produto])
```

#### Alerta Saldo

Saldo físico de estoque do produto quando em situação de alerta

```dax
Alerta Saldo =
VAR Situacao = [Alerta Situação]
RETURN
	IF(NOT ISBLANK(Situacao), CALCULATE(SUM(fEstoque[Saldo])))
```

Formato: `#,0`

#### Alerta Cobertura

Dias de cobertura do produto quando em situação de alerta

```dax
Alerta Cobertura =
VAR Situacao = [Alerta Situação]
RETURN
	IF(NOT ISBLANK(Situacao), CALCULATE(SELECTEDVALUE(fEstoque[Cobertura (dias)])))
```

Formato: `0.0`

### 8 Textos

#### Título Dashboard

Título executivo dinâmico da página de visão comercial com indicadores-chave

```dax
Título Dashboard =
VAR AnoSel = SELECTEDVALUE(dCalendario[Ano], "2024–2025")
VAR FatMi = FORMAT(DIVIDE([Faturamento], 1000000), "#,0.0")
VAR AtingFmt = FORMAT([Atingimento %], "0.0%")
VAR ConvFmt = FORMAT([Taxa de Conversão], "0.0%")
RETURN
	AnoSel & " — R$ " & FatMi & " mi faturados, " & AtingFmt & " da meta e " & ConvFmt & " de conversão"
```

#### Título ABC

Título dinâmico da página de Curva ABC e Estoque com o total de produtos classe A

```dax
Título ABC =
VAR N = [Produtos Classe A]
VAR NFmt = IF(ISBLANK(N), "—", FORMAT(N, "#,0"))
RETURN
	"Curva ABC e estoque — " & NFmt & " produtos concentram 80% do faturamento"
```

#### Data Atualização

Data da última venda disponível na base de dados

```dax
Data Atualização =
"Dados até " & FORMAT(MAX(dCalendario[Data]), "dd/mm/yyyy")
```

### 9 HTML

#### Card Faturamento

Card HTML de KPI do Faturamento com valor em mi/mil, chip YoY, minigráfico e alertas

```dax
Card Faturamento =
VAR BaseVal = [Faturamento]
VAR VAbs = ABS(BaseVal)
VAR ValorFmt =
	SWITCH(
		TRUE(),
		ISBLANK(BaseVal), "—",
		VAbs >= 1000000, "R$ " & FORMAT(DIVIDE(BaseVal, 1000000), "#,0.0") & " mi",
		VAbs >= 1000, "R$ " & FORMAT(DIVIDE(BaseVal, 1000), "#,0.0") & " mil",
		"R$ " & FORMAT(BaseVal, "#,0")
	)
VAR VarYoY = [Faturamento YoY %]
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
				[Faturamento],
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
VAR FatQ1 = CALCULATE([Faturamento], ALL(dCalendario[Trimestre], dCalendario[Mês], dCalendario[Mês Número], dCalendario[Data]), dCalendario[Trimestre] = 1)
VAR FatQ2 = CALCULATE([Faturamento], ALL(dCalendario[Trimestre], dCalendario[Mês], dCalendario[Mês Número], dCalendario[Data]), dCalendario[Trimestre] = 2)
VAR FatQ3 = CALCULATE([Faturamento], ALL(dCalendario[Trimestre], dCalendario[Mês], dCalendario[Mês Número], dCalendario[Data]), dCalendario[Trimestre] = 3)
VAR FatQ4 = CALCULATE([Faturamento], ALL(dCalendario[Trimestre], dCalendario[Mês], dCalendario[Mês Número], dCalendario[Data]), dCalendario[Trimestre] = 4)
VAR IsQ4Melhor = (FatQ4 > FatQ1 && FatQ4 > FatQ2 && FatQ4 > FatQ3)
VAR MargemVal = [Margem R$]
VAR MargemFmt =
	SWITCH(
		TRUE(),
		ISBLANK(MargemVal), "—",
		ABS(MargemVal) >= 1000000, "R$ " & FORMAT(DIVIDE(MargemVal, 1000000), "#,0.0") & " mi",
		ABS(MargemVal) >= 1000, "R$ " & FORMAT(DIVIDE(MargemVal, 1000), "#,0.0") & " mil",
		"R$ " & FORMAT(MargemVal, "#,0")
	)
VAR ContextoTxt = IF(IsQ4Melhor, "Q4 é o melhor trimestre da série", "margem " & MargemFmt)
VAR AlertaHtml =
	SWITCH(
		TRUE(),
		ISBLANK(VarYoY), "<div class='kpi-alerta-texto kpi-aviso-neutro'>■ sem base comparativa</div>",
		VarYoY >= 0, "<div class='kpi-alerta-texto kpi-aviso-good'>▲ faturamento em alta vs ano anterior</div>",
		"<div class='kpi-alerta-texto kpi-aviso-warn'>▼ faturamento em queda vs ano anterior</div>"
	)
RETURN
	IF(
		ISBLANK(BaseVal),
		"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>1</span></div><span class='kpi-titulo'>FATURAMENTO</span></div><span class='kpi-origem'>ERP</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
		"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>1</span></div><span class='kpi-titulo'>FATURAMENTO</span></div><span class='kpi-origem'>ERP</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValorFmt & "</div><div class='kpi-linha-chip'><span class='" & ChipClasse & "'>" & ChipTexto & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & ContextoTxt & "</div>" & AlertaHtml & "</div>"
	)
```

#### Card Margem

Card HTML de KPI da Margem com percentual, chip em p.p., minigráfico e alerta de desconto elevado

```dax
Card Margem =
VAR BaseVal = [Margem %]
VAR ValorFmt = IF(ISBLANK(BaseVal), "—", FORMAT(BaseVal, "0.0%"))
VAR VarPP = [Margem Var p.p.]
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
				[Margem %],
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
VAR MargemVal = [Margem R$]
VAR MargemFmt =
	SWITCH(
		TRUE(),
		ISBLANK(MargemVal), "—",
		ABS(MargemVal) >= 1000000, "R$ " & FORMAT(DIVIDE(MargemVal, 1000000), "#,0.0") & " mi",
		ABS(MargemVal) >= 1000, "R$ " & FORMAT(DIVIDE(MargemVal, 1000), "#,0.0") & " mil",
		"R$ " & FORMAT(MargemVal, "#,0")
	)
VAR ContextoTxt = "margem bruta " & MargemFmt
VAR DescontoPct = [Desconto %]
VAR AlertaHtml =
	IF(
		DescontoPct > 0.08,
		"<div class='kpi-alerta-texto kpi-aviso-neg'>! desconto elevado em " & FORMAT(DescontoPct, "0.0%") & "</div>",
		IF(
			ISBLANK(VarPP),
			"<div class='kpi-alerta-texto kpi-aviso-neutro'>■ sem base comparativa</div>",
			IF(
				VarPP >= 0,
				"<div class='kpi-alerta-texto kpi-aviso-good'>■ margem sob controle</div>",
				"<div class='kpi-alerta-texto kpi-aviso-warn'>▼ margem em queda vs ano anterior</div>"
			)
		)
	)
RETURN
	IF(
		ISBLANK(BaseVal),
		"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>2</span></div><span class='kpi-titulo'>MARGEM BRUTA</span></div><span class='kpi-origem'>ERP</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
		"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>2</span></div><span class='kpi-titulo'>MARGEM BRUTA</span></div><span class='kpi-origem'>ERP</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValorFmt & "</div><div class='kpi-linha-chip'><span class='" & ChipClasse & "'>" & ChipTexto & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & ContextoTxt & "</div>" & AlertaHtml & "</div>"
	)
```

#### Card Ticket Médio

Card HTML de KPI do Ticket Médio com valor inteiro, chip de variação %, total de pedidos e minigráfico

```dax
Card Ticket Médio =
VAR BaseVal = [Ticket Médio]
VAR ValorFmt = IF(ISBLANK(BaseVal), "—", "R$ " & FORMAT(BaseVal, "#,0"))
VAR VarPct = [Ticket Médio Var %]
VAR ChipClasse = IF(VarPct >= 0, "kpi-chip kpi-bom", "kpi-chip kpi-ruim")
VAR ChipSinal = IF(VarPct >= 0, "▲ ", "▼ ")
VAR ChipTexto = IF(ISBLANK(VarPct), "—", ChipSinal & FORMAT(ABS(VarPct), "0.0%"))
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
				[Ticket Médio],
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
VAR QtdPeds = [Pedidos]
VAR ContextoTxt = FORMAT(QtdPeds, "#,0") & " pedidos no período"
VAR AlertaHtml =
	SWITCH(
		TRUE(),
		ISBLANK(VarPct), "<div class='kpi-alerta-texto kpi-aviso-neutro'>■ sem base comparativa</div>",
		VarPct >= 0, "<div class='kpi-alerta-texto kpi-aviso-good'>▲ ticket médio em expansão</div>",
		"<div class='kpi-alerta-texto kpi-aviso-warn'>▼ ticket médio abaixo do ano anterior</div>"
	)
RETURN
	IF(
		ISBLANK(BaseVal),
		"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>3</span></div><span class='kpi-titulo'>TICKET MÉDIO</span></div><span class='kpi-origem'>Vendas</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
		"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>3</span></div><span class='kpi-titulo'>TICKET MÉDIO</span></div><span class='kpi-origem'>Vendas</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValorFmt & "</div><div class='kpi-linha-chip'><span class='" & ChipClasse & "'>" & ChipTexto & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & ContextoTxt & "</div>" & AlertaHtml & "</div>"
	)
```

#### Card Atingimento

Card HTML de KPI do Atingimento da Meta com valor %, chip em p.p., meta monetária e alerta da regional mais fraca

```dax
Card Atingimento =
VAR BaseVal = [Atingimento %]
VAR ValorFmt = IF(ISBLANK(BaseVal), "—", FORMAT(BaseVal, "0.0%"))
VAR VarPP = [Atingimento Var p.p.]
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
				[Atingimento %],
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
VAR MetaVal = [Meta]
VAR MetaFmt =
	SWITCH(
		TRUE(),
		ISBLANK(MetaVal), "—",
		ABS(MetaVal) >= 1000000, "R$ " & FORMAT(DIVIDE(MetaVal, 1000000), "#,0.0") & " mi",
		ABS(MetaVal) >= 1000, "R$ " & FORMAT(DIVIDE(MetaVal, 1000), "#,0.0") & " mil",
		"R$ " & FORMAT(MetaVal, "#,0")
	)
VAR ContextoTxt = "meta de " & MetaFmt
VAR TabelaRegionais =
	ADDCOLUMNS(
		ALLSELECTED(dVendedores[Regional]),
		"AtingReg", [Atingimento %]
	)
VAR MenorAting = MINX(FILTER(TabelaRegionais, NOT ISBLANK([AtingReg])), [AtingReg])
VAR PiorRegional =
	SELECTCOLUMNS(
		TOPN(1, FILTER(TabelaRegionais, NOT ISBLANK([AtingReg])), [AtingReg], ASC),
		"Reg", dVendedores[Regional]
	)
VAR NomeRegional = MINX(PiorRegional, [Reg])
VAR AlertaHtml =
	IF(
		NOT ISBLANK(NomeRegional) && MenorAting < 0.90,
		"<div class='kpi-alerta-texto kpi-aviso-neg'>! " & NomeRegional & " em " & FORMAT(MenorAting, "0.0%") & " da meta</div>",
		IF(
			BaseVal >= 1.0,
			"<div class='kpi-alerta-texto kpi-aviso-good'>■ meta superada no período</div>",
			"<div class='kpi-alerta-texto kpi-aviso-warn'>■ atingimento próximo da meta</div>"
		)
	)
RETURN
	IF(
		ISBLANK(BaseVal),
		"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>4</span></div><span class='kpi-titulo'>ATINGIMENTO META</span></div><span class='kpi-origem'>Metas</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
		"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>4</span></div><span class='kpi-titulo'>ATINGIMENTO META</span></div><span class='kpi-origem'>Metas</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValorFmt & "</div><div class='kpi-linha-chip'><span class='" & ChipClasse & "'>" & ChipTexto & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & ContextoTxt & "</div>" & AlertaHtml & "</div>"
	)
```

#### Card Conversão

Card HTML de KPI da Taxa de Conversão do Funil com leads convertidos e alerta do gargalo entre etapas

```dax
Card Conversão =
VAR BaseVal = [Taxa de Conversão]
VAR ValorFmt = IF(ISBLANK(BaseVal), "—", FORMAT(BaseVal, "0.0%"))
VAR ConvAnt = CALCULATE([Taxa de Conversão], SAMEPERIODLASTYEAR(dCalendario[Data]))
VAR VarPP = IF(NOT ISBLANK(ConvAnt), ([Taxa de Conversão] - ConvAnt) * 100)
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
				[Taxa de Conversão],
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
VAR Ganhas = [Oportunidades Ganhas]
VAR Leads = [Oportunidades]
VAR ContextoTxt = FORMAT(Ganhas, "#,0") & " ganhas de " & FORMAT(Leads, "#,0") & " leads"
VAR C_Qual = [Conversão Qualificação]
VAR C_Prop = [Conversão Proposta]
VAR C_Neg  = [Conversão Negociação]
VAR C_Fech = [Conversão Fechamento]
VAR MenorTaxa = MIN(MIN(C_Qual, C_Prop), MIN(C_Neg, C_Fech))
VAR EtapaGargalo =
	SWITCH(
		MenorTaxa,
		C_Neg, "Proposta → Negociação",
		C_Prop, "Qualificação → Proposta",
		C_Qual, "Prospecção → Qualificação",
		C_Fech, "Negociação → Fechamento",
		"Proposta → Negociação"
	)
VAR AlertaHtml =
	IF(
		EtapaGargalo = "Proposta → Negociação",
		"<div class='kpi-alerta-texto kpi-aviso-neg'>! gargalo entre Proposta e Negociação</div>",
		"<div class='kpi-alerta-texto kpi-aviso-warn'>! menor conversão: " & EtapaGargalo & "</div>"
	)
RETURN
	IF(
		ISBLANK(BaseVal),
		"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>5</span></div><span class='kpi-titulo'>CONVERSÃO FUNIL</span></div><span class='kpi-origem'>CRM</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
		"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>5</span></div><span class='kpi-titulo'>CONVERSÃO FUNIL</span></div><span class='kpi-origem'>CRM</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValorFmt & "</div><div class='kpi-linha-chip'><span class='" & ChipClasse & "'>" & ChipTexto & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & ContextoTxt & "</div>" & AlertaHtml & "</div>"
	)
```

#### Card Produtos A

Card HTML de KPI dos Produtos Classe A com contagem de itens, % do catálogo e receita gerada

```dax
Card Produtos A =
VAR BaseVal = [Produtos Classe A]
VAR ValorFmt = IF(ISBLANK(BaseVal), "—", FORMAT(BaseVal, "#,0") & " itens")
VAR TotalCatalogo = CALCULATE(DISTINCTCOUNT(dProdutos[ID Produto]), ALLSELECTED(dProdutos))
VAR PctCatalogo = DIVIDE(BaseVal, TotalCatalogo)
VAR ChipClasse = "kpi-chip kpi-bom"
VAR ChipTexto = IF(ISBLANK(PctCatalogo), "—", FORMAT(PctCatalogo, "0.0%"))
VAR ChipLab = "do catálogo"
VAR Meses = SELECTCOLUMNS({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "M", [Value])
VAR TabelaValores =
	ADDCOLUMNS(
		Meses,
		"Val",
		VAR MesNum = [M]
		RETURN
			CALCULATE(
				[Faturamento],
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
VAR PctFatA = [Participação Classe A Produtos %]
VAR ContextoTxt = "geram " & FORMAT(PctFatA, "0.0%") & " do faturamento"
VAR AlertaHtml = "<div class='kpi-alerta-texto kpi-aviso-good'>■ alta concentração no mix de produtos</div>"
RETURN
	IF(
		ISBLANK(BaseVal),
		"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>1</span></div><span class='kpi-titulo'>PRODUTOS CLASSE A</span></div><span class='kpi-origem'>Curva ABC</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
		"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>1</span></div><span class='kpi-titulo'>PRODUTOS CLASSE A</span></div><span class='kpi-origem'>Curva ABC</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValorFmt & "</div><div class='kpi-linha-chip'><span class='" & ChipClasse & "'>" & ChipTexto & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & ContextoTxt & "</div>" & AlertaHtml & "</div>"
	)
```

#### Card Clientes A

Card HTML de KPI dos Clientes Classe A com contagem de parceiros, % da carteira e concentração top 5

```dax
Card Clientes A =
VAR BaseVal = [Clientes Classe A]
VAR ValorFmt = IF(ISBLANK(BaseVal), "—", FORMAT(BaseVal, "#,0") & " clientes")
VAR TotalCarteira = CALCULATE(DISTINCTCOUNT(dClientes[ID Cliente]), ALLSELECTED(dClientes))
VAR PctCarteira = DIVIDE(BaseVal, TotalCarteira)
VAR ChipClasse = "kpi-chip kpi-bom"
VAR ChipTexto = IF(ISBLANK(PctCarteira), "—", FORMAT(PctCarteira, "0.0%"))
VAR ChipLab = "da carteira"
VAR Meses = SELECTCOLUMNS({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "M", [Value])
VAR TabelaValores =
	ADDCOLUMNS(
		Meses,
		"Val",
		VAR MesNum = [M]
		RETURN
			CALCULATE(
				[Faturamento],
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
VAR Top5 = [Participação Top 5 Clientes %]
VAR ContextoTxt = "top 5 = " & FORMAT(Top5, "0.0%") & " das vendas"
VAR AlertaHtml = "<div class='kpi-alerta-texto kpi-aviso-warn'>! concentração relevante nos maiores clientes</div>"
RETURN
	IF(
		ISBLANK(BaseVal),
		"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>2</span></div><span class='kpi-titulo'>CLIENTES CLASSE A</span></div><span class='kpi-origem'>Curva ABC</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
		"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>2</span></div><span class='kpi-titulo'>CLIENTES CLASSE A</span></div><span class='kpi-origem'>Curva ABC</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValorFmt & "</div><div class='kpi-linha-chip'><span class='" & ChipClasse & "'>" & ChipTexto & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & ContextoTxt & "</div>" & AlertaHtml & "</div>"
	)
```

#### Card Cobertura

Card HTML de KPI da Cobertura de Estoque com dias médios, giro anual e faixa de meta recomendada

```dax
Card Cobertura =
VAR BaseVal = [Cobertura Média (dias)]
VAR ValorFmt = IF(ISBLANK(BaseVal), "—", FORMAT(BaseVal, "0.0") & " dias")
VAR Giro = [Giro Médio]
VAR ChipClasse = "kpi-chip kpi-bom"
VAR ChipTexto = IF(ISBLANK(Giro), "—", FORMAT(Giro, "0.0") & "×")
VAR ChipLab = "giro ao ano"
VAR Meses = SELECTCOLUMNS({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "M", [Value])
VAR TabelaValores =
	ADDCOLUMNS(
		Meses,
		"Val",
		VAR MesNum = [M]
		RETURN
			CALCULATE(
				[Faturamento],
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
VAR ContextoTxt = "giro de " & FORMAT(Giro, "0.0") & "× ao ano"
VAR AlertaHtml =
	IF(
		BaseVal >= 30 && BaseVal <= 60,
		"<div class='kpi-alerta-texto kpi-aviso-good'>■ dentro da meta (30 a 60 dias)</div>",
		"<div class='kpi-alerta-texto kpi-aviso-warn'>! fora da faixa recomendada (30–60 dias)</div>"
	)
RETURN
	IF(
		ISBLANK(BaseVal),
		"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>3</span></div><span class='kpi-titulo'>COBERTURA MÉDIA</span></div><span class='kpi-origem'>Estoque</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
		"<div class='kpi'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>3</span></div><span class='kpi-titulo'>COBERTURA MÉDIA</span></div><span class='kpi-origem'>Estoque</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValorFmt & "</div><div class='kpi-linha-chip'><span class='" & ChipClasse & "'>" & ChipTexto & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & ContextoTxt & "</div>" & AlertaHtml & "</div>"
	)
```

#### Card Ruptura

Card HTML de KPI do Risco de Ruptura em alerta vermelho com venda em risco e itens sem pedido aberto

```dax
Card Ruptura =
VAR BaseVal = [Itens em Ruptura]
VAR ValorFmt = IF(ISBLANK(BaseVal), "—", FORMAT(BaseVal, "#,0") & " itens")
VAR ChipClasse = "kpi-chip kpi-ruim"
VAR ChipTexto = "Classe A"
VAR ChipLab = "cobertura < 7d"
VAR Meses = SELECTCOLUMNS({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "M", [Value])
VAR TabelaValores =
	ADDCOLUMNS(
		Meses,
		"Val",
		VAR MesNum = [M]
		RETURN
			CALCULATE(
				[Faturamento],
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
VAR VendaRisco = [Venda 30d em Risco]
VAR VendaRiscoFmt =
	SWITCH(
		TRUE(),
		ISBLANK(VendaRisco), "—",
		ABS(VendaRisco) >= 1000000, "R$ " & FORMAT(DIVIDE(VendaRisco, 1000000), "#,0.0") & " mi",
		ABS(VendaRisco) >= 1000, "R$ " & FORMAT(DIVIDE(VendaRisco, 1000), "#,0.0") & " mil",
		"R$ " & FORMAT(VendaRisco, "#,0")
	)
VAR ContextoTxt = VendaRiscoFmt & " de venda em risco (30d)"
VAR SemPedido = [Itens sem Pedido de Compra]
VAR AlertaHtml =
	IF(
		SemPedido > 0,
		"<div class='kpi-alerta-texto kpi-aviso-neg'>! " & SemPedido & " itens sem pedido de compra aberto</div>",
		"<div class='kpi-alerta-texto kpi-aviso-good'>■ todos os itens com pedido aberto</div>"
	)
RETURN
	IF(
		ISBLANK(BaseVal),
		"<div class='kpi kpi-alerta'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>4</span></div><span class='kpi-titulo'>RISCO DE RUPTURA</span></div><span class='kpi-origem'>Estoque</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
		"<div class='kpi kpi-alerta'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>4</span></div><span class='kpi-titulo'>RISCO DE RUPTURA</span></div><span class='kpi-origem'>Estoque</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValorFmt & "</div><div class='kpi-linha-chip'><span class='" & ChipClasse & "'>" & ChipTexto & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & ContextoTxt & "</div>" & AlertaHtml & "</div>"
	)
```

#### Barra Lateral HTML

Barra lateral completa em HTML Content (272x1080 px) com logo, navegação de páginas (página 1 ativa), seções e rodapé

```dax
Barra Lateral HTML =
VAR DataTexto = [Data Atualização]
RETURN
	"<div class='sidebar-container'><div class='side-logo'><div class='side-logo-icon'>V</div><div class='side-logo-text'><span class='side-logo-nome'>Vértice</span><span class='side-logo-sub'>Distribuidora fictícia</span></div></div><div class='side-btn-recolher'><div class='side-btn-icon'><div class='side-btn-div'></div><span class='side-btn-arrow'>‹</span></div></div><div class='side-sec-paginas'>PÁGINAS</div><div class='side-item side-item-ativo' style='top:116px;'><div class='side-icon-grade'><span></span><span></span><span></span><span></span></div><span class='side-item-label'>Visão comercial</span></div><div class='side-item' style='top:164px;'><div class='side-icon-linhas'><span></span><span></span><span></span></div><span class='side-item-label'>Curva ABC e Estoque</span></div><div class='side-sec-filtros'>FILTROS</div><div class='side-label-filtro' style='top:258px;'>ANO</div><div class='side-label-filtro' style='top:332px;'>MÊS</div><div class='side-label-filtro' style='top:406px;'>REGIONAL</div><div class='side-label-filtro' style='top:480px;'>VENDEDOR</div><div class='side-btn-limpar' style='top:562px;'><span class='side-icon-limpar'>⟲</span><span class='side-label-limpar'>Limpar filtros</span></div><div class='side-rodape'><div class='side-rodape-data'>" & DataTexto & "</div><div class='side-rodape-sub'>Empresa fictícia · dados sintéticos</div><div class='side-rodape-assina'>Henry Santos | Power BI & Data Design</div></div></div>"
```

#### Barra Lateral HTML Pág2

Barra lateral completa em HTML Content (272x1080 px) com página 2 ativa (Curva ABC e Estoque)

```dax
Barra Lateral HTML Pág2 =
VAR DataTexto = [Data Atualização]
RETURN
	"<div class='sidebar-container'><div class='side-logo'><div class='side-logo-icon'>V</div><div class='side-logo-text'><span class='side-logo-nome'>Vértice</span><span class='side-logo-sub'>Distribuidora fictícia</span></div></div><div class='side-btn-recolher'><div class='side-btn-icon'><div class='side-btn-div'></div><span class='side-btn-arrow'>‹</span></div></div><div class='side-sec-paginas'>PÁGINAS</div><div class='side-item' style='top:116px;'><div class='side-icon-grade'><span></span><span></span><span></span><span></span></div><span class='side-item-label'>Visão comercial</span></div><div class='side-item side-item-ativo' style='top:164px;'><div class='side-icon-linhas'><span></span><span></span><span></span></div><span class='side-item-label'>Curva ABC e Estoque</span></div><div class='side-sec-filtros'>FILTROS</div><div class='side-label-filtro' style='top:258px;'>ANO</div><div class='side-label-filtro' style='top:332px;'>MÊS</div><div class='side-label-filtro' style='top:406px;'>REGIONAL</div><div class='side-label-filtro' style='top:480px;'>VENDEDOR</div><div class='side-btn-limpar' style='top:562px;'><span class='side-icon-limpar'>⟲</span><span class='side-label-limpar'>Limpar filtros</span></div><div class='side-rodape'><div class='side-rodape-data'>" & DataTexto & "</div><div class='side-rodape-sub'>Empresa fictícia · dados sintéticos</div><div class='side-rodape-assina'>Henry Santos | Power BI & Data Design</div></div></div>"
```

#### Trilho HTML

Trilho estreito retrátil em HTML Content (64x1080 px) com botão expandir, ícones de páginas e contador de filtros ativos

```dax
Trilho HTML =
VAR F_Ano = IF(ISFILTERED(dCalendario[Ano]), 1, 0)
VAR F_Mes = IF(ISFILTERED(dCalendario[Mês]) || ISFILTERED(dCalendario[Mês Número]), 1, 0)
VAR F_Reg = IF(ISFILTERED(dVendedores[Regional]), 1, 0)
VAR F_Vend = IF(ISFILTERED(dVendedores[Vendedor]), 1, 0)
VAR QtdFiltros = F_Ano + F_Mes + F_Reg + F_Vend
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
VAR RegSel = SELECTEDVALUE(dVendedores[Regional])
VAR RegAtivo = NOT ISBLANK(RegSel)
VAR RegTxt = IF(RegAtivo, "Regional: " & RegSel, "Regional: todas")
VAR RegClasse = IF(RegAtivo, "header-chip header-chip-ativo", "header-chip")
VAR VendSel = SELECTEDVALUE(dVendedores[Vendedor])
VAR VendAtivo = NOT ISBLANK(VendSel)
VAR VendTxt = IF(VendAtivo, "Vendedor: " & VendSel, "Vendedor: todos")
VAR VendClasse = IF(VendAtivo, "header-chip header-chip-ativo", "header-chip")
VAR DataTexto = [Data Atualização]
RETURN
	"<div class='header-container'><div class='header-logo'><div class='header-logo-icon'>V</div><div class='header-logo-text'><span class='header-logo-nome'>Vértice</span><span class='header-logo-sub'>Distribuidora fictícia</span></div></div><div class='header-espaco-vazio'></div><div class='header-chips'><span class='" & AnoClasse & "'>" & AnoTxt & "</span><span class='" & MesClasse & "'>" & MesTxt & "</span><span class='" & RegClasse & "'>" & RegTxt & "</span><span class='" & VendClasse & "'>" & VendTxt & "</span><span class='header-data'>" & DataTexto & "</span></div></div>"
```
