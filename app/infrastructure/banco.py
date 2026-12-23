import sqlite3
from pathlib import Path

BANCO = Path(__file__).resolve().parents[2] / "raizes.db"


def conectar():
    conexao = sqlite3.connect(BANCO)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao


def criar_tabelas():
    conexao = conectar()

    try:
        conexao.executescript("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            senha_hash TEXT NOT NULL,
            perfil TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS unidades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            endereco TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            descricao TEXT,
            preco_centavos INTEGER NOT NULL
                CHECK (preco_centavos > 0),
            ativo INTEGER NOT NULL DEFAULT 1
                CHECK (ativo IN (0, 1))
        );

        CREATE TABLE IF NOT EXISTS estoque (
            unidade_id INTEGER NOT NULL,
            produto_id INTEGER NOT NULL,
            quantidade INTEGER NOT NULL DEFAULT 0
                CHECK (quantidade >= 0),
            PRIMARY KEY (unidade_id, produto_id),
            FOREIGN KEY (unidade_id) REFERENCES unidades(id),
            FOREIGN KEY (produto_id) REFERENCES produtos(id)
        );

        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER,
            unidade_id INTEGER NOT NULL,
            canalPedido TEXT NOT NULL CHECK (
                canalPedido IN (
                    'APP', 'TOTEM', 'BALCAO', 'PICKUP', 'WEB'
                )
            ),
            status TEXT NOT NULL DEFAULT 'PENDENTE',
            total_centavos INTEGER NOT NULL
                CHECK (total_centavos >= 0),
            data_criacao TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (cliente_id) REFERENCES usuarios(id),
            FOREIGN KEY (unidade_id) REFERENCES unidades(id)
        );

        CREATE TABLE IF NOT EXISTS itens_pedido (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pedido_id INTEGER NOT NULL,
            produto_id INTEGER NOT NULL,
            quantidade INTEGER NOT NULL
                CHECK (quantidade > 0),
            preco_unitario_centavos INTEGER NOT NULL,
            FOREIGN KEY (pedido_id) REFERENCES pedidos(id),
            FOREIGN KEY (produto_id) REFERENCES produtos(id)
        );

        CREATE TABLE IF NOT EXISTS pagamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pedido_id INTEGER UNIQUE NOT NULL,
            valor_centavos INTEGER NOT NULL
                CHECK (valor_centavos > 0),
            forma TEXT NOT NULL DEFAULT 'MOCK',
            status TEXT NOT NULL,
            data_pagamento TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (pedido_id) REFERENCES pedidos(id)
        );
        """)

        conexao.commit()
    finally:
        conexao.close()


if __name__ == "__main__":
    criar_tabelas()
    print("Banco de dados criado com sucesso!")