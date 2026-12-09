"""Monta o site a partir de projetos.json.

Gera:
  site/index.html                  o Índice
  site/projetos/<slug>/index.html  uma página por projeto (coluna fixa + imagens descendo)
  site/sobre/index.html            sobre e contato
  site/img/<slug>/capa.jpg         capa pequena usada no fundo do Índice

Uso: python3 portfolio/_gerador/montar.py
Rode baixar.py antes se tiver projeto novo.
"""
import html
import json
import subprocess
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SITE = AQUI.parent / "site"
FONTE = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500&display=swap" rel="stylesheet">')


def e(t):
    return html.escape(str(t), quote=True)


def cabeca(titulo, raiz, descricao=""):
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(descricao)}">
{FONTE}
<link rel="stylesheet" href="{raiz}css/site.css">
</head>
"""


def topo(cfg, raiz, atual, total):
    def item(rotulo, href, chave, extra=""):
        cls = (' class="atual"' if chave == atual else "")
        return f'<a href="{href}"{cls}{extra}>{rotulo}</a>'
    behance = (f'<a href="{e(cfg["behance"])}" class="some-celular" target="_blank" rel="noopener">Behance ↗</a>'
               if cfg.get("behance") else "")
    insta = (f'<a href="{e(cfg["instagram"])}" class="some-celular" target="_blank" rel="noopener">Instagram ↗</a>'
             if cfg.get("instagram") else '<span class="some-celular"></span>')
    return f"""<header class="topo">
<a href="{raiz}" class="nome">{e(cfg["nome"])}</a>
{item("Índice", raiz, "indice")}
{item("Sobre", raiz + "sobre/", "sobre")}
{behance}
{insta}
<span class="fim some-celular"></span>
</header>
<img class="eu-hover" src="{raiz}img/eu.jpg" alt="" aria-hidden="true">
<script>
(function(){{var n=document.querySelector('.topo .nome'),f=document.querySelector('.eu-hover');
if(!n||!f||!matchMedia('(hover:hover)').matches)return;
n.addEventListener('mouseenter',function(){{f.classList.add('ver')}});
n.addEventListener('mouseleave',function(){{f.classList.remove('ver')}});
n.addEventListener('mousemove',function(ev){{f.style.left=(ev.clientX+18)+'px';f.style.top=(ev.clientY+18)+'px'}});}})();
</script>
"""


def medidas(pasta):
    """Largura e altura de cada imagem, lidas com sips."""
    todos = sorted(p for p in pasta.glob("[0-9][0-9].*") if p.suffix in (".jpg", ".mp4"))
    videos = {}
    for v in (p for p in todos if p.suffix == ".mp4"):
        import cv2
        c = cv2.VideoCapture(str(v))
        videos[v.name] = (int(c.get(cv2.CAP_PROP_FRAME_WIDTH)), int(c.get(cv2.CAP_PROP_FRAME_HEIGHT)))
        c.release()
    arqs = [p for p in todos if p.suffix == ".jpg"]
    if not arqs:
        return [(a.name, *videos[a.name]) for a in todos]
    saida = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", *map(str, arqs)],
                           capture_output=True, text=True).stdout
    dims, w = {}, None
    atual = None
    for linha in saida.splitlines():
        linha = linha.strip()
        if linha.startswith("/"):
            atual = Path(linha).name
        elif linha.startswith("pixelWidth"):
            w = int(linha.split()[-1])
        elif linha.startswith("pixelHeight"):
            dims[atual] = (w, int(linha.split()[-1]))
    dims.update(videos)
    return [(a.name, *dims[a.name]) for a in todos]


def capa(pasta):
    destino = pasta / "capa.jpg"
    origem = pasta / "01.jpg"
    if origem.exists() and not destino.exists():
        subprocess.run(["sips", "-Z", "640", "-s", "format", "jpeg", "-s", "formatOptions", "70",
                        str(origem), "--out", str(destino)], check=True, capture_output=True)


def pagina_indice(cfg, projetos):
    itens = []
    for i, p in enumerate(projetos):
        sep = ", " if i < len(projetos) - 1 else ""
        itens.append(
            f'<a href="projetos/{p["slug"]}/" data-capa="img/{p["slug"]}/capa.jpg" '
            f'data-info="{e(p["nome"])} — {e(p["tipo"])}, {e(p["ano"])}">{e(p["nome"])}</a>{sep}')
    lista = "".join(itens)
    return (cabeca(f'{cfg["nome"]} — índice', "", f'Portfólio de {cfg["nome"]}, designer no {cfg["cidade"]}.')
            + f"""<body class="pagina-indice">
<div class="fundo" aria-hidden="true"><img alt="" src=""></div>
{topo(cfg, "", "indice", len(projetos))}
<main>
<h1 class="sr-only" style="position:absolute;left:-9999px">{e(cfg["nome"])} — projetos</h1>
<p class="lista">{lista}</p>
</main>
<footer class="rodape">
<span data-info-atual></span>
<span></span>
<span>{e(cfg["cidade"])}</span>
</footer>
<script src="js/indice.js"></script>
</body>
</html>
""")


def galeria(p, imagens):
    """Agrupa imagens: duas verticais seguidas ficam lado a lado; o resto ocupa a largura toda."""
    legendas, inicio = [], {}
    for parte in p["partes"]:
        if p.get("secoes"):
            inicio[len(legendas)] = parte[0]
        legendas.extend([parte[1]] * p["_qtd"][parte[0]])
    total = len(imagens)
    figs = []
    for n, (arq, w, h) in enumerate(imagens):
        leg = legendas[n] if n < len(legendas) else ""
        alt = f'{p["nome"]}' + (f", {leg}" if leg else "") + f", imagem {n + 1}"
        src = f'../../img/{p["slug"]}/{arq}'
        if arq.endswith(".mp4"):
            midia = (f'<video src="{src}" width="{w}" height="{h}" autoplay muted loop playsinline '
                     f'preload="{"auto" if n < 2 else "metadata"}" aria-label="{e(alt)}"></video>')
        else:
            midia = f'<img src="{src}" width="{w}" height="{h}" alt="{e(alt)}" loading="{"eager" if n < 2 else "lazy"}">'
            if p.get("ampliar"):
                midia = f'<a class="ampliar" href="{src}" target="_blank" rel="noopener" title="ver em tamanho grande">{midia}</a>'
        if n in inicio:
            figs.append((None, f'<h2 class="secao">{e(inicio[n])}</h2>'))
        figs.append((h > w * 1.05, f"""<figure>
{midia}
<figcaption><span>{e(leg)}</span><span>{n + 1}/{total}</span></figcaption>
</figure>"""))
    if p.get("grade"):
        blocos, atual = [], []
        for vert, html in figs:
            if vert is None:
                if atual:
                    blocos.append('<div class="grade">\n' + "\n".join(atual) + "\n</div>")
                    atual = []
                blocos.append(html)
            else:
                atual.append(html)
        if atual:
            blocos.append('<div class="grade">\n' + "\n".join(atual) + "\n</div>")
        return "\n".join(blocos)
    blocos, i = [], 0
    while i < len(figs):
        if figs[i][0] and i + 1 < len(figs) and figs[i + 1][0]:
            blocos.append(f'<div class="par">\n{figs[i][1]}\n{figs[i + 1][1]}\n</div>')
            i += 2
        else:
            blocos.append(figs[i][1])
            i += 1
    return "\n".join(blocos)


def pagina_projeto(cfg, p, prox, total):
    imagens = medidas(SITE / "img" / p["slug"])
    return (cabeca(f'{p["nome"]} — {cfg["nome"]}', "../../", f'{p["nome"]}: {p["tipo"]}, {p["ano"]}.')
            + f"""<body>
<div class="projeto">
<aside class="ficha">
<div class="alto"><a href="../../">{e(cfg["nome"])}</a><a href="../../">← Índice</a></div>
<h1>{e(p["nome"])}</h1>
<div class="meta">
<div><span>Quando</span><br>{e(p["ano"])}</div>
<div><span>Tipo</span><br>{e(p["tipo"])}</div>
</div>
<p class="texto">{e(p["texto"])}</p>
<div class="proximo"><span>Próximo</span><a href="../{prox["slug"]}/">{e(prox["nome"])} →</a></div>
</aside>
<main class="galeria">
{galeria(p, imagens)}
<a class="proximo-grande" href="../{prox["slug"]}/">Próximo: {e(prox["nome"])} →</a>
</main>
</div>
</body>
</html>
""")


def recado(cfg):
    """Formulário de recado. Só aparece com "recado" ligado em projetos.json.
    Sem "recado_destino" (o endereço do serviço que entrega por email) ele fica em modo teste:
    mostra a confirmação mas não envia nada."""
    if not cfg.get("recado"):
        return ""
    destino = cfg.get("recado_destino", "")
    return f"""<section class="recado" aria-labelledby="titulo-recado">
<h2 id="titulo-recado">Deixa um recado</h2>
<form action="{e(destino)}" method="POST" data-teste="{'nao' if destino else 'sim'}">
<label class="campo grande"><span>Recado</span><textarea name="recado" rows="3" required placeholder="Escreve aqui…"></textarea></label>
<div class="linha">
<label class="campo"><span>Seu nome</span><input name="nome" autocomplete="name" required></label>
<label class="campo"><span>Seu email, se quiser resposta</span><input name="email" type="email" autocomplete="email"></label>
<input type="text" name="_gotcha" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px">
<button type="submit">Enviar →</button>
</div>
<p class="aviso" role="status" aria-live="polite"></p>
</form>
</section>"""


def curriculo(cv):
    if not cv:
        return ""
    def lista(itens):
        linhas = []
        for nome, desc, quando in itens:
            q = f'<span class="quando">{e(quando)}</span>' if quando else ""
            linhas.append(f'<li><strong>{e(nome)}</strong>{q}<br>{e(desc)}</li>')
        return "\n".join(linhas)
    comp = "\n".join(f"<li>{e(c)}</li>" for c in cv.get("competencias", []))
    return f"""<div class="cv">
<section class="cv-exp"><h2>Experiência</h2><ul>
{lista(cv.get("experiencia", []))}
</ul></section>
<section><h2>Formação</h2><ul>
{lista(cv.get("formacao", []))}
</ul></section>
<section><h2>Competências</h2><ul>
{comp}
</ul></section>
</div>"""


def pagina_sobre(cfg, total, cv=None):
    def contato(rotulo, valor, href):
        if not valor:
            return f"<div><span>{rotulo}</span>[{rotulo.lower()}]</div>"
        nova = ' target="_blank" rel="noopener"' if href.startswith("http") else ""
        return f'<div><span>{rotulo}</span><a href="{e(href)}"{nova}>{e(valor)}</a></div>'
    insta = cfg.get("instagram", "")
    return (cabeca(f'Sobre — {cfg["nome"]}', "../", f'Sobre {cfg["nome"]}.')
            + f"""<body>
{topo(cfg, "../", "sobre", total)}
<main class="sobre">
<h1>Sobre</h1>
<div class="apresenta">
<img src="../img/amanda.jpg" width="276" height="276" alt="Foto de {e(cfg["nome"])}">
<p class="bio">{e(cfg.get("bio") or "[Um parágrafo sobre você, na sua voz.]")}</p>
</div>
<div class="contatos">
{contato("Email", cfg.get("email"), "mailto:" + cfg.get("email", ""))}
{contato("Instagram", insta.rstrip("/").split("/")[-1] if insta else "", insta)}
</div>
{curriculo(cv)}
{recado(cfg)}
</main>
{'<script src="../js/recado.js"></script>' if cfg.get("recado") else ""}
</body>
</html>
""")


def main():
    dados = json.loads((AQUI / "projetos.json").read_text())
    cfg, projetos = dados["site"], dados["projetos"]
    behance = {b[0]: b for b in json.loads((AQUI / "behance.json").read_text())}
    for p in projetos:
        p["_qtd"] = {x[0]: (x[2] if len(x) > 2 else len(behance[x[0]][3])) for x in p["partes"]}
        capa(SITE / "img" / p["slug"])

    (SITE / "index.html").write_text(pagina_indice(cfg, projetos))
    for i, p in enumerate(projetos):
        prox = projetos[(i + 1) % len(projetos)]
        destino = SITE / "projetos" / p["slug"]
        destino.mkdir(parents=True, exist_ok=True)
        (destino / "index.html").write_text(pagina_projeto(cfg, p, prox, len(projetos)))
    (SITE / "sobre").mkdir(exist_ok=True)
    (SITE / "sobre" / "index.html").write_text(pagina_sobre(cfg, len(projetos), dados.get("curriculo")))
    print(f"ok: índice + {len(projetos)} projetos + sobre em {SITE}")


if __name__ == "__main__":
    main()
