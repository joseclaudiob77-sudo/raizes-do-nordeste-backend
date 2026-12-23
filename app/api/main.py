from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, Request
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.infrastructure.banco import criar_tabelas
from app.infrastructure import seguranca
from app.application import servicos
from app.application.servicos import ErroNegocio

from app.domain.modelos import (
    UsuarioCriar,
    Login,
    UnidadeCriar,
    ProdutoCriar,
    EstoqueMovimentar,
    PedidoCriar,
    PagamentoCriar,
    CanalPedido
)


@asynccontextmanager
async def lifespan(app):
    criar_tabelas()
    seguranca.preparar_seguranca()
    yield


app = FastAPI(
    title="Raizes do Nordeste - API Back-End",
    description=(
        "API de gestao de unidades, produtos, estoque, "
        "pedidos multicanal e pagamentos simulados."
    ),
    version="1.0.0",
    lifespan=lifespan
)

bearer = HTTPBearer(auto_error=False)


@app.exception_handler(ErroNegocio)
async def tratar_erro_negocio(request: Request, exc: ErroNegocio):
    headers = {"WWW-Authenticate": "Bearer"} if exc.status == 401 else None

    return JSONResponse(
        status_code=exc.status,
        content={
            "erro": exc.mensagem,
            "status": exc.status
        },
        headers=headers
    )


@app.exception_handler(RequestValidationError)
async def tratar_validacao(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "erro": "Dados invalidos",
            "status": 422,
            "campos": [
                {"campo": list(e["loc"]), "mensagem": e["msg"]}
                for e in exc.errors()
            ]
        }
    )


@app.exception_handler(StarletteHTTPException)
async def tratar_http(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "erro": str(exc.detail),
            "status": exc.status_code
        },
        headers=exc.headers
    )


def usuario_atual(
    credenciais: HTTPAuthorizationCredentials = Depends(bearer)
):
    if credenciais is None:
        raise ErroNegocio(401, "Autenticacao necessaria")

    return seguranca.autenticar(credenciais.credentials)


def administrador(usuario=Depends(usuario_atual)):
    if usuario["perfil"] not in ("ADMIN", "GERENTE"):
        raise ErroNegocio(403, "Perfil sem permissao")

    return usuario


def filtro_cliente(usuario):
    if usuario["perfil"] == "CLIENTE":
        return usuario["id"]

    return None


@app.get("/", tags=["Sistema"])
def inicio():
    return {
        "sistema": "Raizes do Nordeste",
        "status": "API em funcionamento",
        "versao": "1.0.0"
    }


@app.post("/usuarios", status_code=201, tags=["Autenticacao"])
def cadastrar_usuario(dados: UsuarioCriar):
    return seguranca.cadastrar_usuario(dados)


@app.post("/auth/login", tags=["Autenticacao"])
def login(dados: Login):
    return seguranca.realizar_login(
        dados.email, dados.senha
    )


@app.get("/usuarios/me", tags=["Autenticacao"])
def meu_perfil(usuario=Depends(usuario_atual)):
    return usuario


@app.post("/unidades", status_code=201, tags=["Unidades"])
def cadastrar_unidade(
    dados: UnidadeCriar,
    usuario=Depends(administrador)
):
    resultado = servicos.cadastrar_unidade(dados)

    seguranca.registrar_auditoria(
        usuario["id"], "CADASTRO_UNIDADE", resultado["id"]
    )

    return resultado


@app.get("/unidades", tags=["Unidades"])
def listar_unidades():
    return servicos.listar_unidades()


@app.post("/produtos", status_code=201, tags=["Produtos"])
def cadastrar_produto(
    dados: ProdutoCriar,
    usuario=Depends(administrador)
):
    resultado = servicos.cadastrar_produto(dados)

    seguranca.registrar_auditoria(
        usuario["id"], "CADASTRO_PRODUTO", resultado["id"]
    )

    return resultado


@app.get("/produtos", tags=["Produtos"])
def listar_produtos(unidade_id: int | None = None):
    return servicos.listar_produtos(unidade_id)


@app.post("/estoque/movimentar", tags=["Estoque"])
def movimentar_estoque(
    dados: EstoqueMovimentar,
    usuario=Depends(administrador)
):
    resultado = servicos.movimentar_estoque(dados)

    seguranca.registrar_auditoria(
        usuario["id"], "MOVIMENTACAO_ESTOQUE", dados.produto_id
    )

    return resultado


@app.get("/estoque/{unidade_id}", tags=["Estoque"])
def consultar_estoque(
    unidade_id: int,
    usuario=Depends(administrador)
):
    return servicos.consultar_estoque(unidade_id)


@app.post("/pedidos", status_code=201, tags=["Pedidos"])
def criar_pedido(
    dados: PedidoCriar,
    usuario=Depends(usuario_atual)
):
    resultado = servicos.criar_pedido(
        dados, usuario["id"]
    )

    seguranca.registrar_auditoria(
        usuario["id"], "CRIACAO_PEDIDO", resultado["id"]
    )

    return resultado


@app.get("/pedidos", tags=["Pedidos"])
def listar_pedidos(
    canalPedido: CanalPedido | None = None,
    usuario=Depends(usuario_atual)
):
    canal = canalPedido.value if canalPedido else None

    return servicos.listar_pedidos(
        canal, filtro_cliente(usuario)
    )


@app.patch("/pedidos/{pedido_id}/cancelar", tags=["Pedidos"])
def cancelar_pedido(
    pedido_id: int,
    usuario=Depends(usuario_atual)
):
    resultado = servicos.cancelar_pedido(
        pedido_id, filtro_cliente(usuario)
    )

    seguranca.registrar_auditoria(
        usuario["id"], "CANCELAMENTO_PEDIDO", pedido_id
    )

    return resultado


@app.post("/pagamentos/{pedido_id}", status_code=201, tags=["Pagamentos"])
def registrar_pagamento(
    pedido_id: int,
    dados: PagamentoCriar,
    usuario=Depends(usuario_atual)
):
    resultado = servicos.registrar_pagamento(
        pedido_id,
        dados.resultado,
        filtro_cliente(usuario)
    )

    seguranca.registrar_auditoria(
        usuario["id"], "PAGAMENTO_SIMULADO", pedido_id
    )

    return resultado


@app.get("/auditoria", tags=["Auditoria"])
def consultar_auditoria(usuario=Depends(administrador)):
    return seguranca.listar_auditoria()