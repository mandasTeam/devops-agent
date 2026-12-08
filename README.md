<p align="center">
  <a href="agents/devops.md"><img src="assets/devops-agent.svg" width="100%" alt="DevOps Agent da mandasTeam. Agente em Markdown com seis skills para workflow, CI/CD, releases, infraestrutura, segurança operacional e observabilidade. Abra a ficha para consultar o contrato de entrada e saída."></a>
</p>

A [ficha DevOps](agents/devops.md) é a fonte única do agente. Os arquivos de Claude Code e Codex são gerados a partir dela e instalados no projeto com as skills ao lado (veja [Instalação num projeto](#instalação-num-projeto)). Em um chat de texto sem suporte a agentes, envie a ficha, o conteúdo da skill indicada e os dados da tarefa.

Por exemplo, para investigar um build, envie a [skill de CI/CD](skills/devops-ci-cd/SKILL.md), a referência do commit e o log da execução. O agente devolve a causa que o log permite verificar e as checagens pendentes. Orquestradores recebem esse resultado em JSON.

A ficha segue o método de autoria da organização. Os casos simulados cobrem diagnóstico, falha de ferramenta, encaminhamento e aprovação operacional. [Agent Author](https://github.com/mandasTeam/agent-author) · [Casos de avaliação](evals/casos.json)

Referências das práticas de DevOps e revisão defensiva. [Jeffallan Claude Skills](https://github.com/jeffallan/claude-skills) · [Superpowers](https://github.com/obra/superpowers) · [Trail of Bits Skills](https://github.com/trailofbits/skills)

## Instalação num projeto

Requer Python 3.11+ e um clone deste repositório fora do projeto.

```bash
git clone https://github.com/mandasTeam/devops-agent ../agentes/devops-agent
cd <raiz-do-projeto>
python ../agentes/devops-agent/tools/instalar.py . --plataforma claude   # ou codex, ou ambas
```

| Plataforma | Agente | Skills |
| --- | --- | --- |
| Claude Code | `.claude/agents/devops.md` | `.claude/skills/devops-*/` |
| Codex | `.codex/agents/devops.toml` | `.agents/skills/devops-*/` |

- As skills ficam ao lado do agente, nas pastas que cada ferramenta lê. Os links da ficha gerada
  já apontam para lá a partir da raiz do projeto; não mova uma sem a outra.
- Para todos os projetos de uma vez, instale na pasta pessoal: `python tools/instalar.py ~ --plataforma ambas`
  (`~/.claude/agents/`, `~/.claude/skills/`, `~/.codex/agents/`, `~/.agents/skills/`).
- No Codex, os agentes de `.codex/agents/` só carregam em projeto marcado como confiável
  (`trust_level = "trusted"` no `~/.codex/config.toml`, que o Codex pergunta na primeira abertura).
- Comite as pastas instaladas se o time inteiro deve ter o agente.

**Atualizar:** `git -C ../agentes/devops-agent pull` e rode o mesmo comando de instalação. Ele
sobrescreve o que instalou antes, apaga o que saiu do pacote e para, sem mudar nada, se achar um
arquivo de mesmo nome com outro conteúdo que não veio daqui (edição local ou outro repositório);
`--forcar` sobrescreve. A lista do que foi instalado fica em `.claude/.mandasteam/devops-agent.json`
e `.codex/.mandasteam/devops-agent.json`.

## Rodar só este agente

**Claude Code**, na sessão do projeto:

```text
Use o subagente devops para auditar se a branch main exige revisão de PR e o check verify. Modo auditoria, não altere nada.
```

Ou com `@"devops (agent)"`, ou a sessão inteira como o agente: `claude --agent devops`.

**Codex**, na sessão do projeto:

```text
Crie um subagente do tipo devops e peça a ele: auditar se a branch main exige revisão de PR e o check verify. Modo auditoria, não altere nada.
```

O Codex cria o subagente com a ferramenta `spawn_agent` e o papel `devops`; peça pelo nome do papel.

### Chamada de um orquestrador

A entrada e a saída são as da [ficha](agents/devops.md#entrada). Diga que a chamada é de
orquestrador: sem isso o agente responde em prosa, como num chat.

```bash
ENTRADA='{"tarefa":"Diagnostique por que o job test falha na main. Modo auditoria.","repositorio":".","referencia":"main","contexto":"Execução 1234 falhou com exit 1 no passo npm test."}'

claude -p --agent devops --output-format json \
  "Chamada de orquestrador: responda só com o objeto JSON da seção Saída da sua ficha. Entrada: $ENTRADA" \
  | jq -r .result > saida.json

codex exec --output-last-message saida.json \
  "Crie um subagente do tipo devops e repasse a entrada abaixo. Devolva só o JSON que ele responder, sem texto. Entrada: $ENTRADA"
```

Saída esperada:

```json
{
  "status": "ok",
  "resultado": {"resumo": "O job test falha porque ...", "acoes": []},
  "evidencias": ["execução 1234: npm test → exit 1, trecho ..."],
  "pendencias": ["corrigir o teste X — equipe de aplicação"],
  "destino": null
}
```

O orquestrador valida o JSON, segue pelo `status` e, em `fora_de_escopo` ou `escalar`, manda a
pendência a quem está em `destino`.

## Fluxo do time, cada agente no seu contexto

O ganho do time vem da independência: quem verifica não escreveu o código e quem aceita não fez a
entrega. Por isso cada papel roda como um agente separado, com o próprio contexto, e só o
orquestrador vê o conjunto. Instale cada agente a partir do próprio repositório no mesmo projeto:

```bash
for repo in devops-agent frontend-autoral frontend-code qa-agent; do
  git clone https://github.com/mandasTeam/$repo ../agentes/$repo
done
python ../agentes/devops-agent/tools/instalar.py . --plataforma ambas
python ../agentes/frontend-autoral/tools/instalar.py . --plataforma ambas --agente frontend-autoral
python ../agentes/frontend-code/tools/instalar.py . --plataforma ambas
python ../agentes/qa-agent/tools/instalar.py . --plataforma ambas
```

O `frontend-code` existe em dois repositórios com fichas diferentes; o comando acima instala o do
repositório próprio e só o `frontend-autoral` do outro. Se os dois tentarem pôr o mesmo arquivo, o
instalador para sem sobrescrever. O `product-owner` ainda não tem instalador: copie a ficha e as
skills `po-*` à mão nas mesmas pastas (`.claude/agents/`, `.claude/skills/`, `.codex/agents/`,
`.agents/skills/`) até o repositório dele ganhar os adaptadores.

O orquestrador é a sessão principal do Claude Code ou do Codex (ou um script com `claude -p` /
`codex exec`). Ele não faz o trabalho dos agentes: monta a entrada de cada um, chama, valida o JSON
de saída e decide o próximo passo pelo `status` e pelo `destino`.

| Etapa | Agente | Recebe | Devolve | Próximo passo |
| --- | --- | --- | --- | --- |
| 1 | `product-owner` | pedido do solicitante | especificação com requisitos e critérios de aceite | aprovada → 2 |
| 2 | `devops` | especificação, repositório, referência | ambiente, branch, CI e gates prontos; pendências | `ok` → 3 |
| 3a | `frontend-autoral` | tarefa visual, conteúdo real | `DESIGN.md`, interface, screenshots, portão | `destino: frontend-code` → 3b |
| 3b | `frontend-code` | `approved_spec`, `ownership`, `design_contract` | diff por arquivo, `checks`, `requirements` | `ok`/`parcial` → 4 |
| 4 | `qa` | `approved_spec`, `project`, `ownership.test_paths`, handoffs da etapa 3 | veredito por critério e gate | `reprovado` → volta a 3b com `rodada + 1`; `aprovado` → 5 |
| 5 | `product-owner` | especificação + relatório do QA | aceite ou recusa por critério | fim, ou nova rodada |

As linhas do `product-owner` não foram conferidas com a ficha dele nesta revisão (o repositório não
estava acessível); confira o contrato em [product-owner](https://github.com/mandasTeam/product-owner).

Regras do orquestrador:

- Uma chamada nova por etapa, sem reaproveitar a conversa de outro agente. No Claude Code, cada
  subagente já roda em contexto próprio; com `claude -p`/`codex exec`, cada comando é um processo.
- Diga sempre que a chamada é de orquestrador e peça só o JSON da seção Saída: sem isso, as fichas
  respondem em prosa, porque o mesmo agente atende pessoas em chat.
- Passe adiante só os campos do contrato. O QA não recebe a conversa do frontend-code, só o handoff.
- O QA não lembra de rodadas anteriores: o orquestrador manda `rodada`, `max_rodadas` e `historico`.
- `escalar` e `destino: humano` param o fluxo até uma pessoa decidir.

Lacunas conhecidas entre os contratos (abertas para decisão, não resolvidas aqui): as fichas do QA e
do frontend-code tratam o DevOps como orquestrador, mas a ficha do DevOps não descreve distribuir
tarefas; o QA espera o handoff do frontend-code com `agent` e estados `completed/partial`, e a ficha
atual do frontend-code devolve o envelope com `status: ok | parcial` e sem `agent`. Até a decisão, o
orquestrador acrescenta `"agent": "frontend-code"` ao handoff que repassa ao QA e trata `ok` como
`completed` e `parcial` como `partial`.
