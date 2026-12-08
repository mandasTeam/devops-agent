# Para quem mantém este repositório

O produto é a ficha `agents/devops.md` e as skills `skills/devops-*`. A ficha é a fonte única:
`.claude/agents/devops.md` e `.codex/agents/devops.toml` saem dela e não se editam à mão.

## Comandos

```bash
python tools/gerar_adaptadores.py                 # regenera os arquivos de Claude Code e Codex
python tools/gerar_adaptadores.py --verificar     # a CI roda este: falha se divergirem da ficha
python -m unittest discover -s tests -v           # instalação portátil e instalação num projeto
python tools/instalar.py <projeto> --plataforma ambas   # instala num projeto de teste
python <agent-author>/skills/agent-author/scripts/auditar_agente.py agents/devops.md
python <agent-author>/tools/auditar_skill.py skills/
```

## Ao mudar a ficha

Siga o [agent-author](https://github.com/mandasTeam/agent-author): rode `evals/casos.json` com a
versão atual e com a nova, cada execução em contexto limpo, pontue com o `pontuar_evals.py` de lá e
só aceite a mudança se nenhum caso piorar. Depois, `python tools/gerar_adaptadores.py` e comite a
ficha junto com os arquivos gerados.
