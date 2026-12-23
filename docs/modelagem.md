\# Raízes do Nordeste – Modelagem de Dados



\## 1. Objetivo

Organizar os dados necessários à gestão de pedidos,

produtos, unidades, estoque e pagamentos simulados.



\## 2. Entidades candidatas

\- Clientes

\- Unidades

\- Produtos

\- Estoque

\- Pedidos

\- Itens do pedido

\- Pagamentos

\- Usuários



\## 3. Modelagem a definir

\- Atributos das entidades

\- Chaves primárias e estrangeiras

\- Relacionamentos e cardinalidades

\- Regras de negócio

\- Diagrama entidade-relacionamento (DER)



\## 4. Fluxo prioritário

Registro do pedido, validação dos dados,

pagamento simulado e atualização do status.





\## 5. Conceitos para elaboracao do DER



PK - Chave primaria: identifica cada registro.



FK - Chave estrangeira: relaciona registros de

entidades diferentes.



Cardinalidade 1:N - Um registro pode estar

relacionado a varios registros de outra entidade.



\## 6. Relacionamentos iniciais para analise



\- Unidade e Estoque.

\- Estoque e Produto.

\- Unidade e Pedido.

\- Pedido e Item do Pedido.

\- Produto e Item do Pedido.

\- Pedido e Pagamento.



\## 7. Conferencia da modelagem



\- Identificar as chaves primarias e estrangeiras.

\- Definir os atributos de cada entidade.

\- Validar as cardinalidades.

\- Verificar as restricoes de integridade.

\- Considerar o canal de origem de cada pedido.





\## 8. Esquema conceitual preliminar



```mermaid

erDiagram

&#x20;   UNIDADE ||--o{ ESTOQUE : possui

&#x20;   PRODUTO ||--o{ ESTOQUE : compoe

&#x20;   UNIDADE ||--o{ PEDIDO : recebe

&#x20;   PEDIDO ||--|{ ITEM\_PEDIDO : contem

&#x20;   PRODUTO ||--o{ ITEM\_PEDIDO : integra

```



Esquema parcial para estudo dos relacionamentos.

Os atributos, as chaves e as demais entidades

deverao ser validados na modelagem definitiva.







## 9. Dicionario de dados preliminar

### Produto - campos do catalogo demonstrativo

| Campo | Tipo | Finalidade |
|---|---|---|
| id | INTEGER | Identificador do produto |
| nome | TEXT | Nome do produto |
| descricao | TEXT | Descricao do produto |
| preco | DECIMAL | Valor de comercializacao |
| ativo | BOOLEAN | Situacao do cadastro |

Observacao: no exemplo SQLite executado, o preco
foi armazenado como texto e convertido para Decimal
na validacao em Python.

### Canal de atendimento - requisito obrigatorio

O roteiro determina o registro do campo canalPedido.

Valores previstos:
- APP
- TOTEM
- BALCAO
- PICKUP
- WEB

O campo deve permitir identificar a origem do pedido
e possibilitar consultas filtradas por canal.