# Autenticação do FixIt

- Usar as views `LoginView` e `LogoutView` e manter a rota de saúde pública.
- Criar os grupos Solicitante e Técnico com uma migração de dados. Associar as contas existentes a um grupo pelo admin do Django.
- Cada área exige uma sessão autenticada e participação no grupo correspondente. Usuários anônimos são redirecionados para o login e usuários autenticados sem o grupo recebem HTTP 403.
- Após o login, abrir o destino interno solicitado ou a página inicial. Após o logout por POST com CSRF, retornar à página inicial.
- Usar `base.html` como estrutura das páginas, com links de acordo com a sessão e os grupos do usuário.
- Testar autenticação, encerramento da sessão, acesso direto por URL e navegação com o executor padrão do Django.
