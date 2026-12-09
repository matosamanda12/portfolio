"""Monta site/img/seiva/ com as peças aprovadas dos trabalhos da Seiva.

Cada parte é um trabalho (vira uma seção na página do projeto). Imagens viram JPG
de até 2400px com fundo branco; vídeos MP4 são copiados como estão.
Rodar:  python3 _gerador/seiva.py   (depois montar.py)
Imprime o bloco "partes" para conferir com projetos.json.
"""
import json
import shutil
from pathlib import Path

from PIL import Image

T = Path.home() / "Documents/claude/teste1"
DEST = Path(__file__).resolve().parent / "seiva-selecao"  # rascunho: só vai pro site depois que ela escolher

PARTES = [
    ("Arte Negra: Harlem Renaissance", [
        "arte-negra/harlem_mobile_1080x1350.png",
        "arte-negra/ads-harlem/ad_harlem_chamativo_branco_1080x1350.mp4",
        "arte-negra/banner-animado/banner_arte_negra_animado.mp4",
        "arte-negra/carrossel-artistas/02_langston_hughes.png",
        "arte-negra/carrossel-artistas/11_josephine_baker.png",
        "arte-negra/ads-harlem/ad_harlem_faixa_inclinada_letreiro_1080x1350.mp4",
        "arte-negra/carrossel-artistas/artistas_1080x1350.mp4",
        "arte-negra/hughes-desenhos/finais/hughes_desenho_01.png",
        "arte-negra/hughes-desenhos/finais/hughes_desenho_03.png",
        "arte-negra/banner-xerox/finais/orquestra_xerox_humano.png",
        "arte-negra/banner-xerox/finais/danca_xerox_humano.png",
        "arte-negra/harlem_youtube_inteiro_1280x720.png",
    ]),
    ("Calendário Seiva 2027", [
        "divulgacao/calendario_completo/2027_00_CAPA.png",
        "divulgacao/calendario_completo/ads calendario/calendario_2027_palco_1080x1350.mp4",
        "divulgacao/calendario_completo/ads calendario/calendario_2027_preto_1080x1350.mp4",
        "divulgacao/calendario_completo/2027_05_MAIO.png",
        "divulgacao/calendario_completo/2027_10_OUTUBRO.png",
    ]),
    ("Black Friday", [
        "gifs-black-friday/saida/finais/anuncios/ad_estrelas_feed.mp4",
        "gifs-black-friday/saida/finais/anuncios/ad_queda_feed.mp4",
        "gifs-black-friday/saida/finais/anuncios/ad_carrossel_feed.mp4",
        "gifs-black-friday/saida/finais/banner_home/estrelas_mobile_655x1010_2x.png",
        "gifs-black-friday/saida/finais/estante_lombadas/estante_lombadas_site.mp4",
    ]),
    ("Do espiritual na arte", [
        "mockups-do-espiritual-na-arte/mockups_2d/01_livro_frente_fundo_branco.jpg",
        "kandinsky-gif/saida/finais/kandinsky_02_colagem_1080x1350.mp4",
        "kandinsky-gif/saida/finais/kandinsky_01_troca_1080x1350.mp4",
        "mockups-do-espiritual-na-arte/mockups_2d/03_capa_aberta_com_orelhas_fundo_branco.jpg",
        "mockups-do-espiritual-na-arte/mockups_elogios/livro_girando_elogios_1080x1350.mp4",
        "mockups-do-espiritual-na-arte/pilha_centopeia/pilha_kandinsky_fundo_cinza_1080x1350.jpg",
        "mockups-do-espiritual-na-arte/mockups_amazon/06_livro_aberto_polen_claro_p028_p029_fundo_branco.jpg",
    ]),
    ("Isto é para todos", [
        "mockups-isto-e-para-todos/mockups_capa05_corrigida/03_livro_girando_3d_fundo_preto_1080x1350.mp4",
        "mockups-isto-e-para-todos/mockups_miolo/feed2_polen_livro_aberto_1080x1350.mp4",
        "mockups-isto-e-para-todos/mockups_capa05_corrigida/02_capa_aberta_com_orelhas_fundo_branco.jpg",
    ]),
    ("Retrospectiva 2026, com Melted Videos", [
        "MELTED/retrospectiva_animado_op1_1080x1350.mp4",
        "MELTED/retrospectiva_animado_op2_1080x1350.mp4",
        "MELTED/ad_assombracao_2_titulo_1080x1350.mp4",
        "MELTED/ad_carrossel_bomdia_1080x1350.mp4",
        "MELTED/retrospectiva_seo_1200x630.png",
    ]),
    ("Aula aberta e curso internet.BR", [
        "divulgacao/scroll-infinito/finais/VIDEO FINAL - clique escorrega/POSTAR - clique escorrega 1080x1350.mp4",
        "divulgacao/melted-curso-internetbro/terra/terra_internetbr_estrelas_1080x1350.mp4",
        "divulgacao/melted-aula-aberta/ads-balanco/finais/ad_live_1080x1350.png",
        "divulgacao/melted-aula-aberta/ads-balanco/finais/ad_topicos_1080x1350.png",
    ]),
    ("Assinaturas de email", [
        "assinatura/exemplos/01-nome-sobrenome-pilha.png",
        "assinatura/exemplos/02-nome-sobrenome-envelope.png",
        "assinatura/exemplos/03-nome-sobrenome-pote.png",
    ]),
]


def jpg(origem, destino):
    im = Image.open(origem)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        fundo = Image.new("RGB", im.size, "white")
        fundo.paste(im, mask=im.split()[-1])
        im = fundo
    else:
        im = im.convert("RGB")
    im.thumbnail((2400, 2400), Image.LANCZOS)
    im.save(destino, quality=82)


def main():
    if DEST.exists():
        shutil.rmtree(DEST)
    DEST.mkdir(parents=True)
    n, partes = 0, []
    for nome, arqs in PARTES:
        for a in arqs:
            n += 1
            o = T / a
            if o.suffix == ".mp4":
                shutil.copy(o, DEST / f"{n:02d}.mp4")
            else:
                jpg(o, DEST / f"{n:02d}.jpg")
        partes.append([nome, nome, len(arqs)])
    print(json.dumps(partes, ensure_ascii=False))


if __name__ == "__main__":
    main()
