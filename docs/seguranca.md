# Segurança e privacidade (LGPD)

Dados de usuário: nome, email, hash de senha e perfil. São utilizados para identificação, acesso e associação do usuário ao pedido. Dados demonstrativos devem ser fictícios; não há coleta de dados de cartão ou pagamento real.

Controles implementados: hash de senha PBKDF2-HMAC-SHA256 com salt; tokens opacos aleatórios armazenados como hash e com validade de uma hora; autorização por perfil e propriedade do pedido; erros JSON padronizados; consultas parametrizadas ao banco; registros de auditoria de ações sensíveis, sem senha ou token no log de auditoria.

Em futura operação real, é necessário definir bases legais e finalidades por tratamento, política de retenção, eliminação/anônimização e procedimento para direitos dos titulares. O consentimento específico de fidelização, que permanece como proposta, deve ser separado dos dados estritamente necessários à execução do pedido. Também devem ser acrescentados HTTPS, limitação de tentativas de login, gestão de segredos, monitoramento e avaliação de segurança. Não houve teste de carga ou auditoria de produção.
