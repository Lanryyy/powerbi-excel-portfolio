"""Gera 04-people-analytics/docs/powerbi_dax_measures.md a partir do modelo em TMDL.

Uso: python -I -B -X utf8 gerar_doc_medidas.py
"""
import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
DEF = os.path.join(AQUI, "..", "PeopleAnalytics.SemanticModel", "definition")
SAIDA = os.path.join(AQUI, "..", "..", "docs", "powerbi_dax_measures.md")


def nome_tmdl(s):
    s = s.strip()
    return s[1:-1] if s.startswith("'") and s.endswith("'") else s


def ler_medidas():
    linhas = open(os.path.join(DEF, "tables", "Medidas.tmdl"), encoding="utf-8").read().split("\n")
    medidas, i, doc = [], 0, ""
    while i < len(linhas):
        l = linhas[i]
        if l.startswith("\t///"):
            doc = l.strip()[3:].strip()
        elif l.startswith("\tmeasure "):
            resto = l[len("\tmeasure "):]
            nome, _, expr = resto.partition(" =")
            corpo = [expr.strip()] if expr.strip() else []
            fmt = pasta = ""
            i += 1
            while i < len(linhas) and (linhas[i].startswith("\t\t") or not linhas[i].strip()):
                t = linhas[i]
                if t.startswith("\t\tformatString:"):
                    fmt = t.split(":", 1)[1].strip()
                elif t.startswith("\t\tdisplayFolder:"):
                    pasta = t.split(":", 1)[1].strip()
                elif t.strip() and not t.startswith("\t\t\t\tannotation") and not t.startswith("\t\tlineageTag"):
                    corpo.append(t)
                i += 1
            minimo = min((len(c) - len(c.lstrip("\t")) for c in corpo if c.strip()), default=0)
            expr_txt = "\n".join(c[minimo:] for c in corpo).strip()
            medidas.append(dict(nome=nome_tmdl(nome), doc=doc, expr=expr_txt, fmt=fmt, pasta=pasta))
            doc = ""
            continue
        i += 1
    return medidas


def ler_tabelas():
    out = []
    pasta = os.path.join(DEF, "tables")
    for arq in sorted(os.listdir(pasta)):
        if arq == "Medidas.tmdl":
            continue
        txt = open(os.path.join(pasta, arq), encoding="utf-8").read()
        nome = re.match(r"table (\S+)", txt).group(1)
        colunas = []
        for m in re.finditer(r"\tcolumn (.+)\n((?:\t\t.*\n)*)", txt):
            props = m.group(2)
            colunas.append((nome_tmdl(m.group(1)), re.search(r"dataType: (\w+)", props).group(1), "isHidden" in props))
        out.append((nome, colunas))
    return out


def ler_relacionamentos():
    txt = open(os.path.join(DEF, "relationships.tmdl"), encoding="utf-8").read()
    return re.findall(r"fromColumn: (.+)\n\ttoColumn: (.+)", txt)


def main():
    medidas, tabelas, rels = ler_medidas(), ler_tabelas(), ler_relacionamentos()
    o = [
        "# Modelo e medidas DAX — Projeto 4 (People Analytics & DP)",
        "",
        "> Gerado automaticamente por `powerbi/tools/gerar_doc_medidas.py` a partir do modelo TMDL. Empresa fictícia (**Horizonte Facilities**), dados sintéticos.",
        "",
        "## Como usar",
        "",
        "1. Abra `powerbi/PeopleAnalytics.pbip` no Power BI Desktop.",
        "2. Se a pasta do projeto for outra, ajuste o parâmetro `pPastaDados` (Transformar dados > Editar parâmetros) para a pasta `dados/csv`.",
        "3. Clique em Atualizar. Use `dCompetencia[Ano]` (padrão 2025) e `dCompetencia[Ano-Mês]` para filtrar o período.",
        "",
        "## Modelo estrela e RLS",
        "",
        "```text",
        "dEmpresa ─< dCentroCusto >─ dFilial",
        "                 │",
        "                 ├──< fQuadroMensal / fMovimentos / fJornadaMensal / fAusencias",
        "                 ├──< fFolha / fFerias / fExames / fSolicitacoes",
        "                 │",
        "dCompetencia ────┴──< fQuadroMensal / fMovimentos / fJornadaMensal / fAusencias / fFolha / fSolicitacoes",
        "dCargo ─< dColaboradores ──< todas as tabelas fato (sem vínculo direto com dCentroCusto para evitar ambiguidade)",
        "dAcessoRLS (oculta, consultada pela regra RLS em dCentroCusto)",
        "```",
        "",
        "- **Segurança por linha (RLS):** função `Gestor por Centro de Custo` filtra `dCentroCusto[ID Centro Custo]` via `USERPRINCIPALNAME()` na tabela oculta `dAcessoRLS`; função `RH Central` libera todos os 36 centros de custo.",
        "",
        "| Tabela | Tipo | Colunas visíveis |",
        "|---|---|---|",
    ]
    tipo = {"d": "Dimensão", "f": "Fato"}
    for nome, cols in tabelas:
        vis = ", ".join(f"`{c}`" for c, _, oculta in cols if not oculta) or "*(oculta)*"
        t = "Segurança (oculta)" if nome == "dAcessoRLS" else tipo.get(nome[0], "Apoio")
        o.append(f"| `{nome}` | {t} | {vis} |")
    o += ["", "Relacionamentos (muitos para um, filtro em uma direção):", ""]
    for a, b in rels:
        o.append(f"- `{a.replace(chr(39), '')}` → `{b.replace(chr(39), '')}`")
    o += ["", f"## Medidas ({len(medidas)})", ""]
    pastas = []
    for m in medidas:
        if m["pasta"] not in pastas:
            pastas.append(m["pasta"])
    for p in sorted(pastas):
        o += [f"### {p}", ""]
        for m in [x for x in medidas if x["pasta"] == p]:
            o += [f"#### {m['nome']}", ""]
            if m["doc"]:
                o += [m["doc"], ""]
            o += ["```dax", f"{m['nome']} =", m["expr"], "```", ""]
            if m["fmt"]:
                o += [f"Formato: `{m['fmt']}`", ""]
    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    with open(SAIDA, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(o).rstrip("\n") + "\n")
    print(f"{len(medidas)} medidas, {len(tabelas)} tabelas ->", os.path.normpath(SAIDA))


if __name__ == "__main__":
    main()
