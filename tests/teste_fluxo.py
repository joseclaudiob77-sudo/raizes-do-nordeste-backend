import json
import uuid
from getpass import getpass
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

URL = "http://127.0.0.1:8000"
resultados = []


def testar(nome, metodo, rota, esperado, dados=None,
           token=None, verificar=None):

    headers = {"Content-Type": "application/json"}

    if token:
        headers["Authorization"] = "Bearer " + token

    corpo = json.dumps(dados).encode() if dados is not None else None

    requisicao = Request(
        URL + rota,
        data=corpo,
        headers=headers,
        method=metodo
    )

    try:
        with urlopen(requisicao, timeout=30) as resposta:
            status = resposta.status
            retorno = json.loads(resposta.read())

    except HTTPError as erro:
        status = erro.code
        retorno = json.loads(erro.read())

    aprovado = status == esperado

    if aprovado and verificar:
        aprovado = bool(verificar(retorno))

    registro = {
        "teste": nome,
        "metodo": metodo,
        "endpoint": rota,
        "status_esperado": esperado,
        "status_observado": status,
        "resultado": "APROVADO" if aprovado else "FALHOU"
    }

    resultados.append(registro)

    print(
        registro["resultado"],
        nome,
        "- HTTP",
        status
    )

    if not aprovado:
        raise AssertionError(nome + " falhou")

    return retorno


def executar():
    senha_admin = getpass("Senha do administrador: ")

    admin = testar(
        "T01 Login administrador",
        "POST", "/auth/login", 200,
        {
            "email": "admin@raizes.local",
            "senha": senha_admin
        }
    )["access_token"]

    identificador = uuid.uuid4().hex[:8]
    email = "cliente" + identificador + "@teste.local"
    senha_cliente = uuid.uuid4().hex

    testar(
        "T02 Cadastro de cliente",
        "POST", "/usuarios", 201,
        {
            "nome": "Cliente de teste",
            "email": email,
            "senha": senha_cliente
        }
    )

    cliente = testar(
        "T03 Login cliente",
        "POST", "/auth/login", 200,
        {"email": email, "senha": senha_cliente}
    )["access_token"]

    testar(
        "T04 Acesso sem token",
        "GET", "/pedidos", 401
    )

    testar(
        "T05 Cliente sem permissao administrativa",
        "POST", "/unidades", 403,
        {"nome": "Unidade", "endereco": "Endereco teste"},
        cliente
    )

    unidade = testar(
        "T06 Cadastro de unidade",
        "POST", "/unidades", 201,
        {
            "nome": "Unidade teste " + identificador,
            "endereco": "Endereco ficticio"
        },
        admin
    )["id"]

    produto = testar(
        "T07 Cadastro de produto",
        "POST", "/produtos", 201,
        {
            "nome": "Cuscuz nordestino",
            "descricao": "Produto de teste",
            "preco_centavos": 1490,
            "ativo": True
        },
        admin
    )["id"]

    testar(
        "T08 Entrada de estoque",
        "POST", "/estoque/movimentar", 200,
        {
            "unidade_id": unidade,
            "produto_id": produto,
            "quantidade": 10,
            "tipo": "ENTRADA"
        },
        admin,
        lambda r: r["saldo"] == 10
    )

    testar(
        "T09 Consulta de cardapio por unidade",
        "GET", "/produtos?unidade_id=" + str(unidade),
        200,
        verificar=lambda r: any(p["id"] == produto for p in r)
    )

    testar(
        "T10 Pedido sem canal",
        "POST", "/pedidos", 422,
        {
            "unidade_id": unidade,
            "itens": [{"produto_id": produto, "quantidade": 2}]
        },
        cliente
    )

    testar(
        "T11 Quantidade invalida",
        "POST", "/pedidos", 422,
        {
            "unidade_id": unidade,
            "canalPedido": "APP",
            "itens": [{"produto_id": produto, "quantidade": 0}]
        },
        cliente
    )

    testar(
        "T12 Produto inexistente",
        "POST", "/pedidos", 404,
        {
            "unidade_id": unidade,
            "canalPedido": "APP",
            "itens": [
                {"produto_id": 999999999, "quantidade": 1}
            ]
        },
        cliente
    )

    testar(
        "T13 Estoque insuficiente",
        "POST", "/pedidos", 409,
        {
            "unidade_id": unidade,
            "canalPedido": "APP",
            "itens": [{"produto_id": produto, "quantidade": 99}]
        },
        cliente
    )

    pedido = testar(
        "T14 Criacao de pedido",
        "POST", "/pedidos", 201,
        {
            "unidade_id": unidade,
            "canalPedido": "APP",
            "itens": [{"produto_id": produto, "quantidade": 2}]
        },
        cliente,
        lambda r: r["total_centavos"] == 2980
    )["id"]

    testar(
        "T15 Consulta por canal",
        "GET", "/pedidos?canalPedido=APP", 200,
        token=cliente,
        verificar=lambda r: any(p["id"] == pedido for p in r)
    )

    testar(
        "T16 Pagamento aprovado",
        "POST", "/pagamentos/" + str(pedido), 201,
        {"resultado": "APROVADO"},
        cliente,
        lambda r: r["status_pedido"] == "CONFIRMADO"
    )

    testar(
        "T17 Consulta do estoque atualizado",
        "GET", "/estoque/" + str(unidade), 200,
        token=admin,
        verificar=lambda r: any(
            p["produto_id"] == produto and p["quantidade"] == 8
            for p in r
        )
    )

    testar(
        "T18 Pagamento duplicado",
        "POST", "/pagamentos/" + str(pedido), 409,
        {"resultado": "APROVADO"},
        cliente
    )

    pedido2 = testar(
        "T19 Criacao de pedido para recusa",
        "POST", "/pedidos", 201,
        {
            "unidade_id": unidade,
            "canalPedido": "TOTEM",
            "itens": [{"produto_id": produto, "quantidade": 1}]
        },
        cliente
    )["id"]

    testar(
        "T20 Pagamento recusado",
        "POST", "/pagamentos/" + str(pedido2), 201,
        {"resultado": "RECUSADO"},
        cliente,
        lambda r: r["status_pedido"] == "CANCELADO"
    )

    testar(
        "T21 Auditoria do pagamento",
        "GET", "/auditoria", 200,
        token=admin,
        verificar=lambda r: any(
            a["acao"] == "PAGAMENTO_SIMULADO"
            and a["entidade_id"] == pedido
            for a in r
        )
    )


try:
    executar()
finally:
    arquivo = Path(__file__).resolve().parents[1] / "docs" / "resultados_testes.json"

    arquivo.write_text(
        json.dumps(resultados, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    aprovados = sum(
        r["resultado"] == "APROVADO" for r in resultados
    )

    print("\nTotal executado:", len(resultados))
    print("Total aprovado:", aprovados)
    print("Evidencias salvas em:", arquivo)