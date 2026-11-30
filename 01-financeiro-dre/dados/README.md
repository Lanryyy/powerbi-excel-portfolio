# Dados Sintéticos — Projeto 1 (Financeiro & DRE)

Conjunto de dados sintéticos e determinísticos da empresa fictícia **Norte Embalagens** (indústria de embalagens de porte médio), cobrindo o período fechado de **2024-01-01 a 2025-12-31** (24 meses), com semente fixa `20251231`.

## Como gerar e validar

A partir da raiz do repositório (usando Python 3.12 com `-I -B` e `openpyxl`):

```bash
python -I -B 01-financeiro-dre/dados/gerar_dados_financeiros.py
python -I -B 01-financeiro-dre/dados/validar_dados.py
```

O gerador não utiliza relógio do sistema nem rede e normaliza os metadados dos arquivos `.xlsx`; duas execuções produzem arquivos idênticos byte a byte.

## Arquivos produzidos

- `base_financeira_erp.xlsx`: abas `fLancamentos`, `fTitulos`, `dPlanoContas`, `dCentroCusto`, `dCalendario`.
- `orcamento_anual.xlsx`: aba `fOrcamento` (12 meses de 2025).
- `csv/*.csv`: um arquivo CSV por tabela (UTF-8 com BOM, separador `;`, ponto decimal, datas `AAAA-MM-DD`).
- `gabarito.json`: totais de conferência gerados diretamente a partir da base final.

## Esquema das tabelas

| Tabela | Grão | Colunas |
|---|---|---|
| `dCalendario` | 1 dia (731 linhas) | `data`, `ano`, `trimestre` (1–4), `mes` (1–12), `nome_mes` (`jan`..`dez`), `ano_mes` (`AAAA-MM`), `dia_semana` |
| `dCentroCusto` | 1 centro de custo (8 linhas) | `id_cc`, `centro_custo` (`Produção`, `Comercial`, `Logística`, `Marketing`, `Administrativo`, `Financeiro`, `TI`, `Diretoria`) |
| `dPlanoContas` | 1 conta contábil (25 linhas) | `id_conta`, `conta`, `grupo_dre`, `linha_dre`, `ordem`, `natureza` (`fixa`\|`variável`), `sinal` (`+1`\|`-1`) |
| `fLancamentos` | 1 lançamento (5.000 linhas) | `id_lancamento`, `data`, `id_conta`, `id_cc`, `valor`, `historico`, `documento` |
| `fOrcamento` | mês × conta × centro (468 linhas) | `ano_mes`, `id_conta`, `id_cc`, `valor_orcado` |
| `fTitulos` | 1 título (1.200 linhas) | `id_titulo`, `tipo` (`Receber`\|`Pagar`), `parceiro`, `emissao`, `vencimento`, `pagamento`, `valor`, `status` (`Pago`\|`Em aberto`\|`Vencido` em `2025-12-31`) |

## Convenções de sinal e estrutura da DRE

- **Lançamentos e Orçamento (`fLancamentos.valor` e `fOrcamento.valor_orcado`):**
  - Receitas (`dPlanoContas.sinal = +1`): valores **positivos**.
  - Deduções, custos e despesas (`dPlanoContas.sinal = -1`): valores **negativos**.
  - A soma simples de `valor` (ou `valor_orcado`) sobre qualquer grupo de linhas entrega diretamente o subtotal contábil (Receita Líquida, Lucro Bruto, EBITDA e Lucro Líquido).
- **Ordem das linhas da DRE (`linha_dre` e subtotais calculados):**
  1. `Receita Bruta`
  2. `(−) Deduções`
  3. **Receita Líquida** *(subtotal = 1 + 2)*
  4. `(−) CMV`
  5. **Lucro Bruto** *(subtotal = 3 + 4)*
  6. `(−) Despesas de Venda`
  7. `(−) Despesas Fixas`
  8. **EBITDA** *(subtotal = 5 + 6 + 7)*
  9. `(−) Depreciação e Financeiro`
  10. `(−) IR/CSLL`
  11. **Lucro Líquido** *(subtotal = 8 + 9 + 10)*
- **Títulos (`fTitulos.valor`):** valores sempre positivos; a natureza do fluxo é dada por `tipo` (`Receber` ou `Pagar`) e a situação na data de corte (`2025-12-31`) por `status`.
