from enum import Enum
from typing import Literal
from pydantic import BaseModel, Field


class CanalPedido(str, Enum):
    APP = "APP"
    TOTEM = "TOTEM"
    BALCAO = "BALCAO"
    PICKUP = "PICKUP"
    WEB = "WEB"


class UsuarioCriar(BaseModel):
    nome: str = Field(min_length=2, max_length=100)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    senha: str = Field(min_length=8, max_length=128)


class Login(BaseModel):
    email: str
    senha: str


class UnidadeCriar(BaseModel):
    nome: str = Field(min_length=1)
    endereco: str = Field(min_length=1)


class ProdutoCriar(BaseModel):
    nome: str = Field(min_length=1)
    descricao: str = ""
    preco_centavos: int = Field(gt=0)
    ativo: bool = True


class EstoqueMovimentar(BaseModel):
    unidade_id: int = Field(gt=0)
    produto_id: int = Field(gt=0)
    quantidade: int = Field(gt=0)
    tipo: Literal["ENTRADA", "SAIDA"]


class ItemPedido(BaseModel):
    produto_id: int = Field(gt=0)
    quantidade: int = Field(gt=0)


class PedidoCriar(BaseModel):
    unidade_id: int = Field(gt=0)
    canalPedido: CanalPedido
    itens: list[ItemPedido] = Field(min_length=1)


class PagamentoCriar(BaseModel):
    resultado: Literal["APROVADO", "RECUSADO"]