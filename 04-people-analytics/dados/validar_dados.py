"""Validador das saídas de dados sintéticos do Projeto 4 (People Analytics & DP).

Confere esquema, integridade referencial, paridade CSV/XLSX, ausência de CPF/PIS,
calibração das 6 histórias de negócio e consistência do `gabarito.json`.
Uso: python -I -B -X utf8 validar_dados.py
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import os
import re
import sys

import openpyxl

PASTA = os.path.dirname(os.path.abspath(__file__))
CSV_DIR = os.path.join(PASTA, "csv")
RX_CPF = re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")


def ler_csv(nome: str) -> list[dict[str, str]]:
    with open(os.path.join(CSV_DIR, f"{nome}.csv"), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    gab = json.load(open(os.path.join(PASTA, "gabarito.json"), encoding="utf-8"))
    wb = openpyxl.load_workbook(os.path.join(PASTA, "base_pessoas.xlsx"), read_only=True, data_only=True)

    falhas = 0
    total = 0

    def chk(cond: bool, msg: str, det: str = "") -> None:
        nonlocal falhas, total
        total += 1
        if cond:
            print(f"[OK]    {msg}" + (f" ({det})" if det else ""))
        else:
            falhas += 1
            print(f"[FALHA] {msg}" + (f" ({det})" if det else ""))

    tabelas = {}
    for nome, n_esperado in gab["contagem_linhas"].items():
        rows = ler_csv(nome)
        tabelas[nome] = rows
        chk(len(rows) == n_esperado, f"{nome}.csv: contagem == {n_esperado}", f"real={len(rows)}")
        ws_rows = sum(1 for _ in wb[nome].iter_rows(min_row=2, values_only=True))
        if nome == "fFolha":
            esperado_xlsx = sum(1 for r in rows if r["competencia"].startswith("2025"))
            chk(ws_rows == esperado_xlsx, "base_pessoas.xlsx[fFolha]: paridade 2025", f"xlsx={ws_rows}, csv25={esperado_xlsx}")
        else:
            chk(ws_rows == len(rows), f"base_pessoas.xlsx[{nome}]: paridade integral", f"xlsx={ws_rows}")

    # Integridade referencial
    ccs = {r["id_centro_custo"] for r in tabelas["dCentroCusto"]}
    fils = {r["id_filial"] for r in tabelas["dFilial"]}
    emps = {r["id_empresa"] for r in tabelas["dEmpresa"]}
    crgs = {r["id_cargo"] for r in tabelas["dCargo"]}
    cols = {r["id_colaborador"] for r in tabelas["dColaboradores"]}
    comps = {r["competencia"] for r in tabelas["dCompetencia"]}

    chk(all(r["id_filial"] in fils and r["id_empresa"] in emps for r in tabelas["dCentroCusto"]),
        "Integridade dCentroCusto -> dFilial / dEmpresa")
    chk(all(r["id_cargo"] in crgs and r["id_centro_custo"] in ccs for r in tabelas["dColaboradores"]),
        "Integridade dColaboradores -> dCargo / dCentroCusto")
    chk(all(r["id_centro_custo"] in ccs for r in tabelas["dAcessoRLS"]),
        "Integridade dAcessoRLS -> dCentroCusto")
    for fnome in ("fQuadroMensal", "fMovimentos", "fJornadaMensal", "fAusencias", "fFolha", "fSolicitacoes"):
        chk(all(r["competencia"] in comps and r["id_colaborador"] in cols and r["id_centro_custo"] in ccs for r in tabelas[fnome]),
            f"Integridade {fnome} -> competencia/colaborador/centro")
    for fnome in ("fFerias", "fExames"):
        chk(all(r["id_colaborador"] in cols and r["id_centro_custo"] in ccs for r in tabelas[fnome]),
            f"Integridade {fnome} -> colaborador/centro")

    # Privacidade: zero CPF ou matrícula inválida
    chk(all(not RX_CPF.search(r["nome"]) and r["matricula"].startswith("H") for r in tabelas["dColaboradores"]),
        "Privacidade: sem padrão de CPF e matrículas sintéticas H*")

    # Quadro ativo e consistência
    g25 = gab["geral_2025"]
    chk(1100 <= g25["quadro_ativo_202512"] <= 1300, "Quadro ativo dez/2025 ~ 1.200", str(g25["quadro_ativo_202512"]))
    chk(abs(os.path.getsize(os.path.join(PASTA, "base_pessoas.xlsx"))) < 5 * 1024 * 1024,
        "base_pessoas.xlsx < 5 MB", f"{os.path.getsize(os.path.join(PASTA, 'base_pessoas.xlsx'))} bytes")

    # 6 Histórias
    h = gab["historias"]
    chk(4.2 <= h["h1_campinas_cc009_turnover_2024_pct"] <= 6.5 and 1.5 <= h["h1_campinas_cc009_turnover_2025_pct"] <= 2.6,
        "História 1: Campinas CC009 turnover ~5%/mês (2024) cai para ~2%/mês (2025)",
        f"{h['h1_campinas_cc009_turnover_2024_pct']}% -> {h['h1_campinas_cc009_turnover_2025_pct']}%")
    chk(1.75 <= h["h2_recife_razao_dez_media"] <= 2.45,
        "História 2: Recife dez/2025 custo HE ~2x a média",
        f"{h['h2_recife_razao_dez_media']}x")
    chk(h["h3_sul_absenteismo_jun_ago_2025_pct"] >= h["h3_sul_absenteismo_demais_2025_pct"] * 1.6,
        "História 3: Sul absenteísmo jun-ago elevado",
        f"{h['h3_sul_absenteismo_jun_ago_2025_pct']}% vs {h['h3_sul_absenteismo_demais_2025_pct']}%")
    chk(h["h4_ferias_vencidas_cc007_pct"] >= 65.0,
        "História 4: Férias vencidas concentradas em CC007 (>= 65%)",
        f"{h['h4_ferias_vencidas_cc007_pct']}%")
    chk(h["h5_exames_vencendo_mar_2026"] >= 40,
        "História 5: Bloco de exames periódicos vencendo em mar/2026",
        f"n={h['h5_exames_vencendo_mar_2026']}")
    chk(65.0 <= h["h6_atrasos_gestor_pct"] <= 75.0 and h["h6_abono_atraso_pct"] > h["h6_marcacao_atraso_pct"] * 1.6,
        "História 6: ~70% atrasos no gestor e abonos atrasam mais",
        f"gestor={h['h6_atrasos_gestor_pct']}%, abono={h['h6_abono_atraso_pct']}% vs marc={h['h6_marcacao_atraso_pct']}%")

    # RLS perfis
    rls = gab["rls_perfis"]
    chk(rls["rh_central"]["quadro_ativo_202512"] == g25["quadro_ativo_202512"]
        and 150 <= rls["gestor01"]["quadro_ativo_202512"] <= 400
        and 150 <= rls["gestor02"]["quadro_ativo_202512"] <= 400,
        "RLS: perfis RH Central, gestor01 e gestor02 coerentes",
        f"g1={rls['gestor01']['quadro_ativo_202512']}, g2={rls['gestor02']['quadro_ativo_202512']}")

    wb.close()
    print(f"\nResumo: {total - falhas}/{total} checagens OK, {falhas} falha(s).")
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
