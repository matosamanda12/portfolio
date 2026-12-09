# amanda matos — portfólio

Site estático, sem dependências: HTML, CSS e um pouco de JavaScript.

- `site/`: o site pronto. É essa pasta que vai pra hospedagem.
- `_gerador/projetos.json`: os projetos (nome, ano, tipo, texto, imagens). A ordem ali é a ordem do Índice.
- `_gerador/montar.py`: gera as páginas a partir do `projetos.json`.
- `_gerador/baixar.py`: baixa as imagens do Behance pra `site/img/`.

Pra atualizar depois de editar o `projetos.json`:

```bash
python3 _gerador/montar.py
```
