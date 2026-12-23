# API REST e contratos

O contrato gerado pela aplicação está em [openapi.json](openapi.json). Com servidor iniciado, Swagger em http://127.0.0.1:8000/docs. Usar Authorization: Bearer <token> onde exigido. Valores monetários em centavos.

| Método e rota | Acesso | Entrada / exemplo | Sucesso |
|---|---|---|---|
| GET / | Público | Sem parâmetros | 200, status da API |
| POST /usuarios | Público | nome, email, senha | 201, id, nome, email, perfil CLIENTE |
| POST /auth/login | Público | email, senha | 200, access_token, token_type, expires_in, perfil |
| GET /usuarios/me | Autenticado | Bearer token | 200, id, nome, email, perfil |
| POST /unidades | ADMIN/GERENTE | nome, endereco | 201, id e dados da unidade |
| GET /unidades | Público | Sem parâmetros | 200, lista de unidades |
| POST /produtos | ADMIN/GERENTE | nome, descricao, preco_centavos, ativo | 201, id e dados |
| GET /produtos | Público | query unidade_id opcional | 200, lista de produtos ativos; com filtro, inclui quantidade |
| POST /estoque/movimentar | ADMIN/GERENTE | unidade_id, produto_id, quantidade, tipo ENTRADA/SAIDA | 200, ids e saldo |
| GET /estoque/{unidade_id} | ADMIN/GERENTE | id da unidade no path | 200, lista de produtos e quantidades |
| POST /pedidos | Autenticado | unidade_id, canalPedido, itens | 201, id, canalPedido, status, total_centavos |
| GET /pedidos | Autenticado | query canalPedido opcional | 200, lista; cliente apenas seus pedidos |
| PATCH /pedidos/{pedido_id}/cancelar | Autenticado | id no path; pedido pendente | 200, pedido_id, status CANCELADO |
| POST /pagamentos/{pedido_id} | Autenticado | resultado APROVADO/RECUSADO | 201, pedido_id, pagamento, status_pedido, valor_centavos |
| GET /auditoria | ADMIN/GERENTE | Bearer token | 200, lista de eventos |

## Exemplos de contrato

Os identificadores abaixo são ilustrativos e devem corresponder aos cadastros no banco de teste.

```json
{"nome":"Cliente teste","email":"cliente@teste.local","senha":"<senha-local>"}
```

```json
{"nome":"Cuscuz nordestino","descricao":"Produto teste","preco_centavos":1490,"ativo":true}
```

```json
{"unidade_id":1,"produto_id":1,"quantidade":10,"tipo":"ENTRADA"}
```

Pedido:

```json
{"unidade_id":1,"canalPedido":"APP","itens":[{"produto_id":1,"quantidade":2}]}
```

Resposta de criação (201):

```json
{"id":1,"canalPedido":"APP","status":"PENDENTE","total_centavos":2980}
```

Pagamento:

```json
{"resultado":"APROVADO"}
```

Resposta (201):

```json
{"pedido_id":1,"pagamento":"APROVADO","status_pedido":"CONFIRMADO","valor_centavos":2980}
```

## Erros

- 401: credenciais inválidas ou ausência/invalidade do token.
- 403: perfil sem permissão ou pedido de outro cliente.
- 404: unidade/produto/pedido inexistente nas operações que os validam.
- 409: email já cadastrado, saldo insuficiente ou pedido já processado.
- 422: dados inválidos ou campo obrigatório ausente.

Exemplo de erro:
```json
{"erro":"Estoque insuficiente","status":409}
```

A validação Pydantic acrescenta a lista campos ao erro 422. A coleção Postman e o script Python documentam a sequência reproduzível de chamadas. Paginação e CRUD administrativo completo não estão implementados nesta versão.
