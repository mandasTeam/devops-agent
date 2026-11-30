<p align="center">
  <a href="agents/devops.md"><img src="assets/devops-agent.svg" width="100%" alt="DevOps Agent da mandasTeam. Agente em Markdown com seis skills para workflow, CI/CD, releases, infraestrutura, segurança operacional e observabilidade. Abra a ficha para consultar o contrato de entrada e saída."></a>
</p>

Clone o repositório, use a [ficha DevOps](agents/devops.md) como instrução do agente e disponibilize a pasta [skills/](skills/) ao assistente. Ao copiar a instalação, mantenha `agents/` e `skills/` lado a lado. Em um chat de texto, envie a ficha, o conteúdo da skill indicada e os dados da tarefa.

Por exemplo, para investigar um build, envie a [skill de CI/CD](skills/devops-ci-cd/SKILL.md), a referência do commit e o log da execução. O agente devolve a causa que o log permite verificar e as checagens pendentes. Orquestradores recebem esse resultado em JSON.

A ficha segue o método de autoria da organização. Os casos simulados cobrem diagnóstico, falha de ferramenta, encaminhamento e aprovação operacional. [Agent Author](https://github.com/mandasTeam/agent-author) · [Casos de avaliação](evals/casos.json)

Referências das práticas de DevOps e revisão defensiva. [Jeffallan Claude Skills](https://github.com/jeffallan/claude-skills) · [Superpowers](https://github.com/obra/superpowers) · [Trail of Bits Skills](https://github.com/trailofbits/skills)
