# Relatório Executivo Q4 2025 — Projeto 2 (`02-comercial-crm/relatorio/`)

Relatório editorial de 10 páginas em A4 retrato para a empresa fictícia **Vértice Distribuidora**, diagramado no **DesignCraft**, com gráficos vetoriais SVG gerados em Python puro a partir dos mesmos CSVs do Excel e do Power BI, e validado via **PdfCraft**.

## Conteúdo

- `gerar_graficos_svg.py`: gera os 6 gráficos SVG em `graficos/` usando apenas biblioteca padrão do Python 3.12 (sem `matplotlib`).
- `gerar_relatorio_pdf.py`: monta `Relatorio_Executivo_Q4.designcraft` (10 páginas A4) e exporta `Relatorio_Executivo_Q4.pdf`.
- `Relatorio_Executivo_Q4.pdf` / `Relatorio_Executivo_Q4.designcraft`: PDF final e arquivo-fonte editável.
- `miniaturas/pag_01.png` .. `pag_10.png`: miniaturas (96 DPI) renderizadas pelo `pdfcraft-cli` para conferência visual e vitrine.

## Estrutura das 10 páginas

1. **Capa:** título, síntese numérica do fechamento, assinatura e nota de dados sintéticos.
2. **Sumário executivo:** 5 KPIs principais, 3 mensagens-chave e quadro consolidado 2024 × 2025 × Q4 2025.
3. **Vendas do trimestre × meta × Q4/2024:** evolução mensal 2025 × meta × 2024 e detalhamento Out/Nov/Dez.
4. **Regionais e vendedores:** faturamento por regional e ranking dos 12 vendedores (128,3% a 78,2%).
5. **Curva ABC de produtos:** Pareto 80/15/5 (42 A / 55 B / 103 C) e margem bruta das 8 categorias (compressão em Higiene e Limpeza).
6. **Clientes ABC e concentração:** Pareto de clientes (40 A / 77 B / 183 C) e Top 5 clientes somando 31,0% da receita.
7. **Funil e CRM:** passagem entre etapas destacando o gargalo Qualificação → Proposta (57,1%), ciclo médio de 24,3 dias e CAC por canal.
8. **Estoque em 31/12/2025:** cobertura por categoria, os 9 itens Classe A em ruptura (< 7 d, sendo 3 sem pedido aberto) e excesso Classe C (> 120 d).
9. **Recomendações e próximos passos:** plano de ação 0–15 / 30–60 / 90 dias e ritual de governança.
10. **Contracapa:** nota metodológica de paridade com Excel e Power BI e assinatura.

## Como regerar e validar

A partir da raiz do repositório:

```powershell
& $py -I -B -X utf8 02-comercial-crm/relatorio/gerar_graficos_svg.py
& $py -I -B -X utf8 02-comercial-crm/relatorio/gerar_relatorio_pdf.py
pdfcraft-cli info 02-comercial-crm/relatorio/Relatorio_Executivo_Q4.pdf
pdfcraft-cli check 02-comercial-crm/relatorio/Relatorio_Executivo_Q4.pdf
```
