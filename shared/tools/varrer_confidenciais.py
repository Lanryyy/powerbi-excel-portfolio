"""Varre o repositório (e dist/) atrás de dados confidenciais.

Uso: python -I -B shared/tools/varrer_confidenciais.py [pasta ...]
Sem argumentos varre a raiz do repositório e dist/. Sai com código 1 se achar algo.

- Termos proibidos: arquivo FORA do repo (%USERPROFILE%/.config/portfolio-freelancer/termos-proibidos.txt)
  ou variável PORTFOLIO_TERMOS.
- Padrões genéricos (CPF, CNPJ, e-mail, caminhos de rede/usuário, links de workspace) ficam aqui.
- Abre arquivos compactados (xlsx, zip, figcraft, pbix...) e varre os membros em texto.
"""
import os
import re
import sys
import zipfile
import io

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IGNORAR_DIRS = {".git", "node_modules", "__pycache__", "_local"}
EMAIL_OK = re.compile(r"(noreply|example\.|exemplo\.|users\.noreply\.github\.com)", re.I)

PADROES = {
    "cpf": re.compile(rb"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b"),
    "cnpj": re.compile(rb"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b"),
    "email": re.compile(rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    "caminho_rede": re.compile(rb"\\\\[A-Za-z0-9_.-]+\\[A-Za-z0-9_$.-]+"),
    "caminho_usuario": re.compile(rb"[A-Za-z]:\\Users\\[A-Za-z0-9_.-]+", re.I),
    "workspace_powerbi": re.compile(rb"powerbi\.com/groups/[0-9a-f-]{36}", re.I),
}


def carregar_termos():
    caminho = os.environ.get("PORTFOLIO_TERMOS") or os.path.join(
        os.path.expanduser("~"), ".config", "portfolio-freelancer", "termos-proibidos.txt")
    if not os.path.exists(caminho):
        sys.exit(f"ERRO: lista de termos não encontrada em {caminho}")
    termos = []
    with open(caminho, encoding="utf-8") as f:
        for linha in f:
            linha = linha.strip()
            if linha and not linha.startswith("#"):
                termos.append(linha.lower())
    return termos


def variantes(termo):
    """Codificações em que o termo pode aparecer (utf-8, utf-16le, latin-1)."""
    out = set()
    for enc in ("utf-8", "utf-16-le", "latin-1"):
        try:
            out.add(termo.encode(enc))
        except UnicodeEncodeError:
            pass
    return out


def varrer_bytes(dados, rotulo, termos_var, achados):
    baixo = dados.lower()
    # utf-16 ASCII em minúsculas: lower() em bytes só afeta A-Z, suficiente aqui
    for termo, vs in termos_var.items():
        for v in vs:
            if v in baixo:
                achados.append((rotulo, f"termo proibido: {termo!r}"))
                break
    for nome, rx in PADROES.items():
        for m in rx.finditer(dados):
            achado = m.group(0)
            if nome == "email" and EMAIL_OK.search(achado.decode("latin-1")):
                continue
            achados.append((rotulo, f"{nome}: {achado[:60].decode('latin-1')}"))
            break


def varrer_arquivo(caminho, termos_var, achados, rel):
    # o nome do arquivo também conta
    for termo, vs in termos_var.items():
        if termo in rel.lower():
            achados.append((rel, f"termo proibido no nome: {termo!r}"))
    try:
        if zipfile.is_zipfile(caminho):
            with zipfile.ZipFile(caminho) as z:
                for info in z.infolist():
                    if info.is_dir():
                        continue
                    for termo, vs in termos_var.items():
                        if termo in info.filename.lower():
                            achados.append((f"{rel}!{info.filename}", f"termo no nome interno: {termo!r}"))
                    if info.file_size > 50_000_000:
                        continue
                    dados = z.read(info)
                    if zipfile.is_zipfile(io.BytesIO(dados)):
                        continue  # zip dentro de zip: raro; verificador de arquivos avisa
                    varrer_bytes(dados, f"{rel}!{info.filename}", termos_var, achados)
            return
        with open(caminho, "rb") as f:
            dados = f.read()
        varrer_bytes(dados, rel, termos_var, achados)
    except (OSError, zipfile.BadZipFile) as e:
        achados.append((rel, f"não foi possível ler: {e}"))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    termos = carregar_termos()
    termos_var = {t: variantes(t) for t in termos}
    alvos = [os.path.abspath(a) for a in sys.argv[1:]] or [RAIZ, os.path.join(RAIZ, "dist")]
    achados = []
    n = 0
    for alvo in alvos:
        if not os.path.exists(alvo):
            continue
        for pasta, dirs, arqs in os.walk(alvo):
            dirs[:] = [d for d in dirs if d not in IGNORAR_DIRS]
            for a in arqs:
                caminho = os.path.join(pasta, a)
                # o próprio varredor cita os padrões; não varrer o código dele
                if os.path.abspath(caminho) == os.path.abspath(__file__):
                    continue
                n += 1
                varrer_arquivo(caminho, termos_var, achados, os.path.relpath(caminho, RAIZ))
    if achados:
        for rotulo, msg in achados:
            print(f"OCORRÊNCIA  {rotulo}  ->  {msg}")
        print(f"\nFALHOU: {len(achados)} ocorrência(s) em {n} arquivo(s).")
        sys.exit(1)
    print(f"OK: 0 ocorrências em {n} arquivo(s).")


if __name__ == "__main__":
    main()
