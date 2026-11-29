# Agente DevOps para Codex

O agente `devops` ajuda o time a aplicar e verificar seus padrões de desenvolvimento e entrega. Ele identifica as convenções, ferramentas e ambientes do projeto antes de propor ou executar mudanças.

- **Workflow e CI** — verifica regras de branches, revisão, merge e checks obrigatórios. Diagnostica falhas e mantém os comandos locais alinhados com o pipeline.
- **Entrega e infraestrutura** — cuida de builds, artefatos, releases, deploys, rollback, ambientes e infraestrutura como código.
- **Operação** — cobre segurança defensiva dos pipelines, observabilidade, resposta a incidentes e recuperação. Encaminha alterações na aplicação à equipe responsável.

## Instalação e uso

Copie o [arquivo do agente](.codex/agents/devops.toml) para `.codex/agents/devops.toml` na raiz do projeto que o receberá. Abra o projeto no Codex, autorize a configuração do projeto se solicitado e peça que ele use `devops` para uma tarefa específica. [Documentação do Codex sobre agentes personalizados](https://developers.openai.com/codex/subagents)

> Use o agente devops para auditar o fluxo de PRs. Compare as regras de contribuição com os checks obrigatórios e mostre as divergências com evidências.

> Use o agente devops para diagnosticar a falha na CI desta branch e corrigir o pipeline. Encaminhe ao time de aplicação qualquer falha que exija mudança em código de produto.

> Use o agente devops para verificar se o release está pronto para staging. Confira a versão do artefato, os gates, os smoke tests e o plano de rollback.

O agente herda as permissões da sessão do Codex. A aplicação contínua das regras depende dos checks obrigatórios, proteções e aprovações configurados no repositório e na plataforma de deploy. [Documentação do Codex sobre permissões de agentes](https://developers.openai.com/codex/subagents)

Ao auditar uma regra, o agente indica onde ela é aplicada, quais verificações confirmam o controle e onde há lacunas. Quando solicitado a implementar a regra, valida tanto o caminho que deve passar quanto o que deve bloquear, quando houver um ambiente seguro para os testes.

## Referências

O processo de autoria usa as orientações do Skill Author para delimitar o papel, definir critérios de aceitação e descrever os encaminhamentos. A cobertura de DevOps, a verificação antes da conclusão e a segurança defensiva da cadeia de fornecimento seguem as referências abaixo. [Skill Author](https://github.com/felvieira/claude-skills-fv/blob/main/skills/35-skill-author/SKILL.md), [Jeffallan Claude Skills](https://github.com/jeffallan/claude-skills), [Superpowers](https://github.com/obra/superpowers), [Trail of Bits Skills](https://github.com/trailofbits/skills)
