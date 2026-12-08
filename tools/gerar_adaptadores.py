#!/usr/bin/env python3
"""Gera os arquivos de agente do Claude Code e do Codex a partir das fichas em `agents/`.

    python tools/gerar_adaptadores.py              # escreve .claude/agents/<nome>.md e .codex/agents/<nome>.toml
    python tools/gerar_adaptadores.py --verificar  # sai com 1 se algum divergir das fichas (CI)

As fichas `agents/*.md` são a fonte única. Os arquivos gerados não se editam à mão.
Campos que os formatos não têm (`padrao`, `max_iteracoes`) vão para o corpo, em texto.

Formatos conferidos em 08/12/2026:
- Claude Code (code.claude.com/docs/en/sub-agents): subagente em `.claude/agents/<nome>.md`, frontmatter
  com `name` e `description` obrigatórios, corpo como prompt de sistema; skills de projeto em
  `.claude/skills/<nome>/SKILL.md`.
- Codex (código-fonte de openai/codex, commit 0471024; o site developers.openai.com não abriu da
  sessão): papel em `.codex/agents/<nome>.toml` de projeto confiável ou `~/.codex/agents/`, com
  `name` e `developer_instructions` obrigatórios e `description` usada na orientação do
  `spawn_agent`; skills de repositório em `.agents/skills/<nome>/SKILL.md`.

Os links `../skills/<nome>/SKILL.md` da ficha viram caminhos a partir da raiz do projeto
(`.claude/skills/...` ou `.agents/skills/...`), que é onde `tools/instalar.py` põe as skills.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FICHAS = RAIZ / "agents"
ORIGEM = "mandasTeam/{repo}"
REPO = "devops-agent"  # nome deste repositório na organização

PLATAFORMAS = {
    "claude": {"skills": ".claude/skills", "saida": RAIZ / ".claude" / "agents", "ext": ".md",
               "usuario": "~/.claude/skills"},
    "codex": {"skills": ".agents/skills", "saida": RAIZ / ".codex" / "agents", "ext": ".toml",
              "usuario": "~/.agents/skills"},
}


def nome_repo() -> str:
    return REPO


def ler_ficha(caminho: Path) -> tuple[dict[str, str], str]:
    texto = caminho.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", texto, re.S)
    if not m:
        sys.exit(f"{caminho.name}: ficha sem frontmatter")
    meta = {}
    for linha in m.group(1).splitlines():
        chave, _, valor = linha.partition(":")
        valor = valor.strip()
        if valor.startswith('"') and valor.endswith('"'):
            valor = valor[1:-1].replace('\\"', '"')
        meta[chave.strip()] = valor
    for campo in ("name", "description"):
        if not meta.get(campo):
            sys.exit(f"{caminho.name}: frontmatter sem {campo}")
    return meta, m.group(2).lstrip("\n")


def localizar(plataforma: str, skills: list[str]) -> str:
    p = PLATAFORMAS[plataforma]
    lista = ", ".join(f"`{s}`" for s in skills)
    return (
        "## Onde estão as skills nesta instalação\n\n"
        f"As skills desta ficha ({lista}) ficam em `{p['skills']}/<nome>/` na raiz do projeto, ou em "
        f"`{p['usuario']}/<nome>/` numa instalação de usuário. Os links da seção Skills já apontam para "
        "lá a partir da raiz do projeto: onde a ficha diz \"relativo a esta ficha\", leia \"relativo à "
        "raiz do projeto\". Caminhos `references/`, `scripts/` e `assets/` citados por uma skill são "
        "relativos à pasta dela. Sem a pasta, siga a regra da ficha para skill indisponível.\n"
    )


def corpo(meta: dict[str, str], texto: str, plataforma: str) -> str:
    skills = sorted(set(re.findall(r"\]\(\.\./skills/([^/)]+)/SKILL\.md\)", texto)))
    texto = texto.replace("](../skills/", f"]({PLATAFORMAS[plataforma]['skills']}/")
    titulo, _, resto = texto.partition("\n")
    extras = []
    if meta.get("padrao"):
        extras.append(f"Padrão de orquestração: `{meta['padrao']}`.")
    if meta.get("max_iteracoes"):
        extras.append(f"`max_iteracoes`: {meta['max_iteracoes']} por chamada.")
    cabeca = f"{titulo}\n\n{' '.join(extras)}\n" if extras else f"{titulo}\n"
    return f"{cabeca}{resto.rstrip()}\n\n{localizar(plataforma, skills)}"


def gerar() -> dict[Path, str]:
    repo = nome_repo()
    aviso = f"Gerado por tools/gerar_adaptadores.py a partir de {{ficha}} ({ORIGEM.format(repo=repo)}). Não edite."
    saida: dict[Path, str] = {}
    fichas = sorted(FICHAS.glob("*.md"))
    if not fichas:
        sys.exit("nenhuma ficha em agents/")
    for ficha in fichas:
        meta, texto = ler_ficha(ficha)
        nome, rel = meta["name"], ficha.relative_to(RAIZ).as_posix()
        desc = meta["description"].replace("\\", "\\\\").replace('"', '\\"')
        c_claude = corpo(meta, texto, "claude")
        c_codex = corpo(meta, texto, "codex")
        if "'''" in c_codex:
            sys.exit(f"{rel} tem ''' e quebraria a string literal do TOML")
        saida[PLATAFORMAS["claude"]["saida"] / f"{nome}.md"] = (
            f"---\nname: {nome}\ndescription: \"{desc}\"\n---\n\n"
            f"<!-- {aviso.format(ficha=rel)} -->\n\n{c_claude}")
        saida[PLATAFORMAS["codex"]["saida"] / f"{nome}.toml"] = (
            f"# {aviso.format(ficha=rel)}\n"
            f"name = \"{nome}\"\ndescription = \"{desc}\"\n"
            f"developer_instructions = '''\n{c_codex}'''\n")
    return saida


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--verificar", action="store_true", help="só confere; sai com 1 se divergir")
    args = p.parse_args(argv)
    gerados = gerar()
    divergentes = []
    for caminho, conteudo in gerados.items():
        rel = caminho.relative_to(RAIZ).as_posix()
        if args.verificar:
            if not caminho.is_file() or caminho.read_text(encoding="utf-8") != conteudo:
                divergentes.append(rel)
        else:
            caminho.parent.mkdir(parents=True, exist_ok=True)
            caminho.write_text(conteudo, encoding="utf-8")
            print(f"escrito {rel}")
    for pasta in (PLATAFORMAS["claude"]["saida"], PLATAFORMAS["codex"]["saida"]):
        for orfao in sorted(pasta.glob("*")) if pasta.is_dir() else []:
            if orfao not in gerados:
                divergentes.append(f"{orfao.relative_to(RAIZ).as_posix()} (sem ficha)")
    if divergentes:
        print("divergem das fichas; rode python tools/gerar_adaptadores.py: " + ", ".join(divergentes))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
