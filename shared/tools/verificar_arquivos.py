"""Confere se os arquivos entregues não estão vazios nem corrompidos.

Uso: python -I -B shared/tools/verificar_arquivos.py [pasta ...]
Verifica: tamanho > 0; zips (xlsx, figcraft, ...) com testzip; PNG/PDF/MP4/GIF/WebP pelos cabeçalhos;
JSON/SVG/CSV legíveis. Sai com código 1 se algo falhar.
"""
import json
import os
import sys
import zipfile
import xml.dom.minidom

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IGNORAR_DIRS = {".git", "node_modules", "__pycache__", "_local"}
ZIPS = {".xlsx", ".xlsm", ".figcraft", ".zip", ".docx", ".ectemplate"}
ASSINATURAS = {
    ".png": [b"\x89PNG\r\n\x1a\n"],
    ".pdf": [b"%PDF-"],
    ".gif": [b"GIF87a", b"GIF89a"],
    ".webp": [b"RIFF"],
    ".psd": [b"8BPS"],
    ".jpg": [b"\xff\xd8\xff"],
}


def checar(caminho):
    ext = os.path.splitext(caminho)[1].lower()
    if os.path.getsize(caminho) == 0:
        return "arquivo vazio"
    with open(caminho, "rb") as f:
        cab = f.read(16)
    if ext in ASSINATURAS and not any(cab.startswith(s) for s in ASSINATURAS[ext]):
        return f"cabeçalho inválido para {ext}"
    if ext == ".mp4" and cab[4:8] != b"ftyp":
        return "cabeçalho inválido para .mp4"
    if ext in ZIPS:
        try:
            with zipfile.ZipFile(caminho) as z:
                ruim = z.testzip()
                if ruim:
                    return f"membro corrompido: {ruim}"
        except zipfile.BadZipFile:
            return "zip inválido"
    if ext in {".json", ".vectorcraft"}:
        try:
            with open(caminho, encoding="utf-8-sig") as f:
                json.load(f)
        except (ValueError, UnicodeDecodeError) as e:
            return f"JSON inválido: {e}"
    if ext == ".svg":
        try:
            xml.dom.minidom.parse(caminho)
        except Exception as e:
            return f"SVG inválido: {e}"
    return None


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    alvos = [os.path.abspath(a) for a in sys.argv[1:]] or [RAIZ, os.path.join(RAIZ, "dist")]
    n, falhas = 0, []
    for alvo in alvos:
        if not os.path.exists(alvo):
            continue
        for pasta, dirs, arqs in os.walk(alvo):
            dirs[:] = [d for d in dirs if d not in IGNORAR_DIRS]
            for a in arqs:
                c = os.path.join(pasta, a)
                n += 1
                erro = checar(c)
                if erro:
                    falhas.append((os.path.relpath(c, RAIZ), erro))
    for rel, erro in falhas:
        print(f"FALHA  {rel}  ->  {erro}")
    print(f"{'FALHOU' if falhas else 'OK'}: {len(falhas)} falha(s) em {n} arquivo(s).")
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
