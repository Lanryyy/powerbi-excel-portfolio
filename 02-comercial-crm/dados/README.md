# Dados Sintéticos — Projeto 2 (Comercial, CRM & Estoque)

Conjunto de dados sintéticos e determinísticos da empresa fictícia **Vértice Distribuidora** (distribuidora atacadista de alimentos, higiene, descartáveis e papelaria atendendo quatro regionais: Sudeste, Sul, Nordeste e Norte), cobrindo o período fechado de **2024-01-01 a 2025-12-31** (24 meses), com semente fixa `20251231`.

## Como gerar e validar

A partir da raiz do repositório (usando Python 3.12 com `-I -B` e `openpyxl`):

```bash
python -I -B 02-comercial-crm/dados/gerar_dados_comerciais.py
python -I -B 02-comercial-crm/dados/validar_dados.py
```

O gerador não utiliza relógio do sistema nem rede e normaliza os metadados dos arquivos `.xlsx`; duas execuções produzem arquivos idênticos byte a byte. O validador executa 90 checagens de integridade referencial, limites de tolerância e regras de negócio, saindo com código 0 apenas se todas passarem.

## Arquivos produzidos

- `base_comercial_crm.xlsx`: abas `dCalendario`, `dClientes`, `dProdutos`, `dVendedores`, `fVendas`, `fMetas`, `fPipeline`, `fMarketing` e `fEstoque`.
- `csv/*.csv`: um arquivo CSV por tabela (UTF-8 com BOM, separador `;`, ponto decimal, datas ISO `AAAA-MM-DD`).
- `gabarito.json`: resumo executivo e métricas de controle geradas diretamente a partir da base final para auditoria automática.

## Esquema das tabelas

| Tabela | Grão | Colunas principais |
|---|---|---|
| `dCalendario` | 1 dia (731 linhas) | `data`, `ano`, `trimestre` (1–4), `mes` (1–12), `nome_mes` (`jan`..`dez`), `ano_mes` (`AAAA-MM`), `dia_semana` |
| `dVendedores` | 1 vendedor (12 linhas) | `id_vendedor`, `vendedor`, `regional` (Sudeste, Sul, Nordeste, Norte — 3 vendedores por regional) |
| `dClientes` | 1 cliente B2B (300 linhas) | `id_cliente`, `cliente`, `regional`, `uf`, `segmento` (Mercado, Padaria, Restaurante, Atacarejo, Conveniência, Escola), `canal_origem` (Indicação, Site, Feiras, Prospecção ativa), `data_primeira_compra` |
| `dProdutos` | 1 produto (200 linhas) | `id_produto`, `produto`, `categoria` (8 categorias: Bebidas, Mercearia, Higiene e Limpeza, Laticínios, Congelados, Descartáveis, Papelaria, Utilidades), `custo_unitario`, `preco_tabela` |
| `fVendas` | 1 item de pedido (~25 mil linhas) | `id_item`, `id_pedido`, `data`, `id_cliente`, `id_vendedor`, `id_produto`, `quantidade`, `preco_unitario`, `desconto_pct`, `valor_liquido` (= quantidade × preço × (1 − desconto)), `custo_total` (= quantidade × custo_unitario) |
| `fMetas` | vendedor × mês (288 linhas) | `ano_mes`, `id_vendedor`, `meta` (12 vendedores × 12 meses × 2 anos) |
| `fPipeline` | 1 oportunidade (1.480 linhas) | `id_oportunidade`, `id_cliente`, `canal_origem`, `id_vendedor`, `data_criacao`, `data_qualificacao`, `data_proposta`, `data_negociacao`, `data_fechamento`, `resultado` (Ganho, Perdido, Em andamento), `valor`, `motivo_perda` |
| `fMarketing` | canal × mês em 2025 (48 linhas) | `ano_mes`, `canal_origem`, `investimento` (4 canais × 12 meses de 2025) |
| `fEstoque` | foto em 2025-12-31 (200 linhas) | `id_produto`, `saldo`, `custo_unitario`, `venda_media_diaria` (últimos 90 dias), `cobertura_dias` (= saldo ÷ venda_media_diaria), `giro_anual` (= custo das vendas dos últimos 12 meses ÷ valor médio do estoque), `pedido_compra_aberto` (sim \| não) |

## Histórias de negócio e calibrações incorporadas

1. **Sazonalidade e Q4 Forte:** O faturamento cresce 11,3% de 2024 (R$ 29,1 mi) para 2025 (R$ 32,4 mi). O 4º trimestre de 2025 soma R$ 9,8 mi (out 3,0 mi, nov 3,2 mi, dez 3,6 mi), configurando o pico anual de vendas.
2. **Compressão de Margem em Higiene e Limpeza:** A margem bruta global cai de 25,7% (2024) para 24,8% (2025), puxada por descontos crescentes em Higiene e Limpeza (desconto médio de ~6% em jan/2025 a ~21% em dez/2025), cuja margem cai de ~33% para ~26% (as demais categorias mantêm margens próprias, entre ~16% e ~30%).
3. **Distribuição Regional e Desempenho de Vendedores:**
   - Sudeste lidera (R$ 12,9 mi), seguido por Sul (R$ 8,1 mi), Nordeste (R$ 6,7 mi) e Norte (R$ 4,7 mi).
   - O atingimento global de 2025 é de 96,2% da meta (R$ 33,68 mi orçados).
   - Destaques individuais: Rafael Torres supera a meta com 128,3%, enquanto a regional Norte apresenta sub-atingimento consistente (80,95%), com Larissa Nunes a 78,2% e Patrícia Lima a 80,2%.
4. **Concentração de Clientes e Curva ABC (Regra 80/15/5):**
   - Produtos: classe A 42 itens (80,2% das vendas), B 55 itens (14,9%), C 102 itens (4,9%); um dos 200 produtos não vende em 2025.
   - Clientes: classe A 40 clientes (80,2%), B 77 (14,8%), C 183 (5,0%); os 5 maiores somam 31%.
   - **Regra Pareto 80/15/5 (a mesma do Excel e do Power BI):** em ordem decrescente de faturamento, o item é A enquanto o acumulado *anterior* a ele for < 80% do total, B enquanto for < 95% e C no restante. As contagens do `gabarito.json` saem dos dados com essa regra.
   - Os 5 maiores clientes B2B concentram exatamente 31,0% do faturamento de 2025.
5. **Funil Comercial e Eficiência de Marketing:**
   - Funil com 1.480 oportunidades em 2025, afunilando para 910 qualificações, 520 propostas, 330 negociações e 272 vendas ganhas (conversão total de 18,38%). O maior gargalo de conversão ocorre entre **Qualificação e Proposta** (57,1% de passagem; queda de 42,9%), seguido por Proposta → Negociação (63,5% de passagem).
   - O canal **Indicação** possui a maior taxa de conversão (30,91%) e o menor Custo de Aquisição de Clientes (CAC de R$ 900,00), enquanto **Prospecção Ativa** demanda CAC de R$ 2.900,00 para conversão de 11,95%.
6. **Risco de Ruptura e Excesso de Estoque (31/12/2025):**
   - Cobertura média da distribuidora: 46,1 dias, com giro anual de 7,89×.
   - Ruptura Crítica: Exatamente 9 produtos da Classe A estão com cobertura crítica (< 7 dias), totalizando R$ 1,34 mi em vendas estimadas para os próximos 30 dias. Desses, 3 produtos de alto giro não possuem pedido de compra aberto (incluindo "Iogurte natural 170 g", "Leite integral 1 L" e "Queijo mussarela 500 g").
   - Excesso: 19 itens da Classe C pela regra Pareto 80/15/5 acumulam cobertura superior a 120 dias (20 itens no recorte por ID do `gabarito.json`, que inclui "Copo descartável 200 mL" com 148 dias — classificado como B pela venda de 2025 — além de "Caderno universitário" com 163 dias e saldo de 6.200 un).
