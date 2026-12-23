# Raízes do Nordeste — Back-End

API REST de demonstração acadêmica para operações de unidades, cardápio, estoque, pedidos multicanal e pagamento simulado. O fluxo prioritário é o A: pedido, validação, pagamento mock e atualização do status.

## Ambiente

- Python 3.14.11 (versão utilizada no desenvolvimento)
- FastAPI, Pydantic, Uvicorn
- SQLite via biblioteca padrão sqlite3 (SQLite 3.50.4 no ambiente utilizado)
- Dependências: requirements.txt
- O banco local raizes.db é criado automaticamente. Não há variáveis de ambiente obrigatórias nesta versão; .env.example documenta essa opção. Não são utilizadas credenciais de serviços externos.

## Instalação e execução (Windows CMD)

```cmd
git clone https://github.com/joseclaudiob77-sudo/raizes-do-nordeste-backend.git
cd raizes-do-nordeste-backend
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python -m app.infrastructure.banco
python -m app.infrastructure.seguranca
python -m uvicorn app.api.main:app --reload
```

Na criação do administrador, informe admin@raizes.local e uma senha exclusiva de teste com 8 a 128 caracteres. A senha é digitada sem exibição. Não reutilize senhas pessoais. O cadastro do administrador deve ser feito uma vez em cada banco novo. A API cria as tabelas automaticamente no início, sem migrations versionadas.

- Swagger: http://127.0.0.1:8000/docs
- OpenAPI: http://127.0.0.1:8000/openapi.json
- Cópia do contrato: [docs/openapi.json](docs/openapi.json)

## Testes

Com o servidor em execução, abra outro CMD na raiz do projeto e execute:

```cmd
.venv\Scripts\python.exe tests\teste_fluxo.py
```

Informe a senha local do administrador. A rotina cria dados fictícios novos a cada rodada e registra os resultados em [docs/resultados_testes.json](docs/resultados_testes.json). A execução de 23/12/2026 registrou 21 cenários aprovados de 21 executados.

Para Postman: importe [a coleção](docs/Raizes_do_Nordeste.postman_collection.json), configure o valor local de admin_password, usando admin_email e base_url existentes, e execute a coleção inteira na ordem apresentada. Tokens e identificadores são preenchidos automaticamente durante a rodada. Não exporte nem publique credenciais ou tokens. A execução por Python foi confirmada; a execução independente no Postman deve ser conferida.

## Documentação

- [Modelagem e DER](docs/modelagem.md)
- [Classes e contratos de domínio](docs/classes.md)
- [Casos de uso e fluxo crítico](docs/casos_de_uso.md)
- [Arquitetura](docs/arquitetura.md)
- [Endpoints e exemplos](docs/api.md)
- [Segurança, privacidade e limites](docs/seguranca.md)
- [Plano e resultados dos testes](docs/plano_testes.md)

## Escopo e limites

A API é um protótipo local; não efetua pagamentos reais. Armazena valores em centavos inteiros. O estoque é debitado somente na aprovação do pagamento, com nova validação em transação. A identidade do usuário decorre do token de sessão; o papel CLIENTE pode acessar seus próprios pedidos, e ADMIN/GERENTE gerenciam unidades, produtos e estoque. O cadastro público gera clientes; a criação do administrador é local.

Fidelização, promoções, perfis operacionais específicos, política de retenção automatizada, deploy, testes de carga, monitoramento contínuo, migrations versionadas e integração real com gateway não foram implementados. O protótipo não foi auditado para uso em produção.

## Apoio técnico

A organização e a implementação receberam apoio do ChatGPT, inclusive geração de código, documentação e testes; os comandos foram executados em ambiente local e os resultados observados foram registrados. O roteiro acadêmico possui restrições próprias ao uso de IA; esta declaração não equivale a uma garantia de conformidade ou aprovação acadêmica.
