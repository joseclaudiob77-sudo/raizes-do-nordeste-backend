from contextlib import closing
from app.infrastructure.banco import conectar


class ErroNegocio(Exception):
    def __init__(self, status, mensagem):
        self.status = status
        self.mensagem = mensagem


def cadastrar_unidade(dados):
    with closing(conectar()) as banco, banco:
        cursor = banco.execute(
            "INSERT INTO unidades (nome, endereco) VALUES (?, ?)",
            (dados.nome, dados.endereco)
        )
        return {"id": cursor.lastrowid, **dados.model_dump()}


def listar_unidades():
    with closing(conectar()) as banco:
        return [dict(r) for r in banco.execute(
            "SELECT * FROM unidades"
        )]


def cadastrar_produto(dados):
    with closing(conectar()) as banco, banco:
        cursor = banco.execute("""
            INSERT INTO produtos
            (nome, descricao, preco_centavos, ativo)
            VALUES (?, ?, ?, ?)
        """, (
            dados.nome,
            dados.descricao,
            dados.preco_centavos,
            dados.ativo
        ))
        return {"id": cursor.lastrowid, **dados.model_dump()}


def listar_produtos(unidade_id=None):
    with closing(conectar()) as banco:
        if unidade_id is None:
            registros = banco.execute("""
                SELECT * FROM produtos WHERE ativo = 1
            """)
        else:
            registros = banco.execute("""
                SELECT p.*, e.quantidade
                FROM produtos p
                JOIN estoque e ON p.id = e.produto_id
                WHERE e.unidade_id = ? AND p.ativo = 1
            """, (unidade_id,))

        return [dict(r) for r in registros]


def movimentar_estoque(dados):
    with closing(conectar()) as banco, banco:
        banco.execute("BEGIN IMMEDIATE")

        unidade = banco.execute(
            "SELECT id FROM unidades WHERE id = ?",
            (dados.unidade_id,)
        ).fetchone()

        produto = banco.execute(
            "SELECT id FROM produtos WHERE id = ?",
            (dados.produto_id,)
        ).fetchone()

        if not unidade or not produto:
            raise ErroNegocio(404, "Unidade ou produto inexistente")

        registro = banco.execute("""
            SELECT quantidade FROM estoque
            WHERE unidade_id = ? AND produto_id = ?
        """, (dados.unidade_id, dados.produto_id)).fetchone()

        saldo = registro["quantidade"] if registro else 0

        if dados.tipo == "ENTRADA":
            saldo += dados.quantidade
        else:
            saldo -= dados.quantidade

        if saldo < 0:
            raise ErroNegocio(409, "Estoque insuficiente")

        banco.execute("""
            INSERT INTO estoque
            (unidade_id, produto_id, quantidade)
            VALUES (?, ?, ?)
            ON CONFLICT(unidade_id, produto_id)
            DO UPDATE SET quantidade = excluded.quantidade
        """, (dados.unidade_id, dados.produto_id, saldo))

        return {
            "unidade_id": dados.unidade_id,
            "produto_id": dados.produto_id,
            "saldo": saldo
        }


def consultar_estoque(unidade_id):
    with closing(conectar()) as banco:
        registros = banco.execute("""
            SELECT e.produto_id, p.nome, e.quantidade
            FROM estoque e
            JOIN produtos p ON p.id = e.produto_id
            WHERE e.unidade_id = ?
        """, (unidade_id,))

        return [dict(r) for r in registros]


def criar_pedido(dados, cliente_id):
    with closing(conectar()) as banco, banco:
        banco.execute("BEGIN IMMEDIATE")

        unidade = banco.execute(
            "SELECT id FROM unidades WHERE id = ?",
            (dados.unidade_id,)
        ).fetchone()

        if not unidade:
            raise ErroNegocio(404, "Unidade inexistente")

        total = 0
        itens = []
        quantidades = {}

        for item in dados.itens:
            quantidades[item.produto_id] = (
                quantidades.get(item.produto_id, 0)
                + item.quantidade
            )

        for produto_id, quantidade in quantidades.items():
            produto = banco.execute("""
                SELECT * FROM produtos
                WHERE id = ? AND ativo = 1
            """, (produto_id,)).fetchone()

            if not produto:
                raise ErroNegocio(404, "Produto inexistente ou inativo")

            estoque = banco.execute("""
                SELECT quantidade FROM estoque
                WHERE unidade_id = ? AND produto_id = ?
            """, (dados.unidade_id, produto_id)).fetchone()

            if not estoque or estoque["quantidade"] < quantidade:
                raise ErroNegocio(409, "Estoque insuficiente")

            preco = produto["preco_centavos"]
            total += preco * quantidade
            itens.append((produto_id, quantidade, preco))

        cursor = banco.execute("""
            INSERT INTO pedidos
            (cliente_id, unidade_id, canalPedido,
             status, total_centavos)
            VALUES (?, ?, ?, 'PENDENTE', ?)
        """, (
            cliente_id,
            dados.unidade_id,
            dados.canalPedido.value,
            total
        ))

        pedido_id = cursor.lastrowid

        for produto_id, quantidade, preco in itens:
            banco.execute("""
                INSERT INTO itens_pedido
                (pedido_id, produto_id, quantidade,
                 preco_unitario_centavos)
                VALUES (?, ?, ?, ?)
            """, (pedido_id, produto_id, quantidade, preco))

        return {
            "id": pedido_id,
            "canalPedido": dados.canalPedido.value,
            "status": "PENDENTE",
            "total_centavos": total
        }


def listar_pedidos(canal=None, cliente_id=None):
    with closing(conectar()) as banco:
        sql = "SELECT * FROM pedidos WHERE 1 = 1"
        parametros = []

        if canal is not None:
            sql += " AND canalPedido = ?"
            parametros.append(canal)

        if cliente_id is not None:
            sql += " AND cliente_id = ?"
            parametros.append(cliente_id)

        return [dict(r) for r in banco.execute(sql, parametros)]


def registrar_pagamento(pedido_id, resultado, cliente_id=None):
    with closing(conectar()) as banco, banco:
        banco.execute("BEGIN IMMEDIATE")

        pedido = banco.execute("""
            SELECT * FROM pedidos WHERE id = ?
        """, (pedido_id,)).fetchone()

        if not pedido:
            raise ErroNegocio(404, "Pedido inexistente")

        if cliente_id is not None and pedido["cliente_id"] != cliente_id:
            raise ErroNegocio(403, "Acesso nao autorizado")

        if pedido["status"] != "PENDENTE":
            raise ErroNegocio(409, "Pedido ja processado")

        if resultado == "APROVADO":
            itens = banco.execute("""
                SELECT * FROM itens_pedido WHERE pedido_id = ?
            """, (pedido_id,)).fetchall()

            for item in itens:
                cursor = banco.execute("""
                    UPDATE estoque
                    SET quantidade = quantidade - ?
                    WHERE unidade_id = ?
                    AND produto_id = ?
                    AND quantidade >= ?
                """, (
                    item["quantidade"],
                    pedido["unidade_id"],
                    item["produto_id"],
                    item["quantidade"]
                ))

                if cursor.rowcount != 1:
                    raise ErroNegocio(
                        409, "Estoque insuficiente"
                    )

            novo_status = "CONFIRMADO"
        else:
            novo_status = "CANCELADO"

        banco.execute("""
            INSERT INTO pagamentos
            (pedido_id, valor_centavos, forma, status)
            VALUES (?, ?, 'MOCK', ?)
        """, (
            pedido_id,
            pedido["total_centavos"],
            resultado
        ))

        banco.execute("""
            UPDATE pedidos SET status = ? WHERE id = ?
        """, (novo_status, pedido_id))

        return {
            "pedido_id": pedido_id,
            "pagamento": resultado,
            "status_pedido": novo_status,
            "valor_centavos": pedido["total_centavos"]
        }


def cancelar_pedido(pedido_id, cliente_id=None):
    with closing(conectar()) as banco, banco:
        banco.execute("BEGIN IMMEDIATE")

        pedido = banco.execute(
            "SELECT * FROM pedidos WHERE id = ?",
            (pedido_id,)
        ).fetchone()

        if not pedido:
            raise ErroNegocio(404, "Pedido inexistente")

        if cliente_id is not None and pedido["cliente_id"] != cliente_id:
            raise ErroNegocio(403, "Acesso nao autorizado")

        if pedido["status"] != "PENDENTE":
            raise ErroNegocio(409, "Pedido ja processado")

        banco.execute(
            "UPDATE pedidos SET status = 'CANCELADO' WHERE id = ?",
            (pedido_id,)
        )

        return {
            "pedido_id": pedido_id,
            "status": "CANCELADO"
        }