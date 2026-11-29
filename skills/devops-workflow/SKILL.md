---
name: devops-workflow
description: "Use para padronizar branches, commits, PRs e setup. Audite revisões, checks obrigatórios e merge quando o time quer aplicar uma convenção de desenvolvimento ou verificar onde ela é exigida."
---

# Workflow de desenvolvimento

## Quando usar

Audite ou implemente convenções de contribuição. Use a skill de CI/CD para ajustes na execução dos checks.

## Procedimento

Use as políticas vigentes do time como entrada. Consulte as instruções do projeto, o guia de contribuição, os comandos locais e as regras efetivas da plataforma para as branches relevantes.

1. Identifique a regra, quem ela abrange e onde deveria ser aplicada. Inclua setup reproduzível, versões de ferramentas e dependências quando o pedido envolver onboarding ou diferença entre execução local e CI.
   Pronto quando a fonte, o alvo e o responsável pela regra estiverem registrados.
2. Compare a regra escrita com o controle observável. Verifique, conforme o pedido, revisão mínima, revisão por responsáveis, proteção de branches, nomes dos checks, permissões de bypass e condições de merge. Marque como pendente todo controle remoto que o acesso atual não permite consultar.
   Pronto quando houver a configuração efetiva ou uma pendência de acesso para cada controle.
3. Registre cada regra como aplicada, com lacuna ou pendente. Cite a fonte de cada estado. Se houver conflito entre regras, indique a decisão que precisa do responsável pelo fluxo.
   Pronto quando cada regra tiver estado, evidência e impacto.
4. Para uma implementação autorizada, reutilize scripts e verificações do projeto. Configure o controle acordado por meio da CI ou da plataforma. Para mudança remota sensível, confirme a aprovação do responsável.
   Pronto quando o diff ou o plano corresponder à regra aprovada.
5. Quando houver ambiente seguro, verifique um PR ou execução que deve passar e outro que deve bloquear. Confirme o efeito na branch alvo e a correspondência entre os nomes dos jobs publicados e os checks obrigatórios.
   Pronto quando os cenários demonstrarem o efeito esperado ou a verificação estiver marcada como pendente.

## Verificação

Entregue o estado de cada regra com a fonte que o confirma, o impacto das lacunas e o responsável por fechá-las. Registre os cenários de aceitação e de bloqueio para cada controle alterado.
