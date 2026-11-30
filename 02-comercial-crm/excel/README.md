# Dashboard Comercial e Curva ABC — Excel (`02-comercial-crm/excel/`)

Painel executivo comercial, Curva ABC de produtos e clientes, ranking de vendedores, funil de CRM e monitoramento de estoques da empresa fictícia **Vértice Distribuidora**, construído em Excel (`.xlsx`) com **100% das métricas, rankings, classificações e gráficos alimentados por fórmulas vivas** compatíveis com Excel 2016 ou superior.

## 1. Como gerar o arquivo

A partir da raiz do repositório (utilizando Python 3.12 com `-I -B` e `xlsxwriter` 3.2):

```bash
python -I -B 02-comercial-crm/excel/gerar_excel_comercial.py
```

O script lê os CSVs de `02-comercial-crm/dados/csv/` (UTF-8 com BOM, separador `;`) por caminho relativo e gera deterministicamente `02-comercial-crm/excel/Dashboard_Comercial_Curva_ABC.xlsx`. Como o `xlsxwriter` grava apenas as expressões das fórmulas (sem valores em cache), abra o arquivo no Excel e salve para persistir o cache calculado (ou utilize `.\finalizar_excel.ps1`).

## 2. Estrutura das abas e nomes definidos

| Ordem | Aba | Conteúdo |
|---|---|---|
| 1 | `Dashboard` | Painel visual executivo em tema claro (`#F4F6FA` / `#FFFFFF`), 3 controles com validação de dados (`pAno`, `pLimiteRuptura`, `pLimiteExcesso`), 5 cards de KPI, 6 gráficos nativos e 2 painéis de resumo (Curva ABC e Alertas de Estoque). Ativa ao abrir. |
| 2 | `Curva_ABC` | Curva ABC dinâmica de **Produtos** (200 itens, bloco esquerdo) e de **Clientes** (300 clientes, bloco direito), com rankings dinâmicos, % do total, % acumulado e classe pela regra Pareto 80/15/5, acompanhados de resumos executivos no topo. |
| 3 | `Vendedores` | Ranking dos 12 vendedores ordenados por fórmula pelo atingimento da meta em `pAno`, com formatação condicional (verde ≥ 100%, âmbar 90–99%, vermelho < 90%) e resumo consolidado por regional. |
| 4 | `Funil_CRM` | Funil comercial por etapas (`Prospecção`, `Qualificação`, `Proposta`, `Negociação`, `Fechado ganho`), taxas de conversão de passagem e global, ciclo médio de venda e eficiência por canal com apuração de CAC. |
| 5 | `Estoque` | Posição em 31/12/2025: cobertura média, giro médio anual, cobertura por categoria e tabelas dinâmicas de alertas (Top 10 menores coberturas / rupturas e Top 10 maiores coberturas / excessos). |
| 6 | `Base_Vendas` | Tabela oficial `tVendas` (~25 mil linhas): colunas de entrada (`A:K`) e colunas calculadas estruturadas (`L:T`: `Ano`, `Mês`, `Ano-Mês`, `Margem`, `Categoria`, `Regional`, `Vendedor`, `Cliente`, `Primeira Linha Pedido`). |
| 7 | `Base_Metas` | Tabela oficial `tMetas` (288 linhas): `Ano-Mês`, `ID Vendedor`, `Meta`, `Ano`, `Mês`, `Vendedor`, `Regional`. |
| 8 | `Base_Pipeline` | Tabela oficial `tPipeline` (1.480 linhas): oportunidades comerciais com datas das etapas, resultado, valor, motivo de perda, ano de criação, vendedor, cliente e dias de ciclo. |
| 9 | `Base_Marketing` | Tabela oficial `tMarketing` (48 linhas): investimentos mensais por canal de aquisição em 2025. |
| 10 | `Base_Estoque` | Tabela oficial `tEstoque` (200 linhas): saldo, custo unitário, venda média diária, cobertura em dias, giro anual, pedido de compra aberto e status dinâmico. |
| 11 | `Cadastros` | Tabelas de dimensão oficiais dispostas lado a lado: `tClientes` (colunas `A:G`), `tProdutos` (`I:M`) e `tVendedores` (`O:Q`). |
| 12 | `Apoio` | *(Oculta)* Motor de agregação analítica que alimenta todos os gráficos nativos, rankings com desempate determinístico, séries de cobertura de estoque e cartões de KPI do `Dashboard`. |

### Nomes definidos globais
- **`pAno`**: célula de seleção do ano comercial (`2024` ou `2025`, padrão `2025`).
- **`pLimiteRuptura`**: teto de cobertura em dias para classificação de ruptura crítica (padrão `7` dias).
- **`pLimiteExcesso`**: piso de cobertura em dias para classificação de excesso de estoque (padrão `120` dias).

## 3. Como colar uma base nova

1. **Vendas (`Base_Vendas`):** selecione as linhas de dados das colunas de entrada **`A:K`** (`ID Item` até `Custo Total`) na Tabela `tVendas` e cole os novos lançamentos. O Excel expandirá automaticamente a tabela e propagará as fórmulas estruturadas das colunas **`L:T`**.
2. **Metas (`Base_Metas`):** atualize ou adicione linhas nas colunas **`A:C`** (`Ano-Mês`, `ID Vendedor`, `Meta`). As colunas **`D:G`** recalcularão automaticamente.
3. **Pipeline CRM (`Base_Pipeline`):** cole as novas oportunidades nas colunas **`A:L`** da Tabela `tPipeline`. As colunas **`M:P`** apurarão automaticamente o ano, nomes e dias de ciclo.
4. **Marketing (`Base_Marketing`):** atualize os investimentos nas colunas **`A:C`**.
5. **Estoque (`Base_Estoque`):** atualize as fotos de posição nas colunas **`A:G`**. As colunas **`H:M`** recalcularão categorias, classe ABC e status de ruptura/excesso.
6. **Novos cadastros (`Cadastros`):** se houver novos clientes, produtos ou vendedores, insira-os previamente nas respectivas tabelas `tClientes`, `tProdutos` ou `tVendedores`.

## 4. Convenções e regras de negócio

- **Regra Pareto 80/15/5:** em ordem decrescente de faturamento do `pAno`, o item é classificado como **A** enquanto o faturamento acumulado *anterior* a ele for estritamente menor que 80% do total; como **B** enquanto for menor que 95%; e como **C** no restante. Produtos sem vendas no ano selecionado são ordenados no fim e atribuídos à classe C.
- **Contagem distinta de pedidos sem sobrecarga de cálculo:** a coluna calculada `Primeira Linha Pedido` em `tVendas` sinaliza com `1` exclusivamente a primeira linha de cada pedido (`=IF(MATCH([@[ID Pedido]],tVendas[ID Pedido],0)=(ROW()-ROW(tVendas[[#Headers],[ID Pedido]])),1,0)`). Isso permite apurar pedidos distintos e ticket médio instantaneamente via `SUMIFS` com complexidade $O(N)$, sem a lentidão de fórmulas matriciais pesadas como `SUMPRODUCT(1/COUNTIF)`.
- **Desempate determinístico de rankings:** todo ordenamento em fórmulas vivas utiliza a expressão `=RANK(val, intervalo, 0) + COUNTIF(topo:val, val) - 1` com valores pré-arredondados a centavos (`ROUND(..., 2)`), eliminando distorções de ponto flutuante do IEEE 754 e garantindo correspondências biunívocas em `INDEX/MATCH`.
- **Independência de idioma em datas:** nenhuma fórmula utiliza strings literais de formatação como `TEXT(x, "yyyy")` (que falham no Excel em português). Todas as extrações temporais usam funções canônicas `YEAR()`, `MONTH()`, `DAY()` e concatenações seguras.
- **Gráficos condicionais sem macros:** o gráfico de cobertura de estoque por categoria utiliza 3 séries sobrepostas com 100% de overlap (`Normal`, `Ruptura < pLimiteRuptura`, `Excesso > pLimiteExcesso`), colorindo automaticamente as barras em índigo, vermelho ou âmbar sem necessidade de código VBA.

## 5. Limitações

- **Pipeline e Marketing disponíveis apenas para 2025:** a base sintética contempla histórico detalhado de pipeline CRM e verba de marketing apenas para 2025. Quando `pAno = 2024` é selecionado, métricas dependentes de marketing (como CAC) e variações YoY exibem `"–"` de forma limpa, sem gerar erros de cálculo (`#DIV/0!`, `#N/D`, `#VALOR!` ou `#REF!`).
- **Cache inicial de fórmulas:** arquivos gerados diretamente via `xlsxwriter` armazenam a árvore de fórmulas sem os valores calculados em cache. O recálculo integral ocorre automaticamente na primeira abertura no Microsoft Excel.

## Fluxo de geração (3 passos)

```powershell
python -I -B 02-comercial-crm/excel/gerar_excel_comercial.py   # 1. gera o .xlsx com fórmulas vivas
.\02-comercial-crm\excel\finalizar_excel.ps1                  # 2. recalcula tudo e salva pelo Excel
python -I -B 02-comercial-crm/excel/sanitizar_metadados.py     # 3. autor "Henry Santos", sem empresa
```

## Conferência e homologação visual (`30/11/2026`)

- `conferir_excel.ps1`: `0` erros de fórmula em 5 cenários de `pAno` / `pLimiteRuptura` / `pLimiteExcesso`.
- Exportado por `exportar_painel_pdf.ps1` e renderizado em `150 dpi` ([`docs/dashboard_comercial.png`](docs/dashboard_comercial.png)): cards de KPI, funil CRM, Curva ABC (`42 / 55 / 103` produtos; `40 / 77 / 183` clientes), ranking dos 12 vendedores e painéis de ruptura/excesso renderizados sem `###` ou erros.

![Prévia visual do Dashboard Comercial](docs/dashboard_comercial.png)
