# Diagrama de classes e modelos de entrada

![Classes](diagrama_classes.png)

Os modelos Pydantic da pasta domain validam os contratos de entrada, e a camada application implementa serviços como funções, não classes de entidade ORM. ItemPedido é componente de PedidoCriar; CanalPedido restringe o canal de origem. Os identificadores relacionam dados nas tabelas representadas no DER.
