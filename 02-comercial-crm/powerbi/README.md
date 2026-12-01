# Power BI — Projeto 2 (Comercial, CRM e Estoque)

Projeto PBIP com modelo semântico em TMDL (`ComercialCRM.SemanticModel`) e relatório (`ComercialCRM.Report`), tema claro. Empresa fictícia (**Vértice Distribuidora**), dados sintéticos.

## Situação

| Parte | Situação |
|---|---|
| Modelo semântico (12 tabelas de dados/apoio, relacionamentos, 82 medidas DAX) | Pronto; validado via DAX no Desktop |
| Relatório: 2 páginas (Visão comercial com barra aberta/recolhida; Curva ABC e Estoque), 7 gráficos Deneb | Gerado por script e validado estruturalmente (`pbi_report_validate`); conferência visual interativa pendente no Desktop |

## Abrir

1. Gere os dados, se ainda não existirem: `python -I -B ..\dados\gerar_dados_comerciais.py`.
2. Abra `ComercialCRM.pbip` no Power BI Desktop.
3. O parâmetro `pPastaDados` aponta para `C:\Projetos\Portfolio-Freelancer\02-comercial-crm\dados\csv`. Em outro local, ajuste-o em Transformar dados > Editar parâmetros e atualize.

## Atualizar e documentação

- A documentação do modelo e das medidas fica em [`../docs/powerbi_dax_measures.md`](../docs/powerbi_dax_measures.md) e é gerada a partir do TMDL: `python -I -B -X utf8 tools\gerar_doc_medidas.py`.
- Mantenha o Power BI Desktop fechado durante edições externas de TMDL ou PBIR.

## Validação feita

- **Validação estrutural PBIR (`pbi_report_validate`):** 123 arquivos conferidos, 0 erros; todas as 33 medidas referenciadas nos visuais existem em `Medidas.tmdl`.
- **Auditoria geométrica, Deneb e bookmarks (`30/11/2026`):** `2` páginas (`1920×1080`), `114` visuais (`18` HTML, `12` Deneb/Vega-Lite) e `3` bookmarks (`suppressData: true`); `0` visuais fora da tela, `0` sobreposições (> 2 px), `0` erros de JSON/Vega-Lite e `0` alvos quebrados (ver [`../../HOMOLOGACAO_VISUAL.md`](../../HOMOLOGACAO_VISUAL.md)).
- **Validação DAX no modelo carregado no Desktop (`dCalendario[Ano] = 2025`):**
  - Vendas e metas: Faturamento R$ 32.399.119,89, Custo R$ 24.350.928,42, Margem 24,84%, Pedidos 7.860, Ticket Médio R$ 4.122,03, Meta R$ 33.677.734,45, Atingimento 96,20% (Rafael Torres 128,26% a Larissa Nunes 78,16%).
  - Curva ABC (regra Pareto 80/15/5): Produtos 42 A (80,18%) / 55 B (14,91%) / 102 C com venda (4,91%); Clientes 40 A (80,18%) / 77 B (14,83%) / 183 C (5,00%), Top 5 clientes = 31,00%.
  - Funil CRM e canais: 1.480 → 910 → 520 → 330 → 272 (conversão 18,38%, gargalo Qualificação → Proposta 57,1%, ciclo médio 24,33 dias); Indicação 30,91% / CAC R$ 900, Site 19,42% / R$ 1.600, Feiras 16,36% / R$ 2.400, Prospecção ativa 11,95% / R$ 2.900.
  - Estoque (31/12/2025): cobertura média 46,06 dias, giro 7,89×, 9 itens Classe A em ruptura (< 7 d, sendo 3 sem pedido aberto e R$ 1,34 mi em risco em 30 d), 19 itens Classe C em excesso (> 120 d pela regra Pareto).
  - Caso de borda 2024: Faturamento R$ 29.099.203,08 (7.071 pedidos, margem 25,69%, atingimento 97,60%), com `CAC` e `Taxa de Conversão` retornando em branco sem erros.
- Teste interativo no Desktop feito em 01/12/2026 (hover, clique com filtro cruzado, barra retrátil); resultado e correções em [`HOMOLOGACAO_VISUAL.md`](../../HOMOLOGACAO_VISUAL.md), seção 3.

## Observações

- Ao salvar pelo Desktop, a serialização muda (fim de linha e `lineageTag`); commite só o que for intencional.
- Visuais personalizados (HTML Content e Deneb) vêm do AppSource e exigem internet na primeira carga.
- A pasta `../relatorio/` (Etapa 9, relatório executivo Q4/2025 em PDF) é tratada separadamente.

## Relatório

- **Página 1, Visão comercial:** barra lateral com filtros de Ano, Mês, Regional e Vendedor; 5 cards HTML (Faturamento, Margem %, Ticket Médio, Atingimento, Taxa de Conversão); Faturamento × Meta por mês, Funil CRM, Ranking de vendedores, Vendas por regional e Conversão por canal (Deneb).
- **Página 2, Curva ABC e Estoque:** 4 cards HTML (Produtos A, Clientes A, Cobertura média, Itens em ruptura); Pareto de produtos (Deneb), Resumo da classificação ABC (matriz), Cobertura por categoria (Deneb) e Alertas de estoque (tabela).
- **Barra lateral retrátil e interações:** o botão de recolher alterna dois layouts por indicadores preservando os filtros; os gráficos Deneb destacam no hover e filtram os outros visuais no clique.

## Regerar o relatório

As páginas, visuais e indicadores são gerados por `tools/gerar_relatorio.mjs` (Node), com os gráficos em `tools/graficos_deneb.mjs`, o CSS dos cards em `tools/estilos_html.mjs` e o kit comum em `../../../shared/componentes/`. Com o Desktop **fechado**:

```bash
node tools/gerar_relatorio.mjs
```

Não edite o PBIR à mão nem salve pelo Desktop sem conferir o diff, para não sobrescrever o que foi gerado.
