# Casos de uso e fluxo principal

![Casos de uso](diagrama_casos_de_uso.png)

**Atores do recorte implementado:** cliente autenticado; administrador/gerente; simulador de pagamento interno. Atendimento de balcão, totem e pickup são identificados pelo canal do pedido. Cozinha, perfil específico de atendente e gateway externo são propostas de evolução, sem integração externa real.

## Fluxo A — Pedido com pagamento mock

- Pré-condições: cliente autenticado; unidade e produto ativo existentes; estoque suficiente.
- Fluxo principal: criar pedido com canal válido e itens com quantidade positiva; calcular total; registrar pedido pendente; simular aprovação; revalidar e baixar estoque; registrar pagamento e confirmar pedido.
- Pós-condições: pedido confirmado, estoque reduzido, registro de pagamento associado e registro de auditoria.
- Alternativas: canal ausente ou quantidade inválida (422); unidade/produto inexistente (404); estoque insuficiente (409); acesso sem token (401); perfil sem autorização (403).
- Pagamento recusado: registra recusa e cancela pedido sem debitar estoque.
- Repetição de pagamento: conflito 409; não cria segundo pagamento.
- Fidelização (proposta): registro de consentimento, pontos por compras confirmadas e resgate conforme saldo. Promoções (proposta): regras de elegibilidade, faixa temporal e não cumulatividade conforme política comercial. Não implementadas.
