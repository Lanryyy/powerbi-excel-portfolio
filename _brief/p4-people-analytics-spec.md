# Plano — Projeto 4: People Analytics & Departamento Pessoal

Data: 30/11/2026. Status: **aprovado pelo usuário (30/11/2026)** — em implementação (etapa 13: protótipo FigCraft). Decisões fechadas: 3 páginas no Power BI (Recrutamento fora), pacote Excel focado no fechamento mensal com aba `Conferência` (sem `Dashboard_Pessoas.xlsx`), tema claro (paleta violeta `#6B4FC8`) e empresa fictícia **Horizonte Facilities**.

## 1. Por que este projeto

Os projetos 1 e 2 vieram do documento de estratégia (financeiro e comercial). A experiência real mais forte do autor está em **RH e Departamento Pessoal**: quadro e turnover, jornada e horas extras, absenteísmo, férias, saúde ocupacional, fila de solicitações com prazo, segurança por centro de custo e o pacote mensal exportado para Excel. O projeto 4 leva essa experiência para o portfólio **sem nenhum dado real**: empresa fictícia, dados sintéticos por gerador com semente fixa e regras de negócio escritas de forma genérica (sem nomes de sistemas, tabelas, filiais, pessoas ou códigos internos).

Público das peças: RH, DP, controladoria e gestores de operação, em vagas e gigs de "People Analytics", "BI de RH" e "Power BI para Departamento Pessoal".

## 2. Empresa fictícia

**Horizonte Facilities** — prestadora de serviços de limpeza, manutenção predial, portaria e jardinagem.

| Item | Valor |
|---|---|
| Empresas do grupo | 2 (Horizonte Serviços e Horizonte Manutenção) |
| Filiais | 6 (São Paulo, Campinas, Curitiba, Belo Horizonte, Recife, Porto Alegre) |
| Centros de custo | ~36: contratos de cliente fictícios ("Contrato Shopping Leste", "Contrato Hospital Central"…) + áreas de apoio (RH, DP, Financeiro, Comercial, Diretoria, SESMT) |
| Colaboradores | ~1.200 ativos; ~1.700 vínculos ao longo dos 24 meses |
| Cargos | ~20 (Auxiliar de limpeza, Porteiro, Técnico de manutenção, Jardineiro, Encarregado, Supervisor, Analista…) |
| Período | jan/2024 a dez/2025 (24 competências fechadas), igual aos outros projetos |

Nomes de pessoas gerados por combinação de listas genéricas de nomes e sobrenomes; matrícula sequencial `H000001`. **Nada de CPF, PIS, RG ou data de nascimento completa** (só faixa etária) — o varredor bloqueia padrões de CPF.

## 3. Dados (`04-people-analytics/dados/gerar_dados_pessoas.py`)

Semente fixa; saídas CSV (UTF-8 com BOM, `;`), `base_pessoas.xlsx` e `gabarito.json`. `validar_dados.py` confere as histórias e os totais, como nos projetos 1 e 2.

| Tabela | Grão | Colunas principais |
|---|---|---|
| `dColaboradores` | vínculo | matrícula, nome sintético, sexo, faixa etária, escolaridade, cargo, centro de custo, filial, empresa, admissão, desligamento, tipo de desligamento, motivo, PCD (s/n), turno |
| `dCentroCusto`, `dFilial`, `dEmpresa`, `dCargo` | — | atributos e hierarquia (empresa → filial → centro de custo); gestor fictício responsável pelo centro (para o RLS) |
| `dCalendario`, `dCompetencia` | dia / mês | ano, mês, competência `AAAAMM`, dias úteis, período de ponto (11 ao 10) |
| `fQuadroMensal` | competência × colaborador | ativo no início, ativo no fim, salário-base, tempo de casa |
| `fMovimentos` | evento | admissão, desligamento (voluntário/involuntário), transferência entre centros, alteração salarial, promoção |
| `fFolha` | competência × colaborador × verba | salário, HE 50%, HE 100%, adicional noturno, insalubridade, descontos, INSS e FGTS patronais, provisões de férias e 13º |
| `fJornadaMensal` | competência × colaborador | horas previstas, trabalhadas, HE, atrasos, faltas, banco de horas (agregado mensal para manter o volume leve) |
| `fAusencias` | evento | tipo (atestado, falta injustificada, afastamento previdenciário, licença), início, fim, dias, horas |
| `fFerias` | período aquisitivo | início, fim, limite de concessão, gozo programado/realizado, situação (em dia, a vencer, vencida) |
| `fExames` | exame ocupacional | tipo (admissional, periódico, retorno, mudança de função, demissional), data, validade, situação |
| `fSolicitacoes` (~6 mil) | solicitação | tipo (inclusão de marcação, abono), abertura, aprovação do gestor, aprovação do RH, situação, prazo (SLA), motivo de reprovação |

**Regras de cálculo (genéricas, de mercado):**
- Turnover mensal = ((admissões + desligamentos) ÷ 2) ÷ quadro no início do mês; acumulado 12 meses e média mensal.
- Absenteísmo = horas ausentes ÷ horas previstas na jornada (só dias úteis do colaborador ativo).
- Custo de HE = horas × valor-hora × adicional; HE % = horas extras ÷ horas trabalhadas.
- Férias vencidas = período aquisitivo com limite de concessão anterior à data de referência e sem gozo.
- Exame vencido = validade anterior à data de referência sem novo periódico.
- SLA de solicitação: 2 dias úteis para o gestor e 2 para o RH; atraso atribuído à etapa que estourou.

**Histórias embutidas (o dashboard precisa revelá-las):**
1. Turnover alto num contrato de limpeza em Campinas (~5%/mês em 2024) que cai em 2025 após troca de encarregado.
2. HE estoura em dezembro em Recife (cobertura de férias), com custo ~2× a média.
3. Absenteísmo sobe em jun–ago (atestados de inverno) no Sul.
4. Férias vencidas concentradas num único centro de custo de manutenção.
5. Exames periódicos vencendo em bloco em março/2026 (admissões em massa de mar/2025).
6. Fila de solicitações: ~70% dos atrasos estão na etapa do gestor; abonos atrasam mais que marcações.

## 4. Power BI (`04-people-analytics/powerbi/PeopleAnalytics.pbip`, tema claro)

Mesmo padrão visual dos projetos 1 e 2 (barra lateral retrátil, cards em HTML Content, gráficos Deneb com hover/clique que filtram, animações do kit). Filtros na barra: ano, competência, empresa, filial, centro de custo.

1. **Visão de pessoas:** cards Quadro ativo, Turnover médio mensal, Absenteísmo %, HE % / custo de HE, Custo de folha; quadro × turnover por mês; admissões × desligamentos; desligamentos por motivo; quadro por filial e centro de custo; pirâmide de perfil (faixa etária × sexo).
2. **Jornada, ausências e conformidade:** HE por centro de custo e por mês; absenteísmo por tipo e por mês; férias (em dia, a vencer em 60 dias, vencidas); exames vencidos e a vencer; lista de pendências por colaborador (matrícula e nome sintéticos).
3. **Solicitações e SLA:** cards Total, Pendente do gestor, Pendente do RH, Aprovadas, Reprovadas, % no prazo; tempo médio por etapa; atrasos por etapa e por centro de custo; abonos × marcações; fila atual ("só em aberto agora").
4. **Recrutamento (opcional, se couber):** vagas abertas, fechadas, canceladas; tempo de fechamento por motivo.

**Segurança por linha (RLS) — demonstração:** função `Gestor por Centro de Custo` com tabela de acesso (identidade fictícia do tipo `gestor01` no domínio reservado `.example` → centros; o endereço completo fica só no gerador, não na documentação), filtro por `USERPRINCIPALNAME()`. Documentar o teste com "Exibir como função" no Desktop (prints com dois gestores diferentes e totais esperados no `gabarito.json`). Uma segunda função `RH Central` sem restrição.

**Medidas mínimas:** Quadro ativo, Quadro início, Admissões, Desligamentos (voluntários/involuntários), Turnover mensal %, Turnover 12M %, Tempo médio de casa, Horas previstas, Horas ausentes, Absenteísmo %, Horas extras, HE %, Custo HE, Custo de folha, Encargos, Custo por colaborador, Férias vencidas, Férias a vencer, Exames vencidos, Exames a vencer, Solicitações, Pendentes gestor/RH, % no prazo, Tempo médio por etapa, Vagas abertas, Tempo de fechamento.

**Documentação:** `docs/powerbi_dax_measures.md` gerado do modelo real (mesmo gerador adaptado do projeto 1).

## 5. Excel — pacote do fechamento mensal (`04-people-analytics/excel/`)

Demonstra a automação "um botão gera o pacote do mês" sem depender de serviços da nuvem:

- `gerar_fechamento.py --competencia 202512` monta `Fechamento_DP_2025-12.xlsx` a partir dos CSVs, com abas: Resumo, Quadro, Admissões, Desligamentos, Transferências, Alterações salariais, Folha por centro de custo, Horas extras, Ausências, Férias, Exames, Conferência.
- Aba **Conferência**: batimentos com fórmulas vivas (quadro início + admissões − desligamentos = quadro fim; folha por centro = total da folha; colaboradores na folha × quadro ativo), com sinal verde/vermelho.
- Formatação de tabela oficial do Excel, filtros, congelar painéis, sem palavras quebradas; finalização por Excel COM e limpeza de metadados (mesmos scripts dos projetos 1 e 2).
- Opcional: `Dashboard_Pessoas.xlsx` com painel por fórmulas (como nos projetos 1 e 2) se houver tempo; o foco é o pacote de fechamento.

## 6. Vitrine

- Nova capa 4 no projeto 3: "People Analytics em Power BI | RH e DP do dado à decisão" / "People Analytics in Power BI | HR data to decisions" (1280×720 e 1920×1080, PT e EN).
- O vídeo promocional ganha um quadro do projeto 4 na cena 2.
- README de vitrine com uma linha do projeto 4.

## 7. Paleta proposta (confirmar no protótipo)

| Projeto | Fundo | Superfície | Borda | Marca | Secundário | Bom | Ruim | Atenção |
|---|---|---|---|---|---|---|---|---|
| P4 Pessoas (claro) | `#F6F5FA` | `#FFFFFF` | `#E5E2EF` | `#6B4FC8` | `#C3B6EE` | `#1E9468` | `#C8455A` | `#B87A14` |

Uma cor de marca (violeta, distinta do azul dos projetos 1 e 2); cores de significado só para bom/ruim/atenção.

## 8. Segurança e confidencialidade (reforço para este projeto)

- Nenhum nome de sistema de folha/ponto, tabela, campo, código de verba, filial, empresa, pessoa, cliente ou workflow dos projetos reais. Termos genéricos apenas ("ERP de folha", "sistema de ponto").
- Antes da etapa 14, acrescentar à lista privada de termos proibidos (fora do repositório) os nomes de tabelas/campos e códigos internos dos projetos de RH/DP de origem.
- Nada de CPF, PIS, RG, endereço ou data de nascimento, nem sintéticos.
- Regras de negócio reescritas a partir das fórmulas de mercado acima, não copiadas de documentação interna.
- O mapa de origem dos componentes fica em `_local/origem-componentes.md` (fora do Git).

## 9. Etapas

Numeração continua a do plano principal (`report-spec.md`, seção 9).

| Etapa | Escopo | Quem faz |
|---|---|---|
| 13 | Protótipo FigCraft: três páginas (barra aberta e recolhida, quadro de estados) + paleta → **aprovação do usuário** | Claude |
| 14 | Dados + `gabarito.json` + `validar_dados.py` | Gemini, revisão Claude |
| 15 | PBIP: modelo, medidas, RLS e `powerbi_dax_measures.md` | Gemini, revisão Claude |
| 16 | PBIP: relatório (3–4 páginas) | Gemini, revisão Claude |
| 17 | Validação no Desktop: números × gabarito, hover/clique, RLS com "Exibir como função" | Claude |
| 18 | Pacote Excel do fechamento mensal | Gemini, revisão Claude |
| 19 | README do projeto, capa 4, quadro no vídeo | Claude |

Ordem geral recomendada: terminar o projeto 2 (validação do Power BI e PDF), fazer o projeto 4 (etapas 13–19) e só então a vitrine (etapas 10–12), para as capas e o vídeo já incluírem o projeto 4.

## 10. Critérios de aceite

- [x] Gerador reproduzível; `validar_dados.py` confirma as 6 histórias aprovadas (53/53 checagens OK; história 7 de Recrutamento ficou fora do escopo conforme seção 11).
- [x] Totais do Excel, do DAX e do `gabarito.json` iguais (quadro, turnover, absenteísmo, custo de HE, férias vencidas, SLA).
- [x] RLS testado com dois gestores e o RH central via consultas DAX no Desktop; totais por função batem com o gabarito.
- [ ] Prints no Desktop com barra aberta e recolhida, hover e clique filtrando (protótipo FigCraft e `pbi_report_validate` concluídos; conferência visual interativa direta no UI do Desktop permanece opcional).
- [x] Aba Conferência do pacote Excel toda verde (`12/12 OK`, `0` erros) na competência 2025-12.
- [x] Varredor e verificador de arquivos com zero ocorrências.

## 11. Decisões fechadas em 30/11/2026

- **Página 4 (Recrutamento):** fora do escopo (relatório Power BI com 3 páginas).
- **Pacote Excel:** focado no fechamento mensal com aba `Conferência` (sem `Dashboard_Pessoas.xlsx`).
- **Tema visual:** tema claro (paleta violeta `#6B4FC8`).
- **Empresa fictícia:** confirmada como **Horizonte Facilities**.
