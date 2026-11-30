# Guia de Exportação e Transferência — Portfolio-Freelancer

> Os estados Git citados são a fotografia de origem, anterior aos commits documentais desta preparação. Consulte o manifesto final para o conteúdo transferido.

## 1. Objetivo e situação vigente

O **Portfolio-Freelancer** reúne projetos demonstrativos públicos de Power BI, Excel e Design Executivo para perfis de freelancer, utilizando exclusivamente **empresas fictícias e dados sintéticos determinísticos** gerados por script.

> **Correção de contexto documental (o `README.md` na raiz está desatualizado):**
> O README antigo afirmava que nada havia sido implementado. O README raiz foi reconciliado nesta preparação; a situação verificada em `27/11/2026` é:
> - **`01-financeiro-dre/` (IMPLEMENTADO E DOCUMENTADO):** contém gerador e validador de dados sintéticos (`01-financeiro-dre/dados/`), Excel com fórmulas vivas (`01-financeiro-dre/excel/`), documentação gerada das medidas (`01-financeiro-dre/docs/powerbi_dax_measures.md`) e projeto PBIP validado no Desktop (`01-financeiro-dre/powerbi/FinanceiroDRE.pbip`, 2 páginas, 69 medidas DAX, validado contra `01-financeiro-dre/dados/gabarito.json` e Excel).
> - **`02-comercial-crm/` (IMPLEMENTADO PARCIALMENTE — COM TRABALHO NÃO COMMITADO):** contém geradores/validadores de dados (`02-comercial-crm/dados/`) e Excel (`02-comercial-crm/excel/`), ambos com READMEs próprios, além do projeto PBIP `02-comercial-crm/powerbi/ComercialCRM.pbip` (com gerador `02-comercial-crm/powerbi/tools/gerar_relatorio.mjs` e **trabalho local não commitado**). Entretanto, **o README operacional de `02-comercial-crm/powerbi/` foi acrescentado nesta preparação**, sem registro de validação final no Desktop, e a subpasta planejada **`02-comercial-crm/relatorio/` (relatório executivo em PDF)** **não existe na origem**.
> - **`03-vitrine/` (PLANEJADO — NÃO EXISTE NA ORIGEM):** listado no `README.md` raiz e planejado em `_brief/report-spec.md` (seções 7 e 9, etapas 10–11), mas a pasta `03-vitrine/` ainda não foi criada no repositório.

## 2. Entradas e estrutura relevante

- **Entradas Power BI existentes (verificadas):**
  1. `01-financeiro-dre/powerbi/FinanceiroDRE.pbip`
  2. `02-comercial-crm/powerbi/ComercialCRM.pbip`
- **Estrutura existente na origem:**
  - `01-financeiro-dre/`: `01-financeiro-dre/dados/` (`gerar_dados_financeiros.py`, `validar_dados.py`, `csv/*.csv`, `*.xlsx`, `gabarito.json`, `README.md`), `01-financeiro-dre/excel/` (`gerar_excel_dre.py`, `finalizar_excel.ps1`, `sanitizar_metadados.py`, `Dashboard_Financeiro_DRE_Executivo.xlsx`, `README.md`), `01-financeiro-dre/powerbi/` (`FinanceiroDRE.pbip`, `.Report/`, `.SemanticModel/`, `tools/gerar_relatorio.mjs`, `tools/gerar_doc_medidas.py`, `README.md`), `01-financeiro-dre/docs/powerbi_dax_measures.md`;
  - `02-comercial-crm/`: `02-comercial-crm/dados/` (`gerar_dados_comerciais.py`, `validar_dados.py`, `csv/*.csv`, `base_comercial_crm.xlsx`, `README.md`), `02-comercial-crm/excel/` (`gerar_excel_comercial.py`, `finalizar_excel.ps1`, `sanitizar_metadados.py`, `Dashboard_Comercial_Curva_ABC.xlsx`, `README.md`), `02-comercial-crm/powerbi/` (`ComercialCRM.pbip`, `.Report/`, `.SemanticModel/`, `tools/gerar_relatorio.mjs`, `tools/estilos_html.mjs`, `tools/graficos_deneb.mjs`);
  - `shared/`: `shared/componentes/` (`deneb_kit.mjs`, `deneb_exemplo_colunas.mjs`, `figkit.py`), `shared/identidade/`, `shared/tools/` (`varrer_confidenciais.py`, `verificar_arquivos.py`);
  - `_brief/`: `report-spec.md`, `video-roteiro.md`, `prototipo/`;
  - `_local/` (ignorado pelo Git): `png/`, `origem-componentes.md`.

## 3. Requisitos e ferramentas

| Ferramenta | Requisito declarado no projeto | Versão observada nesta máquina (27/11/2026; não é mínimo) | Observação |
|---|---|---|---|
| Power BI Desktop | Suporte a PBIP/PBIR/TMDL, HTML Content e Deneb (AppSource — exige internet na 1ª carga) | Microsoft Store `2.160.1151.0` | Manter fechado durante edições em disco |
| Python + bibliotecas | Python 3.12 (uso documentado com `-I -B`), `openpyxl`, `xlsxwriter` 3.2 | `3.12.14` | Reinstalar `openpyxl` e `xlsxwriter` no destino |
| Node.js | Execução de `01-financeiro-dre/powerbi/tools/gerar_relatorio.mjs` e `02-comercial-crm/powerbi/tools/gerar_relatorio.mjs` | `24.21.0` | — |
| Microsoft Excel (opcional) | Apenas para `01-financeiro-dre/excel/finalizar_excel.ps1` e `02-comercial-crm/excel/finalizar_excel.ps1` | — | Recalcula fórmulas e salva cache em `.xlsx` |
| Git | Git local (e-mail *noreply* configurado apenas neste repo) | `2.55.0.windows.3` | — |

## 4. Abrir, atualizar e validar (instruções não executadas nesta preparação)

> **Validação desta preparação:** os dois varredores obrigatórios foram executados pelo Codex na origem e terminaram com zero ocorrências/falhas. Geradores, atualização e abertura no Desktop não foram executados. Cada comando abaixo indica a pasta de trabalho.

### Projeto 1 — `01-financeiro-dre`
1. **Gerar e validar os dados sintéticos (pasta de execução: raiz do repositório):**
   ```bash
   python -I -B 01-financeiro-dre/dados/gerar_dados_financeiros.py
   python -I -B 01-financeiro-dre/dados/validar_dados.py
   ```
2. **Power BI:** abrir `01-financeiro-dre/powerbi/FinanceiroDRE.pbip` no Power BI Desktop e ajustar `pPastaDados` em **Transformar dados > Editar parâmetros** para o caminho local de `01-financeiro-dre/dados/csv`, depois clicar em **Atualizar**.
3. **Regerar o PBIR e documentação de medidas (pasta de execução: `01-financeiro-dre/powerbi/`, com Power BI Desktop fechado):**
   ```bash
   node tools/gerar_relatorio.mjs
   python -I -B -X utf8 tools/gerar_doc_medidas.py
   ```
   *(Atualiza `01-financeiro-dre/powerbi/FinanceiroDRE.Report` e `01-financeiro-dre/docs/powerbi_dax_measures.md`).*
4. **Gerar o Excel:**
   - A partir da **raiz do repositório**, gere o arquivo inicial com `python -I -B 01-financeiro-dre/excel/gerar_excel_dre.py`.
   - Para o fluxo completo de 3 passos (conforme `01-financeiro-dre/excel/README.md`, **pasta de execução: `01-financeiro-dre/excel/`**):
     ```powershell
     python -I -B gerar_excel_dre.py
     .\finalizar_excel.ps1
     python -I -B sanitizar_metadados.py
     ```

### Projeto 2 — `02-comercial-crm`
1. **Gerar e validar os dados sintéticos (pasta de execução: raiz do repositório):**
   ```bash
   python -I -B 02-comercial-crm/dados/gerar_dados_comerciais.py
   python -I -B 02-comercial-crm/dados/validar_dados.py
   ```
2. **Power BI:** abrir `02-comercial-crm/powerbi/ComercialCRM.pbip` no Power BI Desktop e ajustar `pPastaDados` para o caminho local de `02-comercial-crm/dados/csv` antes de atualizar.
3. **Gerador PBIR (`02-comercial-crm/powerbi/tools/gerar_relatorio.mjs`):** caso seja necessário regenerar com o Desktop fechado, a **pasta de execução é `02-comercial-crm/powerbi/`** (`node tools/gerar_relatorio.mjs`). **Não executar cegamente** sem revisar antes o diff das **32 alterações locais pendentes** em `02-comercial-crm/powerbi/`.
4. **Gerar o Excel (pasta de execução: raiz do repositório, conforme `02-comercial-crm/excel/README.md`):**
   ```powershell
   python -I -B 02-comercial-crm/excel/gerar_excel_comercial.py
   .\02-comercial-crm\excel\finalizar_excel.ps1
   python -I -B 02-comercial-crm/excel/sanitizar_metadados.py
   ```

### Verificações obrigatórias de repositório público (pasta de execução: raiz do repositório)
```bash
python -I -B shared/tools/varrer_confidenciais.py
python -I -B shared/tools/verificar_arquivos.py
```
- **Requisito obrigatório do varredor (`shared/tools/varrer_confidenciais.py`):** a função `carregar_termos()` lê a variável de ambiente `PORTFOLIO_TERMOS` ou o arquivo privado padrão fora do repositório (`%USERPROFILE%\.config\portfolio-freelancer\termos-proibidos.txt`) e **aborta com erro (`sys.exit`) se a lista de termos não existir**. Não existe modo de fallback apenas com padrões genéricos. No ambiente de destino, é necessário disponibilizar uma lista privada válida fora do repositório (ou apontar seu caminho via `PORTFOLIO_TERMOS`), **sem versionar, revelar ou enviar essa lista ao pacote para IA; uma cópia privada separada acompanha a transferência**.

## 5. Separação: backup privado completo vs. pacote sanitizado para IA

O pacote sanitizado para IA não constitui backup completo e não precisa ser operacional (em especial, `varrer_confidenciais.py` depende da lista privada externa para executar).

| Categoria | Backup privado completo (outro computador) | Pacote sanitizado para IA |
|---|---|---|
| Código, geradores, docs, `_brief/`, PBIPs (dados são 100% sintéticos) | Incluir integralmente | Incluir na cópia exportada após confirmar passagem limpa em `shared/tools/varrer_confidenciais.py` e `shared/tools/verificar_arquivos.py` |
| `_local/` (inclui `origem-componentes.md`) | Preservar apenas no backup privado | **Excluir obrigatoriamente `_local/`** (contém mapa de origem e rascunhos locais que não devem ir para repositório/análise pública) |
| Lista externa de termos proibidos (`PORTFOLIO_TERMOS` ou `%USERPROFILE%\.config\portfolio-freelancer\termos-proibidos.txt`) | Manter fora do repositório em armazenamento privado para o destino poder rodar o varredor | **Nunca incluir nem revelar conteúdo** no repositório ou em pacote para IA |
| Caches `.pbi/` (`cache.abf`, `localSettings.json`) | Opcional no backup privado | **Excluir `.pbi/`** (reconstruível pelos CSVs sintéticos) |
| `.git`, 32 pendências em `02-comercial-crm/powerbi/` e 10 worktrees | Preservar integralmente no backup privado | **Excluir `.git`** (ou revisar tudo antes de qualquer envio) |

## 6. Parâmetros e caminhos a reconfigurar

| Parâmetro / Variável | Onde reside | Finalidade |
|---|---|---|
| `pPastaDados` (Projeto 1) | `01-financeiro-dre/powerbi/FinanceiroDRE.SemanticModel/definition/expressions.tmdl` | Caminho absoluto da pasta `01-financeiro-dre/dados/csv` (ajustar ao diretório no destino) |
| `pPastaDados` (Projeto 2) | `02-comercial-crm/powerbi/ComercialCRM.SemanticModel/definition/expressions.tmdl` | Caminho absoluto da pasta `02-comercial-crm/dados/csv` (ajustar ao diretório no destino) |
| `PORTFOLIO_TERMOS` | Variável de ambiente opcional para `shared/tools/varrer_confidenciais.py` | Caminho externo da lista privada de termos proibidos (alternativa ao arquivo padrão em `%USERPROFILE%\.config\portfolio-freelancer\termos-proibidos.txt`) |

## 7. Regras críticas de negócio e segurança

- **Repositório público com dados sintéticos:** nenhum dado, logo, nome, caminho de rede, ID ou referência de empregador ou cliente real pode entrar neste repositório.
- **Regras de negócio sintéticas (P1 e P2):**
  - **P1 (Financeiro/DRE):** receitas positivas (`+1`), custos/despesas negativos (`-1`); `Desvio = Realizado − Orçado` (favorável = positivo). Orçamento disponível apenas para 2025.
  - **P2 (Comercial/CRM):** Curva ABC pela regra Pareto 80/15/5 sobre faturamento acumulado *anterior* ao item em `pAno`; pipeline e marketing disponíveis apenas para 2025.
- **Reprovação ou falha de `shared/tools/varrer_confidenciais.py` (incluindo ausência da lista privada) ou `shared/tools/verificar_arquivos.py` bloqueia qualquer commit.**
- **Manter Power BI Desktop fechado** em edições externas de PBIR/TMDL/Power Query e revisar diffs de `lineageTag` / fim de linha ao salvar pelo Desktop.

## 8. Git e trabalho prévio

- **Estado observado na origem (27/11/2026):** branch `main` (`f8ec041`), **32 entradas pendentes no `git status`** (todas concentradas em `02-comercial-crm/powerbi/`, incluindo arquivos modificados e pastas novas em `ComercialCRM.Report/` e `02-comercial-crm/powerbi/tools/`) e **10 checkouts no `git worktree list`**.
- **Restrição:** preservar as 32 alterações pendentes e worktrees no backup privado; **as mudanças funcionais anteriores não entram nos commits documentais, não são descartadas nem publicadas**.

## 9. Limitações de validação e fontes consultadas

- **Limitações:**
  - o README raiz foi reconciliado com o estado real dos arquivos; os registros históricos do plano permanecem separados;
  - `02-comercial-crm/powerbi/` está em desenvolvimento local não commitado, com README operacional acrescentado nesta preparação e sem evidência de homologação concluída no Desktop;
  - `02-comercial-crm/relatorio/` (PDF) e `03-vitrine/` (capas/vídeo) ainda não existem no repositório;
  - os visuais customizados (HTML Content e Deneb) exigem acesso à internet na primeira carga no Power BI Desktop.
- **Fontes consultadas (relativas ao projeto):**
  - `README.md` e `AGENTS.md`
  - `_brief/report-spec.md` (seções 1 a 13)
  - `01-financeiro-dre/powerbi/README.md`, `01-financeiro-dre/dados/README.md`, `01-financeiro-dre/excel/README.md`
  - `02-comercial-crm/dados/README.md`, `02-comercial-crm/excel/README.md`
  - `02-comercial-crm/powerbi/tools/gerar_relatorio.mjs` (cabeçalho de uso)
  - `shared/tools/varrer_confidenciais.py` (comportamento de `carregar_termos()`)
  - `01-financeiro-dre/powerbi/FinanceiroDRE.SemanticModel/definition/expressions.tmdl` e `02-comercial-crm/powerbi/ComercialCRM.SemanticModel/definition/expressions.tmdl` (apenas confirmação dos nomes de parâmetros)
