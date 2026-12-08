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

> Num projeto com o fluxo do time ligado (`--fluxo-do-time`), a guarda só deixa criar subagente pelo
> caminho product-owner → devops → executores. Para rodar este agente sozinho ali, use
> `claude --agent devops` (a sessão inteira vira o agente) ou um projeto sem a guarda; o pedido
> "crie um subagente do tipo devops" só passa quando vem de quem pode chamá-lo.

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

Com o pacote do product-owner, a entrada leva `pacote` (o markdown do "Pacote de escopo" da ficha
do PO) e a saída traz `resultado.atribuicoes` (uma linha por chamada a executor) e
`resultado.mensagem` com o relatório ao PO, `destino: "product-owner"`:

```json
{
  "status": "ok",
  "resultado": {
    "resumo": "P1 executado: T1 implementada pelo frontend-code e aprovada pelo qa na rodada 1.",
    "acoes": ["branch e CI conferidas"],
    "atribuicoes": [
      {"tarefa": "T1", "agente": "frontend-code", "status": "ok", "rodada": 1},
      {"tarefa": "T1", "agente": "qa", "status": "ok", "rodada": 1}
    ],
    "mensagem": "# Relatório · Pacote P1 v1\nDe: DevOps · Para: PO · Tipo: entrega\n..."
  },
  "evidencias": ["qa: npx vitest run → exit 0, Tests 3 passed (3)"],
  "pendencias": [],
  "destino": "product-owner"
}
```

## Fluxo do time, cada agente no seu contexto

O fluxo começa no **product-owner**, que fecha o escopo (o MVP) e manda o pacote ao **devops**. O
devops é o único que atribui tarefas aos executores (**frontend-autoral**, **frontend-code**,
**qa**) e devolve ao PO o relatório, que o PO aceita ou devolve. Cada agente roda no próprio
contexto: quem verifica não escreveu o código e quem aceita não fez a entrega.

```text
pessoa ─▶ product-owner ──pacote──▶ devops ──tarefa──▶ frontend-autoral
              ▲                       │    ──tarefa──▶ frontend-code
              └──────relatório────────┘    ──handoff─▶ qa (verifica o que o frontend-code fez)
```

### Instalar o time num projeto

```bash
for repo in product-owner devops-agent frontend-autoral frontend-code qa-agent; do
  git clone https://github.com/mandasTeam/$repo ../agentes/$repo
done
for repo in product-owner frontend-autoral frontend-code qa-agent; do
  python ../agentes/$repo/tools/instalar.py . --plataforma ambas
done
python ../agentes/devops-agent/tools/instalar.py . --plataforma ambas --fluxo-do-time
```

### Como o caminho é garantido

`--fluxo-do-time` instala uma guarda (`guarda_delegacao.py`, do devops-agent) como hook
`PreToolUse` na criação de subagentes. Ela lê quem chama e quem seria criado e nega, antes de o
subagente existir, qualquer par fora de `fluxo.json`. Em erro, ela nega (falha fechada).

| Quem chama | Pode criar |
| --- | --- |
| sessão principal sem agente | só `product-owner` |
| `product-owner` | só `devops` |
| `devops` | só `frontend-autoral`, `frontend-code`, `qa` |
| qualquer outro | ninguém |

- **Claude Code:** o instalador põe em `.claude/settings.json` o hook na ferramenta `Agent`,
  `"agent": "product-owner"` (toda sessão do projeto começa como o PO) e
  `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=2` (PO → devops → executor; o executor não cria ninguém).
  Conferido no Claude Code 2.1.339: product-owner → qa, devops → product-owner e qa → devops foram
  negados pela guarda; product-owner → devops e devops → qa passaram.
- **Codex:** o instalador põe o hook na ferramenta `spawn_agent` em `.codex/hooks.json` e
  `[agents] max_depth = 3` em `.codex/config.toml` (sessão principal → PO → devops → executor). O
  Codex só roda hook de projeto depois que você o aprova: aprove o `guarda_delegacao.py` na
  primeira abertura. Formato conferido no código-fonte do Codex, **não executado** (o CLI do Codex
  não pôde ser instalado na sessão de validação).
- As skills instaladas só entram pelo agente dono delas: no Claude Code o `SKILL.md` instalado
  ganha `disable-model-invocation: true`, e no Codex a skill ganha `agents/openai.yaml` com
  `allow_implicit_invocation: false`. A sessão principal não carrega a skill do QA e "vira" o QA.

A guarda controla quem delega para quem; ela não impede uma sessão de editar arquivos por conta
própria. Por isso a sessão principal é o próprio PO, cuja ficha manda código, CI e deploy ao devops.

### Usar

**Claude Code:** abra o projeto (`claude`) e fale com o PO, que já é a sessão:

```text
Quero que o cardápio filtre os itens por categoria. Monte o MVP, mande ao devops e faça o aceite.
```

**Codex:** abra o projeto (`codex`) e peça à sessão para criar o PO:

```text
Crie um subagente do tipo product-owner e passe a ele: quero que o cardápio filtre os itens por categoria. Monte o MVP, mande ao devops e faça o aceite.
```

### Contratos entre os agentes

- PO → devops: o "Pacote de escopo" da ficha do PO, no campo `pacote` da entrada do devops.
- devops → frontend-code: a atribuição da ficha do frontend-code (`task_id` = T#, `approved_spec`
  com os critérios literais do pacote, `ownership`).
- devops → qa: a entrada da ficha do qa; o devops converte o handoff do frontend-code (acrescenta
  `"agent": "frontend-code"`, mapeia `ok` → `completed` e `parcial` → `partial`).
- devops → PO: o "Relatório" da ficha do PO em `resultado.mensagem`, com `destino: "product-owner"`.
- Toda chamada entre agentes leva o aviso "Chamada de orquestrador: responda só com o objeto JSON
  da seção Saída da sua ficha".
