import hashlib
import hmac
import secrets
import time
from getpass import getpass
from contextlib import closing

from app.infrastructure.banco import conectar, criar_tabelas
from app.application.servicos import ErroNegocio
from app.domain.modelos import UsuarioCriar


def preparar_seguranca():
    with closing(conectar()) as banco, banco:
        banco.executescript("""
            CREATE TABLE IF NOT EXISTS sessoes (
                token_hash TEXT PRIMARY KEY,
                usuario_id INTEGER NOT NULL,
                expira_em INTEGER NOT NULL,
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
            );

            CREATE TABLE IF NOT EXISTS auditoria (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER NOT NULL,
                acao TEXT NOT NULL,
                entidade_id INTEGER,
                data_registro TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
            );
        """)


def gerar_hash(senha):
    salt = secrets.token_bytes(16)

    derivacao = hashlib.pbkdf2_hmac(
        "sha256", senha.encode(), salt, 600000
    )

    return salt.hex() + ":" + derivacao.hex()


def verificar_senha(senha, senha_hash):
    salt_hex, hash_hex = senha_hash.split(":", 1)

    derivacao = hashlib.pbkdf2_hmac(
        "sha256",
        senha.encode(),
        bytes.fromhex(salt_hex),
        600000
    )

    return hmac.compare_digest(
        derivacao.hex(), hash_hex
    )


def cadastrar_usuario(dados, perfil="CLIENTE"):
    email = dados.email.strip().lower()

    with closing(conectar()) as banco, banco:
        banco.execute("BEGIN IMMEDIATE")

        existente = banco.execute(
            "SELECT id FROM usuarios WHERE email = ?",
            (email,)
        ).fetchone()

        if existente:
            raise ErroNegocio(409, "Email ja cadastrado")

        cursor = banco.execute("""
            INSERT INTO usuarios
            (nome, email, senha_hash, perfil)
            VALUES (?, ?, ?, ?)
        """, (
            dados.nome,
            email,
            gerar_hash(dados.senha),
            perfil
        ))

        return {
            "id": cursor.lastrowid,
            "nome": dados.nome,
            "email": email,
            "perfil": perfil
        }


def realizar_login(email, senha):
    with closing(conectar()) as banco, banco:
        usuario = banco.execute("""
            SELECT * FROM usuarios WHERE email = ?
        """, (email.strip().lower(),)).fetchone()

        if not usuario or not verificar_senha(
            senha, usuario["senha_hash"]
        ):
            raise ErroNegocio(401, "Credenciais invalidas")

        token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(
            token.encode()
        ).hexdigest()

        expira_em = int(time.time()) + 3600

        banco.execute("""
            INSERT INTO sessoes
            (token_hash, usuario_id, expira_em)
            VALUES (?, ?, ?)
        """, (token_hash, usuario["id"], expira_em))

        return {
            "access_token": token,
            "token_type": "bearer",
            "expires_in": 3600,
            "perfil": usuario["perfil"]
        }


def autenticar(token):
    token_hash = hashlib.sha256(
        token.encode()
    ).hexdigest()

    with closing(conectar()) as banco:
        usuario = banco.execute("""
            SELECT u.id, u.nome, u.email, u.perfil
            FROM usuarios u
            JOIN sessoes s ON u.id = s.usuario_id
            WHERE s.token_hash = ?
            AND s.expira_em > ?
        """, (token_hash, int(time.time()))).fetchone()

        if not usuario:
            raise ErroNegocio(401, "Token invalido ou expirado")

        return dict(usuario)


def registrar_auditoria(usuario_id, acao, entidade_id=None):
    with closing(conectar()) as banco, banco:
        banco.execute("""
            INSERT INTO auditoria
            (usuario_id, acao, entidade_id)
            VALUES (?, ?, ?)
        """, (usuario_id, acao, entidade_id))


def listar_auditoria():
    with closing(conectar()) as banco:
        return [dict(r) for r in banco.execute(
            "SELECT * FROM auditoria ORDER BY id DESC"
        )]


if __name__ == "__main__":
    criar_tabelas()
    preparar_seguranca()

    print("Cadastro do administrador de teste")

    email = input("Email: ").strip()
    senha = getpass("Senha: ")

    try:
        dados = UsuarioCriar(
            nome="Administrador",
            email=email,
            senha=senha
        )

        usuario = cadastrar_usuario(dados, "ADMIN")

        print("Administrador criado com sucesso!")
        print("ID:", usuario["id"])

    except (ErroNegocio, ValueError) as erro:
        print("Nao foi possivel cadastrar:", erro)