# Capas de Portfólio (Vitrine — `03-vitrine/capas/`)

Conjunto de **16 capas** (4 temas × 2 idiomas × 2 resoluções), exportadas em **PNG** e **WebP** (`32` arquivos no total), assinadas por **Henry Santos | Power BI & Data Design**. Todas utilizam apenas capturas reais dos projetos `01-financeiro-dre`, `02-comercial-crm` e `04-people-analytics` (100% dados sintéticos).

## Temas e arquivos

| Tema | Paleta | Título (PT) | Título (EN) | Preview (PT 1280×720) |
|---|---|---|---|---|
| 1 — Dashboards Executivos | Escura (`#0D1524` / `#5B9BEA`) | Dashboards Executivos em Power BI & Excel — Do Caos à Decisão | Executive Dashboards in Power BI & Excel — From Chaos to Decisions | [`capa-1-dashboards-pt-1280x720.png`](capa-1-dashboards-pt-1280x720.png) |
| 2 — Automação Excel & Power Query | Ardósia / Esmeralda (`#0F172A` / `#2ECC8F`) | Automação de Planilhas, Power Query & Relatórios Executivos | Spreadsheet Automation, Power Query & Executive Reports | [`capa-2-automacao-pt-1280x720.png`](capa-2-automacao-pt-1280x720.png) |
| 3 — Design Corporativo, PDF & Motion | Azul executivo (`#101828` / `#60A5FA`) | Design Corporativo, Relatórios em PDF & Motion Graphics | Corporate Design, PDF Report Layout & Motion Graphics | [`capa-3-design-pdf-pt-1280x720.png`](capa-3-design-pdf-pt-1280x720.png) |
| 4 — People Analytics & DP | Clara / Violeta (`#F5F3FB` / `#6B4FC8`) | People Analytics, RH & Fechamento de DP | People Analytics, HR & Payroll Closing | [`capa-4-people-analytics-pt-1280x720.png`](capa-4-people-analytics-pt-1280x720.png) |

Cada tema possui variantes em:
- Idiomas: `-pt` e `-en`
- Resoluções: `-1280x720` (YouTube / miniaturas) e `-1920x1080` (Full HD / apresentações)
- Formatos: `.png` e `.webp`

## Variante para o Fiverr (1280×769)

A pasta [`fiverr/`](fiverr/) tem as quatro capas em inglês no tamanho pedido pelo Fiverr (1280×769). Elas saem da versão 1920×1080, reduzida para 769 px de altura e recortada no centro:

```bash
ffmpeg -i capa-1-dashboards-en-1920x1080.png -vf "scale=1367:769:flags=lanczos,crop=1280:769" fiverr/capa-1-dashboards-en-1280x769.png
```

## Como regerar

```powershell
$py = "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
& $py -I -B -X utf8 03-vitrine/capas/gerar_capas.py
```
