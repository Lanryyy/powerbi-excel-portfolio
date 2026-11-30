"""Gera o pacote Excel de fechamento mensal do Departamento Pessoal (Projeto 4).

Empresa fictícia: Horizonte Facilities (dados 100% sintéticos).
Foco na aba Conferência com reconciliação automática via fórmulas vivas,
sem uso de funções sensíveis a idioma (como TEXT(x, "yyyy")).

Uso:
    python -I -B -X utf8 gerar_fechamento.py [--competencia 202512]
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import os
import pathlib
import xlsxwriter

RAIZ_P4 = pathlib.Path(__file__).resolve().parents[1]
DIR_CSV = RAIZ_P4 / "dados" / "csv"
DIR_OUT = pathlib.Path(__file__).resolve().parent

COR = {
    "marca": "#6B4FC8",
    "marca_escuro": "#4C3596",
    "marca_claro": "#EFEBF9",
    "fundo": "#F5F6FA",
    "cartao": "#FFFFFF",
    "borda": "#DCDCE6",
    "texto": "#1A1D26",
    "suave": "#5E6476",
    "bom_bg": "#E7F6F0",
    "bom_fg": "#1F8B63",
    "ruim_bg": "#FDECEF",
    "ruim_fg": "#C83E4D",
    "warn_bg": "#FFF6E5",
    "warn_fg": "#A86400",
}


def ler_csv(nome: str) -> list[dict[str, str]]:
    with (DIR_CSV / f"{nome}.csv").open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def parse_data(s: str) -> dt.date | None:
    s = (s or "").strip()
    if not s:
        return None
    return dt.date.fromisoformat(s[:10])


def comp_label(comp: str) -> str:
    return f"{comp[:4]}-{comp[4:6]}"


def escrever_cabecalho_aba(ws, fmt, titulo: str, subtitulo: str, ncols: int) -> None:
    ws.hide_gridlines(2)
    ws.set_row(0, 28)
    ws.set_row(1, 20)
    ws.set_row(2, 18)
    ws.set_row(3, 8)
    ws.merge_range(0, 0, 0, max(ncols - 1, 5), titulo, fmt["h1"])
    ws.merge_range(1, 0, 1, max(ncols - 1, 5), subtitulo, fmt["sub"])


def aplicar_larguras(ws, larguras: list[int]) -> None:
    for idx, w in enumerate(larguras):
        ws.set_column(idx, idx, w)


def construir_formatos(wb: xlsxwriter.Workbook) -> dict[str, object]:
    base = {"font_name": "Segoe UI", "font_size": 10, "font_color": COR["texto"], "valign": "vcenter"}
    return {
        "h1": wb.add_format({**base, "font_size": 15, "bold": True, "font_color": COR["marca_escuro"]}),
        "sub": wb.add_format({**base, "font_size": 10, "font_color": COR["suave"]}),
        "nota": wb.add_format({**base, "font_size": 9, "italic": True, "font_color": COR["suave"]}),
        "sec": wb.add_format({**base, "font_size": 11, "bold": True, "font_color": COR["marca_escuro"], "bottom": 2, "bottom_color": COR["marca"]}),
        "th": wb.add_format({**base, "bold": True, "font_color": "#FFFFFF", "bg_color": COR["marca"], "align": "left", "border": 1, "border_color": COR["marca_escuro"]}),
        "th_r": wb.add_format({**base, "bold": True, "font_color": "#FFFFFF", "bg_color": COR["marca"], "align": "right", "border": 1, "border_color": COR["marca_escuro"]}),
        "txt": wb.add_format({**base, "border": 1, "border_color": COR["borda"]}),
        "txt_b": wb.add_format({**base, "bold": True, "border": 1, "border_color": COR["borda"]}),
        "txt_c": wb.add_format({**base, "align": "center", "border": 1, "border_color": COR["borda"]}),
        "int": wb.add_format({**base, "num_format": "#,##0", "align": "right", "border": 1, "border_color": COR["borda"]}),
        "dec": wb.add_format({**base, "num_format": "#,##0.0", "align": "right", "border": 1, "border_color": COR["borda"]}),
        "brl": wb.add_format({**base, "num_format": '"R$" #,##0.00', "align": "right", "border": 1, "border_color": COR["borda"]}),
        "pct": wb.add_format({**base, "num_format": "0.00%", "align": "right", "border": 1, "border_color": COR["borda"]}),
        "dt": wb.add_format({**base, "num_format": "dd/mm/yyyy", "align": "center", "border": 1, "border_color": COR["borda"]}),
        "tot_lbl": wb.add_format({**base, "bold": True, "bg_color": COR["marca_claro"], "border": 1, "border_color": COR["borda"]}),
        "tot_int": wb.add_format({**base, "bold": True, "bg_color": COR["marca_claro"], "num_format": "#,##0", "align": "right", "border": 1, "border_color": COR["borda"]}),
        "tot_dec": wb.add_format({**base, "bold": True, "bg_color": COR["marca_claro"], "num_format": "#,##0.0", "align": "right", "border": 1, "border_color": COR["borda"]}),
        "tot_brl": wb.add_format({**base, "bold": True, "bg_color": COR["marca_claro"], "num_format": '"R$" #,##0.00', "align": "right", "border": 1, "border_color": COR["borda"]}),
        "tot_pct": wb.add_format({**base, "bold": True, "bg_color": COR["marca_claro"], "num_format": "0.00%", "align": "right", "border": 1, "border_color": COR["borda"]}),
        "kpi_lbl": wb.add_format({**base, "font_size": 9, "bold": True, "font_color": COR["suave"], "bg_color": COR["cartao"], "top": 2, "top_color": COR["marca"], "left": 1, "right": 1, "left_color": COR["borda"], "right_color": COR["borda"]}),
        "kpi_val_int": wb.add_format({**base, "font_size": 16, "bold": True, "num_format": "#,##0", "bg_color": COR["cartao"], "left": 1, "right": 1, "left_color": COR["borda"], "right_color": COR["borda"]}),
        "kpi_val_brl": wb.add_format({**base, "font_size": 15, "bold": True, "num_format": '"R$" #,##0.00', "bg_color": COR["cartao"], "left": 1, "right": 1, "left_color": COR["borda"], "right_color": COR["borda"]}),
        "kpi_val_pct": wb.add_format({**base, "font_size": 16, "bold": True, "num_format": "0.00%", "bg_color": COR["cartao"], "left": 1, "right": 1, "left_color": COR["borda"], "right_color": COR["borda"]}),
        "kpi_sub": wb.add_format({**base, "font_size": 9, "font_color": COR["suave"], "bg_color": COR["cartao"], "bottom": 1, "left": 1, "right": 1, "bottom_color": COR["borda"], "left_color": COR["borda"], "right_color": COR["borda"]}),
        "ok": wb.add_format({**base, "bold": True, "align": "center", "bg_color": COR["bom_bg"], "font_color": COR["bom_fg"], "border": 1, "border_color": COR["bom_fg"]}),
        "erro": wb.add_format({**base, "bold": True, "align": "center", "bg_color": COR["ruim_bg"], "font_color": COR["ruim_fg"], "border": 1, "border_color": COR["ruim_fg"]}),
        "banner_ok": wb.add_format({**base, "font_size": 12, "bold": True, "align": "center", "bg_color": COR["bom_bg"], "font_color": COR["bom_fg"], "border": 2, "border_color": COR["bom_fg"]}),
    }


def escrever_tabela(ws, fmt, nome_tbl: str, start_row: int, colunas: list[tuple[str, str, int]], linhas: list[list[object]], freeze_row: int = 5) -> int:
    """Escreve cabeçalho + linhas + Table oficial. Retorna linha seguinte à tabela."""
    ncols = len(colunas)
    ws.freeze_panes(freeze_row, 0)
    ws.set_row(start_row, 24)
    dados_escrever = linhas if linhas else [[None] * ncols]
    for c, (titulo, _, _) in enumerate(colunas):
        ws.write(start_row, c, titulo, fmt["th"])

    r0 = start_row + 1
    for i, row in enumerate(dados_escrever):
        r = r0 + i
        for c, val in enumerate(row):
            tipo = colunas[c][1]
            cell_fmt = fmt[tipo]
            if isinstance(val, str) and val.startswith("="):
                ws.write_formula(r, c, val, cell_fmt)
            elif val is None or val == "":
                ws.write_blank(r, c, None, cell_fmt)
            elif isinstance(val, dt.date):
                ws.write_datetime(r, c, dt.datetime.combine(val, dt.time(0, 0)), cell_fmt)
            else:
                ws.write(r, c, val, cell_fmt)

    last_row = r0 + len(dados_escrever) - 1
    ws.add_table(
        start_row,
        0,
        last_row,
        ncols - 1,
        {
            "name": nome_tbl,
            "style": "Table Style Light 15",
            "columns": [{"header": col[0]} for col in colunas],
        },
    )
    aplicar_larguras(ws, [col[2] for col in colunas])
    ws.set_landscape()
    ws.fit_to_pages(1, 0)
    return last_row + 1


def gerar(competencia: str) -> pathlib.Path:
    empresas = {r["id_empresa"]: r for r in ler_csv("dEmpresa")}
    filiais = {r["id_filial"]: r for r in ler_csv("dFilial")}
    ccs = {r["id_centro_custo"]: r for r in ler_csv("dCentroCusto")}
    cargos = {r["id_cargo"]: r for r in ler_csv("dCargo")}
    colabs = {r["id_colaborador"]: r for r in ler_csv("dColaboradores")}

    qm_comp = [r for r in ler_csv("fQuadroMensal") if r["competencia"] == competencia]
    mov_comp = [r for r in ler_csv("fMovimentos") if r["competencia"] == competencia]
    jor_comp = {r["id_colaborador"]: r for r in ler_csv("fJornadaMensal") if r["competencia"] == competencia}
    aus_comp = [r for r in ler_csv("fAusencias") if r["competencia"] == competencia]
    fol_comp = [r for r in ler_csv("fFolha") if r["competencia"] == competencia]
    fer_all = ler_csv("fFerias")
    exa_all = ler_csv("fExames")

    lbl = comp_label(competencia)
    out_path = DIR_OUT / f"Fechamento_DP_{lbl}.xlsx"

    wb = xlsxwriter.Workbook(str(out_path))
    fmt = construir_formatos(wb)

    # Criação das 12 abas na ordem definida
    nomes_abas = [
        "Resumo",
        "Quadro",
        "Admissões",
        "Desligamentos",
        "Transferências",
        "Alterações salariais",
        "Folha por centro de custo",
        "Horas extras",
        "Ausências",
        "Férias",
        "Exames",
        "Conferência",
    ]
    abas = {nome: wb.add_worksheet(nome) for nome in nomes_abas}
    abas["Resumo"].set_tab_color(COR["marca"])
    abas["Conferência"].set_tab_color(COR["bom_fg"])

    # --- 2. Quadro ---
    ativos_qm = [r for r in qm_comp if int(r["ativo_fim"]) == 1]
    ativos_qm.sort(key=lambda r: (r["id_centro_custo"], colabs[r["id_colaborador"]]["matricula"]))
    quadro_inicio_total = sum(int(r["ativo_inicio"]) for r in qm_comp)

    linhas_quadro = []
    for r in ativos_qm:
        cid = r["id_colaborador"]
        col = colabs[cid]
        cc = ccs[r["id_centro_custo"]]
        fil = filiais[cc["id_filial"]]
        emp = empresas[cc["id_empresa"]]
        crg = cargos[col["id_cargo"]]
        linhas_quadro.append([
            col["matricula"],
            col["nome"],
            col["sexo"],
            emp["empresa"],
            fil["filial"],
            fil["regiao"],
            f"{cc['id_centro_custo']} - {cc['centro_custo']}",
            crg["cargo"],
            col["turno"],
            parse_data(col["data_admissao"]),
            int(r["tempo_casa_meses"]),
            round(float(r["salario_base"]), 2),
        ])

    ws_q = abas["Quadro"]
    escrever_cabecalho_aba(ws_q, fmt, f"Quadro ativo no fechamento — {lbl}", "Horizonte Facilities (dados sintéticos) · posição ao final da competência", 12)
    ws_q.write(2, 0, f"Ativos no fim do mês: {len(linhas_quadro)} | Início do mês: {quadro_inicio_total}", fmt["nota"])
    q_end = escrever_tabela(
        ws_q, fmt, "tblQuadro", 4,
        [
            ("Matrícula", "txt_c", 12), ("Colaborador", "txt", 28), ("Sexo", "txt_c", 7),
            ("Empresa", "txt", 22), ("Filial", "txt", 16), ("Região", "txt", 13),
            ("Centro de Custo", "txt", 30), ("Cargo", "txt", 24), ("Turno", "txt", 12),
            ("Data Admissão", "dt", 14), ("Tempo Casa (m)", "int", 15), ("Salário Base", "brl", 16),
        ],
        linhas_quadro,
    )
    q_last = q_end  # 1-based Excel last row of table == q_end (0-based next row index)

    # --- 3. Admissões ---
    adm_rows = [r for r in mov_comp if r["tipo_movimento"] == "Admissão"]
    adm_rows.sort(key=lambda r: (r["data"], int(r["id_movimento"])))
    linhas_adm = []
    for r in adm_rows:
        col = colabs[r["id_colaborador"]]
        cc = ccs[r["id_centro_custo"]]
        fil = filiais[cc["id_filial"]]
        crg = cargos[col["id_cargo"]]
        linhas_adm.append([
            int(r["id_movimento"]), parse_data(r["data"]), col["matricula"], col["nome"],
            f"{cc['id_centro_custo']} - {cc['centro_custo']}", fil["filial"], crg["cargo"],
            round(float(r["salario_novo"]), 2),
        ])
    ws_adm = abas["Admissões"]
    escrever_cabecalho_aba(ws_adm, fmt, f"Admissões na competência — {lbl}", "Movimentações de entrada registradas no mês", 8)
    ws_adm.write(2, 0, f"Total de admissões: {len(linhas_adm)}", fmt["nota"])
    adm_end = escrever_tabela(
        ws_adm, fmt, "tblAdmissoes", 4,
        [
            ("ID Mov", "int", 10), ("Data", "dt", 13), ("Matrícula", "txt_c", 12), ("Colaborador", "txt", 28),
            ("Centro de Custo", "txt", 30), ("Filial", "txt", 16), ("Cargo", "txt", 24), ("Salário Inicial", "brl", 16),
        ],
        linhas_adm,
    )

    # --- 4. Desligamentos ---
    desl_rows = [r for r in mov_comp if r["tipo_movimento"].startswith("Desligamento")]
    desl_rows.sort(key=lambda r: (r["data"], int(r["id_movimento"])))
    linhas_desl = []
    for r in desl_rows:
        col = colabs[r["id_colaborador"]]
        cc = ccs[r["id_centro_custo"]]
        fil = filiais[cc["id_filial"]]
        linhas_desl.append([
            int(r["id_movimento"]), parse_data(r["data"]), col["matricula"], col["nome"],
            f"{cc['id_centro_custo']} - {cc['centro_custo']}", fil["filial"],
            r["tipo_movimento"], r["motivo"], round(float(r["salario_anterior"]), 2),
        ])
    ws_desl = abas["Desligamentos"]
    escrever_cabecalho_aba(ws_desl, fmt, f"Desligamentos na competência — {lbl}", "Desligamentos voluntários e involuntários registrados no mês", 9)
    ws_desl.write(2, 0, f"Total de desligamentos: {len(linhas_desl)}", fmt["nota"])
    desl_end = escrever_tabela(
        ws_desl, fmt, "tblDesligamentos", 4,
        [
            ("ID Mov", "int", 10), ("Data", "dt", 13), ("Matrícula", "txt_c", 12), ("Colaborador", "txt", 28),
            ("Centro de Custo", "txt", 30), ("Filial", "txt", 16), ("Tipo", "txt", 24),
            ("Motivo", "txt", 22), ("Último Salário", "brl", 16),
        ],
        linhas_desl,
    )

    # --- 5. Transferências ---
    transf_rows = [r for r in mov_comp if r["tipo_movimento"] == "Transferência"]
    linhas_transf = []
    for r in transf_rows:
        col = colabs[r["id_colaborador"]]
        cc = ccs[r["id_centro_custo"]]
        fil = filiais[cc["id_filial"]]
        linhas_transf.append([
            int(r["id_movimento"]), parse_data(r["data"]), col["matricula"], col["nome"],
            f"{cc['id_centro_custo']} - {cc['centro_custo']}", fil["filial"], r["motivo"],
        ])
    ws_tr = abas["Transferências"]
    escrever_cabecalho_aba(ws_tr, fmt, f"Transferências na competência — {lbl}", "Mudanças de centro de custo ou filial no período", 7)
    ws_tr.write(2, 0, "Nenhuma transferência registrada na competência." if not linhas_transf else f"Total: {len(linhas_transf)}", fmt["nota"])
    tr_end = escrever_tabela(
        ws_tr, fmt, "tblTransferencias", 4,
        [
            ("ID Mov", "int", 10), ("Data", "dt", 13), ("Matrícula", "txt_c", 12), ("Colaborador", "txt", 28),
            ("Centro de Custo", "txt", 30), ("Filial", "txt", 16), ("Observação", "txt", 26),
        ],
        linhas_transf,
    )

    # --- 6. Alterações salariais ---
    alt_rows = [r for r in mov_comp if r["tipo_movimento"] in ("Alteração salarial", "Promoção")]
    linhas_alt = []
    for r in alt_rows:
        col = colabs[r["id_colaborador"]]
        cc = ccs[r["id_centro_custo"]]
        linhas_alt.append([
            int(r["id_movimento"]), parse_data(r["data"]), col["matricula"], col["nome"],
            f"{cc['id_centro_custo']} - {cc['centro_custo']}", r["tipo_movimento"],
            round(float(r["salario_anterior"]), 2), round(float(r["salario_novo"]), 2),
        ])
    ws_alt = abas["Alterações salariais"]
    escrever_cabecalho_aba(ws_alt, fmt, f"Alterações salariais e promoções — {lbl}", "Reajustes, promoções e enquadramentos no período", 8)
    ws_alt.write(2, 0, "Nenhuma alteração salarial ou promoção na competência." if not linhas_alt else f"Total: {len(linhas_alt)}", fmt["nota"])
    alt_end = escrever_tabela(
        ws_alt, fmt, "tblAlteracoes", 4,
        [
            ("ID Mov", "int", 10), ("Data", "dt", 13), ("Matrícula", "txt_c", 12), ("Colaborador", "txt", 28),
            ("Centro de Custo", "txt", 30), ("Tipo", "txt", 22), ("Salário Anterior", "brl", 16), ("Salário Novo", "brl", 16),
        ],
        linhas_alt,
    )

    # --- 7. Folha por centro de custo ---
    agg_fol = {
        cc_id: {
            "ativos": 0, "salario_base": 0.0, "he_50": 0.0, "he_100": 0.0,
            "adicional_noturno": 0.0, "insalubridade": 0.0, "descontos": 0.0,
            "inss_patronal": 0.0, "fgts": 0.0, "provisao_ferias": 0.0, "provisao_13": 0.0,
        }
        for cc_id in sorted(ccs)
    }
    for r in fol_comp:
        d = agg_fol[r["id_centro_custo"]]
        d["ativos"] += 1
        for k in ("salario_base", "he_50", "he_100", "adicional_noturno", "insalubridade", "descontos", "inss_patronal", "fgts", "provisao_ferias", "provisao_13"):
            d[k] += float(r[k])

    linhas_fol_cc = []
    for idx, cc_id in enumerate(sorted(ccs)):
        row_excel = 6 + idx
        cc = ccs[cc_id]
        fil = filiais[cc["id_filial"]]
        emp = empresas[cc["id_empresa"]]
        d = agg_fol[cc_id]
        linhas_fol_cc.append([
            cc_id, cc["centro_custo"], emp["empresa"], fil["filial"], fil["regiao"],
            d["ativos"],
            round(d["salario_base"], 2), round(d["he_50"], 2), round(d["he_100"], 2),
            round(d["adicional_noturno"], 2), round(d["insalubridade"], 2), round(d["descontos"], 2),
            round(d["inss_patronal"], 2), round(d["fgts"], 2),
            round(d["provisao_ferias"], 2), round(d["provisao_13"], 2),
            f"=ROUND(H{row_excel}+I{row_excel},2)",
            f"=ROUND(SUM(G{row_excel}:K{row_excel})+SUM(M{row_excel}:P{row_excel}),2)",
        ])

    ws_fol = abas["Folha por centro de custo"]
    escrever_cabecalho_aba(ws_fol, fmt, f"Folha de pagamento por centro de custo — {lbl}", "Totais da competência com proventos, descontos, encargos e provisões (custo empresa = proventos + encargos + provisões)", 18)
    ws_fol.write(2, 0, "Colunas Total HE e Custo Total calculadas por fórmula viva em cada centro de custo.", fmt["nota"])
    fol_end = escrever_tabela(
        ws_fol, fmt, "tblFolhaCC", 4,
        [
            ("ID CC", "txt_c", 9), ("Centro de Custo", "txt", 28), ("Empresa", "txt", 20), ("Filial", "txt", 15), ("Região", "txt", 12),
            ("Ativos", "int", 9), ("Salário Base", "brl", 15), ("HE 50%", "brl", 14), ("HE 100%", "brl", 14),
            ("Adic. Noturno", "brl", 14), ("Insalubridade", "brl", 14), ("Descontos", "brl", 14),
            ("INSS Patronal", "brl", 15), ("FGTS", "brl", 14), ("Prov. Férias", "brl", 14), ("Prov. 13º", "brl", 14),
            ("Total HE", "brl", 15), ("Custo Total", "brl", 16),
        ],
        linhas_fol_cc,
    )
    fol_tot_row = fol_end  # 0-based index immediately below table
    fol_tot_excel = fol_tot_row + 1
    ws_fol.write(fol_tot_row, 0, "Total", fmt["tot_lbl"])
    for c in range(1, 5):
        ws_fol.write(fol_tot_row, c, "", fmt["tot_lbl"])
    for c in range(5, 18):
        col_let = xlsxwriter.utility.xl_col_to_name(c)
        f_style = fmt["tot_int"] if c == 5 else fmt["tot_brl"]
        ws_fol.write_formula(fol_tot_row, c, f"=SUM({col_let}6:{col_let}{fol_end})", f_style)

    # --- 8. Horas extras ---
    agg_jor = {
        cc_id: {"prev": 0.0, "trab": 0.0, "he": 0.0, "aus": 0.0}
        for cc_id in sorted(ccs)
    }
    for cid, r in jor_comp.items():
        d = agg_jor[r["id_centro_custo"]]
        d["prev"] += float(r["horas_previstas"])
        d["trab"] += float(r["horas_trabalhadas"])
        d["he"] += float(r["horas_extras"])
        d["aus"] += float(r["horas_ausentes"])

    linhas_he = []
    for idx, cc_id in enumerate(sorted(ccs)):
        row_excel = 6 + idx
        cc = ccs[cc_id]
        fil = filiais[cc["id_filial"]]
        dj = agg_jor[cc_id]
        df = agg_fol[cc_id]
        linhas_he.append([
            cc_id, cc["centro_custo"], fil["filial"], fil["regiao"],
            round(dj["prev"], 1), round(dj["trab"], 1), round(dj["he"], 1),
            f"=IF(F{row_excel}>0,G{row_excel}/F{row_excel},0)",
            round(dj["aus"], 1),
            round(df["he_50"], 2), round(df["he_100"], 2),
            f"=ROUND(J{row_excel}+K{row_excel},2)",
        ])

    ws_he = abas["Horas extras"]
    escrever_cabecalho_aba(ws_he, fmt, f"Horas extras e jornada por centro de custo — {lbl}", "Comparativo de horas trabalhadas, horas extras (%), ausências e custo de HE", 12)
    ws_he.write(2, 0, "Custo Total HE deve reconciliar integralmente com a soma HE 50% + HE 100% da Folha.", fmt["nota"])
    he_end = escrever_tabela(
        ws_he, fmt, "tblHE", 4,
        [
            ("ID CC", "txt_c", 9), ("Centro de Custo", "txt", 28), ("Filial", "txt", 15), ("Região", "txt", 12),
            ("H. Previstas", "dec", 14), ("H. Trabalhadas", "dec", 15), ("H. Extras", "dec", 13), ("% HE", "pct", 10),
            ("H. Ausentes", "dec", 13), ("HE 50% (R$)", "brl", 15), ("HE 100% (R$)", "brl", 15), ("Custo Total HE", "brl", 16),
        ],
        linhas_he,
    )
    he_tot_row = he_end
    he_tot_excel = he_tot_row + 1
    ws_he.write(he_tot_row, 0, "Total", fmt["tot_lbl"])
    for c in range(1, 4):
        ws_he.write(he_tot_row, c, "", fmt["tot_lbl"])
    for c in range(4, 12):
        col_let = xlsxwriter.utility.xl_col_to_name(c)
        if c == 7:
            ws_he.write_formula(he_tot_row, c, f"=IF(F{he_tot_excel}>0,G{he_tot_excel}/F{he_tot_excel},0)", fmt["tot_pct"])
        elif c in (4, 5, 6, 8):
            ws_he.write_formula(he_tot_row, c, f"=SUM({col_let}6:{col_let}{he_end})", fmt["tot_dec"])
        else:
            ws_he.write_formula(he_tot_row, c, f"=SUM({col_let}6:{col_let}{he_end})", fmt["tot_brl"])

    # --- 9. Ausências ---
    aus_comp.sort(key=lambda r: (r["data_inicio"], int(r["id_ausencia"])))
    linhas_aus = []
    for r in aus_comp:
        col = colabs[r["id_colaborador"]]
        cc = ccs[r["id_centro_custo"]]
        fil = filiais[cc["id_filial"]]
        linhas_aus.append([
            int(r["id_ausencia"]), parse_data(r["data_inicio"]), parse_data(r["data_fim"]),
            col["matricula"], col["nome"], f"{cc['id_centro_custo']} - {cc['centro_custo']}",
            fil["filial"], r["tipo_ausencia"], int(r["dias"]), round(float(r["horas"]), 1),
        ])
    ws_aus = abas["Ausências"]
    escrever_cabecalho_aba(ws_aus, fmt, f"Eventos de ausência na competência — {lbl}", "Atestados, faltas justificadas/injustificadas e licenças no mês", 10)
    ws_aus.write(2, 0, "Soma das horas de ausência reconciliada com o consolidado de jornada.", fmt["nota"])
    aus_end = escrever_tabela(
        ws_aus, fmt, "tblAusencias", 4,
        [
            ("ID Ausência", "int", 12), ("Início", "dt", 13), ("Fim", "dt", 13), ("Matrícula", "txt_c", 12),
            ("Colaborador", "txt", 28), ("Centro de Custo", "txt", 30), ("Filial", "txt", 15),
            ("Tipo Ausência", "txt", 24), ("Dias", "int", 8), ("Horas", "dec", 11),
        ],
        linhas_aus,
    )
    aus_tot_row = aus_end
    aus_tot_excel = aus_tot_row + 1
    ws_aus.write(aus_tot_row, 0, "Total", fmt["tot_lbl"])
    for c in range(1, 8):
        ws_aus.write(aus_tot_row, c, "", fmt["tot_lbl"])
    ws_aus.write_formula(aus_tot_row, 8, f"=SUM(I6:I{aus_end})", fmt["tot_int"])
    ws_aus.write_formula(aus_tot_row, 9, f"=SUM(J6:J{aus_end})", fmt["tot_dec"])

    # --- 10. Férias ---
    prio_fer = {"Vencida": 0, "A vencer 60d": 1, "Em dia": 2}
    fer_sorted = sorted(fer_all, key=lambda r: (prio_fer.get(r["situacao"], 9), r["limite_concessao"], colabs[r["id_colaborador"]]["matricula"]))
    linhas_fer = []
    for r in fer_sorted:
        col = colabs[r["id_colaborador"]]
        cc = ccs[r["id_centro_custo"]]
        fil = filiais[cc["id_filial"]]
        linhas_fer.append([
            col["matricula"], col["nome"], f"{cc['id_centro_custo']} - {cc['centro_custo']}",
            fil["filial"], parse_data(r["inicio_aquisitivo"]), parse_data(r["fim_aquisitivo"]),
            parse_data(r["limite_concessao"]), parse_data(r["data_gozo"]), r["situacao"],
        ])
    ws_fer = abas["Férias"]
    escrever_cabecalho_aba(ws_fer, fmt, f"Posição de férias (colaboradores ativos) — {lbl}", "Ordenado por criticidade: Vencidas, A vencer 60d e Em dia", 9)
    ws_fer.write(2, 0, "Conferência monitora férias vencidas e cobertura integral dos colaboradores ativos.", fmt["nota"])
    fer_end = escrever_tabela(
        ws_fer, fmt, "tblFerias", 4,
        [
            ("Matrícula", "txt_c", 12), ("Colaborador", "txt", 28), ("Centro de Custo", "txt", 30),
            ("Filial", "txt", 15), ("Início Aquis.", "dt", 14), ("Fim Aquis.", "dt", 14),
            ("Limite Concessão", "dt", 16), ("Último Gozo", "dt", 14), ("Situação", "txt_c", 15),
        ],
        linhas_fer,
    )

    # --- 11. Exames ---
    prio_exa = {"Vencido": 0, "A vencer 90d": 1, "Em dia": 2}
    exa_sorted = sorted(exa_all, key=lambda r: (prio_exa.get(r["situacao"], 9), r["data_validade"], colabs[r["id_colaborador"]]["matricula"]))
    linhas_exa = []
    for r in exa_sorted:
        col = colabs[r["id_colaborador"]]
        cc = ccs[r["id_centro_custo"]]
        fil = filiais[cc["id_filial"]]
        linhas_exa.append([
            col["matricula"], col["nome"], f"{cc['id_centro_custo']} - {cc['centro_custo']}",
            fil["filial"], r["tipo_exame"], parse_data(r["data_exame"]),
            parse_data(r["data_validade"]), r["situacao"],
        ])
    ws_exa = abas["Exames"]
    escrever_cabecalho_aba(ws_exa, fmt, f"Posição de exames ocupacionais (ASO) — {lbl}", "Ordenado por criticidade: Vencidos, A vencer 90d e Em dia", 8)
    ws_exa.write(2, 0, "Inclui controle da coorte com vencimento em março/2026 para programação de renovação.", fmt["nota"])
    exa_end = escrever_tabela(
        ws_exa, fmt, "tblExames", 4,
        [
            ("Matrícula", "txt_c", 12), ("Colaborador", "txt", 28), ("Centro de Custo", "txt", 30),
            ("Filial", "txt", 15), ("Tipo Exame", "txt", 16), ("Data Exame", "dt", 14),
            ("Data Validade", "dt", 14), ("Situação", "txt_c", 15),
        ],
        linhas_exa,
    )

    # --- 1. Resumo (fórmulas vivas ligadas às abas de detalhe) ---
    ws_res = abas["Resumo"]
    ws_res.hide_gridlines(2)
    ws_res.set_row(0, 30)
    ws_res.set_row(1, 20)
    ws_res.set_row(2, 10)
    ws_res.merge_range(0, 0, 0, 11, f"Fechamento Mensal de Departamento Pessoal — {lbl}", fmt["h1"])
    ws_res.merge_range(1, 0, 1, 11, "Horizonte Facilities · Consolidado automático por centro de custo e reconciliação na aba Conferência (dados sintéticos)", fmt["sub"])
    ws_res.set_column(0, 11, 15)
    ws_res.set_column(2, 2, 3)
    ws_res.set_column(5, 5, 3)
    ws_res.set_column(8, 8, 3)

    # Banner ligado à Conferência (célula C4 na aba Conferência)
    ws_res.set_row(3, 28)
    ws_res.merge_range(3, 0, 3, 11, "=Conferência!C4", fmt["banner_ok"])

    def card_resumo(r0: int, c0: int, titulo: str, formula: str, val_fmt_key: str, sub: str) -> None:
        ws_res.merge_range(r0, c0, r0, c0 + 1, titulo, fmt["kpi_lbl"])
        ws_res.merge_range(r0 + 1, c0, r0 + 1, c0 + 1, "", fmt[val_fmt_key])
        ws_res.write_formula(r0 + 1, c0, formula, fmt[val_fmt_key])
        ws_res.merge_range(r0 + 2, c0, r0 + 2, c0 + 1, sub, fmt["kpi_sub"])

    ws_res.set_row(5, 22)
    ws_res.set_row(6, 30)
    ws_res.set_row(7, 20)
    ws_res.set_row(9, 22)
    ws_res.set_row(10, 30)
    ws_res.set_row(11, 20)

    card_resumo(5, 0, "QUADRO ATIVO (FIM)", f"=COUNTIF(Quadro!A6:A{q_last}, \"<>\")", "kpi_val_int", f"Início do mês: {quadro_inicio_total:,}".replace(",", "."))
    card_resumo(5, 3, "ADMISSÕES / DESLIG.", f"=COUNTIF(Admissões!C6:C{adm_end}, \"<>\")", "kpi_val_int", f"Desligamentos: {len(linhas_desl)} | Saldo: +{len(linhas_adm) - len(linhas_desl)}")
    card_resumo(5, 6, "CUSTO TOTAL DE FOLHA", f"='Folha por centro de custo'!R{fol_tot_excel}", "kpi_val_brl", "Salários, adicionais, encargos e provisões")
    card_resumo(5, 9, "CUSTO HORAS EXTRAS", f"='Horas extras'!L{he_tot_excel}", "kpi_val_brl", f"{round(sum(float(r['horas_extras']) for r in jor_comp.values()), 1):,.1f} horas extras no mês".replace(",", "X").replace(".", ",").replace("X", "."))

    card_resumo(9, 0, "% HE SOBRE TRABALHADAS", f"='Horas extras'!H{he_tot_excel}", "kpi_val_pct", "Base: horas trabalhadas na competência")
    card_resumo(9, 3, "% ABSENTEÍSMO", f"='Horas extras'!I{he_tot_excel}/'Horas extras'!E{he_tot_excel}", "kpi_val_pct", f"{round(sum(float(r['horas_ausentes']) for r in jor_comp.values()), 1):,.1f} h ausentes / previstas".replace(",", "X").replace(".", ",").replace("X", "."))
    card_resumo(9, 6, "FÉRIAS VENCIDAS", f'=COUNTIFS(Férias!I6:I{fer_end},"Vencida")', "kpi_val_int", f"A vencer 60d: {sum(1 for r in fer_all if r['situacao'] == 'A vencer 60d')}")
    card_resumo(9, 9, "EXAMES VENCIDOS", f'=COUNTIFS(Exames!H6:H{exa_end},"Vencido")', "kpi_val_int", f"A vencer 90d: {sum(1 for r in exa_all if r['situacao'] == 'A vencer 90d')}")

    # Bloco resumo numérico + movimentações abaixo dos cards
    ws_res.merge_range(13, 0, 13, 5, "Movimentação do Quadro na Competência", fmt["sec"])
    ws_res.merge_range(13, 6, 13, 11, "Composição Financeira da Folha", fmt["sec"])

    mov_tbl = [
        ("Quadro no início da competência", quadro_inicio_total, "int"),
        ("(+) Admissões no mês", f"=COUNTIF(Admissões!C6:C{adm_end}, \"<>\")", "int"),
        ("(-) Desligamentos no mês", f"=COUNTIF(Desligamentos!C6:C{desl_end}, \"<>\")", "int"),
        ("(=) Quadro final esperado", "=D15+D16-D17", "tot_int"),
        ("Quadro efetivo listado na aba Quadro", f"=COUNTIF(Quadro!A6:A{q_last}, \"<>\")", "int"),
        ("Transferências no período", f"=COUNTIF(Transferências!C6:C{tr_end}, \"<>\")", "int"),
        ("Alterações salariais / promoções", f"=COUNTIF('Alterações salariais'!C6:C{alt_end}, \"<>\")", "int"),
    ]
    fol_tbl = [
        ("Salários base", f"='Folha por centro de custo'!G{fol_tot_excel}", "brl"),
        ("Horas extras (HE 50% + HE 100%)", f"='Folha por centro de custo'!Q{fol_tot_excel}", "brl"),
        ("Adicional noturno + Insalubridade", f"='Folha por centro de custo'!J{fol_tot_excel}+'Folha por centro de custo'!K{fol_tot_excel}", "brl"),
        ("Encargos (INSS Patronal + FGTS)", f"='Folha por centro de custo'!M{fol_tot_excel}+'Folha por centro de custo'!N{fol_tot_excel}", "brl"),
        ("Provisões (Férias + 13º)", f"='Folha por centro de custo'!O{fol_tot_excel}+'Folha por centro de custo'!P{fol_tot_excel}", "brl"),
        ("Custo Total da Folha", f"='Folha por centro de custo'!R{fol_tot_excel}", "tot_brl"),
        ("Descontos em folha (informativo)", f"='Folha por centro de custo'!L{fol_tot_excel}", "brl"),
    ]
    for i in range(7):
        rr = 14 + i
        lbl_m, f_m, t_m = mov_tbl[i]
        lbl_f, f_f, t_f = fol_tbl[i]
        ws_res.merge_range(rr, 0, rr, 2, lbl_m, fmt["tot_lbl"] if t_m.startswith("tot") else fmt["txt"])
        ws_res.merge_range(rr, 3, rr, 4, "", fmt[t_m])
        if isinstance(f_m, str) and f_m.startswith("="):
            ws_res.write_formula(rr, 3, f_m, fmt[t_m])
        else:
            ws_res.write_number(rr, 3, f_m, fmt[t_m])

        ws_res.merge_range(rr, 6, rr, 8, lbl_f, fmt["tot_lbl"] if t_f.startswith("tot") else fmt["txt"])
        ws_res.merge_range(rr, 9, rr, 11, "", fmt[t_f])
        ws_res.write_formula(rr, 9, f_f, fmt[t_f])

    ws_res.set_landscape()
    ws_res.fit_to_pages(1, 0)

    # --- 12. Conferência (reconciliação automatizada via fórmulas vivas) ---
    ws_conf = abas["Conferência"]
    escrever_cabecalho_aba(
        ws_conf, fmt, f"Conferência Automatizada do Fechamento — {lbl}",
        "Reconciliação cruzada entre Quadro, Movimentações, Folha, Jornada, Ausências, Férias e Exames",
        7,
    )
    ws_conf.set_row(3, 28)
    ws_conf.write(3, 0, "Status geral do fechamento:", fmt["txt_b"])
    # Controles nas linhas 7..18 (0-based 6..17)
    checks = [
        ("CHK-01", "Movimentação de quadro (Início + Adm - Desl = Quadro Fim)", "Resumo!D18", "Resumo!D19", "int"),
        ("CHK-02", "Ativos na Folha por CC = Linhas na aba Quadro", f"='Folha por centro de custo'!F{fol_tot_excel}", f"=COUNTIF(Quadro!A6:A{q_last}, \"<>\")", "int"),
        ("CHK-03", "Custo total Folha (Resumo = Folha por centro de custo)", "=Resumo!J20", f"='Folha por centro de custo'!R{fol_tot_excel}", "brl"),
        ("CHK-04", "Total HE na Folha = Soma das colunas HE 50% + HE 100%", f"='Folha por centro de custo'!Q{fol_tot_excel}", f"='Folha por centro de custo'!H{fol_tot_excel}+'Folha por centro de custo'!I{fol_tot_excel}", "brl"),
        ("CHK-05", "Custo HE na aba Horas extras = Total HE na Folha por CC", f"='Horas extras'!L{he_tot_excel}", f"='Folha por centro de custo'!Q{fol_tot_excel}", "brl"),
        ("CHK-06", "Horas de ausência (Jornada = Eventos na aba Ausências)", f"='Horas extras'!I{he_tot_excel}", f"=Ausências!J{aus_tot_excel}", "dec"),
        ("CHK-07", "Admissões no Resumo = Linhas na aba Admissões", "=Resumo!D16", f"=COUNTIF(Admissões!C6:C{adm_end}, \"<>\")", "int"),
        ("CHK-08", "Desligamentos no Resumo = Linhas na aba Desligamentos", "=Resumo!D17", f"=COUNTIF(Desligamentos!C6:C{desl_end}, \"<>\")", "int"),
        ("CHK-09", "Cobertura da aba Férias = Colaboradores ativos no Quadro", f"=COUNTIF(Férias!A6:A{fer_end}, \"<>\")", f"=COUNTIF(Quadro!A6:A{q_last}, \"<>\")", "int"),
        ("CHK-10", "Cobertura da aba Exames = Colaboradores ativos no Quadro", f"=COUNTIF(Exames!A6:A{exa_end}, \"<>\")", f"=COUNTIF(Quadro!A6:A{q_last}, \"<>\")", "int"),
        ("CHK-11", "Férias vencidas (Resumo = Contagem direta na aba Férias)", "=Resumo!G11", f'=COUNTIFS(Férias!I6:I{fer_end},"Vencida")', "int"),
        ("CHK-12", "Exames vencendo em mar/2026 (coorte anual = 54)", f'=COUNTIFS(Exames!G6:G{exa_end},">="&DATE(2026,3,1),Exames!G6:G{exa_end},"<="&DATE(2026,3,31))', "=54", "int"),
    ]
    first_chk_excel = 7
    last_chk_excel = first_chk_excel + len(checks) - 1
    ws_conf.merge_range(
        3, 2, 3, 6,
        f'=IF(COUNTIF(G{first_chk_excel}:G{last_chk_excel},"OK")=COUNTA(A{first_chk_excel}:A{last_chk_excel}),"FECHAMENTO CONFERIDO — 100% OK ("&COUNTA(A{first_chk_excel}:A{last_chk_excel})&" controles)","ATENÇÃO: DIVERGÊNCIAS ENCONTRADAS")',
        fmt["banner_ok"],
    )

    ws_conf.set_row(5, 24)
    conf_headers = [
        ("Código", 10, "th"),
        ("Controle de Reconciliação", 54, "th"),
        ("Origem / Regra", 20, "th"),
        ("Valor A", 18, "th_r"),
        ("Valor B", 18, "th_r"),
        ("Diferença", 15, "th_r"),
        ("Status", 16, "th"),
    ]
    for c, (h_tit, _, h_fmt) in enumerate(conf_headers):
        ws_conf.write(5, c, h_tit, fmt[h_fmt])
    aplicar_larguras(ws_conf, [c[1] for c in conf_headers])

    for i, (cod, desc, f_a, f_b, v_fmt) in enumerate(checks):
        r0 = 6 + i
        rexc = r0 + 1
        ws_conf.set_row(r0, 21)
        ws_conf.write(r0, 0, cod, fmt["txt_c"])
        ws_conf.write(r0, 1, desc, fmt["txt"])
        ws_conf.write(r0, 2, "Fórmula viva", fmt["txt_c"])
        ws_conf.write_formula(r0, 3, f_a if str(f_a).startswith("=") else f"={f_a}", fmt[v_fmt])
        ws_conf.write_formula(r0, 4, f_b if str(f_b).startswith("=") else f"={f_b}", fmt[v_fmt])
        ws_conf.write_formula(r0, 5, f"=ROUND(ABS(D{rexc}-E{rexc}),2)", fmt[v_fmt])
        ws_conf.write_formula(r0, 6, f'=IF(F{rexc}=0,"OK","DIVERGÊNCIA")', fmt["ok"])

    ws_conf.add_table(
        5, 0, 5 + len(checks), 6,
        {
            "name": "tblConferencia",
            "style": "Table Style Light 15",
            "columns": [{"header": h[0]} for h in conf_headers],
        },
    )
    ws_conf.conditional_format(6, 6, 5 + len(checks), 6, {"type": "cell", "criteria": "equal to", "value": '"OK"', "format": fmt["ok"]})
    ws_conf.conditional_format(6, 6, 5 + len(checks), 6, {"type": "cell", "criteria": "not equal to", "value": '"OK"', "format": fmt["erro"]})
    ws_conf.conditional_format(3, 2, 3, 6, {"type": "text", "criteria": "containing", "value": "DIVERGÊNCIA", "format": fmt["erro"]})
    ws_conf.freeze_panes(6, 0)
    ws_conf.set_landscape()
    ws_conf.fit_to_pages(1, 0)

    wb.close()
    print(f"Arquivo Excel gerado: {out_path} ({os.path.getsize(out_path):,} bytes)")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera pacote Excel do fechamento mensal de DP.")
    parser.add_argument("--competencia", default="202512", help="Competência no formato YYYYMM (padrão: 202512)")
    args = parser.parse_args()
    gerar(args.competencia)


if __name__ == "__main__":
    main()
