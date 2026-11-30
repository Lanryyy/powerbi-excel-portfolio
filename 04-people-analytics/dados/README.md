# Dados Sintéticos — Projeto 4 (People Analytics & Departamento Pessoal)

Conjunto de dados sintéticos e determinísticos da empresa fictícia **Horizonte Facilities** (2 empresas, 6 filiais, 36 centros de custo — 30 contratos operacionais e 6 áreas de apoio), cobrindo **2024-01-01 a 2025-12-31** (24 competências: `202401` a `202512`), com semente fixa `20251231`.

> Nenhum dado, nome, CPF, PIS, RG, endereço, data de nascimento completa ou código de verba real integra este projeto.

## Como gerar e validar

```powershell
python -I -B -X utf8 04-people-analytics/dados/gerar_dados_pessoas.py
python -I -B -X utf8 04-people-analytics/dados/validar_dados.py
```

## Arquivos produzidos

- `csv/*.csv`: 16 arquivos CSV (UTF-8 com BOM, separador `;`, ponto decimal, datas ISO `AAAA-MM-DD`) consumidos pelo Power BI e pelo gerador de fechamento mensal.
- `base_pessoas.xlsx`: consolidação determinística das tabelas (`fFolha` com as 12 competências de 2025 para manter o arquivo abaixo de 5 MB).
- `gabarito.json`: métricas globais de 2025, 6 histórias de negócio e totais esperados por perfil de RLS (`rh_central`, `gestor01`, `gestor02`).

## Tabelas principais

| Tabela | Grão | Principais campos |
|---|---|---|
| `dEmpresa`, `dFilial`, `dCentroCusto`, `dCargo` | dimensões | hierarquia empresa/filial/centro de custo, gestor fictício e cargos |
| `dAcessoRLS` | usuário × centro de custo | tabela de controle de acesso para demonstração de RLS |
| `dCalendario`, `dCompetencia` | dia / mês | competência `AAAAMM`, dias úteis e período de ponto (`11 a 10`) |
| `dColaboradores` | vínculo | matrícula `H000001+`, nome sintético, sexo, faixa etária, turno, admissão/desligamento |
| `fQuadroMensal` | competência × colaborador | ativo início/fim, salário-base, tempo de casa (meses) |
| `fMovimentos` | evento | admissão, desligamentos, transferência, alteração salarial e promoção |
| `fJornadaMensal` | competência × colaborador | horas previstas, trabalhadas, extras, atrasos, faltas, ausentes e banco |
| `fAusencias` | evento | atestados, faltas, afastamentos e licenças |
| `fFolha` | competência × colaborador | salário-base, HE 50%/100%, adicionais, descontos, INSS/FGTS, provisões e custo total |
| `fFerias`, `fExames` | vínculo ativo em 31/12/2025 | períodos aquisitivos (`Em dia`, `A vencer 60d`, `Vencida`) e exames (`Em dia`, `A vencer 90d`, `Vencido`) |
| `fSolicitacoes` | solicitação | marcações e abonos com dias úteis por etapa (SLA 2 d gestor + 2 d RH) |
