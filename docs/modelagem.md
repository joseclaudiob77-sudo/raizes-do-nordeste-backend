# Raízes do Nordeste – Modelagem de Dados

## 1. Objetivo

Organizar os dados necessários à gestão de pedidos, produtos, unidades, estoque e pagamentos simulados.

## 2. Entidades candidatas

- Clientes
- Unidades
- Produtos
- Estoque
- Pedidos
- Itens do pedido
- Pagamentos
- Usuários

## 3. Modelagem a definir

- Atributos das entidades
- Chaves primárias e estrangeiras
- Relacionamentos e cardinalidades
- Regras de negócio
- Diagrama Entidade-Relacionamento (DER)

## 4. Fluxo prioritário

Registro do pedido, validação dos dados, pagamento simulado e atualização do status.

## 5. Conceitos de modelagem

- PK: chave primária.
- FK: chave estrangeira.
- 1:N: relacionamento de um para muitos.

## 6. Relacionamentos iniciais para análise

- Unidade e Estoque.
- Estoque e Produto.
- Unidade e Pedido.
- Pedido e Item do Pedido.
- Produto e Item do Pedido.
- Pedido e Pagamento.

## 7. Conferência da modelagem

- Identificar chaves primárias e estrangeiras.
- Definir atributos das entidades.
- Validar cardinalidades.
- Verificar restrições de integridade.
- Considerar os canais de atendimento.

## 8. Esquema conceitual preliminar

```mermaid
erDiagram
UNIDADE ||--o{ ESTOQUE : possui
PRODUTO ||--o{ ESTOQUE : compoe
UNIDADE ||--o{ PEDIDO : recebe
PEDIDO ||--|{ ITEM_PEDIDO : contem
PRODUTO ||--o{ ITEM_PEDIDO : integra
```

Esquema parcial para estudo dos relacionamentos.

## 9. Dicionário de dados preliminar

### Produto - catálogo demonstrativo

| Campo | Tipo no SQLite | Finalidade |
|---|---|---|
| id | INTEGER | Identificador do produto |
| nome | TEXT | Nome do produto |
| descricao | TEXT | Descrição do produto |
| preco | TEXT | Valor comercial, validado como Decimal em Python |
| ativo | INTEGER | Situação do cadastro |

### Canal de atendimento

Valores previstos no roteiro:

- APP
- TOTEM
- BALCAO
- PICKUP
- WEB

O campo canalPedido deve identificar a origem do pedido e permitir consultas filtradas por canal.

## 10. Situação da modelagem

Material preliminar elaborado com apoio de inteligência artificial.

Os atributos, as restrições e os relacionamentos deverão ser validados na implementação definitiva.
