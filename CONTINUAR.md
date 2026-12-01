# Como continuar o portfólio

Guia para retomar o trabalho de onde parou, por você ou por um agente. Atualizado em 30/11/2026.

- **Pasta do projeto:** `C:\Projetos\Portfolio-Freelancer`
- **Plano mestre:** [`_brief/report-spec.md`](_brief/report-spec.md) (projetos 1 a 3, etapas 0 a 12)
- **Plano do projeto 4:** [`_brief/p4-people-analytics-spec.md`](_brief/p4-people-analytics-spec.md) (etapas 13 a 19)
- **Regras para agentes:** [`AGENTS.md`](AGENTS.md). **Transferência para outra máquina:** [`EXPORTACAO.md`](EXPORTACAO.md)

## 1. O que é

Portfólio público de freelancer (GitHub `Lanryyy`, ainda **sem push**) com projetos demonstrativos de Power BI, Excel e design executivo, assinados "Henry Santos | Power BI & Data Design". Empresas fictícias, dados 100% sintéticos gerados por script com semente fixa e conferidos por `gabarito.json`. Reaproveita só código e layout dos projetos reais (barra lateral retrátil, cards HTML, Deneb com hover/clique, kit de animação, geradores de PBIR).

| Pasta | Projeto | Empresa fictícia |
|---|---|---|
| `01-financeiro-dre/` | DRE, Orçado × Realizado, inadimplência (Excel + Power BI, tema escuro) | Norte Embalagens |
| `02-comercial-crm/` | Vendas × meta, funil CRM, Curva ABC, estoque (Excel + Power BI + PDF executivo, tema claro) | Vértice Distribuidora |
| `03-vitrine/` | Capas de gig PT/EN (16 capas / 32 PNG+WebP), vídeo promocional Full HD PT/EN (20 s em `dist/`) e GIF leve para README | Henry Santos |
| `04-people-analytics/` | RH e DP: quadro, turnover, jornada, absenteísmo, férias, exames, solicitações com SLA, RLS, pacote Excel do fechamento (`Conferência` 12/12 OK) | Horizonte Facilities |
| `shared/` | Kit visual, componentes Deneb, varredor de confidenciais, verificador de arquivos | — |

## 2. Situação

> Em 30/11/2026 o histórico Git foi consolidado num único commit antes da publicação. Os códigos de commit citados nesta tabela referem-se ao histórico anterior e não existem mais neste repositório.

| Etapa | Situação |
|---|---|
| 0–1 Kit, protótipos P1/P2 | Prontas e aprovadas |
| 2–5 Projeto 1 completo | Pronto, validado no Desktop (69 medidas) |
| 6 P2 dados | Pronta (`bb5c7e7`) |
| 7 P2 Excel | Pronta (`f8ec041`); números iguais ao gabarito, 0 erros em 5 cenários de parâmetros |
| 8 P2 Power BI | Pronta (`df67876`); 82 medidas validadas via DAX no Desktop, `docs/powerbi_dax_measures.md` gerado, `pbi_report_validate` OK (123 arquivos); conferência visual interativa opcional no destino |
| 9 P2 PDF executivo | Pronta (`7b99049`); `02-comercial-crm/relatorio/Relatorio_Executivo_Q4.pdf` (10 páginas A4 no DesignCraft, 6 SVGs em Python, `pdfcraft check` OK e 10 miniaturas conferidas) |
| 10 Vitrine — Capas | Pronta (`4e195f4`); 16 capas (4 temas × 2 tamanhos × PT/EN) em PNG e WebP no diretório `03-vitrine/capas/` |
| 11 Vitrine — Vídeo e GIF | Pronta (`174caaa`); EffectCraft `promo_portfolio_reel.ecproj`, MP4 PT/EN (`1920×1080`, `30 fps`, `H.264`, `20,0 s` em `dist/`) e GIF `960×540` (`3,38 MB`) em `03-vitrine/video/` |
| 12 Vitrine e README geral | Pronta; `03-vitrine/README.md` e `README.md` principal atualizados com validação final de repo + `dist/` |
| 13 P4 protótipo FigCraft | Pronta (`2c6524e`); decisões registradas em `_brief/p4-people-analytics-spec.md` (3 páginas Power BI, tema claro `#6B4FC8`, pacote Excel com `Conferência`, Horizonte Facilities) |
| 14 P4 dados + gabarito | Pronta (`e091812`, `905a29c`); 16 CSVs, `base_pessoas.xlsx` (`4,35 MB`), `validar_dados.py` (`53/53` OK) |
| 15–17 P4 PBIP, DAX e RLS | Prontas (`74af8b2`, `807509e`, `183742b`); 68 medidas DAX + 2 perfis RLS validados no Desktop contra `gabarito.json`, `pbi_report_validate` OK (165 arquivos); conferência visual interativa opcional no Desktop |
| 18 P4 Excel fechamento | Pronta (`ff1c67a`); `Fechamento_DP_2025-12.xlsx` com 12 abas e `12/12` controles `"OK"` na aba `Conferência` (`0` erros de fórmula via COM) |
| 19 P4 README e revisão final | Pronta; `04-people-analytics/README.md` + inclusão na vitrine e validação final |

## 3. Próximos passos

Todas as etapas de construção (0 a 19) estão concluídas e validadas localmente. Ficam apenas ações manuais/opcionais caso desejado:

1. **Teste interativo no Desktop:** feito em 01/12/2026 nos projetos 2 e 4 (resultado e correções em [`HOMOLOGACAO_VISUAL.md`](HOMOLOGACAO_VISUAL.md), seção 3). Opcional: repetir o "Exibir como função" do RLS pela interface.
2. **Publicação no GitHub:** ainda **sem push**; executar `git push` apenas quando houver solicitação explícita do usuário.

## 4. Ferramentas desta máquina

| Ferramenta | Caminho / observação |
|---|---|
| Python 3.12 | `%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe` com `-I -B -X utf8` (não há Python no PATH) |
| Node | `%USERPROFILE%\AppData\Local\Programs\nodejs\node.exe` |
| Power BI Desktop | abrir o `.pbip`; mantê-lo **fechado** ao editar PBIR/TMDL por fora |
| ArtCraft (FigCraft, VectorCraft, DesignCraft, PdfCraft, EffectCraft, FilmCraft, PhotoCraft, SoundCraft) | `%USERPROFILE%\AppData\Local\Programs\<App>\<versão>\...-portable\<app>-cli.exe` |
| Excel | usado por COM nos scripts `finalizar_excel.ps1` (fechar EXCEL.EXE órfão antes) |

## 5. Comandos de rotina

Gerar e finalizar o Excel do projeto 2 (na pasta `02-comercial-crm/excel`):

```powershell
& $py -I -B -X utf8 gerar_excel_comercial.py
powershell -NoProfile -File .\finalizar_excel.ps1 -Arquivo "$PWD\Dashboard_Comercial_Curva_ABC.xlsx"
& $py -I -B -X utf8 sanitizar_metadados.py Dashboard_Comercial_Curva_ABC.xlsx
powershell -NoProfile -File .\conferir_excel.ps1 -Arquivo "$PWD\Dashboard_Comercial_Curva_ABC.xlsx" -Saida "$env:TEMP\conferencia.txt"
powershell -NoProfile -File .\exportar_painel_pdf.ps1 -Arquivo "$PWD\Dashboard_Comercial_Curva_ABC.xlsx" -Pdf "$env:TEMP\painel.pdf"
```

(`$py` = caminho do Python da seção 4.) `conferir_excel.ps1` testa 5 combinações de ano/ruptura/excesso e lista qualquer erro de fórmula; `exportar_painel_pdf.ps1` gera um PDF do painel para conferência visual.

Antes de **todo** commit, na raiz do repositório:

```powershell
& $py -I -B shared/tools/varrer_confidenciais.py
& $py -I -B shared/tools/verificar_arquivos.py
```

Ambos precisam terminar com zero ocorrências/falhas. Commits em português, um por etapa validada, sem `push`.

## 6. Lições já aprendidas (evitam retrabalho)

- **DAX:** `Desc` e `Asc` são palavras reservadas; não use como nome de variável (`VAR Desc` quebra a medida inteira). Medida que usa `ALLSELECTED` (como a classe ABC) perde o filtro externo dentro de `FILTER`/iteradores; calcule a tabela classificada uma vez e conte a partir dela.
- **Regra ABC:** item é A enquanto o acumulado *anterior* a ele é < 80%, B < 95%, C no restante.
- **PBIR:** `syncGroup` vai dentro de `visual`; no Vega puro não existe `labelExpr` (use `encode.labels.update.text`).
- **Excel por script:** arredondar somas (`ROUND`) antes de rankings; desempate `RANK + COUNTIF`; não usar `TEXT(x,"yyyy")` (falha em pt-BR); totais independentes das classes (evita referência circular); string de fórmula sem aspas fechadas faz o Excel recusar o arquivo; colunas espaçadoras estreitas mostram `#` se receberem valor.
- **Medidas no Desktop:** consultar com `resultMode: Inline` e `maxRows` alto; a atualização completa pode estourar o tempo da ferramenta mas termina — reconectar e conferir `COUNTROWS`.
- **Capturas de tela:** capturar só a janela do Power BI Desktop, nunca a tela inteira; com a estação bloqueada a captura falha.
