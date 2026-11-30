"""Gerador determinístico de dados sintéticos do Projeto 4 — People Analytics & DP.

Empresa fictícia: Horizonte Facilities (2 empresas, 6 filiais, 36 centros de custo, ~1.200 ativos).
Período fechado: 2024-01-01 a 2025-12-31 (24 competências: 202401 a 202512).
Semente fixa: 20251231. Zero CPF, PIS, RG, endereço ou data de nascimento completa.

Saídas:
  - csv/*.csv (UTF-8 com BOM, delimitador ';')
  - base_pessoas.xlsx (metadados normalizados, determinístico byte a byte)
  - gabarito.json (totais gerais, por competência, histórias e perfis RLS)

Uso: python -I -B -X utf8 gerar_dados_pessoas.py
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import json
import os
import random
import re
import zipfile
from collections import defaultdict

import openpyxl

SEMENTE = 20251231
DATA_INICIO = dt.date(2024, 1, 1)
DATA_FIM = dt.date(2025, 12, 31)
DATA_REF = dt.date(2025, 12, 31)
TIMESTAMP_ZIP = (2025, 12, 31, 0, 0, 0)

NOMES_M = [
    "Lucas", "Gabriel", "Rafael", "Mateus", "Bruno", "Felipe", "Rodrigo", "Thiago",
    "Eduardo", "Marcelo", "André", "Diego", "Gustavo", "Carlos", "Henrique", "Leonardo",
    "Vinícius", "Daniel", "Fernando", "Paulo", "Ricardo", "Leandro", "Fábio", "Alexandre",
]
NOMES_F = [
    "Mariana", "Juliana", "Camila", "Fernanda", "Patrícia", "Aline", "Larissa", "Beatriz",
    "Amanda", "Letícia", "Bruna", "Vanessa", "Renata", "Tatiane", "Carla", "Simone",
    "Natália", "Priscila", "Cristiane", "Daniela", "Helena", "Luciana", "Raquel", "Sandra",
]
SOBRENOMES = [
    "Silva", "Santos", "Oliveira", "Souza", "Pereira", "Costa", "Rodrigues", "Almeida",
    "Nascimento", "Lima", "Araújo", "Fernandes", "Carvalho", "Gomes", "Martins", "Rocha",
    "Ribeiro", "Alves", "Monteiro", "Mendes", "Barros", "Freitas", "Barbosa", "Teixeira",
    "Dias", "Nogueira", "Cardoso", "Correia", "Moreira", "Pires",
]
MESES_PT = ["", "jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
DIAS_SEM_PT = ["seg", "ter", "qua", "qui", "sex", "sab", "dom"]

EMPRESAS = [
    {"id_empresa": "EMP01", "empresa": "Horizonte Serviços"},
    {"id_empresa": "EMP02", "empresa": "Horizonte Manutenção"},
]

FILIAIS = [
    {"id_filial": "FIL01", "filial": "São Paulo", "uf": "SP", "regiao": "Sudeste"},
    {"id_filial": "FIL02", "filial": "Campinas", "uf": "SP", "regiao": "Sudeste"},
    {"id_filial": "FIL03", "filial": "Curitiba", "uf": "PR", "regiao": "Sul"},
    {"id_filial": "FIL04", "filial": "Belo Horizonte", "uf": "MG", "regiao": "Sudeste"},
    {"id_filial": "FIL05", "filial": "Recife", "uf": "PE", "regiao": "Nordeste"},
    {"id_filial": "FIL06", "filial": "Porto Alegre", "uf": "RS", "regiao": "Sul"},
]

CARGOS = [
    ("CRG01", "Auxiliar de Limpeza", "Operacional", 1780.0, True),
    ("CRG02", "Auxiliar de Serviços Gerais", "Operacional", 1850.0, True),
    ("CRG03", "Porteiro", "Operacional", 2050.0, False),
    ("CRG04", "Controlador de Acesso", "Operacional", 2150.0, False),
    ("CRG05", "Jardineiro", "Operacional", 2100.0, True),
    ("CRG06", "Zelador", "Operacional", 2450.0, False),
    ("CRG07", "Técnico de Manutenção Predial", "Técnico", 3200.0, True),
    ("CRG08", "Eletricista Predial", "Técnico", 3450.0, True),
    ("CRG09", "Encanador Industrial", "Técnico", 3300.0, True),
    ("CRG10", "Técnico de Refrigeração", "Técnico", 3650.0, True),
    ("CRG11", "Serralheiro", "Técnico", 3150.0, True),
    ("CRG12", "Encarregado Operacional", "Liderança", 3850.0, False),
    ("CRG13", "Supervisor de Contratos", "Liderança", 5600.0, False),
    ("CRG14", "Coordenador Operacional", "Liderança", 7900.0, False),
    ("CRG15", "Assistente Administrativo", "Administrativo", 2650.0, False),
    ("CRG16", "Analista de RH", "Administrativo", 4400.0, False),
    ("CRG17", "Analista de DP", "Administrativo", 4600.0, False),
    ("CRG18", "Analista Financeiro", "Administrativo", 4800.0, False),
    ("CRG19", "Técnico de Segurança do Trabalho", "Técnico", 4100.0, False),
    ("CRG20", "Gerente de Área", "Liderança", 11200.0, False),
]


def gerar_centros_custo() -> list[dict]:
    """36 centros de custo: 30 contratos operacionais + 6 áreas de apoio."""
    espec = [
        # São Paulo (FIL01) - 8 contratos
        ("CC001", "Contrato Shopping Leste", "Contrato", "FIL01", "EMP01", "Marcos Tavares", 54),
        ("CC002", "Contrato Hospital Central", "Contrato", "FIL01", "EMP01", "Marcos Tavares", 50),
        ("CC003", "Contrato Torre Paulista", "Contrato", "FIL01", "EMP01", "Renato Queiroz", 46),
        ("CC004", "Contrato Parque Logístico Sul", "Contrato", "FIL01", "EMP02", "Renato Queiroz", 40),
        ("CC005", "Contrato Campus Barra Funda", "Contrato", "FIL01", "EMP01", "Cláudia Borges", 42),
        ("CC006", "Contrato Condomínio Pinheiros", "Contrato", "FIL01", "EMP01", "Cláudia Borges", 36),
        ("CC007", "Contrato Manutenção Industrial", "Contrato", "FIL01", "EMP02", "Eduardo Nóbrega", 48),
        ("CC008", "Contrato Centro Empresarial Vila", "Contrato", "FIL01", "EMP01", "Eduardo Nóbrega", 34),
        # Campinas (FIL02) - 5 contratos (CC009 = Limpeza Campinas com história de turnover)
        ("CC009", "Contrato Limpeza Campinas", "Contrato", "FIL02", "EMP01", "Sérgio Fonseca", 50),
        ("CC010", "Contrato Polo Tecnológico", "Contrato", "FIL02", "EMP02", "Sérgio Fonseca", 36),
        ("CC011", "Contrato Distrito Viracopos", "Contrato", "FIL02", "EMP01", "Bianca Ribeiro", 32),
        ("CC012", "Contrato Residencial Taquaral", "Contrato", "FIL02", "EMP01", "Bianca Ribeiro", 30),
        ("CC013", "Contrato Atacado Anhanguera", "Contrato", "FIL02", "EMP02", "Sérgio Fonseca", 34),
        # Curitiba (FIL03) - 5 contratos
        ("CC014", "Contrato Centro Cívico", "Contrato", "FIL03", "EMP01", "Andréia Macedo", 36),
        ("CC015", "Contrato Parque Industrial CIC", "Contrato", "FIL03", "EMP02", "Andréia Macedo", 38),
        ("CC016", "Contrato Terminal Batel", "Contrato", "FIL03", "EMP01", "Henrique Leal", 30),
        ("CC017", "Contrato Hospital Araucária", "Contrato", "FIL03", "EMP01", "Henrique Leal", 34),
        ("CC018", "Contrato Condomínio Ecoville", "Contrato", "FIL03", "EMP01", "Andréia Macedo", 26),
        # Belo Horizonte (FIL04) - 4 contratos
        ("CC019", "Contrato Savassi Mall", "Contrato", "FIL04", "EMP01", "Fabiana Prado", 38),
        ("CC020", "Contrato Complexo Pampulha", "Contrato", "FIL04", "EMP01", "Fabiana Prado", 34),
        ("CC021", "Contrato Manutenção Contagem", "Contrato", "FIL04", "EMP02", "Gustavo Salles", 36),
        ("CC022", "Contrato Clínica Lourdes", "Contrato", "FIL04", "EMP01", "Gustavo Salles", 30),
        # Recife (FIL05) - 4 contratos (história de HE dez)
        ("CC023", "Contrato Shopping Boa Viagem", "Contrato", "FIL05", "EMP01", "Tiago Bezerra", 38),
        ("CC024", "Contrato Porto Suape Logística", "Contrato", "FIL05", "EMP02", "Tiago Bezerra", 34),
        ("CC025", "Contrato Hospital Recife Norte", "Contrato", "FIL05", "EMP01", "Lívia Cavalcanti", 30),
        ("CC026", "Contrato Empresarial Derby", "Contrato", "FIL05", "EMP01", "Lívia Cavalcanti", 26),
        # Porto Alegre (FIL06) - 4 contratos
        ("CC027", "Contrato Complexo Moinhos", "Contrato", "FIL06", "EMP01", "Rodrigo Farias", 28),
        ("CC028", "Contrato Distrito Guaíba", "Contrato", "FIL06", "EMP02", "Rodrigo Farias", 26),
        ("CC029", "Contrato Shopping Zona Norte", "Contrato", "FIL06", "EMP01", "Camila Peixoto", 24),
        ("CC030", "Contrato Manutenção Canoas", "Contrato", "FIL06", "EMP02", "Camila Peixoto", 24),
        # Apoio (6 áreas na matriz SP/Campinas)
        ("CC031", "Recursos Humanos", "Apoio", "FIL01", "EMP01", "Daniela Pacheco", 12),
        ("CC032", "Departamento Pessoal", "Apoio", "FIL01", "EMP01", "Daniela Pacheco", 14),
        ("CC033", "Financeiro", "Apoio", "FIL01", "EMP01", "Roberto Aguiar", 12),
        ("CC034", "Comercial", "Apoio", "FIL01", "EMP01", "Helena Viana", 14),
        ("CC035", "Diretoria", "Apoio", "FIL01", "EMP01", "Diretoria Executiva", 8),
        ("CC036", "SESMT", "Apoio", "FIL02", "EMP02", "Paulo Rezende", 10),
    ]
    return [
        {
            "id_centro_custo": cc_id,
            "centro_custo": nome,
            "tipo_centro": tipo,
            "id_filial": fil,
            "id_empresa": emp,
            "gestor_nome": gestor,
            "alvo_ativos": alvo,
        }
        for cc_id, nome, tipo, fil, emp, gestor, alvo in espec
    ]


def gerar_acesso_rls(centros: list[dict]) -> list[dict]:
    linhas = []
    # Gestor 01: 6 contratos de São Paulo (CC001..CC006)
    for cc in centros[:6]:
        linhas.append({
            "email": "gestor01@horizonte.example.com",
            "perfil": "Gestor por Centro de Custo",
            "id_centro_custo": cc["id_centro_custo"],
        })
    # Gestor 02: 6 contratos de Curitiba/Campinas (CC013..CC018)
    for cc in centros[12:18]:
        linhas.append({
            "email": "gestor02@horizonte.example.com",
            "perfil": "Gestor por Centro de Custo",
            "id_centro_custo": cc["id_centro_custo"],
        })
    # RH Central: todos os 36 centros
    for cc in centros:
        linhas.append({
            "email": "rh.central@horizonte.example.com",
            "perfil": "RH Central",
            "id_centro_custo": cc["id_centro_custo"],
        })
    return linhas


def gerar_calendario() -> list[dict]:
    linhas = []
    d = DATA_INICIO
    while d <= DATA_FIM:
        linhas.append({
            "data": d,
            "ano": d.year,
            "trimestre": (d.month - 1) // 3 + 1,
            "mes": d.month,
            "nome_mes": MESES_PT[d.month],
            "ano_mes": f"{d.year}-{d.month:02d}",
            "competencia": f"{d.year}{d.month:02d}",
            "dia_semana": DIAS_SEM_PT[d.weekday()],
            "dia_util": 1 if d.weekday() < 5 else 0,
        })
        d += dt.timedelta(days=1)
    return linhas


def gerar_competencias(calendario: list[dict]) -> list[dict]:
    dias_uteis = defaultdict(int)
    for r in calendario:
        dias_uteis[r["competencia"]] += r["dia_util"]
    comps = []
    for ano in (2024, 2025):
        for mes in range(1, 13):
            comp = f"{ano}{mes:02d}"
            ant_ano = ano - 1 if mes == 1 else ano
            ant_mes = 12 if mes == 1 else mes - 1
            comps.append({
                "competencia": comp,
                "ano": ano,
                "mes": mes,
                "nome_mes": MESES_PT[mes],
                "ano_mes": f"{ano}-{mes:02d}",
                "dias_uteis": dias_uteis[comp],
                "periodo_ponto": f"11/{ant_mes:02d}/{ant_ano} a 10/{mes:02d}/{ano}",
            })
    return comps


def ultimo_dia_mes(ano: int, mes: int) -> dt.date:
    if mes == 12:
        return dt.date(ano, 12, 31)
    return dt.date(ano, mes + 1, 1) - dt.timedelta(days=1)


def nome_aleatorio(rng: random.Random, sexo: str) -> str:
    p = rng.choice(NOMES_F if sexo == "F" else NOMES_M)
    s1 = rng.choice(SOBRENOMES)
    s2 = rng.choice(SOBRENOMES)
    while s2 == s1:
        s2 = rng.choice(SOBRENOMES)
    return f"{p} {s1} {s2}"


def escolher_cargo(rng: random.Random, tipo_cc: str, id_emp: str) -> dict:
    if tipo_cc == "Apoio":
        pool = ["CRG15", "CRG16", "CRG17", "CRG18", "CRG19", "CRG20"]
        pesos = [30, 18, 18, 14, 14, 6]
    elif id_emp == "EMP02":
        pool = ["CRG07", "CRG08", "CRG09", "CRG10", "CRG11", "CRG12", "CRG13"]
        pesos = [32, 20, 16, 14, 10, 5, 3]
    else:
        pool = ["CRG01", "CRG02", "CRG03", "CRG04", "CRG05", "CRG06", "CRG12", "CRG13"]
        pesos = [34, 22, 16, 10, 6, 5, 5, 2]
    cid = rng.choices(pool, weights=pesos, k=1)[0]
    for c in CARGOS:
        if c[0] == cid:
            return {
                "id_cargo": c[0], "cargo": c[1], "familia": c[2],
                "salario_ref": c[3], "insalubre": c[4],
            }
    raise RuntimeError(cid)


def gerar_colaboradores_e_movimentos(
    rng: random.Random, centros: list[dict], competencias: list[dict]
) -> tuple[list[dict], list[dict], list[dict]]:
    """Constrói vínculos, histórico de quadro mensal e eventos de movimentação.

    Garante:
    - ~1.200 colaboradores ativos em dez/2025;
    - História 1: CC009 (Limpeza Campinas) com turnover ~5%/mês em 2024 caindo para ~2%/mês em 2025;
    - História 5: coorte de ~85 admissões em mar/2025 (para exames periódicos vencendo em mar/2026).
    """
    faixas = ["18-24", "25-29", "30-39", "40-49", "50+"]
    pesos_fx = [10, 17, 30, 25, 18]
    escolaridades = ["Fundamental", "Médio completo", "Técnico", "Superior"]
    turnos = ["Diurno", "Vespertino", "Noturno"]

    colabs: list[dict] = []
    movimentos: list[dict] = []
    seq_col = 0
    seq_mov = 0

    def novo_colab(cc: dict, adm: dt.date, salario_mult: float | None = None) -> dict:
        nonlocal seq_col
        seq_col += 1
        sexo = rng.choices(["F", "M"], weights=[54, 46] if cc["id_empresa"] == "EMP01" else [26, 74], k=1)[0]
        cargo = escolher_cargo(rng, cc["tipo_centro"], cc["id_empresa"])
        mult = salario_mult if salario_mult is not None else rng.uniform(0.96, 1.08)
        sal = round(cargo["salario_ref"] * mult, 2)
        esc = (
            rng.choices(escolaridades, weights=[5, 20, 25, 50], k=1)[0]
            if cargo["familia"] in ("Administrativo", "Liderança")
            else rng.choices(escolaridades, weights=[22, 54, 20, 4], k=1)[0]
        )
        turno = rng.choices(turnos, weights=[68, 17, 15], k=1)[0] if cc["tipo_centro"] == "Contrato" else "Diurno"
        c = {
            "id_colaborador": seq_col,
            "matricula": f"H{seq_col:06d}",
            "nome": nome_aleatorio(rng, sexo),
            "sexo": sexo,
            "faixa_etaria": rng.choices(faixas, weights=pesos_fx, k=1)[0],
            "escolaridade": esc,
            "id_cargo": cargo["id_cargo"],
            "id_centro_custo": cc["id_centro_custo"],
            "data_admissao": adm,
            "data_desligamento": None,
            "tipo_desligamento": "",
            "motivo_desligamento": "",
            "pcd": "sim" if rng.random() < 0.045 else "não",
            "turno": turno,
            "_sal": sal,
            "_insalubre": cargo["insalubre"],
        }
        colabs.append(c)
        return c

    # 1) Quadro inicial pré-2024-01-01 (~1.160 ativos)
    ativos_por_cc: dict[str, list[dict]] = defaultdict(list)
    for cc in centros:
        n_ini = max(6, round(cc["alvo_ativos"] * 0.96))
        for _ in range(n_ini):
            dias_casa = rng.randint(30, 1800)
            adm = DATA_INICIO - dt.timedelta(days=dias_casa)
            c = novo_colab(cc, adm)
            ativos_por_cc[cc["id_centro_custo"]].append(c)

    motivos_vol = ["Pedido de demissão", "Nova oportunidade", "Motivo pessoal"]
    motivos_inv = ["Sem justa causa", "Término de contrato", "Acordo / outros", "Justa causa"]
    pesos_inv = [62, 22, 11, 5]

    quadro_mensal: list[dict] = []
    mapa_cc = {cc["id_centro_custo"]: cc for cc in centros}

    # 2) Simulação mês a mês (2024-01 a 2025-12)
    for comp_info in competencias:
        comp = comp_info["competencia"]
        ano, mes = comp_info["ano"], comp_info["mes"]
        ini_mes = dt.date(ano, mes, 1)
        fim_mes = ultimo_dia_mes(ano, mes)

        for cc in centros:
            cc_id = cc["id_centro_custo"]
            lista = ativos_por_cc[cc_id]
            n_inicio = len(lista)

            # Taxa mensal de desligamento calibrada
            if cc_id == "CC009":
                # História 1: Limpeza Campinas ~5%/mês em 2024, cai para ~2%/mês em 2025
                taxa_desl = 0.051 if ano == 2024 else 0.019
            elif cc["tipo_centro"] == "Apoio":
                taxa_desl = 0.012
            else:
                taxa_desl = 0.023 if ano == 2024 else 0.020

            n_desl = round(n_inicio * taxa_desl + rng.uniform(-0.35, 0.35))
            n_desl = max(0, min(n_desl, max(0, len(lista) - 3)))

            desligados_mes = []
            if n_desl > 0:
                candidatos = [x for x in lista if (ini_mes - x["data_admissao"]).days >= 45]
                if len(candidatos) < n_desl:
                    candidatos = list(lista)
                escolhidos = rng.sample(candidatos, k=min(n_desl, len(candidatos)))
                for c in escolhidos:
                    dia_d = rng.randint(2, min(28, fim_mes.day))
                    dt_d = dt.date(ano, mes, dia_d)
                    if dt_d <= c["data_admissao"]:
                        dt_d = fim_mes
                    vol = rng.random() < (0.52 if cc_id == "CC009" else 0.44)
                    tp = "Voluntário" if vol else "Involuntário"
                    mot = rng.choice(motivos_vol) if vol else rng.choices(motivos_inv, weights=pesos_inv, k=1)[0]
                    c["data_desligamento"] = dt_d
                    c["tipo_desligamento"] = tp
                    c["motivo_desligamento"] = mot
                    lista.remove(c)
                    desligados_mes.append(c)
                    seq_mov += 1
                    movimentos.append({
                        "id_movimento": seq_mov,
                        "data": dt_d,
                        "competencia": comp,
                        "id_colaborador": c["id_colaborador"],
                        "id_centro_custo": cc_id,
                        "tipo_movimento": f"Desligamento {tp.lower()}",
                        "motivo": mot,
                        "salario_anterior": c["_sal"],
                        "salario_novo": 0.0,
                    })

            # Admissões para repor e crescer levemente até alvo
            alvo = cc["alvo_ativos"] if ano == 2025 else round(cc["alvo_ativos"] * 0.97)
            gap_alvo = alvo - len(lista)
            if ano == 2025 and mes == 3 and cc["tipo_centro"] == "Contrato":
                # História 5: coorte de admissões em mar/2025
                n_adm = max(n_desl + 1, 2 if cc_id not in ("CC001", "CC002", "CC007", "CC009") else 4)
            else:
                n_adm = max(0, n_desl + (1 if gap_alvo > 0 and rng.random() < 0.7 else 0))

            admitidos_mes = []
            for _ in range(n_adm):
                dia_a = rng.randint(1, min(25, fim_mes.day))
                dt_a = dt.date(ano, mes, dia_a)
                c = novo_colab(cc, dt_a)
                lista.append(c)
                admitidos_mes.append(c)
                seq_mov += 1
                movimentos.append({
                    "id_movimento": seq_mov,
                    "data": dt_a,
                    "competencia": comp,
                    "id_colaborador": c["id_colaborador"],
                    "id_centro_custo": cc_id,
                    "tipo_movimento": "Admissão",
                    "motivo": "Reposição de quadro" if gap_alvo <= 0 else "Expansão de contrato",
                    "salario_anterior": 0.0,
                    "salario_novo": c["_sal"],
                })

            # Reajuste salarial / promoção / transferência pontual
            if mes == 5 and lista:
                for c in lista:
                    if rng.random() < 0.18:
                        ant = c["_sal"]
                        novo = round(ant * rng.uniform(1.04, 1.07), 2)
                        c["_sal"] = novo
                        seq_mov += 1
                        movimentos.append({
                            "id_movimento": seq_mov,
                            "data": dt.date(ano, mes, 1),
                            "competencia": comp,
                            "id_colaborador": c["id_colaborador"],
                            "id_centro_custo": cc_id,
                            "tipo_movimento": "Alteração salarial",
                            "motivo": "Reajuste anual",
                            "salario_anterior": ant,
                            "salario_novo": novo,
                        })
            elif mes in (4, 9) and len(lista) >= 8:
                c_prom = rng.choice(lista)
                ant = c_prom["_sal"]
                novo = round(ant * 1.12, 2)
                c_prom["_sal"] = novo
                seq_mov += 1
                movimentos.append({
                    "id_movimento": seq_mov,
                    "data": dt.date(ano, mes, 10),
                    "competencia": comp,
                    "id_colaborador": c_prom["id_colaborador"],
                    "id_centro_custo": cc_id,
                    "tipo_movimento": "Promoção",
                    "motivo": "Mérito operacional",
                    "salario_anterior": ant,
                    "salario_novo": novo,
                })

            # Registra foto do quadro mensal (ativos no início e/ou no fim)
            ativos_inicio_set = {x["id_colaborador"] for x in lista if x["id_colaborador"] not in {a["id_colaborador"] for a in admitidos_mes}} | {d["id_colaborador"] for d in desligados_mes}
            ativos_fim_set = {x["id_colaborador"] for x in lista}
            todos_mes = ativos_inicio_set | ativos_fim_set
            mapa_c_mes = {x["id_colaborador"]: x for x in lista + desligados_mes}

            for cid in sorted(todos_mes):
                c_obj = mapa_c_mes[cid]
                tempo_m = max(0, (fim_mes.year - c_obj["data_admissao"].year) * 12 + (fim_mes.month - c_obj["data_admissao"].month))
                quadro_mensal.append({
                    "competencia": comp,
                    "id_colaborador": cid,
                    "id_centro_custo": cc_id,
                    "ativo_inicio": 1 if cid in ativos_inicio_set else 0,
                    "ativo_fim": 1 if cid in ativos_fim_set else 0,
                    "salario_base": c_obj["_sal"],
                    "tempo_casa_meses": tempo_m,
                })

        # Pequenas transferências em fev, ago, nov (entre contratos da mesma filial)
        if mes in (2, 8, 11):
            for cc in centros[:12]:
                cc_id = cc["id_centro_custo"]
                mesma_fil = [x for x in centros if x["id_filial"] == cc["id_filial"] and x["id_centro_custo"] != cc_id and x["tipo_centro"] == "Contrato"]
                if mesma_fil and len(ativos_por_cc[cc_id]) > 15:
                    dest = rng.choice(mesma_fil)
                    c_tr = rng.choice(ativos_por_cc[cc_id])
                    ativos_por_cc[cc_id].remove(c_tr)
                    ativos_por_cc[dest["id_centro_custo"]].append(c_tr)
                    c_tr["id_centro_custo"] = dest["id_centro_custo"]
                    seq_mov += 1
                    movimentos.append({
                        "id_movimento": seq_mov,
                        "data": dt.date(ano, mes, 15),
                        "competencia": comp,
                        "id_colaborador": c_tr["id_colaborador"],
                        "id_centro_custo": dest["id_centro_custo"],
                        "tipo_movimento": "Transferência",
                        "motivo": f"De {cc['centro_custo']}",
                        "salario_anterior": c_tr["_sal"],
                        "salario_novo": c_tr["_sal"],
                    })

    # Ordenar movimentos por data
    movimentos.sort(key=lambda m: (m["data"], m["id_movimento"]))
    for i, m in enumerate(movimentos, start=1):
        m["id_movimento"] = i

    return colabs, quadro_mensal, movimentos


def gerar_jornada_folha_ausencias(
    rng: random.Random,
    colabs: list[dict],
    quadro_mensal: list[dict],
    centros: list[dict],
    competencias: list[dict],
) -> tuple[list[dict], list[dict], list[dict]]:
    """Gera fJornadaMensal, fAusencias e fFolha consistentes com histórias 2 e 3."""
    mapa_col = {c["id_colaborador"]: c for c in colabs}
    mapa_cc = {c["id_centro_custo"]: c for c in centros}
    mapa_comp = {c["competencia"]: c for c in competencias}

    jornada: list[dict] = []
    ausencias: list[dict] = []
    folha: list[dict] = []
    seq_aus = 0

    for qm in quadro_mensal:
        if qm["ativo_fim"] == 0:
            continue
        comp = qm["competencia"]
        c_info = mapa_comp[comp]
        ano, mes, dias_u = c_info["ano"], c_info["mes"], c_info["dias_uteis"]
        cc = mapa_cc[qm["id_centro_custo"]]
        col = mapa_col[qm["id_colaborador"]]
        sal = qm["salario_base"]
        val_hora = sal / 220.0

        h_prev = float(dias_u * 8)

        # História 3: Absenteísmo sobe em jun-ago no Sul (Curitiba FIL03 e Porto Alegre FIL06)
        sul_inverno = cc["id_filial"] in ("FIL03", "FIL06") and mes in (6, 7, 8)
        p_aus = 0.56 if sul_inverno else 0.34
        h_aus = 0.0
        if rng.random() < p_aus:
            if sul_inverno:
                tp_aus = rng.choices(
                    ["Atestado médico", "Falta injustificada", "Afastamento previdenciário", "Licença"],
                    weights=[74, 16, 6, 4], k=1,
                )[0]
                dias_aus = rng.choices([1, 2, 3, 5], weights=[35, 32, 22, 11], k=1)[0]
            else:
                tp_aus = rng.choices(
                    ["Atestado médico", "Falta injustificada", "Afastamento previdenciário", "Licença"],
                    weights=[58, 28, 7, 7], k=1,
                )[0]
                dias_aus = rng.choices([1, 2, 3], weights=[58, 28, 14], k=1)[0]
            h_aus = float(min(h_prev * 0.5, dias_aus * 8))
            dt_i = dt.date(ano, mes, rng.randint(1, 20))
            dt_f = dt_i + dt.timedelta(days=dias_aus - 1)
            seq_aus += 1
            ausencias.append({
                "id_ausencia": seq_aus,
                "data_inicio": dt_i,
                "data_fim": dt_f,
                "competencia": comp,
                "id_colaborador": qm["id_colaborador"],
                "id_centro_custo": qm["id_centro_custo"],
                "tipo_ausencia": tp_aus,
                "dias": dias_aus,
                "horas": h_aus,
            })

        h_atraso = round(rng.uniform(0.0, 1.5), 1) if rng.random() < 0.25 else 0.0
        h_faltas = h_aus if h_aus > 0 else 0.0

        # História 2: HE estoura em dez em Recife (FIL05) com custo ~2x a média
        recife_dez = cc["id_filial"] == "FIL05" and mes == 12
        if recife_dez:
            he_50 = round(rng.uniform(6.2, 11.8), 1)
            he_100 = round(rng.uniform(1.5, 4.0), 1) if rng.random() < 0.72 else 0.0
        elif cc["tipo_centro"] == "Contrato":
            he_50 = round(rng.uniform(2.0, 10.0), 1) if rng.random() < 0.72 else 0.0
            he_100 = round(rng.uniform(1.0, 5.0), 1) if rng.random() < 0.32 else 0.0
        else:
            he_50 = round(rng.uniform(1.0, 5.0), 1) if rng.random() < 0.30 else 0.0
            he_100 = 0.0

        he_total = round(he_50 + he_100, 1)
        h_trab = round(max(0.0, h_prev - h_aus - h_atraso + he_total), 1)
        bh = round(rng.uniform(-6.0, 12.0), 1)

        jornada.append({
            "competencia": comp,
            "id_colaborador": qm["id_colaborador"],
            "id_centro_custo": qm["id_centro_custo"],
            "horas_previstas": h_prev,
            "horas_trabalhadas": h_trab,
            "horas_extras": he_total,
            "horas_atraso": h_atraso,
            "horas_faltas": h_faltas,
            "horas_ausentes": h_aus,
            "saldo_banco_horas": bh,
        })

        v_he50 = round(he_50 * val_hora * 1.5, 2)
        v_he100 = round(he_100 * val_hora * 2.0, 2)
        v_not = round(sal * 0.20, 2) if col["turno"] == "Noturno" else 0.0
        v_ins = round(1412.0 * 0.20, 2) if col["_insalubre"] else 0.0
        bruto = sal + v_he50 + v_he100 + v_not + v_ins
        v_desc = round(bruto * 0.09, 2)
        v_inss_pat = round(bruto * 0.20, 2)
        v_fgts = round(bruto * 0.08, 2)
        v_prov_fer = round(bruto * 0.1111, 2)
        v_prov_13 = round(bruto * 0.0833, 2)
        custo_tot = round(bruto + v_inss_pat + v_fgts + v_prov_fer + v_prov_13, 2)

        folha.append({
            "competencia": comp,
            "id_colaborador": qm["id_colaborador"],
            "id_centro_custo": qm["id_centro_custo"],
            "salario_base": sal,
            "he_50": v_he50,
            "he_100": v_he100,
            "adicional_noturno": v_not,
            "insalubridade": v_ins,
            "descontos": v_desc,
            "inss_patronal": v_inss_pat,
            "fgts": v_fgts,
            "provisao_ferias": v_prov_fer,
            "provisao_13": v_prov_13,
            "custo_total": custo_tot,
        })

    return jornada, ausencias, folha


def gerar_ferias_e_exames(rng: random.Random, colabs: list[dict]) -> tuple[list[dict], list[dict]]:
    """Gera fFerias e fExames dos ativos em 31/12/2025 com histórias 4 e 5."""
    ativos = [c for c in colabs if c["data_desligamento"] is None]
    ferias: list[dict] = []
    exames: list[dict] = []
    seq_f = 0
    seq_e = 0

    for c in ativos:
        adm = c["data_admissao"]
        cc_id = c["id_centro_custo"]

        # Férias: período aquisitivo atual/mais recente
        # História 4: férias vencidas concentradas em CC007 (Contrato Manutenção Industrial)
        if cc_id == "CC007" and adm <= dt.date(2024, 1, 1) and rng.random() < 0.72:
            ini_aq = dt.date(2023, 10, 1)
            fim_aq = dt.date(2024, 9, 30)
            lim = dt.date(2025, 11, rng.randint(1, 28))
            sit = "Vencida"
            gozo = None
        elif adm <= dt.date(2024, 2, 28) and rng.random() < 0.014:
            ini_aq = dt.date(2023, 11, 1)
            fim_aq = dt.date(2024, 10, 31)
            lim = dt.date(2025, 12, rng.randint(1, 20))
            sit = "Vencida"
            gozo = None
        elif adm <= dt.date(2024, 5, 15) and rng.random() < 0.09:
            ini_aq = dt.date(2024, 2, 1)
            fim_aq = dt.date(2025, 1, 31)
            lim = dt.date(2026, rng.choice([1, 2]), rng.randint(1, 26))
            sit = "A vencer 60d"
            gozo = None
        else:
            ano_aq = 2025 if adm.year == 2025 else 2024
            mes_aq = adm.month
            dia_aq = min(adm.day, 28)
            ini_aq = dt.date(ano_aq, mes_aq, dia_aq)
            fim_aq = ini_aq + dt.timedelta(days=364)
            lim = fim_aq + dt.timedelta(days=330)
            if lim <= DATA_REF:
                lim = DATA_REF + dt.timedelta(days=95)
            elif (lim - DATA_REF).days <= 60:
                lim = DATA_REF + dt.timedelta(days=80)
            sit = "Em dia"
            gozo = (fim_aq + dt.timedelta(days=60)) if fim_aq < dt.date(2025, 9, 1) and rng.random() < 0.35 else None

        seq_f += 1
        ferias.append({
            "id_ferias": seq_f,
            "id_colaborador": c["id_colaborador"],
            "id_centro_custo": cc_id,
            "inicio_aquisitivo": ini_aq,
            "fim_aquisitivo": fim_aq,
            "limite_concessao": lim,
            "data_gozo": gozo,
            "situacao": sit,
        })

        # Exames ocupacionais
        # História 5: admitidos em mar/2025 têm exame periódico vencendo em bloco em mar/2026
        if adm.year == 2025 and adm.month == 3:
            dt_ex = adm
            tp_ex = "Admissional"
            val = dt.date(2026, 3, min(28, adm.day))
            sit_ex = "A vencer 90d"
        elif rng.random() < 0.028:
            dt_ex = dt.date(2024, rng.randint(9, 11), rng.randint(1, 28))
            tp_ex = "Periódico"
            val = dt.date(2025, rng.randint(10, 12), rng.randint(1, 28))
            sit_ex = "Vencido"
        elif rng.random() < 0.045:
            dt_ex = dt.date(2025, rng.choice([1, 2]), rng.randint(1, 28))
            tp_ex = "Periódico"
            val = dt_ex + dt.timedelta(days=365)
            sit_ex = "A vencer 90d"
        else:
            dt_ex = max(adm, dt.date(2025, rng.randint(4, 12), rng.randint(1, 28)))
            tp_ex = "Admissional" if adm >= dt.date(2025, 4, 1) else "Periódico"
            val = dt_ex + dt.timedelta(days=365)
            sit_ex = "Em dia"

        seq_e += 1
        exames.append({
            "id_exame": seq_e,
            "id_colaborador": c["id_colaborador"],
            "id_centro_custo": cc_id,
            "tipo_exame": tp_ex,
            "data_exame": dt_ex,
            "data_validade": val,
            "situacao": sit_ex,
        })

    return ferias, exames


def gerar_solicitacoes(
    rng: random.Random, quadro_mensal: list[dict], competencias: list[dict]
) -> list[dict]:
    """Gera ~6.000 solicitações de ponto (2024-2025).

    História 6: ~70% dos atrasos estão na etapa do gestor (SLA 2d gestor + 2d RH);
    abonos atrasam mais que inclusões de marcação.
    """
    por_comp = defaultdict(list)
    for qm in quadro_mensal:
        if qm["ativo_fim"] == 1:
            por_comp[qm["competencia"]].append((qm["id_colaborador"], qm["id_centro_custo"]))

    motivos_rep = ["Sem comprovante anexo", "Horário divergente da escala", "Duplicidade de pedido"]
    sols: list[dict] = []
    seq = 0

    for c_info in competencias:
        comp = c_info["competencia"]
        ano, mes = c_info["ano"], c_info["mes"]
        pool = por_comp[comp]
        n_sol = 240 if ano == 2024 else 260
        for _ in range(n_sol):
            cid, cc_id = rng.choice(pool)
            tp = rng.choices(["Inclusão de marcação", "Abono"], weights=[58, 42], k=1)[0]
            # Abono atrasa mais (~38% fora SLA) que marcação (~17% fora SLA)
            p_atraso = 0.38 if tp == "Abono" else 0.17
            atrasou = rng.random() < p_atraso

            if atrasou:
                # ~70% dos atrasos no gestor
                if rng.random() < 0.71:
                    dg = rng.choices([3, 4, 5, 6], weights=[45, 30, 15, 10], k=1)[0]
                    dr = rng.choices([1, 2], weights=[60, 40], k=1)[0]
                    etapa_atr = "Gestor"
                else:
                    dg = rng.choices([1, 2], weights=[55, 45], k=1)[0]
                    dr = rng.choices([3, 4, 5], weights=[55, 30, 15], k=1)[0]
                    etapa_atr = "RH"
                no_prazo = "não"
            else:
                dg = rng.choices([1, 2], weights=[62, 38], k=1)[0]
                dr = rng.choices([1, 2], weights=[68, 32], k=1)[0]
                etapa_atr = "No prazo"
                no_prazo = "sim"

            dt_ab = dt.date(ano, mes, rng.randint(1, 26))
            # Em dez/2025 parte fica pendente na fila atual
            if comp == "202512" and dt_ab >= dt.date(2025, 12, 16):
                if etapa_atr == "Gestor" or rng.random() < 0.67:
                    sit = "Pendente gestor"
                    mot = ""
                else:
                    sit = "Pendente RH"
                    mot = ""
            else:
                if rng.random() < (0.85 if tp == "Abono" else 0.91):
                    sit = "Aprovada"
                    mot = ""
                else:
                    sit = "Reprovada"
                    mot = rng.choice(motivos_rep)

            seq += 1
            sols.append({
                "id_solicitacao": f"SOL-{seq:05d}",
                "competencia": comp,
                "data_abertura": dt_ab,
                "id_colaborador": cid,
                "id_centro_custo": cc_id,
                "tipo": tp,
                "dias_uteis_gestor": dg,
                "dias_uteis_rh": dr,
                "situacao": sit,
                "no_prazo": no_prazo,
                "etapa_atraso": etapa_atr,
                "motivo_reprovacao": mot,
            })

    return sols


def formatar_csv(v) -> str:
    if v is None:
        return ""
    if isinstance(v, dt.date):
        return v.isoformat()
    if isinstance(v, float):
        return f"{v:.2f}"
    return str(v)


def salvar_csv(caminho: str, linhas: list[dict], colunas: list[str]) -> None:
    with open(caminho, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        w.writerow(colunas)
        for item in linhas:
            w.writerow([formatar_csv(item[c]) for c in colunas])


def salvar_xlsx_deterministico(caminho: str, abas: list[tuple[str, list[dict], list[str]]]) -> None:
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    data_fixa = dt.datetime(2025, 12, 31, 0, 0, 0)
    wb.properties.created = data_fixa
    wb.properties.modified = data_fixa
    wb.properties.creator = "Horizonte Facilities - Gerador Sintético"

    for nome_aba, linhas, colunas in abas:
        ws = wb.create_sheet(title=nome_aba)
        ws.append(colunas)
        for item in linhas:
            ws.append([item[c] for c in colunas])
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                if isinstance(cell.value, dt.date):
                    cell.number_format = "yyyy-mm-dd"
                elif isinstance(cell.value, float):
                    cell.number_format = "#,##0.00"

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)

    with zipfile.ZipFile(buf, "r") as zin, zipfile.ZipFile(
        caminho, "w", zipfile.ZIP_DEFLATED, compresslevel=9
    ) as zout:
        for info in sorted(zin.infolist(), key=lambda x: x.filename):
            dados = zin.read(info.filename)
            if info.filename == "docProps/core.xml":
                dados = re.sub(
                    rb"(<dcterms:(?:created|modified)[^>]*>)[^<]+(</dcterms:(?:created|modified)>)",
                    rb"\g<1>2025-12-31T00:00:00Z\g<2>",
                    dados,
                )
            novo = zipfile.ZipInfo(filename=info.filename, date_time=TIMESTAMP_ZIP)
            novo.compress_type = zipfile.ZIP_DEFLATED
            novo.external_attr = info.external_attr
            zout.writestr(novo, dados)


def resumo_escopo(
    ccs_permitidos: set[str],
    quadro_mensal: list[dict],
    movimentos: list[dict],
    jornada: list[dict],
    folha: list[dict],
    ferias: list[dict],
    exames: list[dict],
    solicitacoes: list[dict],
) -> dict:
    q2512 = [q for q in quadro_mensal if q["competencia"] == "202512" and q["id_centro_custo"] in ccs_permitidos]
    quadro_ativo = sum(q["ativo_fim"] for q in q2512)
    quadro_ini = sum(q["ativo_inicio"] for q in q2512)

    m25 = [m for m in movimentos if m["competencia"].startswith("2025") and m["id_centro_custo"] in ccs_permitidos]
    adm25 = sum(1 for m in m25 if m["tipo_movimento"] == "Admissão")
    desl25 = sum(1 for m in m25 if m["tipo_movimento"].startswith("Desligamento"))

    # Turnover médio mensal 2025
    turnovers = []
    for mes in range(1, 13):
        comp = f"2025{mes:02d}"
        qi = sum(q["ativo_inicio"] for q in quadro_mensal if q["competencia"] == comp and q["id_centro_custo"] in ccs_permitidos)
        ad = sum(1 for m in m25 if m["competencia"] == comp and m["tipo_movimento"] == "Admissão")
        ds = sum(1 for m in m25 if m["competencia"] == comp and m["tipo_movimento"].startswith("Desligamento"))
        if qi > 0:
            turnovers.append(((ad + ds) / 2.0) / qi * 100.0)

    j25 = [j for j in jornada if j["competencia"].startswith("2025") and j["id_centro_custo"] in ccs_permitidos]
    h_prev = sum(j["horas_previstas"] for j in j25)
    h_aus = sum(j["horas_ausentes"] for j in j25)
    h_trab = sum(j["horas_trabalhadas"] for j in j25)
    h_ext = sum(j["horas_extras"] for j in j25)

    f2512 = [f for f in folha if f["competencia"] == "202512" and f["id_centro_custo"] in ccs_permitidos]
    custo_folha_2512 = sum(f["custo_total"] for f in f2512)
    custo_he_2512 = sum(f["he_50"] + f["he_100"] for f in f2512)

    f25 = [f for f in folha if f["competencia"].startswith("2025") and f["id_centro_custo"] in ccs_permitidos]
    custo_he_2025 = sum(f["he_50"] + f["he_100"] for f in f25)

    fer_venc = sum(1 for f in ferias if f["id_centro_custo"] in ccs_permitidos and f["situacao"] == "Vencida")
    fer_avenc = sum(1 for f in ferias if f["id_centro_custo"] in ccs_permitidos and f["situacao"] == "A vencer 60d")
    ex_venc = sum(1 for e in exames if e["id_centro_custo"] in ccs_permitidos and e["situacao"] == "Vencido")
    ex_mar26 = sum(1 for e in exames if e["id_centro_custo"] in ccs_permitidos and e["data_validade"].year == 2026 and e["data_validade"].month == 3)

    sol_escopo = [s for s in solicitacoes if s["id_centro_custo"] in ccs_permitidos]
    sol_prazo = sum(1 for s in sol_escopo if s["no_prazo"] == "sim")
    sol_pend_g = sum(1 for s in sol_escopo if s["situacao"] == "Pendente gestor")
    sol_pend_rh = sum(1 for s in sol_escopo if s["situacao"] == "Pendente RH")

    return {
        "quadro_ativo_202512": quadro_ativo,
        "quadro_inicio_202512": quadro_ini,
        "admissoes_2025": adm25,
        "desligamentos_2025": desl25,
        "turnover_medio_mensal_2025_pct": round(sum(turnovers) / len(turnovers), 2) if turnovers else 0.0,
        "absenteismo_2025_pct": round(h_aus / h_prev * 100.0, 2) if h_prev else 0.0,
        "he_2025_pct": round(h_ext / h_trab * 100.0, 2) if h_trab else 0.0,
        "custo_he_2025": round(custo_he_2025, 2),
        "custo_he_202512": round(custo_he_2512, 2),
        "custo_folha_202512": round(custo_folha_2512, 2),
        "ferias_vencidas": fer_venc,
        "ferias_a_vencer_60d": fer_avenc,
        "exames_vencidos": ex_venc,
        "exames_mar_2026": ex_mar26,
        "solicitacoes_total": len(sol_escopo),
        "solicitacoes_no_prazo_pct": round(sol_prazo / len(sol_escopo) * 100.0, 2) if sol_escopo else 0.0,
        "pendentes_gestor": sol_pend_g,
        "pendentes_rh": sol_pend_rh,
    }


def construir_gabarito(
    empresas, filiais, centros, cargos, acesso_rls, calendario, competencias,
    colabs, quadro_mensal, movimentos, jornada, ausencias, folha, ferias, exames, solicitacoes,
) -> dict:
    todos_ccs = {c["id_centro_custo"] for c in centros}
    mapa_cc_fil = {c["id_centro_custo"]: c["id_filial"] for c in centros}

    # História 1: CC009 turnover 2024 vs 2025
    def turn_cc(cc_id: str, ano: int) -> float:
        vals = []
        for m in range(1, 13):
            comp = f"{ano}{m:02d}"
            qi = sum(q["ativo_inicio"] for q in quadro_mensal if q["competencia"] == comp and q["id_centro_custo"] == cc_id)
            ad = sum(1 for x in movimentos if x["competencia"] == comp and x["id_centro_custo"] == cc_id and x["tipo_movimento"] == "Admissão")
            ds = sum(1 for x in movimentos if x["competencia"] == comp and x["id_centro_custo"] == cc_id and x["tipo_movimento"].startswith("Desligamento"))
            vals.append(((ad + ds) / 2.0) / qi * 100.0)
        return round(sum(vals) / 12.0, 2)

    # História 2: Recife custo HE dez vs média jan-nov 2025
    he_rec_mes = defaultdict(float)
    for f in folha:
        if f["competencia"].startswith("2025") and mapa_cc_fil[f["id_centro_custo"]] == "FIL05":
            he_rec_mes[f["competencia"]] += f["he_50"] + f["he_100"]
    med_rec_1_11 = sum(he_rec_mes[f"2025{m:02d}"] for m in range(1, 12)) / 11.0
    dez_rec = he_rec_mes["202512"]

    # História 3: Sul absenteísmo jun-ago vs demais meses 2025
    hp_inv = ha_inv = hp_out = ha_out = 0.0
    for j in jornada:
        if j["competencia"].startswith("2025") and mapa_cc_fil[j["id_centro_custo"]] in ("FIL03", "FIL06"):
            mes = int(j["competencia"][4:])
            if mes in (6, 7, 8):
                hp_inv += j["horas_previstas"]
                ha_inv += j["horas_ausentes"]
            else:
                hp_out += j["horas_previstas"]
                ha_out += j["horas_ausentes"]

    # História 4: Férias vencidas em CC007
    fer_v_tot = sum(1 for f in ferias if f["situacao"] == "Vencida")
    fer_v_cc7 = sum(1 for f in ferias if f["situacao"] == "Vencida" and f["id_centro_custo"] == "CC007")

    # História 6: SLA atrasos gestor vs RH, abono vs marcação
    atrasadas = [s for s in solicitacoes if s["no_prazo"] == "não"]
    atr_gestor = sum(1 for s in atrasadas if s["etapa_atraso"] == "Gestor")
    ab_tot = [s for s in solicitacoes if s["tipo"] == "Abono"]
    mk_tot = [s for s in solicitacoes if s["tipo"] == "Inclusão de marcação"]
    ab_atr_pct = sum(1 for s in ab_tot if s["no_prazo"] == "não") / len(ab_tot) * 100.0
    mk_atr_pct = sum(1 for s in mk_tot if s["no_prazo"] == "não") / len(mk_tot) * 100.0

    # Perfis RLS
    ccs_g1 = {r["id_centro_custo"] for r in acesso_rls if r["email"].startswith("gestor01@")}
    ccs_g2 = {r["id_centro_custo"] for r in acesso_rls if r["email"].startswith("gestor02@")}

    return {
        "empresa": "Horizonte Facilities",
        "semente": SEMENTE,
        "periodo": {"inicio": DATA_INICIO.isoformat(), "fim": DATA_FIM.isoformat(), "data_referencia": DATA_REF.isoformat()},
        "contagem_linhas": {
            "dEmpresa": len(empresas),
            "dFilial": len(filiais),
            "dCentroCusto": len(centros),
            "dCargo": len(cargos),
            "dAcessoRLS": len(acesso_rls),
            "dCalendario": len(calendario),
            "dCompetencia": len(competencias),
            "dColaboradores": len(colabs),
            "fQuadroMensal": len(quadro_mensal),
            "fMovimentos": len(movimentos),
            "fJornadaMensal": len(jornada),
            "fAusencias": len(ausencias),
            "fFolha": len(folha),
            "fFerias": len(ferias),
            "fExames": len(exames),
            "fSolicitacoes": len(solicitacoes),
        },
        "geral_2025": resumo_escopo(todos_ccs, quadro_mensal, movimentos, jornada, folha, ferias, exames, solicitacoes),
        "rls_perfis": {
            "rh_central": resumo_escopo(todos_ccs, quadro_mensal, movimentos, jornada, folha, ferias, exames, solicitacoes),
            "gestor01": resumo_escopo(ccs_g1, quadro_mensal, movimentos, jornada, folha, ferias, exames, solicitacoes),
            "gestor02": resumo_escopo(ccs_g2, quadro_mensal, movimentos, jornada, folha, ferias, exames, solicitacoes),
        },
        "historias": {
            "h1_campinas_cc009_turnover_2024_pct": turn_cc("CC009", 2024),
            "h1_campinas_cc009_turnover_2025_pct": turn_cc("CC009", 2025),
            "h2_recife_he_dez_2025": round(dez_rec, 2),
            "h2_recife_he_media_jan_nov_2025": round(med_rec_1_11, 2),
            "h2_recife_razao_dez_media": round(dez_rec / med_rec_1_11, 2),
            "h3_sul_absenteismo_jun_ago_2025_pct": round(ha_inv / hp_inv * 100.0, 2),
            "h3_sul_absenteismo_demais_2025_pct": round(ha_out / hp_out * 100.0, 2),
            "h4_ferias_vencidas_total": fer_v_tot,
            "h4_ferias_vencidas_cc007": fer_v_cc7,
            "h4_ferias_vencidas_cc007_pct": round(fer_v_cc7 / fer_v_tot * 100.0, 2) if fer_v_tot else 0.0,
            "h5_exames_vencendo_mar_2026": sum(1 for e in exames if e["data_validade"].year == 2026 and e["data_validade"].month == 3),
            "h6_atrasos_total": len(atrasadas),
            "h6_atrasos_gestor_pct": round(atr_gestor / len(atrasadas) * 100.0, 2),
            "h6_abono_atraso_pct": round(ab_atr_pct, 2),
            "h6_marcacao_atraso_pct": round(mk_atr_pct, 2),
        },
    }


def main() -> None:
    rng = random.Random(SEMENTE)
    pasta_saida = os.path.dirname(os.path.abspath(__file__))
    pasta_csv = os.path.join(pasta_saida, "csv")
    os.makedirs(pasta_csv, exist_ok=True)

    d_empresa = EMPRESAS
    d_filial = FILIAIS
    d_centro = gerar_centros_custo()
    d_acesso = gerar_acesso_rls(d_centro)
    d_cargo = [
        {"id_cargo": c[0], "cargo": c[1], "familia": c[2], "salario_referencia": c[3], "insalubre": "sim" if c[4] else "não"}
        for c in CARGOS
    ]
    d_calendario = gerar_calendario()
    d_competencia = gerar_competencias(d_calendario)

    d_colabs, f_quadro, f_mov = gerar_colaboradores_e_movimentos(rng, d_centro, d_competencia)
    f_jornada, f_ausencias, f_folha = gerar_jornada_folha_ausencias(rng, d_colabs, f_quadro, d_centro, d_competencia)
    f_ferias, f_exames = gerar_ferias_e_exames(rng, d_colabs)
    f_sol = gerar_solicitacoes(rng, f_quadro, d_competencia)

    tabelas = [
        ("dEmpresa", d_empresa, ["id_empresa", "empresa"]),
        ("dFilial", d_filial, ["id_filial", "filial", "uf", "regiao"]),
        ("dCentroCusto", d_centro, ["id_centro_custo", "centro_custo", "tipo_centro", "id_filial", "id_empresa", "gestor_nome"]),
        ("dCargo", d_cargo, ["id_cargo", "cargo", "familia", "salario_referencia", "insalubre"]),
        ("dAcessoRLS", d_acesso, ["email", "perfil", "id_centro_custo"]),
        ("dCalendario", d_calendario, ["data", "ano", "trimestre", "mes", "nome_mes", "ano_mes", "competencia", "dia_semana", "dia_util"]),
        ("dCompetencia", d_competencia, ["competencia", "ano", "mes", "nome_mes", "ano_mes", "dias_uteis", "periodo_ponto"]),
        ("dColaboradores", d_colabs, ["id_colaborador", "matricula", "nome", "sexo", "faixa_etaria", "escolaridade", "id_cargo", "id_centro_custo", "data_admissao", "data_desligamento", "tipo_desligamento", "motivo_desligamento", "pcd", "turno"]),
        ("fQuadroMensal", f_quadro, ["competencia", "id_colaborador", "id_centro_custo", "ativo_inicio", "ativo_fim", "salario_base", "tempo_casa_meses"]),
        ("fMovimentos", f_mov, ["id_movimento", "data", "competencia", "id_colaborador", "id_centro_custo", "tipo_movimento", "motivo", "salario_anterior", "salario_novo"]),
        ("fJornadaMensal", f_jornada, ["competencia", "id_colaborador", "id_centro_custo", "horas_previstas", "horas_trabalhadas", "horas_extras", "horas_atraso", "horas_faltas", "horas_ausentes", "saldo_banco_horas"]),
        ("fAusencias", f_ausencias, ["id_ausencia", "data_inicio", "data_fim", "competencia", "id_colaborador", "id_centro_custo", "tipo_ausencia", "dias", "horas"]),
        ("fFolha", f_folha, ["competencia", "id_colaborador", "id_centro_custo", "salario_base", "he_50", "he_100", "adicional_noturno", "insalubridade", "descontos", "inss_patronal", "fgts", "provisao_ferias", "provisao_13", "custo_total"]),
        ("fFerias", f_ferias, ["id_ferias", "id_colaborador", "id_centro_custo", "inicio_aquisitivo", "fim_aquisitivo", "limite_concessao", "data_gozo", "situacao"]),
        ("fExames", f_exames, ["id_exame", "id_colaborador", "id_centro_custo", "tipo_exame", "data_exame", "data_validade", "situacao"]),
        ("fSolicitacoes", f_sol, ["id_solicitacao", "competencia", "data_abertura", "id_colaborador", "id_centro_custo", "tipo", "dias_uteis_gestor", "dias_uteis_rh", "situacao", "no_prazo", "etapa_atraso", "motivo_reprovacao"]),
    ]

    for nome, linhas, cols in tabelas:
        salvar_csv(os.path.join(pasta_csv, f"{nome}.csv"), linhas, cols)

    # Mantém fFolha no XLSX consolidado para 2025 (12 competências) para permanecer < 5 MB no Git;
    # os CSVs (fonte do Power BI e do gerador de fechamento) contêm todas as 24 competências.
    abas_xlsx = [
        (nome, [r for r in linhas if r["competencia"].startswith("2025")] if nome == "fFolha" else linhas, cols)
        for nome, linhas, cols in tabelas
    ]
    salvar_xlsx_deterministico(os.path.join(pasta_saida, "base_pessoas.xlsx"), abas_xlsx)

    gabarito = construir_gabarito(
        d_empresa, d_filial, d_centro, d_cargo, d_acesso, d_calendario, d_competencia,
        d_colabs, f_quadro, f_mov, f_jornada, f_ausencias, f_folha, f_ferias, f_exames, f_sol,
    )
    with open(os.path.join(pasta_saida, "gabarito.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(gabarito, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print("Dados People Analytics gerados com sucesso em:", pasta_saida)


if __name__ == "__main__":
    main()
