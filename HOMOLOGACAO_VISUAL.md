# Homologação Visual do Portfólio

Registro completo das inspeções visuais e auditorias estruturais executadas em **30/11/2026** em todos os módulos de Excel, PDF executivo, Power BI (PBIR/DAX/Deneb) e Vitrine (capas e vídeo).

## 1. Resumo executivo por entregável

| Entregável | Método de homologação visual | Resultado | Evidências |
|---|---|---|---|
| **Projeto 1 — Excel** (`Dashboard_Financeiro_DRE_Executivo.xlsx`) | Exportação via Excel COM (leitura + recálculo) para PDF e renderização `150 dpi` em PNG + revisão visual | **Aprovado** (`0` erros de fórmula, `0` truncamentos `###`, cascata/barras/DRE nítidos) | [`01-financeiro-dre/excel/docs/dashboard_financeiro.png`](01-financeiro-dre/excel/docs/dashboard_financeiro.png) |
| **Projeto 1 — Power BI** (`FinanceiroDRE.pbip`) | Validação direta anterior no Power BI Desktop (69 medidas, 2 páginas, hover, clique cruzado, barra retrátil) | **Aprovado** | [`01-financeiro-dre/powerbi/README.md`](01-financeiro-dre/powerbi/README.md) · [`_brief/prototipo/png/financeiro/`](_brief/prototipo/png/financeiro/) |
| **Projeto 2 — Excel** (`Dashboard_Comercial_Curva_ABC.xlsx`) | Exportação via `exportar_painel_pdf.ps1` para PDF e renderização `150 dpi` em PNG + 5 cenários COM | **Aprovado** (`0` erros de fórmula em 5 cenários, cards/gráficos/Pareto/rupturas legíveis) | [`02-comercial-crm/excel/docs/dashboard_comercial.png`](02-comercial-crm/excel/docs/dashboard_comercial.png) |
| **Projeto 2 — PDF Executivo** (`Relatorio_Executivo_Q4.pdf`) | `pdfcraft-cli info` (`10` págs A4), `pdfcraft-cli check` (`ok: 1`) e revisão visual das `10` miniaturas PNG | **Aprovado** (`10/10` páginas A4 conferidas, 6 SVGs em Python) | [`02-comercial-crm/relatorio/miniaturas/`](02-comercial-crm/relatorio/miniaturas/) |
| **Projeto 2 — Power BI** (`ComercialCRM.pbip`) | Protótipo FigCraft (4 PNGs), `pbi_report_validate` (`123` arquivos, `0` erros), auditoria PBIR (`114` visuais, `18` HTML, `12` Deneb, `3` bookmarks, `0` sobreposições), consultas DAX no Desktop (`82` medidas vs `gabarito.json`) | **Aprovado em estrutura, layout e DAX** *(conferência visual interativa direta na GUI do Desktop pendente — ver seção 3)* | [`02-comercial-crm/powerbi/README.md`](02-comercial-crm/powerbi/README.md) · [`_brief/prototipo/png/comercial/`](_brief/prototipo/png/comercial/) |
| **Projeto 4 — Excel** (`Fechamento_DP_2025-12.xlsx`) | Exportação via `exportar_previa_pdf.ps1` (`Resumo`, `Conferência`, `Folha por centro de custo`) para PDF + PNG `150 dpi` + `conferir_fechamento.ps1` COM | **Aprovado** (`0` erros nas 12 abas, `12/12` controles `"OK"`, todos os 36 CCs legíveis em 1 página) | [`04-people-analytics/excel/docs/fechamento_resumo.png`](04-people-analytics/excel/docs/fechamento_resumo.png) · [`04-people-analytics/excel/docs/fechamento_conferencia.png`](04-people-analytics/excel/docs/fechamento_conferencia.png) |
| **Projeto 4 — Power BI** (`PeopleAnalytics.pbip`) | Protótipo FigCraft (5 PNGs), `pbi_report_validate` (`165` arquivos, `0` erros), auditoria PBIR (`155` visuais, `24` HTML, `16` Deneb, `3` bookmarks, `0` sobreposições), carga no Desktop + DAX e simulação RLS (`16` tabelas, `68` medidas, `2` perfis gestor vs `gabarito.json`) | **Aprovado em estrutura, layout, DAX e RLS** *(conferência visual interativa direta na GUI do Desktop pendente — ver seção 3)* | [`04-people-analytics/powerbi/README.md`](04-people-analytics/powerbi/README.md) · [`_brief/prototipo/png/pessoas/`](_brief/prototipo/png/pessoas/) |
| **Projeto 3 — Vitrine** (`capas/` e `video/`) | Inspeção visual das 4 capas PT `1280×720` (após correção de glifo `✓` → `●`), `ffprobe` PT/EN (`1920×1080`, `30 fps`, `H.264`, `20,0 s`) e inspeção visual de `4` quadros extraídos do MP4 | **Aprovado** (`32` capas PNG/WebP, `2` MP4s em `dist/`, GIF `3,38 MB`) | [`03-vitrine/capas/README.md`](03-vitrine/capas/README.md) · [`03-vitrine/video/README.md`](03-vitrine/video/README.md) |

## 2. Auditoria geométrica, Deneb e bookmarks (PBIR P2 e P4)

Executada auditoria automatizada diretamente nos arquivos JSON do PBIR (`definition/pages/` e `definition/bookmarks/`):

- **Projeto 2 (`ComercialCRM.Report`):** `2` páginas (`1920×1080`), `114` visuais (`18` HTML Content, `12` Deneb/Vega-Lite), `3` bookmarks (`suppressData: true` preservando slicers). Resultado: `0` visuais fora da tela, `0` sobreposições entre cards/gráficos (> 2 px), `0` erros de JSON/Vega-Lite e `0` alvos quebrados nos bookmarks.
- **Projeto 4 (`PeopleAnalytics.Report`):** `3` páginas (`1920×1080`), `155` visuais (`24` HTML Content, `16` Deneb/Vega-Lite), `3` bookmarks (`suppressData: true` preservando slicers). Resultado: `0` visuais fora da tela, `0` sobreposições entre cards/gráficos (> 2 px), `0` erros de JSON/Vega-Lite e `0` alvos quebrados nos bookmarks.

## 3. Limitação técnica de captura da GUI do Power BI Desktop

Durante esta execução automatizada, o runner de comandos executa sem acesso a janelas gráficas visíveis da sessão do usuário (`Get-Process PBIDesktop` reporta `MainWindowHandle = 0`), embora o motor local (`msmdsrv.exe`) abra normalmente para atualização completa e validação DAX/RLS via XMLA/ADOMD.

Para não simular ou adulterar capturas de janela, a inspeção visual interativa final na interface do Power BI Desktop dos projetos **2** e **4** permanece registrada para conferência manual rápida no próprio Windows do usuário:

1. Abrir [`02-comercial-crm/powerbi/ComercialCRM.pbip`](02-comercial-crm/powerbi/ComercialCRM.pbip) → testar **Ctrl+Clique** no botão de recolher/abrir barra lateral, hover e clique cruzado em um gráfico Deneb e navegação para *Curva ABC e Estoque* → fechar sem salvar.
2. Abrir [`04-people-analytics/powerbi/PeopleAnalytics.pbip`](04-people-analytics/powerbi/PeopleAnalytics.pbip) → conferir as 3 páginas (*Visão de pessoas*, *Jornada e conformidade*, *Solicitações e SLA*), barra retrátil, clique cruzado Deneb e **Modelagem → Exibir como** (`Gestor por Centro de Custo` e `RH Central`) → fechar sem salvar.
