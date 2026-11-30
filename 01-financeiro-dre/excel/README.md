# Dashboard Financeiro e DRE Executivo — Excel (`01-financeiro-dre/excel/`)

Painel executivo e Demonstrativo do Resultado do Exercício (DRE) da empresa fictícia **Norte Embalagens**, construído em Excel (`.xlsx`) com **100% das métricas, demonstrativos e gráficos alimentados por fórmulas vivas** compatíveis com Excel 2016 ou superior.

## 1. Como gerar o arquivo

A partir da raiz do repositório (utilizando Python 3.12 com `-I -B` e `xlsxwriter` 3.2):

```bash
python -I -B 01-financeiro-dre/excel/gerar_excel_dre.py
```

O script lê os CSVs de `01-financeiro-dre/dados/csv/` (UTF-8 com BOM, separador `;`) por caminho relativo e gera deterministicamente `01-financeiro-dre/excel/Dashboard_Financeiro_DRE_Executivo.xlsx`. Como o `xlsxwriter` grava apenas as expressões das fórmulas (sem valores em cache), abra o arquivo no Excel e salve para persistir o cache calculado.

## 2. Estrutura das abas e nomes definidos

| Ordem | Aba | Conteúdo |
|---|---|---|
| 1 | `Dashboard` | Painel visual em tema escuro (`#0D1524` / `#162236`), 3 controles com validação de dados (`pAno`, `pMesCorte`, `pDataRef`), 5 cards de KPI, 4 gráficos nativos e DRE gerencial resumida (7 linhas). |
| 2 | `DRE_Gerencial` | Demonstrativo completo (11 linhas) dividido em 3 blocos: **Mensal** (`Jan`–`Dez` + `Total Ano`), **Acumulado até `pMesCorte`** e **Ano Fechado**, com Realizado, `% AV`, Orçado, `Desvio R$`, `Desvio %`, Ano Anterior e `% AH`. |
| 3 | `Base_Lancamentos` | Tabela oficial `tLancamentos` (~5.000 linhas): colunas de entrada (`Data`, `ID Conta`, `ID CC`, `Valor`, `Histórico`, `Documento`) e colunas calculadas (`Ano`, `Mês`, `Ano-Mês`, `Conta`, `Linha DRE`, `Centro de Custo`). |
| 4 | `Base_Orcamento` | Tabela oficial `tOrcamento` (468 linhas): colunas de entrada (`Ano-Mês`, `ID Conta`, `ID CC`, `Valor Orçado`) e colunas calculadas (`Ano`, `Mês`, `Linha DRE`, `Centro de Custo`). |
| 5 | `Base_Titulos` | Tabela oficial `tTitulos` (1.200 linhas): `ID Título`, `Tipo`, `Parceiro`, `Emissão`, `Vencimento`, `Pagamento`, `Valor`, `Status`. |
| 6 | `Cadastros` | Tabelas de dimensão `tPlanoContas` e `tCentroCusto` dispostas lado a lado. |
| 7 | `Apoio` | *(Oculta)* Séries calculadas por fórmula que alimentam os 4 gráficos do `Dashboard` (cascata DRE, evolução mensal, ranking de centros de custo e aging de recebíveis) e a apuração de inadimplência. |

## 3. Como colar uma base nova

1. **Lançamentos (`Base_Lancamentos`):** selecione as linhas de dados das colunas de entrada **`A:F`** (`Data` até `Documento`) na Tabela `tLancamentos`, substitua pelos novos lançamentos ou cole novas linhas imediatamente abaixo da tabela. O Excel expandirá automaticamente a Tabela `tLancamentos` e propagará as fórmulas estruturadas das colunas **`G:L`** (`Ano`, `Mês`, `Ano-Mês`, `Conta`, `Linha DRE` e `Centro de Custo`).
2. **Orçamento (`Base_Orcamento`):** atualize ou adicione linhas nas colunas de entrada **`A:D`** (`Ano-Mês` no formato `AAAA-MM`, `ID Conta`, `ID CC`, `Valor Orçado`) da Tabela `tOrcamento`. As colunas **`E:H`** recalcularão automaticamente.
3. **Títulos (`Base_Titulos`):** cole a nova relação de títulos nas colunas **`A:H`** da Tabela `tTitulos` (mantendo `Pagamento` vazio para títulos ainda não liquidados).
4. **Novas contas ou centros de custo (`Cadastros`):** se a nova base contiver IDs inéditos, cadastre-os previamente em `tPlanoContas` ou `tCentroCusto`.

## 4. Convenções de sinal e desvios

- **Sinal contábil na base:** receitas possuem valor **positivo (`+`)** e deduções, custos, despesas e tributos possuem valor **negativo (`−`)** tanto em `tLancamentos` quanto em `tOrcamento`. Assim, todos os subtotais da DRE (`Receita Líquida`, `Lucro Bruto`, `EBITDA` e `Lucro Líquido`) resultam da soma direta das linhas anteriores.
- **Desvio contra o Orçado e Análise Horizontal (favorável = positivo):**
  - $\text{Desvio R\$} = \text{Realizado} - \text{Orçado}$
  - $\text{Desvio \%} = \dfrac{\text{Realizado} - \text{Orçado}}{|\text{Orçado}|}$
  - $\text{\% AH} = \dfrac{\text{Realizado} - \text{Ano Anterior}}{|\text{Ano Anterior}|}$
  - Como custos e despesas já estão negativos, gastar menos que o orçado gera $\text{Realizado} - \text{Orçado} > 0$ (desvio positivo = favorável, destacado em verde), enquanto gastar mais que o orçado ou faturar menos gera desvio negativo (desfavorável, destacado em vermelho).
- **Inadimplência %:** calculada dinamicamente em `pDataRef` como a razão entre títulos a `Receber` em aberto (emitidos até `pDataRef` e sem pagamento até `pDataRef`) vencidos há mais de 30 dias ($\text{Vencimento} < \text{pDataRef} - 30$) e o total da carteira a `Receber` em aberto em `pDataRef`.

## 5. Limitações

- **Orçamento disponível apenas para 2025:** a base sintética contempla orçamento apenas para 2025. Quando `pAno = 2024` é selecionado, as colunas de `Orçado`, `Desvio R$` e `Desvio %` exibem `"–"` sem gerar erros (`#DIV/0!` ou `#VALUE!`). Da mesma forma, como não há base de 2023, `Ano Anterior` e `% AH` exibem `"–"` quando `pAno = 2024`.
- **Cache inicial de fórmulas:** o arquivo gerado pelo script não traz resultados pré-calculados em cache (limitação de arquivos gerados fora do Excel); o recálculo completo ocorre automaticamente ao abrir a pasta de trabalho no Microsoft Excel.

## Fluxo de geração (3 passos)

O gerador usa `xlsxwriter`, que grava só as fórmulas. Para o arquivo trazer também os valores calculados (visualizadores e o GitHub não recalculam) e não carregar metadados pessoais:

```powershell
python -I -B gerar_excel_dre.py                 # 1. gera o .xlsx com fórmulas vivas
.\finalizar_excel.ps1                           # 2. o Excel recalcula tudo e salva (exige Excel instalado)
python -I -B sanitizar_metadados.py             # 3. autor "Henry Santos", sem empresa nos metadados
```

## Conferência feita

- 24 combinações de `pAno` (2024, 2025) × `pMesCorte` (1–12) sem nenhum `#REF!`, `#N/D`, `#DIV/0!` ou `#VALOR!`.
- DRE de 2025 igual ao `gabarito.json` (receita líquida R$ 40,0 mi, EBITDA R$ 5,5 mi, lucro líquido R$ 2,7 mi); acumulado de jun/2025 igual a um cálculo independente direto dos CSVs.
- As fórmulas de soma da DRE são arredondadas a centavos (`ROUND(…,2)`) para o erro de ponto flutuante não alterar margens e percentuais.
- Datas em texto usam `DAY/MONTH/YEAR`, sem `TEXT(..., "yyyy")`, que quebra no Excel em português.
- **Homologação visual (`30/11/2026`):** exportado pelo Excel COM para PDF e renderizado em PNG (`150 dpi`), confirmando `0` truncamentos (`###`) e layout íntegro ([`docs/dashboard_financeiro.png`](docs/dashboard_financeiro.png)).

![Prévia visual do Dashboard Financeiro](docs/dashboard_financeiro.png)
