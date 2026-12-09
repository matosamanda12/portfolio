"""Baixa as imagens dos projetos do Behance para site/img/<slug>/.

Lê behance.json (lista tirada do perfil) e projetos.json (como os projetos
são agrupados). Imagem que já existe não é baixada de novo.
Cada imagem é reduzida para no máximo 2400 px no lado maior, em JPG.

Uso: python3 portfolio/_gerador/baixar.py
"""
import json
import subprocess
import urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SITE = AQUI.parent / "site"
CDN = "https://mir-s3-cdn-cf.behance.net/project_modules/{}/{}"


def baixar(arquivo, destino):
    for tamanho in ("source", "max_1200"):
        try:
            with urllib.request.urlopen(CDN.format(tamanho, arquivo), timeout=60) as r:
                dados = r.read()
            if dados:
                destino.write_bytes(dados)
                return True
        except Exception:
            continue
    return False


def main():
    behance = {b[0]: b for b in json.loads((AQUI / "behance.json").read_text())}
    projetos = json.loads((AQUI / "projetos.json").read_text())["projetos"]
    tmp = AQUI / ".tmp"
    tmp.mkdir(exist_ok=True)
    for p in projetos:
        pasta = SITE / "img" / p["slug"]
        pasta.mkdir(parents=True, exist_ok=True)
        n = 0
        for titulo, _legenda in p["partes"]:
            for arq in behance[titulo][3]:
                n += 1
                final = pasta / f"{n:02d}.jpg"
                if final.exists():
                    continue
                bruto = tmp / arq
                if not baixar(arq, bruto):
                    print("FALHOU", p["slug"], arq)
                    continue
                subprocess.run(["sips", "-Z", "2400", "-s", "format", "jpeg",
                                "-s", "formatOptions", "82", str(bruto), "--out", str(final)],
                               check=True, capture_output=True)
                bruto.unlink()
        print(p["slug"], n)


if __name__ == "__main__":
    main()
