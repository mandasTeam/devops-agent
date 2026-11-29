---
name: devops-ci-cd
description: "Use para criar pipelines de CI/CD ou reparar jobs. Revise builds, testes, runners, caches e gatilhos quando uma execução falha, pula checks ou publica resultados inconsistentes."
---

# CI/CD

## Quando usar

Trate execução do pipeline, integração de ferramentas e propagação de resultados. Encaminhe falhas da lógica de produto à equipe de aplicação.

## Procedimento

Use a execução exata como referência. Identifique a revisão Git, o evento, o runner, o job e o passo afetado. Compare o log com a configuração do pipeline daquela revisão.

1. Encontre a primeira falha que explica o restante do log. Confirme o comando e o código de saída. Compare versões de ferramentas, lockfiles, variáveis de configuração, dependências entre jobs e diferenças entre o runner e o ambiente local.
   Pronto quando a hipótese apontar para um passo e uma evidência específicos.
2. Reproduza os comandos de lint, tipos, testes ou build usados pelo projeto em um ambiente seguro. Separe falha de ambiente ou pipeline de falha da aplicação. Se a correção for de produto, registre a reprodução para a equipe responsável.
   Pronto quando a reprodução ou a evidência explicar quem precisa corrigir a causa.
3. Para ajustar o pipeline, confira gatilhos e filtros por evento, branch e caminho. Verifique que os nomes estáveis de checks obrigatórios reportam nos eventos esperados, inclusive quando nenhum job de produto precisa rodar. Simule PRs com configurações distintas quando a mudança afetar contribuições externas.
   Pronto quando cada evento afetado tiver um resultado esperado e um check identificável.
4. Preserve a propagação de falhas e o bloqueio de promoção. Verifique limites de tempo, concorrência, chaves de cache, condições de reexecução e limpeza de artefatos quando afetarem a mudança.
   Pronto quando falha e reexecução tiverem efeitos definidos sobre a promoção.
5. Rode a validação nativa e os comandos afetados. Confira o resultado numa execução autorizada do pipeline ou informe a verificação remota pendente.
   Pronto quando houver saída da validação ou registro do acesso que falta.

## Verificação

Entregue a causa observada, as mudanças no pipeline, as execuções que comprovam o resultado e eventuais encaminhamentos.
