# Modelagem de Classes - Estudo Preliminar

## Classe Produto

Atributos:
- nome
- descricao
- preco
- ativo

## Representacao grafica

```mermaid
classDiagram
    class Produto {
        +str nome
        +str descricao
        +Decimal preco
        +bool ativo
    }
```

## Classes candidatas

- Cliente
- Usuario
- Unidade
- Estoque
- Pedido
- ItemPedido
- Pagamento

## Observacao

Modelagem preliminar para estudo e orientacao.
As classes e seus relacionamentos devem ser
validados na implementacao definitiva.