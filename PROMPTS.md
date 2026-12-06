# Registro de prompts de IA

Registrem aqui os prompts que produziram decisões ou materiais mantidos no projeto. Não é necessário copiar conversas inteiras. Atualizem o resultado após revisão das integrantes.

## 2026-11-17 — Mariana — definição técnica inicial do FixIt

Prompt (Gemini): “gostei do sistema de chamados, oq teriamos que desenhar agora pra fechar esse escopo ?”

Resultado: aceito com ajustes. A ideia de chamados, os papéis e o desenho inicial com `Chamado` e `HistoricoChamado` foram usados no planejamento. As histórias foram revisadas na proposta final, aprovada pelo professor; decisões de estado e autorização continuam pendentes.

## 2026-11-17 — Mariana — base e esteira da primeira semana

Prompt (Codex): “os codigos vc altera e os comandos no terminal vc cola aqui pra eu copiar e execuatr ok? so me deixe a par doq vc esta fazendo noc codigos”

Resultado: aceito com ajustes após execução local. A base Django, o teste de integração e a cobertura passaram; o primeiro teste com `--shuffle` registrou 100%. No Windows, os comandos do pre-commit passaram a ser executados por `python -m pre_commit` porque a política bloqueou o atalho de console.

## 2026-11-17 — Mariana — modelos e regras de recusa

Prompt (Codex): “vamos fzr minha parte que falta. mariana , faça no codigo sem comentarios e me de os comandos pra fazer no terminal”

Resultado: aceito com ajustes. Foram implementados `Chamado`, `HistoricoChamado`, as recusas de comentário, avaliação e conclusão, e testes para os caminhos recusados e aceitos. Mariana gerou e aplicou a migration; 13 testes passaram com `--shuffle`, a cobertura ficou em 100% e os hooks executados passaram.

## 2026-11-23 — Maria Clara — ambiente de desenvolvimento com Docker

Prompt (Codex): orientação passo a passo para montar os arquivos do Docker e testar a rota de saúde.

Resultado: ambiente montado e testado no navegador; a configuração lê `DJANGO_SECRET_KEY` do ambiente.

## 2026-11-23 — Maria Clara — autenticação e áreas por grupo

Prompt (Codex): implementar login e logout nativos do Django, grupos Solicitante e Técnico, proteção por URL, template base e testes com cobertura acima de 95%.

Resultado: foram implementadas as áreas protegidas, o menu por grupo e os testes de integração. A especificação está em `docs/autenticacao.md`.

## Fluxo do Técnico — Semana 2

Prompt (Codex): implementar as histórias H6 a H10 reaproveitando os modelos, as regras e a proteção por grupo. Verificar a Recusa 3, as permissões e a cobertura com o executor do Django.

Resultado: a implementação e os testes seguem a especificação em `docs/fluxo-tecnico.md`.

## 2026-12-05 — Mariana — fluxo do solicitante (Semana 2)

Prompt (Antigravity): “veja gr. ela fez a parte dela. se ela tiver feito, faça minhha semana 2”

Resultado: implementado o fluxo completo do solicitante (H1 a H5) em etapas incrementais, incluindo abertura, listagem com filtro por status, cancelamento de chamados abertos, comentários com bloqueio em encerrados (Recusa 1), avaliação de 1 a 5 com bloqueio antes da conclusão (Recusa 2) e testes de integração em `chamados/tests/integration/test_solicitante.py`.
