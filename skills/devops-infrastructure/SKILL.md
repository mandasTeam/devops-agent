---
name: devops-infrastructure
description: "Use para revisar IaC, ambientes, backups ou drift. Avalie capacidade, custos e restauração ao provisionar recursos ou verificar o impacto de um plano de infraestrutura."
---

# Infraestrutura e ambientes

## Quando usar

Trate provisionamento, configuração, custo ou recuperação de um ambiente. Use a skill de releases para publicar uma nova versão em recursos existentes.

## Procedimento

Use o provedor, a ferramenta e a estrutura de ambientes já adotados. Identifique conta, região, projeto, estado e recursos afetados antes de gerar ou interpretar um plano.

1. Compare a configuração versionada com o estado conhecido do ambiente. Identifique alterações manuais e referências cruzadas entre ambientes. Consulte as versões instaladas e a documentação oficial quando houver dúvida de sintaxe ou comportamento.
   Pronto quando a origem da configuração e as diferenças conhecidas estiverem registradas.
2. Valide a configuração com a ferramenta do projeto. Revise o plano por criação, alteração, substituição e remoção. Verifique idempotência, concorrência de aplicação, dependências, isolamento, disponibilidade e impacto de capacidade e custo.
   Pronto quando o plano tiver escopo, efeito e risco revisados.
3. Para recursos com estado, confira backup, janela e evidência de restauração. Use os objetivos de ponto e tempo de recuperação definidos pelo time. Ao substituir ou remover recursos persistentes, condicione a aplicação à aprovação humana e à evidência de que a recuperação planejada funciona. Se faltar essa evidência, escale ao responsável pelo ambiente com a validação de restauração pendente.
   Pronto quando a recuperação estiver comprovada para a ação ou o bloqueio tiver responsável.
4. Registre o plano e a reversão. Aguarde aprovação humana antes de aplicar mudanças de alto risco. Se a aplicação for autorizada e ocorrer erro, consulte o estado atual do recurso antes de tentar outra vez.
   Pronto quando a aplicação autorizada tiver resultado rastreável ou o bloqueio estiver registrado.
5. Confirme os recursos e verificações de saúde após a aplicação. Registre qualquer drift remanescente e a evidência que depende de consulta ao provedor.
   Pronto quando a observação do alvo confirmar o plano ou identificar divergências.

## Verificação

Entregue o alvo, o resumo do plano ou da mudança, o impacto, a evidência e as pendências de aprovação ou recuperação.
