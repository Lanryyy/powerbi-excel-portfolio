# Plano — Portfólio Freelancer (Power BI, Excel e Design Executivo)

Data: 05/11/2026 (revisto em 30/11/2026). Status: **plano aprovado; em implementação** (andamento na seção 13). Em 30/11/2026 foi planejado um **projeto 4 (People Analytics & DP)**, em [`p4-people-analytics-spec.md`](p4-people-analytics-spec.md), aguardando aprovação. Guia para retomar: [`../CONTINUAR.md`](../CONTINUAR.md).

## 1. Objetivo

Construir três projetos demonstrativos para os perfis de freelancer em Workana, 99Freelas, Upwork e Fiverr. Eles mostram engenharia de dados (Power Query, modelo estrela, DAX, Excel com fórmulas vivas) somada a design executivo (UI em vetor, relatório editorial em PDF, motion).

Sucesso = arquivos que abrem sem erro, bonitos o bastante para capa de gig, com números que batem entre gerador, Excel, Power BI e PDF, e **sem nenhum dado confidencial**.

## 2. Decisões tomadas (05/11/2026)

| Tema | Decisão |
|---|---|
| Power BI | PBIP real nos projetos 1 e 2, no padrão visual da casa (barra lateral retrátil, cards em HTML Content, gráficos Deneb com hover/clique, animações de entrada) |
| Assinatura | Nome pessoal: **Henry Santos \| Power BI & Data Design**, com monograma "HS" |
| Idioma | Dashboards, Excel e PDF em português; capas e vídeo em PT e EN |
| Publicação | Repositório preparado para **GitHub público** (conta `Lanryyy`); o push é feito só com pedido explícito |
| Organização | Kit compartilhado (`shared/`) usado pelos três projetos |
| Período dos dados | jan/2024 a dez/2025 (24 meses fechados); relatório PDF do 4º trimestre de 2025 |
| Capa 2 | Sem "VBA" no título (nenhum projeto demonstra VBA) |

## 3. Estrutura do repositório

```text
README.md                 vitrine (prints, GIF, como abrir, tecnologias) + seções operacionais
LICENSE                   MIT para o código; dados sintéticos livres
AGENTS.md                 regras para agentes: sem dado real, varredor obrigatório
_brief/                   este plano e os protótipos FigCraft/VectorCraft
shared/
  identidade/             monograma, assinatura, paletas dos projetos, ícones
  componentes/            cards HTML, barra lateral, especificações Deneb, kit de animação
  tools/                  varrer_confidenciais.py, verificar_arquivos.py
01-financeiro-dre/        dados/ excel/ powerbi/ design/ docs/
02-comercial-crm/         dados/ excel/ powerbi/ design/ relatorio/ docs/
03-vitrine/               capas/ video/
04-people-analytics/      dados/ excel/ powerbi/ docs/   (planejado; ver p4-people-analytics-spec.md)
dist/                     (fora do Git) mp4, psd e PNGs em alta para o Release
_local/                   (fora do Git) rascunhos e o mapa de origem dos componentes
```

## 4. Identidade e componentes compartilhados

- **Assinatura:** "Henry Santos | Power BI & Data Design"; monograma "HS" desenhado no VectorCraft (`.vectorcraft`, `.svg`, `.png`).
- **Paletas** (revisadas em 05/11/2026 para serem sóbrias: uma cor de marca por tema, um tom secundário da mesma família e cores de significado só para bom, ruim e atenção; números dos cards em cor neutra, só o card de alerta em vermelho; barra lateral em azul-ardósia neutro):

| Projeto | Fundo | Superfície | Borda | Marca | Secundário | Bom | Ruim | Atenção |
|---|---|---|---|---|---|---|---|---|
| P1 Financeiro (escuro) | `#0D1524` | `#162236` | `#26344D` | `#5B9BEA` | `#6F83A6` | `#3DB48D` | `#E5737A` | `#DDA94E` |
| P2 Comercial (claro) | `#F4F6FA` | `#FFFFFF` | `#E2E7EF` | `#4453D3` | `#A8B1F0` | `#1E9468` | `#C8455A` | `#B87A14` |

- **Fontes:** Segoe UI (Regular/Semibold/Bold) e Bahnschrift SemiBold para números no Power BI. Nas peças públicas (PDF, capas, vídeo), usar fonte de licença aberta (Inter ou IBM Plex Sans) se os apps ArtCraft a renderizarem; conferir no protótipo.
- **Componentes reaproveitados** (de projetos anteriores, reescritos sem nenhum dado, nome ou marca de origem; o mapa de origem fica em `_local/`, fora do Git):
  - barra lateral retrátil (aberta 272 px, trilho 64 px, cabeçalho fino 60 px) com dois layouts alternados por indicadores, preservando a seleção dos filtros;
  - cards de KPI em HTML Content: número, valor grande, chip de variação, minigráfico, linha de contexto e de alerta, estado "Sem registros no filtro atual", escala automática (mi/mil);
  - kit de animação: entrada 550 ms com subida de 8 px e 80 ms entre itens (teto 320 ms), hover com sombra de 220 ms, barras crescendo em 600 ms, minigráfico em até 1.100 ms, curva `cubic-bezier(.2,.7,.2,1)`, respeito a `prefers-reduced-motion`;
  - gráficos Deneb (Vega): hover deixa a categoria inteira e as demais a 35% com tooltip explicativo; clique com contorno de 2 px, Ctrl para vários, clique no vazio limpa; os gráficos filtram os demais visuais;
  - gerador de protótipo `.figcraft` por script (zip com `document.json`).
- **Legibilidade:** rótulos de dados em todos os gráficos, valores com 12 pt ou mais, tabelas sem palavras quebradas, filtros sem "(Em branco)".

## 5. Projeto 1 — Dashboard Executivo Financeiro & DRE

**Empresa fictícia:** indústria de embalagens de porte médio, receita bruta de R$ 40–50 mi/ano. Rodapé de todas as telas: "Empresa fictícia · dados sintéticos".

### 5.1 Dados (`01-financeiro-dre/dados/gerar_dados_financeiros.py`)

Semente fixa; saídas `base_financeira_erp.xlsx`, `orcamento_anual.xlsx`, CSVs (UTF-8, `;`) e `gabarito.json`.

| Tabela | Grão | Colunas principais |
|---|---|---|
| `fLancamentos` (~5.000 linhas) | lançamento | data, conta, centro de custo, valor (sinal pela natureza), histórico, documento |
| `fOrcamento` | mês × conta × centro de custo | valor orçado |
| `fTitulos` | título a pagar/receber | tipo, parceiro (cliente/fornecedor fictício), emissão, vencimento, pagamento, valor, status |
| `dPlanoContas` | conta | grupo DRE (3 níveis), ordem, sinal, natureza (fixa/variável) |
| `dCentroCusto` | centro de custo | Produção, Logística, Comercial, Marketing, Administrativo, Financeiro, TI, Diretoria |
| `dCalendario` | dia | ano, trimestre, mês, nome do mês, ano-mês |

**Estrutura da DRE:** Receita Bruta → (−) Deduções (impostos, devoluções) → **Receita Líquida** → (−) CMV (matéria-prima, embalagem, mão de obra direta) → **Lucro Bruto** → (−) Despesas variáveis de venda (frete, comissões) → **Margem de Contribuição** → (−) Despesas fixas por centro de custo → **EBITDA** → (−) Depreciação → (±) Resultado financeiro → (−) IR/CSLL → **Lucro Líquido**.

**Histórias embutidas** (o dashboard precisa revelá-las):
1. Sazonalidade: pico no 4º trimestre e queda em jan/fev.
2. Estouro de energia em mar/2025 (+35% no centro Produção).
3. Inadimplência sobe no 3º trimestre de 2025 (um cliente grande atrasando).
4. Margem bruta melhora em 2025 contra 2024 (cerca de +2 p.p., reajuste de preço).
5. Orçamento 2025 otimista na receita (real ~4% abaixo) com despesas sob controle.

### 5.2 Excel (`01-financeiro-dre/excel/Dashboard_Financeiro_DRE_Executivo.xlsx`)

- `Base_Lancamentos`: Tabela oficial do Excel.
- `DRE_Gerencial`: fórmulas vivas (SOMASES sobre a Tabela), mensal e acumulado, % AV, % AH e Orçado × Realizado. Colar uma base nova recalcula tudo.
- `Dashboard`: KPIs, gráficos nativos estilizados e formatação condicional.

### 5.3 Power BI (`01-financeiro-dre/powerbi/`, PBIP, tema escuro)

Filtros na barra lateral: ano, mês, centro de custo.

1. **Visão executiva:** cards Receita Líquida, Margem Bruta %, EBITDA, Lucro Líquido, Inadimplência %; cascata da DRE; Receita × Despesa por mês; despesas por centro de custo; DRE hierárquica (matriz).
2. **DRE e Orçado × Realizado:** matriz da DRE com % AV, % AH e desvio contra o orçado; maiores desvios por conta; aging dos recebíveis.

**Medidas mínimas:** Receita Bruta, Deduções, Receita Líquida, CMV, Lucro Bruto, Margem Bruta %, Margem de Contribuição, Despesas Fixas, EBITDA, EBITDA %, Lucro Líquido, Margem Líquida %, Orçado, Real vs Orçado %, YoY %, MoM %, Inadimplência % (saldo vencido há mais de 30 dias ÷ carteira a receber, na data de referência 31/12/2025).

**Fundo:** VectorCraft, barra aberta e recolhida (`.vectorcraft`, `.svg`, `.png` 1920×1080).

**Documentação:** `docs/powerbi_dax_measures.md` gerado a partir do modelo real: modelo estrela, relacionamentos e todas as medidas.

## 6. Projeto 2 — Inteligência Comercial, Funil CRM & Relatório PDF

**Empresa fictícia:** distribuidora com 4 regionais, 12 vendedores, ~300 clientes e ~200 produtos em 8 categorias.

### 6.1 Dados (`02-comercial-crm/dados/gerar_dados_comerciais.py`)

Saídas `base_comercial_crm.xlsx`, CSVs e `gabarito.json`.

| Tabela | Grão | Colunas principais |
|---|---|---|
| `fVendas` (~25 mil linhas em 2 anos) | item de pedido | pedido, data, cliente, vendedor, regional, produto, categoria, quantidade, preço, desconto, custo, margem |
| `fMetas` | vendedor × mês | meta de faturamento |
| `fPipeline` (~1.500) | oportunidade | canal de origem, data de cada etapa (Prospecção, Qualificação, Proposta, Negociação, Fechado), resultado, valor, motivo de perda |
| `fEstoque` | produto (foto em 31/12/2025) | saldo, custo, venda média diária, giro, cobertura em dias |
| `fMarketing` | canal × mês | investimento (base do CAC) |
| `dClientes`, `dProdutos`, `dVendedores`, `dCalendario` | — | atributos e hierarquias |

**Histórias embutidas:**
1. Um vendedor muito acima da meta (~130%) e a regional Norte abaixo.
2. Uma categoria com margem caindo por excesso de desconto.
3. Produto classe A com cobertura abaixo de 7 dias (risco de ruptura); itens classe C com mais de 120 dias (excesso).
4. Gargalo no funil entre Qualificação e Proposta (57,1% de passagem nos dados gerados; o protótipo citava Proposta → Negociação).
5. Canal Indicação com o menor CAC e a maior conversão.
6. Q4/2025 é o melhor trimestre da série.

### 6.2 Excel (`02-comercial-crm/excel/Dashboard_Comercial_Curva_ABC.xlsx`)

Curva ABC de produtos e de clientes por fórmula (Pareto 80/15/5); ranking de vendedores com barra de progresso do atingimento; taxa de conversão do funil; painel executivo.

### 6.3 Power BI (`02-comercial-crm/powerbi/`, PBIP, tema claro)

Filtros na barra lateral: ano, mês, regional, vendedor.

1. **Visão comercial:** cards Faturamento, Margem %, Ticket médio, Atingimento da meta, Conversão do funil; Faturamento × Meta por mês; ranking de vendedores; funil CRM; vendas por regional.
2. **Curva ABC e Estoque:** Pareto de produtos; tabela ABC; cobertura × giro com alerta de ruptura e de excesso.

**Medidas mínimas:** Faturamento, Custo, Margem R$, Margem %, Desconto %, Ticket médio, Pedidos, Clientes ativos, Meta, Atingimento %, Classe ABC (dinâmica no filtro), Pipeline aberto, Taxa de conversão, Ciclo médio de venda, CAC, LTV, LTV/CAC, Giro, Cobertura em dias.

### 6.4 Relatório Executivo Q4/2025 (`02-comercial-crm/relatorio/`)

DesignCraft (`.designcraft`) exportado para `Relatorio_Executivo_Q4.pdf`, A4 retrato, ~10 páginas:

1. Capa ("Relatório de Performance Comercial & BI — Q4 2025")
2. Sumário executivo (3 mensagens-chave + 5 KPIs)
3. Vendas do trimestre × meta × Q4/2024
4. Regionais e vendedores
5. Curva ABC de produtos
6. Clientes ABC e concentração
7. Funil e CRM (conversão por etapa e CAC por canal)
8. Estoque (ruptura e excesso)
9. Recomendações e próximos passos
10. Contracapa com assinatura

Gráficos em SVG gerados em Python a partir dos mesmos dados (sem matplotlib). PdfCraft: `info`, `check` e miniaturas PNG de cada página para o portfólio.

## 7. Projeto 3 — Vitrine: capas e vídeo

### 7.1 Capas (`03-vitrine/capas/`)

3 temas × 2 tamanhos (1280×720 e 1920×1080) × 2 idiomas = 12 peças. Composição no VectorCraft (`.ai`/`.vectorcraft`: texto, assinatura, monitor/notebook vetorial), acabamento no PhotoCraft (`.psd`: print real dentro da tela, sombras). Saída PNG e WebP.

| Capa | PT | EN | Imagem |
|---|---|---|---|
| 1 | Dashboards Executivos em Power BI & Excel \| Do Caos à Decisão | Executive Dashboards in Power BI & Excel \| From Chaos to Decisions | Projeto 1 |
| 2 | Automação de Planilhas, Power Query & Relatórios Executivos | Spreadsheet Automation, Power Query & Executive Reports | antes (planilha bagunçada) × depois (Excel do Projeto 2) |
| 3 | Design Corporativo, Diagramação de Relatórios em PDF & Motion Graphics | Corporate Design, PDF Report Layout & Motion Graphics | páginas do PDF + quadro do vídeo |

Antes da exportação final, conferir a medida atual da capa de cada plataforma (Fiverr costuma pedir 1280×769) e gerar variante se for diferente.

### 7.2 Vídeo (`03-vitrine/video/`)

EffectCraft, 1920×1080, 30 fps, 20 s, H.264; versões PT e EN do mesmo projeto, trocando só os textos por template (`.ectemplate` + valores).

| Cena | Tempo | Conteúdo |
|---|---|---|
| 1. O problema | 0–5 s | planilha caótica com alerta: "Perdendo horas toda semana atualizando relatórios manuais?" / "Still losing hours every week updating reports by hand?" |
| 2. A transformação | 5–13 s | transição revela o Projeto 1, depois o Projeto 2 e as páginas do PDF, com números animados |
| 3. Chamada | 13–20 s | "Dashboards em Power BI & Excel + Design Executivo \| Entrega rápida e automatizada" + assinatura |

Trilha no SoundCraft se o CLI permitir; senão, vídeo sem áudio. Do mesmo projeto sai um GIF curto para o README.

## 8. Segurança e confidencialidade

- **Origem:** só código e layout de projetos anteriores; nunca dados, prints, `.pbix`, logos, nomes de pessoas, empresas, servidores, caminhos de rede, IDs de workspace ou nomes internos de componentes.
- **Varredor** `shared/tools/varrer_confidenciais.py`:
  - lista de termos proibidos **fora do repositório** (`%USERPROFILE%\.config\portfolio-freelancer\termos-proibidos.txt`), porque ela própria contém nomes reais;
  - padrões genéricos versionados: CPF, CNPJ, e-mails, caminhos `\\servidor` e `C:\Users\`, GUIDs, domínios corporativos;
  - abre arquivos compactados (`.xlsx`, `.figcraft`, PBIR) e metadados (PDF, PSD);
  - precisa terminar com zero ocorrências antes de cada commit.
- **Commits** com o e-mail *noreply* do GitHub, configurado só neste repositório.
- **Power Query** aponta para a pasta `dados/` do projeto por parâmetro (`pPastaDados`), sem caminho de rede.

## 9. Etapas de implementação

| Etapa | Escopo | Quem faz |
|---|---|---|
| 0 | Kit compartilhado (identidade, componentes limpos, varredor, verificador de arquivos), `AGENTS.md`, `LICENSE` | Claude (ponto de segurança) |
| 1 | Protótipos: telas P1 e P2 no FigCraft (aberta, recolhida, estados de hover/clique), fundos no VectorCraft, rascunho de uma capa, roteiro do vídeo, teste do DesignCraft → **aprovação do usuário** | Claude |
| 2 | P1 dados + gabarito | Gemini |
| 3 | P1 Excel | Gemini |
| 4 | P1 PBIP: modelo, medidas e `powerbi_dax_measures.md` | Gemini |
| 5 | P1 PBIP: relatório | Gemini |
| 6 | P2 dados + gabarito | Gemini |
| 7 | P2 Excel | Gemini |
| 8 | P2 PBIP: modelo e relatório | Gemini |
| 9 | P2 relatório PDF (DesignCraft + PdfCraft) | Gemini |
| 10 | Capas PT/EN | Claude |
| 11 | Vídeo PT/EN e GIF | Claude |
| 12 | README de vitrine; verificação final | Gemini (README), Claude (verificação) |

Cada etapa do Gemini roda em worktree isolada; o Claude revisa o diff, valida e faz o commit antes de liberar a próxima.

## 10. Critérios de aceite

- [x] Geradores reproduzíveis: a mesma semente gera arquivos idênticos.
- [x] Totais do Excel (recalculado no próprio Excel), do DAX (consultas no modelo aberto) e do PDF iguais ao `gabarito.json`.
- [x] As histórias da seção 5.1 e 6.1 aparecem nos dashboards.
- [ ] PBIR validado (`pbi_report_validate` OK em P1, P2 e P4); prints no Desktop com barra aberta e recolhida, hover e clique validados no P1 e opcionais no UI para P2/P4 (protótipos FigCraft e DAX/PBIR validados).
- [x] `pdfcraft check` sem erros; miniaturas de todas as páginas.
- [x] mp4 conferido com `ffprobe`: 20 s, 1920×1080, 30 fps, H.264.
- [x] `verificar_arquivos.py`: nenhum arquivo vazio ou corrompido.
- [x] `varrer_confidenciais.py`: zero ocorrências em todo o repositório e em `dist/`.
- [x] README explica como abrir, atualizar e validar cada projeto.

## 11. Riscos e pontos a confirmar no protótipo

- **DesignCraft:** confirmar que o CLI posiciona imagens, tabelas e quadros de texto e exporta o PDF. Se não der, a alternativa é reportlab, com o OK do usuário.
- **Fontes abertas** nas peças públicas: confirmar renderização no VectorCraft, DesignCraft e EffectCraft.
- **Compatibilidade Adobe:** não prometer que `.psd`/`.ai` abrem perfeitamente no Photoshop/Illustrator sem testar; nas descrições, falar em "arquivos-fonte editáveis".
- **Visuais personalizados** (HTML Content e Deneb) vêm do AppSource: quem abrir o PBIP precisa de internet na primeira carga.
- **Tamanho do Git:** manter só arquivos leves; o que passar de ~5 MB vai para `dist/`.

## 12. Protótipos da etapa 1 (para aprovação)

Arquivos em `_brief/prototipo/` (gerados por `gerar_prototipos.py` e `gerar_capa.py`; PNGs em `png/`):

| Arquivo | Conteúdo |
|---|---|
| `financeiro-dre-prototipo.figcraft` | Visão executiva (barra aberta e recolhida), DRE e Orçado × Realizado, quadro de estados de hover e clique |
| `comercial-crm-prototipo.figcraft` | Visão comercial (barra aberta e recolhida), Curva ABC e Estoque, quadro de estados |
| `vitrine-capa-rascunho.figcraft` | Capa 1 em PT e EN (1280×720) com o dashboard do projeto 1 num notebook |
| `../video-roteiro.md` | Roteiro cena a cena do vídeo, textos PT/EN, saídas e conferência |

- Os valores dos protótipos são **ilustrativos**, mas coerentes: a DRE fecha (13,6 − 2,4 − 5,7 = 5,5; EBITDA − 1,5 − 1,3 = 2,7), o funil fecha (272 ÷ 1.480 = 18,4%) e a inadimplência de 3,4% é R$ 0,27 mi vencidos há mais de 30 dias ÷ carteira de R$ 8,0 mi. Os números finais saem dos geradores de dados (etapas 2 e 6), com `gabarito.json`.
- Verificado: o DesignCraft posiciona texto e imagem e exporta PDF, e o PdfCraft lê, valida (`check`) e renderiza o resultado. O risco da seção 11 está resolvido; o relatório do projeto 2 segue em DesignCraft.
- Transição Smart Animate (450 ms, curva `cubic-bezier(.2,.7,.2,1)`) entre barra aberta e recolhida: já ligada nos dois arquivos pelo botão da barra (fluxo "Barra aberta ↔ recolhida"); no FigCraft, Apresentar e clicar no botão. Se os geradores forem rodados de novo, a ligação se perde e precisa ser refeita (`proto.interaction.add` nos dois botões).
- **Adiado para a etapa de implementação:** os fundos `.vectorcraft`/`.svg`/`.png` para o Power BI. Eles saem diretamente destas telas (painéis vazios) no início das etapas 4 e 8, e não mudam o que está sendo aprovado.

## 13. Andamento da implementação (30/11/2026)

> Em 30/11/2026 o histórico Git foi consolidado num único commit antes da publicação. Os códigos de commit citados nesta tabela referem-se ao histórico anterior e não existem mais neste repositório.

| Etapa | Situação |
|---|---|
| 0 Kit e varredor | Pronta |
| 1 Protótipos | Aprovados (paletas harmonizadas) |
| 2 P1 dados + gabarito | Pronta (commit 87e340d) |
| 3 P1 Excel | Pronta (commit ae375a5) |
| 4 P1 modelo e medidas DAX | Pronta; 69 medidas validadas no Desktop |
| 5 P1 relatório | Pronta; duas páginas validadas no Desktop (hover, clique com filtro cruzado e barra retrátil) |
| 6 P2 dados + gabarito | Pronta (commit bb5c7e7); ABC produtos 42/55/103, clientes 40/77/183 |
| 7 P2 Excel | Pronta (commit f8ec041); 0 erros em 5 cenários de parâmetros |
| 8 P2 PBIP | Pronta (`df67876`); 82 medidas validadas via DAX, `docs/powerbi_dax_measures.md` gerado e `pbi_report_validate` OK (123 arquivos); conferência visual interativa pendente |
| 9 P2 PDF | Pronta (`7b99049`); `02-comercial-crm/relatorio/Relatorio_Executivo_Q4.pdf` (10 páginas A4 no DesignCraft, 6 SVGs, `pdfcraft check` OK e 10 miniaturas conferidas) |
| 10 Vitrine — Capas | Pronta (`4e195f4`); 16 capas (4 temas × 2 tamanhos × PT/EN, PNG e WebP) em `03-vitrine/capas/` |
| 11 Vitrine — Vídeo e GIF | Pronta (`174caaa`); EffectCraft `promo_portfolio_reel.ecproj`, MP4 PT/EN (`dist/`) validado no `ffprobe` e GIF `960×540` (`3,38 MB`) |
| 12 Vitrine e README | Pronta; `03-vitrine/README.md` e `README.md` principal atualizados e validados |
| 13 a 19 Projeto 4 | Concluído (`2c6524e`, `e091812`, `905a29c`, `74af8b2`, `807509e`, `183742b`, `ff1c67a` e README final); protótipo, dados, modelo (68 medidas + RLS), relatório PBIR 3 págs, Excel fechamento `Conferência` 12/12 OK e capa/quadro no vídeo |

Observação do P2: o LTV/CAC dos dados sintéticos ficou irrealista (alto demais); não destacá-lo no relatório nem no PDF.

Decisão registrada na etapa 5: o fundo das páginas é cor sólida e os painéis são formas nativas do relatório (editáveis), em vez de imagem de fundo; os PNGs de vitrine saem das capturas do relatório e dos protótipos.
