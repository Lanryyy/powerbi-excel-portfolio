"""Gera o esqueleto PBIP e o modelo semântico em TMDL do Projeto 4 — People Analytics & DP.

Cria:
  - PeopleAnalytics.pbip
  - PeopleAnalytics.SemanticModel/ (.platform, definition.pbism, .pbi/editorSettings.json, definition/*)
  - Funções RLS: 'Gestor por Centro de Custo' e 'RH Central'
  - Todas as medidas DAX de negócio e de HTML Content (tema claro violeta #6B4FC8)

Uso (com Power BI Desktop FECHADO):
  python -I -B -X utf8 gerar_modelo.py
"""
from __future__ import annotations

import json
import os
import uuid

AQUI = os.path.dirname(os.path.abspath(__file__))
PBI_DIR = os.path.join(AQUI, "..")
SM_DIR = os.path.join(PBI_DIR, "PeopleAnalytics.SemanticModel")
DEF_DIR = os.path.join(SM_DIR, "definition")
DADOS_CSV = os.path.normpath(os.path.join(PBI_DIR, "..", "dados", "csv"))


def uid(chave: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"portfolio-freelancer/p4/{chave}"))


def escrever(caminho: str, conteudo: str) -> None:
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8", newline="\n") as f:
        f.write(conteudo.rstrip("\n") + "\n")


def escrever_json(caminho: str, obj: dict) -> None:
    escrever(caminho, json.dumps(obj, ensure_ascii=False, indent=2))


def q_nome(nome: str) -> str:
    if any(ch in nome for ch in " ()/%-º"):
        return f"'{nome}'"
    return nome


def montar_tabela_tmdl(
    nome: str,
    csv_nome: str,
    cols: list[tuple[str, str, str, str, dict]],
    is_hidden: bool = False,
) -> str:
    """cols: [(col_csv, col_modelo, dataType, mType, extras)]"""
    linhas = [f"table {nome}"]
    if is_hidden:
        linhas.append("\tisHidden")
    linhas.append(f"\tlineageTag: {uid('table/' + nome)}")
    linhas.append("")

    for _, col_m, dtype, _, ex in cols:
        linhas.append(f"\tcolumn {q_nome(col_m)}")
        linhas.append(f"\t\tdataType: {dtype}")
        if ex.get("isKey"):
            linhas.append("\t\tisKey")
        if ex.get("isHidden"):
            linhas.append("\t\tisHidden")
        if ex.get("fmt"):
            linhas.append(f"\t\tformatString: {ex['fmt']}")
        linhas.append(f"\t\tlineageTag: {uid('col/' + nome + '/' + col_m)}")
        linhas.append(f"\t\tsummarizeBy: {ex.get('sum', 'none')}")
        linhas.append(f"\t\tsourceColumn: {col_m}")
        if ex.get("sortBy"):
            linhas.append(f"\t\tsortByColumn: {q_nome(ex['sortBy'])}")
        linhas.append("")

    n_cols = len(cols)
    tipos_m = ", ".join(f'{{"{c_csv}", {mtype}}}' for c_csv, _, _, mtype, _ in cols)
    ren_m = ", ".join(f'{{"{c_csv}", "{c_m}"}}' for c_csv, c_m, _, _, _ in cols)

    linhas += [
        f"\tpartition {nome} = m",
        "\t\tmode: import",
        "\t\tsource =",
        "\t\t\t\tlet",
        f'\t\t\t\t\t\tOrigem = Csv.Document(File.Contents(pPastaDados & "\\{csv_nome}"), [Delimiter = ";", Columns = {n_cols}, Encoding = 65001, QuoteStyle = QuoteStyle.None]),',
        "\t\t\t\t\t\tCabecalho = Table.PromoteHeaders(Origem, [PromoteAllScalars = true]),",
        f'\t\t\t\t\t\tTipos = Table.TransformColumnTypes(Cabecalho, {{{tipos_m}}}, "en-US"),',
        f"\t\t\t\t\t\tRenomeado = Table.RenameColumns(Tipos, {{{ren_m}}})",
        "\t\t\t\t\tin",
        "\t\t\t\t\t\tRenomeado",
    ]
    return "\n".join(linhas)


def definir_tabelas() -> list[tuple[str, str, list, bool]]:
    return [
        ("dEmpresa", "dEmpresa.csv", [
            ("id_empresa", "ID Empresa", "string", "type text", {"isKey": True, "isHidden": True}),
            ("empresa", "Empresa", "string", "type text", {}),
        ], False),
        ("dFilial", "dFilial.csv", [
            ("id_filial", "ID Filial", "string", "type text", {"isKey": True, "isHidden": True}),
            ("filial", "Filial", "string", "type text", {}),
            ("uf", "UF", "string", "type text", {}),
            ("regiao", "Região", "string", "type text", {}),
        ], False),
        ("dCentroCusto", "dCentroCusto.csv", [
            ("id_centro_custo", "ID Centro Custo", "string", "type text", {"isKey": True}),
            ("centro_custo", "Centro de Custo", "string", "type text", {}),
            ("tipo_centro", "Tipo de Centro", "string", "type text", {}),
            ("id_filial", "ID Filial", "string", "type text", {"isHidden": True}),
            ("id_empresa", "ID Empresa", "string", "type text", {"isHidden": True}),
            ("gestor_nome", "Gestor", "string", "type text", {}),
        ], False),
        ("dCargo", "dCargo.csv", [
            ("id_cargo", "ID Cargo", "string", "type text", {"isKey": True, "isHidden": True}),
            ("cargo", "Cargo", "string", "type text", {}),
            ("familia", "Família", "string", "type text", {}),
            ("salario_referencia", "Salário Referência", "double", "type number", {"fmt": '"R$"\\ #,0.00'}),
            ("insalubre", "Insalubre", "string", "type text", {}),
        ], False),
        ("dAcessoRLS", "dAcessoRLS.csv", [
            ("email", "Email", "string", "type text", {}),
            ("perfil", "Perfil", "string", "type text", {}),
            ("id_centro_custo", "ID Centro Custo", "string", "type text", {}),
        ], True),
        ("dCompetencia", "dCompetencia.csv", [
            ("competencia", "Competência", "string", "type text", {"isKey": True}),
            ("ano", "Ano", "int64", "Int64.Type", {"fmt": "0"}),
            ("mes", "Mês Número", "int64", "Int64.Type", {"fmt": "0", "isHidden": True}),
            ("nome_mes", "Mês", "string", "type text", {"sortBy": "Mês Número"}),
            ("ano_mes", "Ano-Mês", "string", "type text", {"sortBy": "Competência"}),
            ("dias_uteis", "Dias Úteis", "int64", "Int64.Type", {"fmt": "0"}),
            ("periodo_ponto", "Período Ponto", "string", "type text", {}),
        ], False),
        ("dCalendario", "dCalendario.csv", [
            ("data", "Data", "dateTime", "type date", {"isKey": True, "fmt": "dd/mm/yyyy"}),
            ("ano", "Ano", "int64", "Int64.Type", {"fmt": "0"}),
            ("trimestre", "Trimestre", "int64", "Int64.Type", {"fmt": "0"}),
            ("mes", "Mês Número", "int64", "Int64.Type", {"fmt": "0"}),
            ("nome_mes", "Mês", "string", "type text", {"sortBy": "Mês Número"}),
            ("ano_mes", "Ano-Mês", "string", "type text", {}),
            ("competencia", "Competência", "string", "type text", {}),
            ("dia_semana", "Dia da Semana", "string", "type text", {}),
            ("dia_util", "Dia Útil", "int64", "Int64.Type", {"fmt": "0"}),
        ], True),
        ("dColaboradores", "dColaboradores.csv", [
            ("id_colaborador", "ID Colaborador", "int64", "Int64.Type", {"isKey": True, "isHidden": True}),
            ("matricula", "Matrícula", "string", "type text", {}),
            ("nome", "Colaborador", "string", "type text", {}),
            ("sexo", "Sexo", "string", "type text", {}),
            ("faixa_etaria", "Faixa Etária", "string", "type text", {}),
            ("escolaridade", "Escolaridade", "string", "type text", {}),
            ("id_cargo", "ID Cargo", "string", "type text", {"isHidden": True}),
            ("id_centro_custo", "ID Centro Custo Cadastro", "string", "type text", {"isHidden": True}),
            ("data_admissao", "Data Admissão", "dateTime", "type date", {"fmt": "dd/mm/yyyy"}),
            ("data_desligamento", "Data Desligamento", "dateTime", "type date", {"fmt": "dd/mm/yyyy"}),
            ("tipo_desligamento", "Tipo Desligamento", "string", "type text", {}),
            ("motivo_desligamento", "Motivo Desligamento", "string", "type text", {}),
            ("pcd", "PCD", "string", "type text", {}),
            ("turno", "Turno", "string", "type text", {}),
        ], False),
        ("fQuadroMensal", "fQuadroMensal.csv", [
            ("competencia", "Competência", "string", "type text", {"isHidden": True}),
            ("id_colaborador", "ID Colaborador", "int64", "Int64.Type", {"isHidden": True}),
            ("id_centro_custo", "ID Centro Custo", "string", "type text", {"isHidden": True}),
            ("ativo_inicio", "Ativo Início", "int64", "Int64.Type", {"sum": "sum", "fmt": "#,0"}),
            ("ativo_fim", "Ativo Fim", "int64", "Int64.Type", {"sum": "sum", "fmt": "#,0"}),
            ("salario_base", "Salário Base", "double", "type number", {"sum": "sum", "fmt": '"R$"\\ #,0.00'}),
            ("tempo_casa_meses", "Tempo Casa (meses)", "int64", "Int64.Type", {"sum": "average", "fmt": "0.0"}),
        ], False),
        ("fMovimentos", "fMovimentos.csv", [
            ("id_movimento", "ID Movimento", "int64", "Int64.Type", {"isHidden": True}),
            ("data", "Data", "dateTime", "type date", {"fmt": "dd/mm/yyyy"}),
            ("competencia", "Competência", "string", "type text", {"isHidden": True}),
            ("id_colaborador", "ID Colaborador", "int64", "Int64.Type", {"isHidden": True}),
            ("id_centro_custo", "ID Centro Custo", "string", "type text", {"isHidden": True}),
            ("tipo_movimento", "Tipo Movimento", "string", "type text", {}),
            ("motivo", "Motivo", "string", "type text", {}),
            ("salario_anterior", "Salário Anterior", "double", "type number", {"sum": "sum", "fmt": '"R$"\\ #,0.00'}),
            ("salario_novo", "Salário Novo", "double", "type number", {"sum": "sum", "fmt": '"R$"\\ #,0.00'}),
        ], False),
        ("fJornadaMensal", "fJornadaMensal.csv", [
            ("competencia", "Competência", "string", "type text", {"isHidden": True}),
            ("id_colaborador", "ID Colaborador", "int64", "Int64.Type", {"isHidden": True}),
            ("id_centro_custo", "ID Centro Custo", "string", "type text", {"isHidden": True}),
            ("horas_previstas", "Horas Previstas", "double", "type number", {"sum": "sum", "fmt": "#,0.0"}),
            ("horas_trabalhadas", "Horas Trabalhadas", "double", "type number", {"sum": "sum", "fmt": "#,0.0"}),
            ("horas_extras", "Horas Extras", "double", "type number", {"sum": "sum", "fmt": "#,0.0"}),
            ("horas_atraso", "Horas Atraso", "double", "type number", {"sum": "sum", "fmt": "#,0.0"}),
            ("horas_faltas", "Horas Faltas", "double", "type number", {"sum": "sum", "fmt": "#,0.0"}),
            ("horas_ausentes", "Horas Ausentes", "double", "type number", {"sum": "sum", "fmt": "#,0.0"}),
            ("saldo_banco_horas", "Saldo Banco Horas", "double", "type number", {"sum": "sum", "fmt": "#,0.0"}),
        ], False),
        ("fAusencias", "fAusencias.csv", [
            ("id_ausencia", "ID Ausência", "int64", "Int64.Type", {"isHidden": True}),
            ("data_inicio", "Data Início", "dateTime", "type date", {"fmt": "dd/mm/yyyy"}),
            ("data_fim", "Data Fim", "dateTime", "type date", {"fmt": "dd/mm/yyyy"}),
            ("competencia", "Competência", "string", "type text", {"isHidden": True}),
            ("id_colaborador", "ID Colaborador", "int64", "Int64.Type", {"isHidden": True}),
            ("id_centro_custo", "ID Centro Custo", "string", "type text", {"isHidden": True}),
            ("tipo_ausencia", "Tipo Ausência", "string", "type text", {}),
            ("dias", "Dias", "int64", "Int64.Type", {"sum": "sum", "fmt": "#,0"}),
            ("horas", "Horas", "double", "type number", {"sum": "sum", "fmt": "#,0.0"}),
        ], False),
        ("fFolha", "fFolha.csv", [
            ("competencia", "Competência", "string", "type text", {"isHidden": True}),
            ("id_colaborador", "ID Colaborador", "int64", "Int64.Type", {"isHidden": True}),
            ("id_centro_custo", "ID Centro Custo", "string", "type text", {"isHidden": True}),
            ("salario_base", "Salário Base", "double", "type number", {"sum": "sum", "fmt": '"R$"\\ #,0.00'}),
            ("he_50", "HE 50", "double", "type number", {"sum": "sum", "fmt": '"R$"\\ #,0.00'}),
            ("he_100", "HE 100", "double", "type number", {"sum": "sum", "fmt": '"R$"\\ #,0.00'}),
            ("adicional_noturno", "Adicional Noturno", "double", "type number", {"sum": "sum", "fmt": '"R$"\\ #,0.00'}),
            ("insalubridade", "Insalubridade", "double", "type number", {"sum": "sum", "fmt": '"R$"\\ #,0.00'}),
            ("descontos", "Descontos", "double", "type number", {"sum": "sum", "fmt": '"R$"\\ #,0.00'}),
            ("inss_patronal", "INSS Patronal", "double", "type number", {"sum": "sum", "fmt": '"R$"\\ #,0.00'}),
            ("fgts", "FGTS", "double", "type number", {"sum": "sum", "fmt": '"R$"\\ #,0.00'}),
            ("provisao_ferias", "Provisão Férias", "double", "type number", {"sum": "sum", "fmt": '"R$"\\ #,0.00'}),
            ("provisao_13", "Provisão 13º", "double", "type number", {"sum": "sum", "fmt": '"R$"\\ #,0.00'}),
            ("custo_total", "Custo Total", "double", "type number", {"sum": "sum", "fmt": '"R$"\\ #,0.00'}),
        ], False),
        ("fFerias", "fFerias.csv", [
            ("id_ferias", "ID Férias", "int64", "Int64.Type", {"isHidden": True}),
            ("id_colaborador", "ID Colaborador", "int64", "Int64.Type", {"isHidden": True}),
            ("id_centro_custo", "ID Centro Custo", "string", "type text", {"isHidden": True}),
            ("inicio_aquisitivo", "Início Aquisitivo", "dateTime", "type date", {"fmt": "dd/mm/yyyy"}),
            ("fim_aquisitivo", "Fim Aquisitivo", "dateTime", "type date", {"fmt": "dd/mm/yyyy"}),
            ("limite_concessao", "Limite Concessão", "dateTime", "type date", {"fmt": "dd/mm/yyyy"}),
            ("data_gozo", "Data Gozo", "dateTime", "type date", {"fmt": "dd/mm/yyyy"}),
            ("situacao", "Situação", "string", "type text", {}),
        ], False),
        ("fExames", "fExames.csv", [
            ("id_exame", "ID Exame", "int64", "Int64.Type", {"isHidden": True}),
            ("id_colaborador", "ID Colaborador", "int64", "Int64.Type", {"isHidden": True}),
            ("id_centro_custo", "ID Centro Custo", "string", "type text", {"isHidden": True}),
            ("tipo_exame", "Tipo Exame", "string", "type text", {}),
            ("data_exame", "Data Exame", "dateTime", "type date", {"fmt": "dd/mm/yyyy"}),
            ("data_validade", "Data Validade", "dateTime", "type date", {"fmt": "dd/mm/yyyy"}),
            ("situacao", "Situação", "string", "type text", {}),
        ], False),
        ("fSolicitacoes", "fSolicitacoes.csv", [
            ("id_solicitacao", "ID Solicitação", "string", "type text", {}),
            ("competencia", "Competência", "string", "type text", {"isHidden": True}),
            ("data_abertura", "Data Abertura", "dateTime", "type date", {"fmt": "dd/mm/yyyy"}),
            ("id_colaborador", "ID Colaborador", "int64", "Int64.Type", {"isHidden": True}),
            ("id_centro_custo", "ID Centro Custo", "string", "type text", {"isHidden": True}),
            ("tipo", "Tipo", "string", "type text", {}),
            ("dias_uteis_gestor", "Dias Úteis Gestor", "int64", "Int64.Type", {"sum": "average", "fmt": "0.0"}),
            ("dias_uteis_rh", "Dias Úteis RH", "int64", "Int64.Type", {"sum": "average", "fmt": "0.0"}),
            ("situacao", "Situação", "string", "type text", {}),
            ("no_prazo", "No Prazo", "string", "type text", {}),
            ("etapa_atraso", "Etapa Atraso", "string", "type text", {}),
            ("motivo_reprovacao", "Motivo Reprovação", "string", "type text", {}),
        ], False),
    ]


def montar_relacionamentos() -> str:
    rels = [
        ("dCentroCusto.'ID Empresa'", "dEmpresa.'ID Empresa'"),
        ("dCentroCusto.'ID Filial'", "dFilial.'ID Filial'"),
        ("dColaboradores.'ID Cargo'", "dCargo.'ID Cargo'"),
    ]
    for f_comp in ("fQuadroMensal", "fMovimentos", "fJornadaMensal", "fAusencias", "fFolha", "fSolicitacoes"):
        rels.append((f"{f_comp}.Competência", "dCompetencia.Competência"))
    for f_cc in ("fQuadroMensal", "fMovimentos", "fJornadaMensal", "fAusencias", "fFolha", "fFerias", "fExames", "fSolicitacoes"):
        rels.append((f"{f_cc}.'ID Centro Custo'", "dCentroCusto.'ID Centro Custo'"))
        rels.append((f"{f_cc}.'ID Colaborador'", "dColaboradores.'ID Colaborador'"))

    blocos = []
    for a, b in rels:
        blocos.append(
            f"relationship {uid('rel/' + a + '->' + b)}\n"
            f"\tfromColumn: {a}\n"
            f"\ttoColumn: {b}\n"
        )
    return "\n".join(blocos)


def montar_medidas() -> str:
    # Lista de medidas: (nome, doc, expr, fmt, pasta)
    medidas = [
        # 1 Quadro e Turnover
        ("Quadro Ativo", "Colaboradores ativos ao final da última competência no filtro ativo",
         "VAR UltComp = MAX(dCompetencia[Competência])\nRETURN\n\tCALCULATE(SUM(fQuadroMensal[Ativo Fim]), dCompetencia[Competência] = UltComp)",
         "#,0", "1 Quadro e Turnover"),
        ("Quadro Fim Mês", "Soma de colaboradores ativos ao final de cada competência (uso em gráficos mensais)",
         "SUM(fQuadroMensal[Ativo Fim])", "#,0", "1 Quadro e Turnover"),
        ("Quadro Início", "Colaboradores ativos no início da primeira competência no filtro ativo",
         "VAR PrimComp = MIN(dCompetencia[Competência])\nRETURN\n\tCALCULATE(SUM(fQuadroMensal[Ativo Início]), dCompetencia[Competência] = PrimComp)",
         "#,0", "1 Quadro e Turnover"),
        ("Admissões", "Quantidade de admissões registradas no período",
         'CALCULATE(COUNTROWS(fMovimentos), fMovimentos[Tipo Movimento] = "Admissão") + 0',
         "#,0", "1 Quadro e Turnover"),
        ("Desligamentos", "Total de desligamentos (voluntários e involuntários) no período",
         'CALCULATE(COUNTROWS(fMovimentos), fMovimentos[Tipo Movimento] IN {"Desligamento voluntário", "Desligamento involuntário"}) + 0',
         "#,0", "1 Quadro e Turnover"),
        ("Desligamentos Voluntários", "Desligamentos por iniciativa do colaborador",
         'CALCULATE(COUNTROWS(fMovimentos), fMovimentos[Tipo Movimento] = "Desligamento voluntário") + 0',
         "#,0", "1 Quadro e Turnover"),
        ("Desligamentos Involuntários", "Desligamentos por iniciativa da empresa",
         'CALCULATE(COUNTROWS(fMovimentos), fMovimentos[Tipo Movimento] = "Desligamento involuntário") + 0',
         "#,0", "1 Quadro e Turnover"),
        ("Turnover Mensal %", "Taxa mensal ((admissões + desligamentos) ÷ 2) ÷ quadro no início do mês",
         "AVERAGEX(\n\tVALUES(dCompetencia[Competência]),\n\tVAR QI = CALCULATE(SUM(fQuadroMensal[Ativo Início]))\n\tVAR Adm = [Admissões]\n\tVAR Desl = [Desligamentos]\n\tRETURN DIVIDE((Adm + Desl) / 2, QI)\n)",
         "0.00%", "1 Quadro e Turnover"),
        ("Turnover 12M %", "Turnover acumulado dos últimos 12 meses até a competência selecionada",
         "VAR Ult = MAX(dCompetencia[Competência])\nVAR UltAno = VALUE(LEFT(Ult, 4))\nVAR UltMes = VALUE(RIGHT(Ult, 2))\nVAR UltIdx = UltAno * 12 + UltMes\nVAR Comps12 =\n\tFILTER(\n\t\tALL(dCompetencia),\n\t\t(dCompetencia[Ano] * 12 + dCompetencia[Mês Número]) > (UltIdx - 12)\n\t\t&& (dCompetencia[Ano] * 12 + dCompetencia[Mês Número]) <= UltIdx\n\t)\nRETURN\n\tSUMX(Comps12, [Turnover Mensal %])",
         "0.0%", "1 Quadro e Turnover"),
        ("Tempo Médio de Casa", "Tempo médio de empresa (em meses) na última competência do filtro",
         "VAR UltComp = MAX(dCompetencia[Competência])\nRETURN\n\tCALCULATE(AVERAGE(fQuadroMensal[Tempo Casa (meses)]), dCompetencia[Competência] = UltComp, fQuadroMensal[Ativo Fim] = 1)",
         "0.0", "1 Quadro e Turnover"),
        ("Quadro Pirâmide Fem %", "Participação feminina (%) no quadro ativo por faixa etária",
         'VAR BaseTot = CALCULATE([Quadro Ativo], ALLSELECTED(dColaboradores[Faixa Etária]), ALLSELECTED(dColaboradores[Sexo]))\nVAR Fem = CALCULATE([Quadro Ativo], dColaboradores[Sexo] = "F")\nRETURN -DIVIDE(Fem, BaseTot)',
         "0.0%", "1 Quadro e Turnover"),
        ("Quadro Pirâmide Masc %", "Participação masculina (%) no quadro ativo por faixa etária",
         'VAR BaseTot = CALCULATE([Quadro Ativo], ALLSELECTED(dColaboradores[Faixa Etária]), ALLSELECTED(dColaboradores[Sexo]))\nVAR Masc = CALCULATE([Quadro Ativo], dColaboradores[Sexo] = "M")\nRETURN DIVIDE(Masc, BaseTot)',
         "0.0%", "1 Quadro e Turnover"),

        # 2 Jornada e Absenteísmo
        ("Horas Previstas", "Total de horas previstas na jornada (dias úteis do quadro ativo)",
         "SUM(fJornadaMensal[Horas Previstas])", "#,0.0", "2 Jornada e Absenteísmo"),
        ("Horas Trabalhadas", "Total de horas efetivamente trabalhadas no período",
         "SUM(fJornadaMensal[Horas Trabalhadas])", "#,0.0", "2 Jornada e Absenteísmo"),
        ("Horas Ausentes", "Total de horas ausentes (atestados, faltas e licenças)",
         "SUM(fJornadaMensal[Horas Ausentes])", "#,0.0", "2 Jornada e Absenteísmo"),
        ("Absenteísmo %", "Percentual de horas ausentes sobre as horas previstas",
         "DIVIDE([Horas Ausentes], [Horas Previstas])", "0.00%", "2 Jornada e Absenteísmo"),
        ("Horas Extras", "Total de horas extras (50% e 100%) realizadas",
         "SUM(fJornadaMensal[Horas Extras])", "#,0.0", "2 Jornada e Absenteísmo"),
        ("HE %", "Percentual de horas extras sobre as horas trabalhadas",
         "DIVIDE([Horas Extras], [Horas Trabalhadas])", "0.00%", "2 Jornada e Absenteísmo"),
        ("Horas Ausência Eventos", "Soma de horas registradas nos eventos detalhados de ausência",
         "SUM(fAusencias[Horas])", "#,0.0", "2 Jornada e Absenteísmo"),

        # 3 Folha e Custos
        ("Custo HE", "Custo total com horas extras (HE 50% + HE 100%)",
         "SUM(fFolha[HE 50]) + SUM(fFolha[HE 100])", '"R$"\\ #,0.00', "3 Folha e Custos"),
        ("Custo de Folha", "Custo total da folha (salários, adicionais, encargos e provisões)",
         "SUM(fFolha[Custo Total])", '"R$"\\ #,0.00', "3 Folha e Custos"),
        ("Encargos", "Soma de INSS patronal e FGTS no período",
         "SUM(fFolha[INSS Patronal]) + SUM(fFolha[FGTS])", '"R$"\\ #,0.00', "3 Folha e Custos"),
        ("Provisões", "Soma das provisões de férias e 13º salário",
         "SUM(fFolha[Provisão Férias]) + SUM(fFolha[Provisão 13º])", '"R$"\\ #,0.00', "3 Folha e Custos"),
        ("Custo por Colaborador", "Custo médio mensal da folha por colaborador ativo",
         "DIVIDE([Custo de Folha], SUM(fQuadroMensal[Ativo Fim]))", '"R$"\\ #,0.00', "3 Folha e Custos"),

        # 4 Conformidade (Férias e Exames)
        ("Férias Vencidas", "Quantidade de períodos aquisitivos vencidos em 31/12/2025 sem gozo",
         'CALCULATE(COUNTROWS(fFerias), fFerias[Situação] = "Vencida") + 0', "#,0", "4 Conformidade"),
        ("Férias a Vencer", "Quantidade de férias com limite de concessão nos próximos 60 dias",
         'CALCULATE(COUNTROWS(fFerias), fFerias[Situação] = "A vencer 60d") + 0', "#,0", "4 Conformidade"),
        ("Férias Em Dia", "Quantidade de colaboradores com férias regulares",
         'CALCULATE(COUNTROWS(fFerias), fFerias[Situação] = "Em dia") + 0', "#,0", "4 Conformidade"),
        ("Exames Vencidos", "Quantidade de exames ocupacionais com validade expirada",
         'CALCULATE(COUNTROWS(fExames), fExames[Situação] = "Vencido") + 0', "#,0", "4 Conformidade"),
        ("Exames a Vencer", "Quantidade de exames ocupacionais vencendo em até 90 dias",
         'CALCULATE(COUNTROWS(fExames), fExames[Situação] = "A vencer 90d") + 0', "#,0", "4 Conformidade"),
        ("Exames Em Dia", "Quantidade de colaboradores com exame ocupacional regular",
         'CALCULATE(COUNTROWS(fExames), fExames[Situação] = "Em dia") + 0', "#,0", "4 Conformidade"),
        ("Exames Mar/2026", "Exames ocupacionais vencendo em março/2026 (coorte de mar/2025)",
         "CALCULATE(COUNTROWS(fExames), YEAR(fExames[Data Validade]) = 2026, MONTH(fExames[Data Validade]) = 3) + 0",
         "#,0", "4 Conformidade"),
        ("Pendências Críticas", "Indicador para tabela de pendências (1 = férias/exame vencido ou a vencer)",
         'VAR FV = CALCULATE(COUNTROWS(fFerias), fFerias[Situação] IN {"Vencida", "A vencer 60d"})\nVAR EX = CALCULATE(COUNTROWS(fExames), fExames[Situação] IN {"Vencido", "A vencer 90d"})\nRETURN IF(FV + EX > 0, FV + EX, BLANK())',
         "#,0", "4 Conformidade"),
        ("Tipo Pendência", "Descrição da pendência crítica do colaborador",
         'VAR F_V = CALCULATE(COUNTROWS(fFerias), fFerias[Situação] = "Vencida")\nVAR F_AV = CALCULATE(COUNTROWS(fFerias), fFerias[Situação] = "A vencer 60d")\nVAR E_V = CALCULATE(COUNTROWS(fExames), fExames[Situação] = "Vencido")\nVAR E_AV = CALCULATE(COUNTROWS(fExames), fExames[Situação] = "A vencer 90d")\nRETURN\n\tSWITCH(\n\t\tTRUE(),\n\t\tF_V > 0, "Férias vencidas",\n\t\tE_V > 0, "Exame vencido",\n\t\tE_AV > 0, "Exame a vencer",\n\t\tF_AV > 0, "Férias 60d",\n\t\tBLANK()\n\t)',
         "", "4 Conformidade"),
        ("Prazo Limite Pendência", "Data limite ou validade da pendência crítica do colaborador",
         'VAR F_V = CALCULATE(MIN(fFerias[Limite Concessão]), fFerias[Situação] IN {"Vencida", "A vencer 60d"})\nVAR E_V = CALCULATE(MIN(fExames[Data Validade]), fExames[Situação] IN {"Vencido", "A vencer 90d"})\nRETURN COALESCE(F_V, E_V)',
         "dd/mm/yyyy", "4 Conformidade"),

        # 5 Solicitações e SLA
        ("Solicitações", "Quantidade total de solicitações de ponto",
         "COUNTROWS(fSolicitacoes) + 0", "#,0", "5 Solicitações e SLA"),
        ("Pendentes Gestor", "Solicitações atualmente paradas aguardando aprovação do gestor",
         'CALCULATE(COUNTROWS(fSolicitacoes), fSolicitacoes[Situação] = "Pendente gestor") + 0', "#,0", "5 Solicitações e SLA"),
        ("Pendentes RH", "Solicitações atualmente paradas aguardando aprovação do RH",
         'CALCULATE(COUNTROWS(fSolicitacoes), fSolicitacoes[Situação] = "Pendente RH") + 0', "#,0", "5 Solicitações e SLA"),
        ("Aprovadas", "Solicitações aprovadas no fluxo",
         'CALCULATE(COUNTROWS(fSolicitacoes), fSolicitacoes[Situação] = "Aprovada") + 0', "#,0", "5 Solicitações e SLA"),
        ("Reprovadas", "Solicitações reprovadas no fluxo",
         'CALCULATE(COUNTROWS(fSolicitacoes), fSolicitacoes[Situação] = "Reprovada") + 0', "#,0", "5 Solicitações e SLA"),
        ("% no Prazo", "Percentual de solicitações concluídas/tratadas dentro do SLA (≤ 2 d gestor e ≤ 2 d RH)",
         'DIVIDE(CALCULATE(COUNTROWS(fSolicitacoes), fSolicitacoes[No Prazo] = "sim"), [Solicitações])', "0.0%", "5 Solicitações e SLA"),
        ("Solicitações Fora SLA", "Quantidade de solicitações com estouro de SLA",
         'CALCULATE(COUNTROWS(fSolicitacoes), fSolicitacoes[No Prazo] = "não") + 0', "#,0", "5 Solicitações e SLA"),
        ("Tempo Médio Gestor", "Média de dias úteis na etapa do gestor",
         "AVERAGE(fSolicitacoes[Dias Úteis Gestor])", "0.0", "5 Solicitações e SLA"),
        ("Tempo Médio RH", "Média de dias úteis na etapa do RH",
         "AVERAGE(fSolicitacoes[Dias Úteis RH])", "0.0", "5 Solicitações e SLA"),
        ("Tempo Médio por Etapa", "Soma dos tempos médios (gestor + RH) em dias úteis",
         "[Tempo Médio Gestor] + [Tempo Médio RH]", "0.0", "5 Solicitações e SLA"),
        ("Fila Aberta Flag", "Flag para filtrar apenas solicitações em aberto na tabela de fila atual",
         'IF(SELECTEDVALUE(fSolicitacoes[Situação]) IN {"Pendente gestor", "Pendente RH"}, 1, BLANK())', "0", "5 Solicitações e SLA"),

        # 6 Textos
        ("Título Pessoas", "Título dinâmico da página Visão de pessoas",
         'VAR AnoSel = SELECTEDVALUE(dCalendario[Ano])\nVAR AnoTxt = IF(ISBLANK(AnoSel), "2024–2025", FORMAT(AnoSel, "0"))\nVAR Q = [Quadro Ativo]\nVAR T = [Turnover Mensal %]\nVAR F = [Custo de Folha]\nRETURN\n\tAnoTxt & " — " & FORMAT(Q, "#,0") & " ativos, turnover " & FORMAT(T, "0.0%") & "/mês e folha de R$ " & FORMAT(DIVIDE(F, 1000000), "#,0.0") & " mi"',
         "", "6 Textos"),
        ("Título Jornada", "Título dinâmico da página Jornada e conformidade",
         '"Jornada e conformidade — HE " & FORMAT([HE %], "0.0%") & ", " & FORMAT([Férias Vencidas], "#,0") & " férias e " & FORMAT([Exames Vencidos], "#,0") & " exames vencidos"',
         "", "6 Textos"),
        ("Título Solicitações", "Título dinâmico da página Solicitações e SLA",
         '"Solicitações e SLA — " & FORMAT([% no Prazo], "0.0%") & " no prazo · " & FORMAT([Pendentes Gestor] + [Pendentes RH], "#,0") & " pendentes em aberto"',
         "", "6 Textos"),
        ("Data Atualização", "Texto de competência e nota sintética do rodapé",
         '"Competência até 12/2025 · Empresa fictícia, dados sintéticos"', "", "6 Textos"),
    ]

    # Corrige Título Pessoas para usar dCompetencia[Ano] (sem depender de dCalendario)
    medidas = [
        (n, d, expr.replace("dCalendario[Ano]", "dCompetencia[Ano]"), fmt, p)
        for n, d, expr, fmt, p in medidas
    ]

    # 7 HTML Cards & Barra Lateral
    def html_card(num: int, tit: str, orig: str, val_expr: str, chip_expr: str, chip_cls: str,
                  chip_lab: str, ctx_expr: str, alerta_expr: str, mini_expr: str, alerta_card: bool = False) -> str:
        cls_card = "kpi kpi-alerta" if alerta_card else "kpi"
        return (
            f"VAR BaseVal = {val_expr}\n"
            f"VAR ValorFmt = IF(ISBLANK(BaseVal), \"—\", {val_expr})\n"
            f"RETURN\n"
            f"\t\"<div class='{cls_card}'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>{num}</span></div><span class='kpi-titulo'>{tit}</span></div><span class='kpi-origem'>{orig}</span></div>\""
        )

    # Helpers DAX compactos e válidos para os cards HTML (sem dependência de dCalendario)
    mini_quadro = """
			VAR Comps = SELECTCOLUMNS({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "M", [Value])
			VAR TabM = ADDCOLUMNS(Comps, "Val", VAR MM = [M] RETURN CALCULATE(SUM(fQuadroMensal[Ativo Fim]), ALL(dCompetencia[Mês], dCompetencia[Ano-Mês], dCompetencia[Competência]), dCompetencia[Mês Número] = MM))
			VAR Mx = MAX(1, MAXX(TabM, [Val]))
			VAR MiniHtml = CONCATENATEX(TabM, VAR V = [Val] VAR H = IF(ISBLANK(V) || V <= 0, 2, MAX(2, ROUND(28 * V / Mx, 0))) RETURN "<span class='kpi-bar' style='height:" & H & "px'></span>", "", [M], ASC)"""

    def make_card(nome, doc, num, tit, orig, val_fmt_dax, chip_cls_dax, chip_txt_dax, chip_lab_dax,
                  ctx_dax, alerta_dax, mini_measure, is_alerta=False):
        cls_card = "kpi kpi-alerta" if is_alerta else "kpi"
        expr = f"""VAR ValStr = {val_fmt_dax}
			VAR ChipCls = {chip_cls_dax}
			VAR ChipTxt = {chip_txt_dax}
			VAR ChipLab = {chip_lab_dax}
			VAR CtxTxt = {ctx_dax}
			VAR AlertaHtml = {alerta_dax}
			VAR Comps = SELECTCOLUMNS({{1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}}, "M", [Value])
			VAR TabM = ADDCOLUMNS(Comps, "Val", VAR MM = [M] RETURN CALCULATE({mini_measure}, ALL(dCompetencia[Mês], dCompetencia[Mês Número], dCompetencia[Ano-Mês], dCompetencia[Competência]), dCompetencia[Mês Número] = MM))
			VAR Mx = MAX(1, MAXX(TabM, [Val]))
			VAR MiniHtml = CONCATENATEX(TabM, VAR V = [Val] VAR H = IF(ISBLANK(V) || V <= 0, 2, MAX(2, ROUND(28 * V / Mx, 0))) RETURN "<span class='kpi-bar' style='height:" & H & "px'></span>", "", [M], ASC)
			RETURN
				IF(
					ISBLANK(ValStr) || ValStr = "",
					"<div class='{cls_card}'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>{num}</span></div><span class='kpi-titulo'>{tit}</span></div><span class='kpi-origem'>{orig}</span></div><div class='kpi-vazio'>Sem registros no filtro atual</div></div>",
					"<div class='{cls_card}'><div class='kpi-regua'></div><div class='kpi-header'><div class='kpi-header-left'><div class='kpi-bolinha'><span class='kpi-num'>{num}</span></div><span class='kpi-titulo'>{tit}</span></div><span class='kpi-origem'>{orig}</span></div><div class='kpi-body'><div class='kpi-dados'><div class='kpi-valor'>" & ValStr & "</div><div class='kpi-linha-chip'><span class='" & ChipCls & "'>" & ChipTxt & "</span><span class='kpi-chip-lab'>" & ChipLab & "</span></div></div><div class='kpi-mini'>" & MiniHtml & "</div></div><div class='kpi-divisor'></div><div class='kpi-contexto'>" & CtxTxt & "</div>" & AlertaHtml & "</div>"
				)"""
        medidas.append((nome, doc, expr, "", "7 HTML"))

    make_card(
        "Card Quadro", "Card HTML de KPI do Quadro Ativo", 1, "QUADRO ATIVO", "Quadro",
        'IF(ISBLANK([Quadro Ativo]), "", FORMAT([Quadro Ativo], "#,0"))',
        '"kpi-chip kpi-bom"',
        'FORMAT([Admissões], "#,0") & " adm"',
        '"vs " & FORMAT([Desligamentos], "#,0") & " desl"',
        'FORMAT(DISTINCTCOUNT(dCentroCusto[ID Centro Custo]), "#,0") & " centros · " & FORMAT(DISTINCTCOUNT(dFilial[ID Filial]), "#,0") & " filiais"',
        '"<div class=\'kpi-alerta-texto kpi-aviso-neutro\'>■ tempo médio de casa: " & FORMAT([Tempo Médio de Casa], "0.0") & " m</div>"',
        "[Quadro Fim Mês]",
    )
    make_card(
        "Card Turnover", "Card HTML de KPI do Turnover Médio Mensal", 2, "TURNOVER MENSAL", "Movim.",
        'IF(ISBLANK([Turnover Mensal %]), "", FORMAT([Turnover Mensal %], "0.0%"))',
        'IF([Turnover Mensal %] <= 0.025, "kpi-chip kpi-bom", "kpi-chip kpi-warn")',
        '"12M: " & FORMAT([Turnover 12M %], "0.0%")',
        '"acumulado"',
        'FORMAT([Desligamentos Voluntários], "#,0") & " vol. · " & FORMAT([Desligamentos Involuntários], "#,0") & " invol."',
        '"<div class=\'kpi-alerta-texto kpi-aviso-good\'>■ Campinas: 5,8% (24) → 2,1% (25)</div>"',
        "[Turnover Mensal %]",
    )
    make_card(
        "Card Absenteísmo", "Card HTML de KPI do Absenteísmo %", 3, "ABSENTEÍSMO", "Ponto",
        'IF(ISBLANK([Absenteísmo %]), "", FORMAT([Absenteísmo %], "0.0%"))',
        'IF([Absenteísmo %] <= 0.03, "kpi-chip kpi-bom", "kpi-chip kpi-warn")',
        'FORMAT([Horas Ausentes], "#,0") & " h"',
        '"ausentes"',
        'FORMAT([Horas Previstas], "#,0") & " h previstas"',
        '"<div class=\'kpi-alerta-texto kpi-aviso-warn\'>! pico jun–ago no Sul (5,5%)</div>"',
        "[Absenteísmo %]",
    )
    make_card(
        "Card Custo HE", "Card HTML de KPI do Custo de Horas Extras", 4, "CUSTO DE HE / HE %", "Folha",
        'VAR C = [Custo HE] RETURN IF(ISBLANK(C), "", IF(C >= 1000000, "R$ " & FORMAT(DIVIDE(C, 1000000), "#,0.00") & " mi", "R$ " & FORMAT(DIVIDE(C, 1000), "#,0") & " mil"))',
        'IF([HE %] > 0.035, "kpi-chip kpi-ruim", "kpi-chip kpi-warn")',
        'FORMAT([HE %], "0.0%") & " h"',
        '"s/ trabalhadas"',
        'FORMAT([Horas Extras], "#,0") & " horas extras no filtro"',
        '"<div class=\'kpi-alerta-texto kpi-aviso-neg\'>! dez/25 em Recife: 2,06× a média</div>"',
        "[Custo HE]",
        is_alerta=True,
    )
    make_card(
        "Card Folha", "Card HTML de KPI do Custo de Folha", 5, "CUSTO DE FOLHA", "Folha",
        'VAR F = [Custo de Folha] RETURN IF(ISBLANK(F), "", IF(F >= 1000000, "R$ " & FORMAT(DIVIDE(F, 1000000), "#,0.00") & " mi", "R$ " & FORMAT(DIVIDE(F, 1000), "#,0") & " mil"))',
        '"kpi-chip kpi-neutro"',
        '"R$ " & FORMAT([Custo por Colaborador], "#,0")',
        '"por colaborador"',
        '"encargos R$ " & FORMAT(DIVIDE([Encargos], 1000000), "#,0.0") & " mi"',
        '"<div class=\'kpi-alerta-texto kpi-aviso-neutro\'>■ provisões de férias e 13º inclusas</div>"',
        "[Custo de Folha]",
    )

    # Cards Página 2
    make_card(
        "Card HE Pct", "Card HTML de KPI de Horas Extras % (Pág. 2)", 1, "HORAS EXTRAS %", "Ponto",
        'IF(ISBLANK([HE %]), "", FORMAT([HE %], "0.0%"))',
        'IF([HE %] > 0.035, "kpi-chip kpi-ruim", "kpi-chip kpi-warn")',
        'FORMAT([Horas Extras], "#,0") & " h"',
        '"extras"',
        '"custo HE: R$ " & FORMAT(DIVIDE([Custo HE], 1000), "#,0") & " mil"',
        '"<div class=\'kpi-alerta-texto kpi-aviso-neg\'>! pico dez em Recife (~2,06× média)</div>"',
        "[HE %]",
    )
    make_card(
        "Card Absenteísmo P2", "Card HTML de KPI de Absenteísmo % (Pág. 2)", 2, "ABSENTEÍSMO", "Ponto",
        'IF(ISBLANK([Absenteísmo %]), "", FORMAT([Absenteísmo %], "0.0%"))',
        'IF([Absenteísmo %] <= 0.03, "kpi-chip kpi-bom", "kpi-chip kpi-warn")',
        'FORMAT([Horas Ausentes], "#,0") & " h"',
        '"ausentes"',
        'FORMAT([Horas Ausência Eventos], "#,0") & " h em eventos"',
        '"<div class=\'kpi-alerta-texto kpi-aviso-warn\'>! atestados de inverno no Sul</div>"',
        "[Absenteísmo %]",
    )
    make_card(
        "Card Férias Vencidas", "Card HTML de KPI de Férias Vencidas (Pág. 2)", 3, "FÉRIAS VENCIDAS", "DP",
        'FORMAT([Férias Vencidas], "#,0") & " pend."',
        '"kpi-chip kpi-ruim"',
        'FORMAT([Férias a Vencer], "#,0") & " a vencer"',
        '"em 60 dias"',
        'FORMAT([Férias Em Dia], "#,0") & " colaboradores em dia"',
        '"<div class=\'kpi-alerta-texto kpi-aviso-neg\'>! maioria em Manutenção Industrial</div>"',
        "[Quadro Fim Mês]",
        is_alerta=True,
    )
    make_card(
        "Card Exames", "Card HTML de KPI de Exames Ocupacionais (Pág. 2)", 4, "EXAMES OCUPACIONAIS", "SESMT",
        'FORMAT([Exames Vencidos], "#,0") & " venc."',
        '"kpi-chip kpi-warn"',
        'FORMAT([Exames a Vencer], "#,0") & " a vencer"',
        '"em 90 dias"',
        'FORMAT([Exames Mar/2026], "#,0") & " vencem em mar/2026"',
        '"<div class=\'kpi-alerta-texto kpi-aviso-warn\'>! bloco de admissões mar/2025</div>"',
        "[Quadro Fim Mês]",
    )

    # Cards Página 3
    make_card(
        "Card Solicitações", "Card HTML de KPI Total de Solicitações (Pág. 3)", 1, "SOLICITAÇÕES", "Ponto",
        'FORMAT([Solicitações], "#,0")',
        '"kpi-chip kpi-neutro"',
        'FORMAT([Pendentes Gestor] + [Pendentes RH], "#,0") & " abertas"',
        '"agora"',
        'FORMAT([Aprovadas], "#,0") & " aprov. · " & FORMAT([Reprovadas], "#,0") & " reprov."',
        '"<div class=\'kpi-alerta-texto kpi-aviso-neutro\'>■ marcações e abonos 2024–2025</div>"',
        "[Solicitações]",
    )
    make_card(
        "Card Pendente Gestor", "Card HTML de KPI Pendentes do Gestor (Pág. 3)", 2, "PENDENTE GESTOR", "Fila",
        'FORMAT([Pendentes Gestor], "#,0")',
        '"kpi-chip kpi-ruim"',
        'FORMAT(DIVIDE([Pendentes Gestor], [Pendentes Gestor] + [Pendentes RH]), "0%")',
        '"da fila aberta"',
        '"tempo médio gestor: " & FORMAT([Tempo Médio Gestor], "0.0") & " d"',
        '"<div class=\'kpi-alerta-texto kpi-aviso-neg\'>! ~71% dos atrasos nesta etapa</div>"',
        "[Pendentes Gestor]",
        is_alerta=True,
    )
    make_card(
        "Card Pendente RH", "Card HTML de KPI Pendentes do RH (Pág. 3)", 3, "PENDENTE RH", "Fila",
        'FORMAT([Pendentes RH], "#,0")',
        '"kpi-chip kpi-bom"',
        'FORMAT(DIVIDE([Pendentes RH], [Pendentes Gestor] + [Pendentes RH]), "0%")',
        '"da fila aberta"',
        '"tempo médio RH: " & FORMAT([Tempo Médio RH], "0.0") & " d"',
        '"<div class=\'kpi-alerta-texto kpi-aviso-good\'>■ etapa dentro do SLA (≤ 2 d)</div>"',
        "[Pendentes RH]",
    )
    make_card(
        "Card SLA", "Card HTML de KPI % no Prazo (Pág. 3)", 4, "% NO PRAZO (SLA)", "SLA",
        'IF(ISBLANK([% no Prazo]), "", FORMAT([% no Prazo], "0.0%"))',
        'IF([% no Prazo] >= 0.85, "kpi-chip kpi-bom", "kpi-chip kpi-warn")',
        'FORMAT([Solicitações Fora SLA], "#,0") & " fora"',
        '"do SLA"',
        '"SLA: 2 d úteis gestor + 2 d RH"',
        '"<div class=\'kpi-alerta-texto kpi-aviso-warn\'>! abonos atrasam 2× mais</div>"',
        "[% no Prazo]",
    )
    make_card(
        "Card Aprovadas", "Card HTML de KPI Taxa de Aprovação (Pág. 3)", 5, "TAXA DE APROVAÇÃO", "SLA",
        'VAR Fin = [Aprovadas] + [Reprovadas] RETURN IF(Fin = 0, "", FORMAT(DIVIDE([Aprovadas], Fin), "0.0%"))',
        '"kpi-chip kpi-bom"',
        'FORMAT([Aprovadas], "#,0") & " ok"',
        '"aprovadas"',
        'FORMAT([Reprovadas], "#,0") & " reprovadas no filtro"',
        '"<div class=\'kpi-alerta-texto kpi-aviso-neutro\'>■ líder reprov.: sem comprovante</div>"',
        "[Aprovadas]",
    )

    # Barras laterais, trilho e cabeçalho (3 páginas + 5 filtros)
    def barra_expr(ativa: int) -> str:
        c1 = "side-item side-item-ativo" if ativa == 1 else "side-item"
        c2 = "side-item side-item-ativo" if ativa == 2 else "side-item"
        c3 = "side-item side-item-ativo" if ativa == 3 else "side-item"
        return (
            "VAR DataTexto = [Data Atualização]\n"
            "RETURN\n"
            "\t\"<div class='sidebar-container'>"
            "<div class='side-logo'><div class='side-logo-icon'>H</div><div class='side-logo-text'><span class='side-logo-nome'>Horizonte</span><span class='side-logo-sub'>Facilities · fictícia</span></div></div>"
            "<div class='side-btn-recolher'><div class='side-btn-icon'><div class='side-btn-div'></div><span class='side-btn-arrow'>‹</span></div></div>"
            "<div class='side-sec-paginas'>PÁGINAS</div>"
            f"<div class='{c1}' style='top:114px;'><div class='side-icon-grade'><span></span><span></span><span></span><span></span></div><span class='side-item-label'>Visão de pessoas</span></div>"
            f"<div class='{c2}' style='top:160px;'><div class='side-icon-linhas'><span></span><span></span><span></span></div><span class='side-item-label'>Jornada e conformidade</span></div>"
            f"<div class='{c3}' style='top:206px;'><div class='side-icon-linhas'><span></span><span></span><span></span></div><span class='side-item-label'>Solicitações e SLA</span></div>"
            "<div class='side-sec-filtros' style='top:270px;'>FILTROS</div>"
            "<div class='side-label-filtro' style='top:296px;'>ANO</div>"
            "<div class='side-label-filtro' style='top:366px;'>COMPETÊNCIA</div>"
            "<div class='side-label-filtro' style='top:436px;'>EMPRESA</div>"
            "<div class='side-label-filtro' style='top:506px;'>FILIAL</div>"
            "<div class='side-label-filtro' style='top:576px;'>CENTRO DE CUSTO</div>"
            "<div class='side-btn-limpar' style='top:656px;'><span class='side-icon-limpar'>⟲</span><span class='side-label-limpar'>Limpar filtros</span></div>"
            "<div class='side-rodape'><div class='side-rodape-data'>\" & DataTexto & \"</div><div class='side-rodape-sub'>Horizonte Facilities · fictícia</div><div class='side-rodape-assina'>Henry Santos | Power BI & Data Design</div></div>"
            "</div>\""
        )

    medidas.append(("Barra Lateral HTML Pág1", "Barra lateral 272×1080 com Página 1 ativa", barra_expr(1), "", "7 HTML"))
    medidas.append(("Barra Lateral HTML Pág2", "Barra lateral 272×1080 com Página 2 ativa", barra_expr(2), "", "7 HTML"))
    medidas.append(("Barra Lateral HTML Pág3", "Barra lateral 272×1080 com Página 3 ativa", barra_expr(3), "", "7 HTML"))

    trilho_expr = """VAR F_Ano = IF(ISFILTERED(dCompetencia[Ano]), 1, 0)
			VAR F_Comp = IF(ISFILTERED(dCompetencia[Ano-Mês]) || ISFILTERED(dCompetencia[Competência]), 1, 0)
			VAR F_Emp = IF(ISFILTERED(dEmpresa[Empresa]), 1, 0)
			VAR F_Fil = IF(ISFILTERED(dFilial[Filial]), 1, 0)
			VAR F_CC = IF(ISFILTERED(dCentroCusto[Centro de Custo]), 1, 0)
			VAR QtdFiltros = F_Ano + F_Comp + F_Emp + F_Fil + F_CC
			VAR BadgeHtml = IF(QtdFiltros > 0, "<span class='trilho-badge'>" & QtdFiltros & "</span>", "")
			RETURN
				"<div class='trilho-container'><div class='trilho-btn-expandir'><div class='side-btn-icon'><div class='side-btn-div-dir'></div><span class='side-btn-arrow-dir'>›</span></div></div><div class='trilho-item trilho-item-ativo' style='top:114px;'><div class='side-icon-grade'><span></span><span></span><span></span><span></span></div></div><div class='trilho-item' style='top:160px;'><div class='side-icon-linhas'><span></span><span></span><span></span></div></div><div class='trilho-item' style='top:206px;'><div class='side-icon-linhas'><span></span><span></span><span></span></div></div><div class='trilho-item' style='top:266px;'><div class='trilho-icon-funil'><span class='funil-l1'></span><span class='funil-l2'></span><span class='funil-l3'></span></div>" & BadgeHtml & "</div><div class='trilho-item trilho-btn-limpar' style='top:318px;'><span class='trilho-icon-limpar'>⟲</span></div></div>\""""
    medidas.append(("Trilho HTML", "Trilho estreito retrátil 64×1080", trilho_expr, "", "7 HTML"))

    cab_expr = """VAR AnoSel = SELECTEDVALUE(dCompetencia[Ano])
			VAR AnoTxt = IF(NOT ISBLANK(AnoSel), "Ano: " & AnoSel, "Ano: todos")
			VAR AnoCls = IF(NOT ISBLANK(AnoSel), "header-chip header-chip-ativo", "header-chip")
			VAR CompSel = SELECTEDVALUE(dCompetencia[Ano-Mês])
			VAR CompTxt = IF(NOT ISBLANK(CompSel), "Comp.: " & CompSel, "Comp.: todas")
			VAR CompCls = IF(NOT ISBLANK(CompSel), "header-chip header-chip-ativo", "header-chip")
			VAR EmpSel = SELECTEDVALUE(dEmpresa[Empresa])
			VAR EmpTxt = IF(NOT ISBLANK(EmpSel), "Empresa: " & EmpSel, "Empresa: todas")
			VAR EmpCls = IF(NOT ISBLANK(EmpSel), "header-chip header-chip-ativo", "header-chip")
			VAR FilSel = SELECTEDVALUE(dFilial[Filial])
			VAR FilTxt = IF(NOT ISBLANK(FilSel), "Filial: " & FilSel, "Filial: todas")
			VAR FilCls = IF(NOT ISBLANK(FilSel), "header-chip header-chip-ativo", "header-chip")
			VAR DataTexto = [Data Atualização]
			RETURN
				"<div class='header-container'><div class='header-logo'><div class='header-logo-icon'>H</div><div class='header-logo-text'><span class='header-logo-nome'>Horizonte</span><span class='header-logo-sub'>Facilities · fictícia</span></div></div><div class='header-espaco-vazio'></div><div class='header-chips'><span class='" & AnoCls & "'>" & AnoTxt & "</span><span class='" & CompCls & "'>" & CompTxt & "</span><span class='" & EmpCls & "'>" & EmpTxt & "</span><span class='" & FilCls & "'>" & FilTxt & "</span><span class='header-data'>" & DataTexto & "</span></div></div>\""""
    medidas.append(("Cabeçalho HTML", "Cabeçalho superior fino 1856×60 para estado recolhido", cab_expr, "", "7 HTML"))

    out = ["table Medidas", f"\tlineageTag: {uid('table/Medidas')}", ""]
    for nome, doc, expr, fmt, pasta in medidas:
        out.append(f"\t/// {doc}")
        if "\n" in expr:
            out.append(f"\tmeasure {q_nome(nome)} =")
            for ln in expr.split("\n"):
                out.append(f"\t\t\t{ln.lstrip(chr(9))}")
        else:
            out.append(f"\tmeasure {q_nome(nome)} = {expr}")
        if fmt:
            out.append(f"\t\tformatString: {fmt}")
        out.append(f"\t\tdisplayFolder: {pasta}")
        out.append(f"\t\tlineageTag: {uid('mea/' + nome)}")
        out.append("")

    out += [
        "\tpartition Medidas = m",
        "\t\tmode: import",
        "\t\tsource =",
        "\t\t\t\tlet",
        '\t\t\t\t\tFonte = Table.RemoveColumns(#table(type table [Coluna = text], {}), {"Coluna"})',
        "\t\t\t\tin",
        "\t\t\t\t\tFonte",
        "",
        "\tannotation PBI_ResultType = Table",
    ]
    return "\n".join(out)


def main() -> None:
    escrever_json(os.path.join(PBI_DIR, "PeopleAnalytics.pbip"), {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0",
        "artifacts": [{"report": {"path": "PeopleAnalytics.Report"}}],
        "settings": {"enableAutoRecovery": True},
    })
    escrever_json(os.path.join(SM_DIR, ".platform"), {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "SemanticModel", "displayName": "PeopleAnalytics"},
        "config": {"version": "2.0", "logicalId": uid("platform/SemanticModel")},
    })
    escrever_json(os.path.join(SM_DIR, "definition.pbism"), {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "4.2",
        "settings": {},
    })
    escrever_json(os.path.join(SM_DIR, ".pbi", "editorSettings.json"), {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/editorSettings/1.0.0/schema.json",
        "autodetectRelationships": True,
        "parallelQueryLoading": True,
        "typeDetectionEnabled": True,
        "relationshipImportEnabled": True,
        "shouldNotifyUserOfNameConflictResolution": True,
    })

    escrever(os.path.join(DEF_DIR, "database.tmdl"), "database\n\tcompatibilityLevel: 1606\n")
    escrever(os.path.join(DEF_DIR, "expressions.tmdl"),
             f'expression pPastaDados = "{DADOS_CSV}" meta [IsParameterQuery = true, IsParameterQueryRequired = true, Type = "Text"]\n'
             f"\tlineageTag: {uid('expr/pPastaDados')}\n\n\tannotation PBI_ResultType = Text\n")
    escrever(os.path.join(DEF_DIR, "cultures", "pt-BR.tmdl"), "cultureInfo pt-BR\n")

    tabelas = definir_tabelas()
    for nome, csv_nome, cols, hid in tabelas:
        escrever(os.path.join(DEF_DIR, "tables", f"{nome}.tmdl"), montar_tabela_tmdl(nome, csv_nome, cols, hid))

    escrever(os.path.join(DEF_DIR, "tables", "Medidas.tmdl"), montar_medidas())
    escrever(os.path.join(DEF_DIR, "relationships.tmdl"), montar_relacionamentos())

    # Funções RLS
    escrever(
        os.path.join(DEF_DIR, "roles", "Gestor por Centro de Custo.tmdl"),
        "role 'Gestor por Centro de Custo'\n\tmodelPermission: read\n\n"
        "\ttablePermission dCentroCusto = 'dCentroCusto'[ID Centro Custo] IN CALCULATETABLE(VALUES(dAcessoRLS[ID Centro Custo]), dAcessoRLS[Email] = USERPRINCIPALNAME())\n",
    )
    escrever(
        os.path.join(DEF_DIR, "roles", "RH Central.tmdl"),
        "role 'RH Central'\n\tmodelPermission: read\n",
    )

    query_order = ["pPastaDados"] + [t[0] for t in tabelas]
    model_lines = [
        "model Model",
        "\tculture: pt-BR",
        "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
        "\tsourceQueryCulture: pt-BR",
        "\tvalueFilterBehavior: independent",
        "\tdataAccessOptions",
        "\t\tlegacyRedirects",
        "\t\treturnErrorValuesAsNull",
        "",
        "annotation __PBI_TimeIntelligenceEnabled = 0",
        "",
        f"annotation PBI_QueryOrder = {json.dumps(query_order, ensure_ascii=False)}",
        "",
        'annotation PBI_ProTooling = ["DevMode"]',
        "",
    ]
    for nome, _, _, _ in tabelas:
        model_lines.append(f"ref table {nome}")
    model_lines.append("ref table Medidas")
    model_lines.append("")
    model_lines.append("ref role 'Gestor por Centro de Custo'")
    model_lines.append("ref role 'RH Central'")
    model_lines.append("")
    model_lines.append("ref cultureInfo pt-BR")
    escrever(os.path.join(DEF_DIR, "model.tmdl"), "\n".join(model_lines))
    print("Modelo PeopleAnalytics gerado com sucesso em", os.path.normpath(SM_DIR))


if __name__ == "__main__":
    main()
