# Arquitetura por camadas

| Camada | Implementação |
|---|---|
| Domain | app/domain/modelos.py: contratos Pydantic e enum de canais |
| Application | app/application/servicos.py: operações, regras de negócio e transações |
| Infrastructure | app/infrastructure/banco.py: SQLite e criação de tabelas; seguranca.py: autenticação e auditoria |
| API | app/api/main.py: FastAPI, rotas, dependências de autorização e handlers de erros |

O servidor é executado pelo Uvicorn. A API chama os serviços, que acessam o SQLite local. O pagamento mock é registrado no banco sem comunicação com instituições financeiras. A autenticação usa tokens opacos com validade de uma hora. Testes automatizados ficam em tests/teste_fluxo.py.

Limites arquiteturais: separação simplificada, serviços consultam diretamente a infraestrutura, sem repositórios abstratos nem ORM; auditoria é registrada após operações, em transação separada; protótipo não dimensionado para picos de produção.
