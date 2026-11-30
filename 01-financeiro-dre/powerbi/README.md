# Power BI — Projeto 1 (Financeiro e DRE)

Projeto PBIP com modelo semântico em TMDL (`FinanceiroDRE.SemanticModel`) e relatório (`FinanceiroDRE.Report`). Empresa fictícia, dados sintéticos.

## Situação

| Parte | Situação |
|---|---|
| Modelo semântico (tabelas, relacionamentos, 69 medidas DAX) | Pronto e validado |
| Relatório: 2 páginas (Visão executiva com barra aberta/recolhida, DRE e Orçado × Realizado) | Pronto; validado no Desktop |

## Abrir

1. Gere os dados, se ainda não existirem: `python -I -B ..\dados\gerar_dados_financeiros.py`.
2. Abra `FinanceiroDRE.pbip` no Power BI Desktop.
3. O parâmetro `pPastaDados` aponta para `C:\Projetos\Portfolio-Freelancer\01-financeiro-dre\dados\csv`. Em outro local, ajuste-o em Transformar dados > Editar parâmetros e atualize.

## Atualizar e documentação

- A documentação do modelo e das medidas fica em [`../docs/powerbi_dax_measures.md`](../docs/powerbi_dax_measures.md) e é gerada do TMDL: `python -I -B -X utf8 tools\gerar_doc_medidas.py`.
- Mantenha o Power BI Desktop fechado durante edições externas de TMDL ou PBIR.

## Validação feita

Com o modelo carregado no Desktop e atualizado, as medidas foram consultadas por DAX e comparadas ao `gabarito.json` e ao Excel do projeto (ano 2025):

- DRE: receita bruta R$ 48,8 mi, receita líquida R$ 40,0 mi, EBITDA R$ 5,5 mi, lucro líquido R$ 2,7 mi; margens 34,0%, 13,75% e 6,75%.
- Orçado: receita líquida R$ 41,6 mi, EBITDA R$ 6,0 mi, lucro líquido R$ 3,1 mi; ano anterior (2024): R$ 36,52 mi e R$ 4,0 mi.
- Matriz da DRE (11 linhas): realizado, orçado, ano anterior, % AV, desvios e % AH iguais aos do Excel.
- Recebíveis em 31/12/2025: carteira R$ 7,97 mi, vencidos há mais de 30 dias R$ 0,27 mi, inadimplência 3,39% (ano anterior 2,30%); aging: 7,20 / 0,50 / 0,15 / 0,07 / 0,05 mi.
- Casos de borda: junho/2025 (YTD R$ 17,8 mi, referência 30/06), 2024 (orçado e ano anterior em branco, sem erro) e sem filtro de ano.

## Observações

- Ao salvar pelo Desktop, a serialização muda (fim de linha e `lineageTag`); commite só o que for intencional.
- Visuais personalizados (HTML Content e Deneb) vêm do AppSource e exigem internet na primeira carga.

## Relatório

- **Página 1, Visão executiva:** barra lateral com filtros de Ano, Mês e Centro de custo; 5 cards HTML (receita líquida, margem bruta, EBITDA, lucro líquido, inadimplência) com minigráfico e alerta; cascata da DRE, receita × despesa por mês e despesas por centro de custo (Deneb); DRE resumida (matriz).
- **Página 2, DRE e Orçado × Realizado:** DRE completa (realizado, % AV, orçado, desvios, ano anterior, % AH), maiores desvios contra o orçado e aging dos recebíveis.
- **Barra lateral retrátil:** o botão de recolher (Ctrl+clique no Desktop; clique simples no Service e em modo de leitura) alterna dois layouts por indicadores, preservando os filtros. A página 2 mantém a barra aberta; o botão dela abre a página 1 já recolhida.
- **Interação dos gráficos (Deneb):** o hover deixa a categoria inteira e as demais a 35%, com tooltip explicativo; o clique marca o item com contorno de 2 px e **filtra** os outros visuais (cards, matriz e demais gráficos); Ctrl seleciona vários; clique no vazio limpa.
- **Animações:** entrada de 550 ms com subida de 8 px, hover com sombra de 220 ms, barras crescendo em 600 ms e minigráfico em até 1.100 ms; respeita `prefers-reduced-motion`.

## Regerar o relatório

As páginas, visuais e indicadores são gerados por `tools/gerar_relatorio.mjs` (Node), com os gráficos em `tools/graficos_deneb.mjs`, o CSS dos cards em `tools/estilos_html.mjs` e o kit comum em `../../../shared/componentes/`. Com o Desktop **fechado**:

```bash
node tools/gerar_relatorio.mjs
```

Não edite o PBIR à mão nem salve pelo Desktop sem conferir o diff, para não sobrescrever o que foi gerado.
