# Modelagem de dados

O banco SQLite persistente utiliza nove tabelas. Valores monetários são armazenados em centavos inteiros. Os diagramas representam as tabelas implantadas no banco do protótipo.

![DER](diagrama_der.png)

| Tabela | Chave primária | Relacionamentos e restrições |
|---|---|---|
| usuarios | id | email único; senha_hash; perfil |
| unidades | id | nome e endereço obrigatórios |
| produtos | id | preco_centavos > 0; ativo 0 ou 1 |
| estoque | unidade_id + produto_id | FK unidades e produtos; quantidade >= 0 |
| pedidos | id | FK cliente_id (opcional no esquema) e unidade_id; canalPedido obrigatório; total >= 0 |
| itens_pedido | id | FK pedido_id e produto_id; quantidade > 0 |
| pagamentos | id | FK pedido_id único; valor > 0; um registro por pedido |
| sessoes | token_hash | FK usuario_id; validade em timestamp |
| auditoria | id | FK usuario_id; ação, identificador opcional e data |

A API exige usuário autenticado para criar pedidos. O canalPedido aceita APP, TOTEM, BALCAO, PICKUP e WEB. O estoque só é debitado após aprovação do pagamento mock; a transação de pagamento verifica disponibilidade novamente. Um pedido cancelado ou confirmado não pode ser pago outra vez.
