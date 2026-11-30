# Excel — Pacote de Fechamento Mensal de DP (Projeto 4)

Pasta de trabalho mensal automatizada em Excel (`Fechamento_DP_2025-12.xlsx`) com foco na aba **Conferência** e reconciliação cruzada por fórmulas vivas. Empresa fictícia (**Horizonte Facilities**), dados 100% sintéticos.

## Estrutura das 12 abas

| Aba | Conteúdo |
|---|---|
| `Resumo` | Cards de KPI e consolidação executiva ligados às demais abas, com banner dinâmico espelhado da `Conferência` |
| `Quadro` | Colaboradores ativos ao final da competência (`1.213` em 2025-12), salário base e tempo de casa |
| `Admissões` | Entradas registradas na competência (`27` em 2025-12) |
| `Desligamentos` | Desligamentos voluntários e involuntários na competência (`25` em 2025-12) |
| `Transferências` | Movimentações de centro de custo/filial no período (`0` em 2025-12) |
| `Alterações salariais` | Reajustes salariais e promoções no período (`0` em 2025-12) |
| `Folha por centro de custo` | Totais dos 36 centros de custo (salários, HE 50%/100%, adicionais, encargos, provisões e custo total por fórmula) |
| `Horas extras` | Horas previstas, trabalhadas, extras (`% HE`), ausências e custo de HE por centro de custo |
| `Ausências` | Eventos detalhados de atestados, faltas e licenças (`389` eventos / `4.992,0` h em 2025-12) |
| `Férias` | Posição de férias dos `1.213` colaboradores ativos, ordenada por criticidade (`32` vencidas, `68` a vencer em 60d) |
| `Exames` | Posição de ASO dos `1.213` colaboradores ativos, ordenada por criticidade (`25` vencidos, `100` a vencer em 90d, `54` em mar/2026) |
| `Conferência` | `12` controles automáticos de reconciliação (`CHK-01` a `CHK-12`) com status condicional verde `"OK"` / vermelho `"DIVERGÊNCIA"` |

## Como regerar e validar

```powershell
$py = "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
& $py -I -B -X utf8 gerar_fechamento.py --competencia 202512
powershell -NoProfile -ExecutionPolicy Bypass -File .\finalizar_excel.ps1
& $py -I -B -X utf8 sanitizar_metadados.py Fechamento_DP_2025-12.xlsx
powershell -NoProfile -ExecutionPolicy Bypass -File .\conferir_fechamento.ps1
```

## Validação executada

- Recálculo integral em Excel COM (`finalizar_excel.ps1`) seguido de limpeza de metadados (`sanitizar_metadados.py`, autor `"Henry Santos"`).
- `conferir_fechamento.ps1`: **0 erros de fórmula** nas 12 abas e **12/12 controles `"OK"`** (`dif = 0`) na competência `2025-12`:
  - `CHK-01`: `1.211 + 27 − 25 = 1.213` ativos.
  - `CHK-03`: Custo total da folha `R$ 5.584.881,78` reconciliado entre `Resumo` e `Folha por centro de custo`.
  - `CHK-04` / `CHK-05`: Custo de horas extras `R$ 131.730,62` reconciliado entre `Folha` e `Horas extras`.
  - `CHK-06`: `4.992,0` horas de ausência reconciliadas entre `Horas extras` e `Ausências`.
  - `CHK-09`..`CHK-12`: Cobertura integral de férias e exames (`1.213`), `32` férias vencidas e `54` exames vencendo em mar/2026.
- Todas as fórmulas evitam `TEXT(x, "yyyy")` e usam referências explícitas + `DATE()`/`ROUND()`/`COUNTIFS()` compatíveis com Excel pt-BR e EN.
- **Homologação visual (`30/11/2026`):** abas `Resumo`, `Conferência` e `Folha por centro de custo` exportadas via [`exportar_previa_pdf.ps1`](exportar_previa_pdf.ps1) e inspecionadas em PNG (`150 dpi`), sem `###`, cortes ou erros de fórmula.

| Aba `Resumo` | Aba `Conferência` |
|---|---|
| ![Resumo fechamento DP](docs/fechamento_resumo.png) | ![Conferência fechamento DP](docs/fechamento_conferencia.png) |
