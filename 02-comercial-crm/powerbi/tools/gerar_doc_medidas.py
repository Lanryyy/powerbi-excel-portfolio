"""Gera 02-comercial-crm/docs/powerbi_dax_measures.md a partir do modelo em TMDL (fonte da verdade).

Lê as tabelas, os relacionamentos e as medidas de ComercialCRM.SemanticModel e escreve o guia com
o modelo estrela e todas as medidas DAX por pasta. Rode de novo sempre que o modelo mudar.
Uso: python -I -B -X utf8 gerar_doc_medidas.py
"""
import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
DEF = os.path.join(AQUI, "..", "ComercialCRM.SemanticModel", "definition")
SAIDA = os.path.join(AQUI, "..", "..", "docs", "powerbi_dax_measures.md")

TABELAS_PRINCIPAIS = {
    "dCalendario", "dClientes", "dProdutos", "dVendedores", "dCanal",
    "fVendas", "fMetas", "fPipeline", "fMarketing", "fEstoque",
}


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
        "# Modelo e medidas DAX — Projeto 2 (Comercial, CRM e Estoque)",
        "",
        "> Gerado automaticamente por `powerbi/tools/gerar_doc_medidas.py` a partir do modelo TMDL. Empresa fictícia, dados sintéticos.",
        "",
        "## Como usar",
        "",
        "1. Abra `powerbi/ComercialCRM.pbip` no Power BI Desktop.",
        "2. Se a pasta do projeto for outra, ajuste o parâmetro `pPastaDados` (Transformar dados > Editar parâmetros) para a pasta `dados/csv`.",
        "3. Clique em Atualizar. Use `dCalendario[Ano]` como filtro de página (padrão 2025): as medidas de comparação anual, Curva ABC e CRM dependem do contexto de datas.",
        "",
        "## Modelo estrela",
        "",
        "```text",
        "dCalendario ──< fVendas / fMetas / fPipeline / fMarketing",
        "dClientes   ──< fVendas / fPipeline",
        "dVendedores ──< fVendas / fMetas / fPipeline",
        "dProdutos   ──< fVendas / fEstoque",
        "dCanal      ──< fPipeline / fMarketing",
        "",
        "Tabelas desconectadas (eixos e apoio visual): dClasse (A/B/C), dEtapa (etapas do funil)",
        "```",
        "",
        "| Tabela | Tipo | Colunas |",
        "|---|---|---|",
    ]
    tipo = {"d": "Dimensão", "f": "Fato"}
    for nome, cols in tabelas:
        vis = ", ".join(f"`{c}`" for c, _, oculta in cols if not oculta)
        t = tipo.get(nome[0], "Apoio") if nome in TABELAS_PRINCIPAIS else "Apoio (desconectada)"
        o.append(f"| `{nome}` | {t} | {vis} |")
    o += ["", "Relacionamentos (muitos para um, filtro em uma direção):", ""]
    for a, b in rels:
        o.append(f"- `{a.replace(chr(39), '')}` → `{b.replace(chr(39), '')}`")
    o += [
        "",
        "Regras e observações:",
        "- **Regra Curva ABC (Pareto 80/15/5):** ordenado de forma decrescente pelo faturamento no filtro ativo, o item é **A** enquanto o faturamento acumulado *anterior* a ele for < 80% do total, **B** enquanto for < 95%, e **C** no restante.",
        "- **Funil CRM e Marketing:** os dados de `fPipeline` e `fMarketing` cobrem 2025. A métrica `LTV/CAC` existe no modelo, porém nos dados sintéticos o valor resultou artificialmente elevado e não deve ser destacado como indicador principal nos painéis nem no relatório executivo.",
        "",
        f"## Medidas ({len(medidas)})",
        "",
    ]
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
