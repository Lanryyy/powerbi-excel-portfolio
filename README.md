# Henry Santos | Power BI, Excel & Data Design

Portfólio público de projetos demonstrativos em **Power BI (PBIP / TMDL / PBIR / Deneb / HTML)**, **Excel automatizado (Power Query / fórmulas vivas / reconciliação)** e **Design Executivo (PDF vetorial A4, SVGs e Motion)** para plataformas freelancer e apresentações comerciais.

> **Garantia de confidencialidade e reprodutibilidade:** Todas as empresas são fictícias e todos os dados são **100% sintéticos**, gerados por scripts determinísticos com semente fixa, `gabarito.json` e dupla auditoria automatizada (`varrer_confidenciais.py` e `verificar_arquivos.py`). Nenhum dado, nome, caminho ou artefato de projetos reais entra neste repositório.

<p align="center">
  <img src="03-vitrine/video/promo_portfolio_reel.gif" alt="Vídeo promocional Henry Santos — Power BI, Excel e Design Executivo" width="840" />
</p>

<p align="center">Vídeo completo (20 s, Full HD): <a href="https://github.com/Lanryyy/powerbi-excel-portfolio/releases/download/v1.0.0/promo_portfolio_reel_pt.mp4">português</a> · <a href="https://github.com/Lanryyy/powerbi-excel-portfolio/releases/download/v1.0.0/promo_portfolio_reel_en.mp4">English</a> · <a href="https://github.com/Lanryyy/powerbi-excel-portfolio/releases/tag/v1.0.0">Release v1.0.0</a></p>

## Projetos do portfólio

| Módulo | Empresa fictícia | Entregáveis e escopo | Documentação |
|---|---|---|---|
| **01 · Financeiro & DRE** (`01-financeiro-dre/`) | *Norte Embalagens* | Dashboard Power BI (tema escuro, barra lateral retrátil, cards HTML, cascata DRE e Deneb, 69 medidas DAX) + pacote Excel + base sintética | [`powerbi/README.md`](01-financeiro-dre/powerbi/README.md) · [`dados/README.md`](01-financeiro-dre/dados/README.md) |
| **02 · Comercial, CRM & Estoque** (`02-comercial-crm/`) | *Vértice Distribuidora* | Dashboard Power BI (tema claro, 82 medidas DAX, Pareto dinâmico, funil CRM e ruptura) + Excel com 5 cenários validados + **Relatório Executivo Q4/2025 em PDF** (10 páginas A4, 6 SVGs nativos) | [`powerbi/README.md`](02-comercial-crm/powerbi/README.md) · [`relatorio/README.md`](02-comercial-crm/relatorio/README.md) · [`dados/README.md`](02-comercial-crm/dados/README.md) |
| **03 · Vitrine** (`03-vitrine/`) | *Henry Santos* | **16 capas de gig** (4 temas × 2 tamanhos `1280×720` e `1920×1080` × PT/EN, PNG e WebP) + **vídeo Full HD de 20 s** PT/EN em EffectCraft (`dist/`) e GIF para README | [`03-vitrine/README.md`](03-vitrine/README.md) · [`capas/README.md`](03-vitrine/capas/README.md) · [`video/README.md`](03-vitrine/video/README.md) |
| **04 · People Analytics & DP** (`04-people-analytics/`) | *Horizonte Facilities* | Modelo estrela com 16 tabelas, **68 medidas DAX** e **RLS por Centro de Custo** (3 páginas PBIR em tema claro violeta `#6B4FC8`) + pacote Excel `Fechamento_DP_2025-12.xlsx` (12 abas e **12/12 controles `"OK"`** na aba `Conferência`) | [`04-people-analytics/README.md`](04-people-analytics/README.md) · [`powerbi/README.md`](04-people-analytics/powerbi/README.md) · [`excel/README.md`](04-people-analytics/excel/README.md) · [`dados/README.md`](04-people-analytics/dados/README.md) |
| **Kit Compartilhado** (`shared/`) | — | Componentes visuais FigCraft (`figkit.py`), helpers Vega-Lite/Deneb (`deneb_kit.mjs`), varredor de confidenciais e verificador de integridade | [`shared/tools/`](shared/tools/) |

## Capas da vitrine (PT · 1280×720)

| Dashboards Executivos | Automação Excel & Power Query |
|---|---|
| ![Capa 1 — Dashboards Executivos](03-vitrine/capas/capa-1-dashboards-pt-1280x720.png) | ![Capa 2 — Automação Excel](03-vitrine/capas/capa-2-automacao-pt-1280x720.png) |

| Design Corporativo & PDF A4 | People Analytics & Fechamento DP |
|---|---|
| ![Capa 3 — Design e PDF](03-vitrine/capas/capa-3-design-pdf-pt-1280x720.png) | ![Capa 4 — People Analytics](03-vitrine/capas/capa-4-people-analytics-pt-1280x720.png) |

## Tecnologias e padrão de engenharia

- **Power BI (PBIP):** Semantic Model em **TMDL** + Report em **PBIR**, visuais customizados **HTML Content** (cards com mini-gráficos e variação) e **Deneb / Vega-Lite** (gráficos com hover e filtro cruzado), barra lateral retrátil com preservação de filtros por indicadores e **RLS** com `USERPRINCIPALNAME()`.
- **Excel automatizado:** Geração programática via `xlsxwriter`, Tabelas estruturadas oficiais, painéis congelados, fórmulas 100% compatíveis com Excel pt-BR e EN (sem `TEXT(x,"yyyy")`), recálculo em COM, sanitização de metadados e abas de auditoria/conferência.
- **Design & Motion:** Protótipos FigCraft, diagramação vetorial A4 em **DesignCraft + PdfCraft** com gráficos **SVG** em Python puro e vídeo Full HD em **EffectCraft + FFmpeg**.

## Como abrir, regerar e validar

Consulte [EXPORTACAO.md](EXPORTACAO.md), [CONTINUAR.md](CONTINUAR.md) e o registro de [homologação visual](HOMOLOGACAO_VISUAL.md) para evidências de Excel, PDF, PBIR/Deneb e vitrine.

```powershell
# 1. Conferir integridade de todos os arquivos (repo + dist/)
$py = "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
& $py -I -B shared/tools/varrer_confidenciais.py
& $py -I -B shared/tools/verificar_arquivos.py
```

- **Power BI:** mantenha o Power BI Desktop fechado durante edições externas de TMDL/PBIR; ajuste o parâmetro `pPastaDados` ao abrir em outro computador e atualize o modelo.
- **Arquivos pesados (`dist/`):** os vídeos `.mp4` em Full HD ficam fora do Git em `dist/` (conforme `.gitignore`), mantendo o repositório leve (< 5 MB por arquivo).
