"""Remove metadados pessoais de um .xlsx salvo pelo Excel (usuário, empresa, gerente).

Uso: python -I -B -X utf8 sanitizar_metadados.py [arquivo.xlsx]
"""
import os
import re
import sys
import zipfile

AUTOR = "Henry Santos"
PADRAO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Fechamento_DP_2025-12.xlsx")


def limpar_core(xml: str) -> str:
    for tag in ("dc:creator", "cp:lastModifiedBy"):
        xml = re.sub(rf"<{tag}>.*?</{tag}>", f"<{tag}>{AUTOR}</{tag}>", xml, flags=re.S)
        xml = re.sub(rf"<{tag}\s*/>", f"<{tag}>{AUTOR}</{tag}>", xml)
    return xml


def limpar_app(xml: str) -> str:
    xml = re.sub(r"<Company>.*?</Company>|<Company\s*/>", "", xml, flags=re.S)
    xml = re.sub(r"<Manager>.*?</Manager>|<Manager\s*/>", "", xml, flags=re.S)
    return xml


def main(caminho: str) -> None:
    with zipfile.ZipFile(caminho) as z:
        itens = [(i, z.read(i.filename)) for i in z.infolist()]
    tmp = caminho + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for info, dados in itens:
            if info.filename == "docProps/core.xml":
                dados = limpar_core(dados.decode("utf-8")).encode("utf-8")
            elif info.filename == "docProps/app.xml":
                dados = limpar_app(dados.decode("utf-8")).encode("utf-8")
            z.writestr(info, dados)
    os.replace(tmp, caminho)
    print("Metadados limpos:", caminho)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else PADRAO)
