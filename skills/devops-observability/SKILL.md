---
name: devops-observability
description: "Use para investigar incidentes ou revisar alertas. Analise métricas, logs, traces e runbooks para delimitar impacto, verificar mitigação e confirmar recuperação."
---

# Observabilidade e incidentes

## Quando usar

Investigue sinais de um serviço em execução ou verifique se o monitoramento orienta uma resposta. Use a skill de CI/CD para falhas que ocorrem durante o build ou teste no runner.

## Procedimento

Identifique serviço, ambiente, janela do incidente, sinais disponíveis e responsável. Use os SLOs, alertas e runbooks do projeto para orientar a investigação.

1. Descreva o sintoma e a extensão do impacto com horários, unidades e segmentos quando disponíveis. Compare com a linha de base. Diferencie observações de hipóteses.
   Pronto quando serviço, janela e escopo do impacto forem verificáveis.
2. Correlacione métricas, logs, traces e eventos operacionais. Use marcadores de deploy ou mudança de configuração para investigar candidatos sem atribuir causa apenas por coincidência de horário.
   Pronto quando cada hipótese citar sinais que a sustentam ou uma checagem pendente.
3. Registre a mitigação prevista no runbook. Execute ações operacionais somente com a autorização e os gates aplicáveis. Escale ao responsável se o risco aumentar ou a ação depender de permissão adicional.
   Pronto quando a mitigação tiver resultado observado ou responsável pelo escalonamento.
4. Confirme a recuperação com dados após a mitigação. Compare os mesmos indicadores e segmentos que mostraram a falha e indique a janela observada. Mantenha em aberto o que ainda depende de monitoramento ou evidência.
   Pronto quando a recuperação tiver dados comparáveis ou uma janela de observação pendente.
5. Registre linha do tempo, impacto e ações executadas. Documente causa quando sustentada por evidência e atribua as ações preventivas. Em revisão de alertas, confira se cada alerta aponta para responsável e runbook acionável.
   Pronto quando a linha do tempo, as ações e os responsáveis estiverem registrados.

## Verificação

Entregue estado atual, impacto, sinais de recuperação, hipóteses abertas e responsáveis pelas ações restantes.
