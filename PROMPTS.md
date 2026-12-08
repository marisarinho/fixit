# Registro de prompts de IA

Registrem aqui os prompts que produziram decisões ou materiais mantidos no projeto. Não é necessário copiar conversas inteiras. Atualizem o resultado após revisão das integrantes.

## 2026-11-17 — Mariana — definição técnica inicial do FixIt

Prompt (Gemini): revisar a modelagem inicial do FixIt com os modelos Chamado e HistoricoChamado, os papéis Solicitante e Técnico e os estados do ciclo de atendimento.

Resultado: aceito com ajustes. A ideia de chamados, os papéis e o desenho inicial com `Chamado` e `HistoricoChamado` foram usados no planejamento. As histórias foram revisadas na proposta final, aprovada pelo professor; decisões de estado e autorização continuam pendentes.

## 2026-11-17 — Mariana — base e esteira da primeira semana

Prompt (Codex, resumo do registro em `f3e2dc4`): alterar o código da base e fornecer os comandos de terminal para execução pela integrante.

Resultado: aceito para a base Django, o teste de integração e a cobertura. O registro daquela data aponta que o atalho do pre-commit no Windows precisou ser substituído por `python -m pre_commit`.

## 2026-11-17 — Mariana — modelos e regras de recusa

Prompt (Codex): implementar Chamado e HistoricoChamado em chamados/models.py com validações em clean(), métodos adicionar_comentario, registrar_avaliacao e concluir para as três recusas e testes unitários em chamados/tests/unit/test_regras_chamado.py.

Resultado: aceito com ajustes. Foram implementados `Chamado`, `HistoricoChamado`, as recusas de comentário, avaliação e conclusão, e testes para os caminhos recusados e aceitos. Mariana gerou e aplicou a migration; 13 testes passaram com `--shuffle`, a cobertura ficou em 100% e os hooks executados passaram.

## 2026-11-23 — Maria Clara — ambiente de desenvolvimento com Docker

Prompt (Codex): orientação passo a passo para montar os arquivos do Docker e testar a rota de saúde.

Resultado: aceito com ajustes — corrigidos os nomes e o conteúdo dos arquivos de ambiente; o Docker foi testado no navegador.

## 2026-11-23 — Maria Clara — autenticação e áreas por grupo

Prompt (Codex): implementar login e logout nativos do Django, grupos Solicitante e Técnico, proteção por URL, template base e testes com cobertura acima de 95%.

Resultado: aceito como veio — foram mantidos o login e logout nativos, a proteção por grupo, o template base e os testes. A especificação está em `docs/autenticacao.md`.

## 2026-12-06 — Maria Clara — fluxo do técnico (Semana 2)

Prompt (Codex): implementar as histórias H6 a H10 reaproveitando os modelos, as regras e a proteção por grupo. Verificar a Recusa 3, as permissões e a cobertura com o executor do Django.

Resultado: aceito com ajustes — o fluxo reutilizou o histórico e as recusas do modelo e reforçou a transição de cancelamento para preservar atribuições simultâneas. A especificação está em `docs/fluxo-tecnico.md`.

## 2026-12-05 — Mariana — fluxo do solicitante (Semana 2)

Prompt (Antigravity): implementar o fluxo do Solicitante (H1–H5) com decorator exigir_grupo, formulários ChamadoForm, ComentarioForm e AvaliacaoForm, método Chamado.cancelar(), views/templates sob /solicitante/ e testes em chamados/tests/integration/test_solicitante.py cobrindo permissões e Recusas 1 e 2.

Resultado: implementado o fluxo completo do solicitante (H1 a H5) em etapas incrementais, incluindo abertura, listagem com filtro por status, cancelamento de chamados abertos, comentários com bloqueio em encerrados (Recusa 1), avaliação de 1 a 5 com bloqueio antes da conclusão (Recusa 2) e testes de integração em `chamados/tests/integration/test_solicitante.py`.

## 2026-12-06 — Mariana — carga inicial de dados e documentação de entrega

Prompt (Antigravity): implementar o comando idempotente carregar_dados_iniciais (BaseCommand com get_or_create) integrado ao Dockerfile e docker-compose.yml, testes em chamados/tests/integration/test_carga_inicial.py e atualização do README.md com contas, rotas e localização das três recusas.

Resultado: implementado o comando `chamados/management/commands/carregar_dados_iniciais.py` com testes de integração em `chamados/tests/integration/test_carga_inicial.py`, atualizado o ambiente Docker e completado o `README.md` com portas, contas, localização das recusas, CI e roteiro de apresentação.

## 2026-12-07 — Maria Clara — auditoria de entrega

Prompt (Codex): comparar o repositório com os requisitos finais de RAD, corrigir lacunas pontuais, revisar testes e documentação e validar o Docker a partir de um clone limpo.

Resultado: correções registradas na branch de auditoria, pendentes de revisão pela dupla.

## 2026-12-08 — Maria Clara — fechamento da entrega

Prompt (Codex): revisar documentação e artefatos de IA, estilizar os templates com CSS próprio e validar a versão de entrega em um clone limpo.

Resultado: revisão da dupla pendente. O trabalho foi organizado em commits por bloco na branch de auditoria.

## Registros históricos a complementar

Para cada uso relevante ainda ausente, preencher com a data, a integrante, a ferramenta, o prompt ou um resumo fiel e o resultado após a revisão (aceito como veio, aceito com ajustes ou descartado).
