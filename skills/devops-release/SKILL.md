---
name: devops-release
description: "Use para preparar releases, deploy ou rollback. Verifique promoção de artefatos, prontidão de staging ou produção, gates e saúde após a mudança."
---

# Releases e deploy

## Quando usar

Planeje ou verifique a entrega de uma versão a um ambiente. Use a skill de infraestrutura para mudanças nos recursos que hospedam a versão.

## Procedimento

Identifique a versão, o commit, o artefato e o ambiente alvo. Confirme a rastreabilidade pelo identificador do build ou digest disponível.

1. Confira que o artefato validado é o que será promovido entre ambientes. Verifique resultados de build e testes, dependências, configuração, secrets referenciados e aprovações exigidas.
   Pronto quando versão, artefato e resultado dos gates forem rastreáveis.
2. Defina a condição de sucesso com sinais observáveis do serviço e defina o ponto de interrupção. Use os health checks, smoke tests, SLOs e mecanismos de promoção já adotados.
   Pronto quando cada critério tiver um sinal, um limiar ou um resultado esperado.
3. Prepare a reversão para uma versão conhecida. Confirme com o responsável por dados a compatibilidade das migrações, a existência de backup e o procedimento de recuperação, quando a mudança afetar estado persistente.
   Pronto quando a versão de recuperação e os pré-requisitos de dados estiverem confirmados.
4. Execute deploy ou rollback dentro da autorização e dos gates aplicáveis. Com aprovação obrigatória pendente, informe o ambiente, a versão e o responsável pelo gate. Preserve o estado atual enquanto prepara as verificações.
   Pronto quando houver execução rastreável ou escalonamento para aprovação.
5. Após a execução, confirme a versão efetiva e os sinais de saúde na janela definida. Quando falhar, registre o impacto e siga o procedimento de mitigação aprovado ou escale ao responsável.
   Pronto quando houver um resultado de saúde para a versão efetiva ou uma ação de mitigação registrada.

## Verificação

Entregue versão e ambiente, resultado dos gates, saúde observada e estado da reversão ou da aprovação pendente.
