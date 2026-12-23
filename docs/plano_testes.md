# Plano de testes do fluxo A

Execução observada no ambiente local em 23/12/2026: 21 de 21 cenários aprovados no script Python tests/teste_fluxo.py, após correção da senha do administrador. Os resultados completos estão em [resultados_testes.json](resultados_testes.json). A coleção [Postman](Raizes_do_Nordeste.postman_collection.json) replica os cenários, mas sua execução própria ainda deve ser conferida.

| ID | Cenário | Endpoint | Precondição / entrada | Esperado e observado |
|---|---|---|---|---|
| T01 | Login admin | POST /auth/login | Admin cadastrado; credenciais válidas | 200 |
| T02 | Cadastro cliente | POST /usuarios | Email fictício novo, senha válida | 201 |
| T03 | Login cliente | POST /auth/login | Cliente cadastrado | 200 |
| T04 | Sem token | GET /pedidos | Ausência de token | 401 |
| T05 | Sem permissão | POST /unidades | Token CLIENTE, dados válidos | 403 |
| T06 | Cadastro unidade | POST /unidades | Token ADMIN e dados válidos | 201 |
| T07 | Cadastro produto | POST /produtos | Token ADMIN e preço 1490 centavos | 201 |
| T08 | Entrada estoque | POST /estoque/movimentar | Unidade/produto existentes; 10 unidades | 200; saldo 10 |
| T09 | Cardápio | GET /produtos | Filtro unidade_id | 200; produto encontrado |
| T10 | Sem canal | POST /pedidos | Cliente; itens válidos, canal ausente | 422 |
| T11 | Quantidade inválida | POST /pedidos | Cliente; quantidade zero | 422 |
| T12 | Produto inexistente | POST /pedidos | Cliente; identificador inexistente | 404 |
| T13 | Estoque insuficiente | POST /pedidos | Cliente; 99 unidades solicitadas | 409 |
| T14 | Criação pedido | POST /pedidos | Canal APP, 2 unidades de 1490 centavos | 201; total 2980 |
| T15 | Consulta canal | GET /pedidos | Cliente; canalPedido=APP | 200; pedido encontrado |
| T16 | Pagamento aprovado | POST /pagamentos/{id} | Pedido pendente; APROVADO | 201; CONFIRMADO |
| T17 | Saldo | GET /estoque/{id} | Admin; após pagamento | 200; saldo 8 |
| T18 | Duplicidade | POST /pagamentos/{id} | Pedido confirmado | 409 |
| T19 | Pedido para recusa | POST /pedidos | Cliente; canal TOTEM, 1 unidade | 201 |
| T20 | Recusa | POST /pagamentos/{id} | Pedido pendente; RECUSADO | 201; CANCELADO |
| T21 | Auditoria | GET /auditoria | Admin; pagamento registrado | 200; evento encontrado |

Os 14 cenários de operações esperadas e 7 cenários de rejeição HTTP foram aprovados. T20 testa um resultado de negócio negativo sem erro HTTP, pois a recusa é registrada com sucesso. Não se presume validação de funcionalidades fora dos cenários executados.
