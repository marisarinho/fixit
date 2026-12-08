# FixIt — Controle de Chamados de Manutenção Interna

Sistema web em Django para colaboradores (**Solicitante**) registrarem e acompanharem pedidos de manutenção interna e para a equipe de manutenção (**Técnico**) atender, registrar atualizações, concluir chamados e acompanhar indicadores por status e urgência.

## Integrantes

- Mariana dos Santos Sarinho — [@marisarinho](https://github.com/marisarinho)
- Maria Clara Almeida Gomes Silva — [@euclaraalmeida](https://github.com/euclaraalmeida)

## Requisitos e execução

### Opção 1 — Docker Compose (recomendada)

Suba a aplicação com migrações e carga inicial automáticas:

```powershell
docker compose up
```

- Porta exposta: `127.0.0.1:8000` (`http://127.0.0.1:8000`).
- Use `docker compose up --build` para reconstruir a imagem depois de alterar o código.
- Variáveis de ambiente opcionais em `.env` (consulte `.env.example`):
  - `DJANGO_SECRET_KEY`: chave secreta do Django em desenvolvimento.
  - `FIXIT_DEMO_PASSWORD`: senha padrão criada para as contas de demonstração (`fixit1234` por padrão).

### Opção 2 — Execução local com `uv`

Requisitos: Python 3.12+ e `uv` instalados.

```powershell
uv sync --locked
uv run python manage.py migrate
uv run python manage.py carregar_dados_iniciais
uv run python manage.py runserver
```

## Portas e rotas principais

- Aplicação web: `http://127.0.0.1:8000/`
- Verificação de saúde: `http://127.0.0.1:8000/health/`
- Login / Logout: `http://127.0.0.1:8000/entrar/` e `/sair/`
- Área do Solicitante: `http://127.0.0.1:8000/solicitante/`
- Abrir chamado: `http://127.0.0.1:8000/solicitante/novo/`
- Área do Técnico: `http://127.0.0.1:8000/tecnico/`
- Admin Django: `http://127.0.0.1:8000/admin/`

## Contas de teste e dados iniciais

O comando idempotente `uv run python manage.py carregar_dados_iniciais` (executado automaticamente no `docker compose up`) cria os grupos `Solicitante` e `Técnico`, 3 contas prontas e 6 chamados de demonstração.

| Usuário | Grupo | Senha padrão | Finalidade na demonstração |
| --- | --- | --- | --- |
| `solicitante` | `Solicitante` | `fixit1234` | Abrir, listar/filtrar, cancelar, comentar e avaliar chamados (H1–H5) |
| `solicitante2` | `Solicitante` | `fixit1234` | Comprovar isolamento de chamados entre solicitantes |
| `tecnico` | `Técnico` | `fixit1234` | Fila por urgência, assumir, atualizar, concluir e dashboard (H6–H10) |

### Chamados pré-carregados

| Título | Solicitante | Urgência | Status inicial | Uso ao vivo |
| --- | --- | --- | --- | --- |
| `Vazamento na torneira do refeitório` | `solicitante` | Alta | Aberto | Cancelamento (H3) ou prioridade máxima na fila do Técnico (H6–H7) |
| `Projetor sem sinal HDMI` | `solicitante` | Média | Aberto | Assumir pelo Técnico e iniciar atendimento |
| `Dobradiça da porta rangendo` | `solicitante2` | Baixa | Aberto | Testar isolamento entre solicitantes (404 para `solicitante`) |
| `Ar-condicionado sem gelar` | `solicitante` | Alta | Em andamento | Registrar comentário/atualização (H4/H8) e testar **Recusa 2** e **Recusa 3** |
| `Lâmpada queimada no corredor` | `solicitante` | Média | Concluído | Avaliar de 1 a 5 (H5) e testar **Recusa 1** |
| `Troca de pilha do relógio de parede` | `solicitante` | Baixa | Cancelado | Filtrar por status (H2) e testar **Recusa 1** e **Recusa 2** |

## Onde cada recusa obrigatória está no código

| Regra de recusa | Domínio (`chamados/models.py`) | Camada web (`chamados/`) | Testes | Demonstração ao vivo |
| --- | --- | --- | --- | --- |
| **Recusa 1:** bloquear comentários em chamado `Concluído` ou `Cancelado` | `Chamado.adicionar_comentario` | `views.comentar_chamado` e `templates/chamados/solicitante_detalhe.html` | `chamados/tests/unit/test_regras_chamado.py` e `chamados/tests/integration/test_solicitante.py` | Tentar comentar no chamado `Lâmpada queimada no corredor` ou `Troca de pilha do relógio de parede` |
| **Recusa 2:** bloquear avaliação fora do status `Concluído` | `Chamado.registrar_avaliacao` e `Chamado.clean` | `views.avaliar_chamado` e `templates/chamados/solicitante_detalhe.html` | `chamados/tests/unit/test_regras_chamado.py` e `chamados/tests/integration/test_solicitante.py` | Tentar enviar nota para `Ar-condicionado sem gelar` antes da conclusão |
| **Recusa 3:** bloquear conclusão com solução vazia ou em branco | `Chamado.concluir` e `Chamado.clean` | `chamados/views.py`, `chamados/forms.py` e `templates/chamados/tecnico_detalhe.html` | `chamados/tests/unit/test_regras_chamado.py` e `chamados/tests/integration/test_tecnico.py` | Logado como `tecnico`, tentar concluir `Ar-condicionado sem gelar` com a solução em branco |

## As 5 histórias da apresentação ao vivo

1. **H1 — Abrir chamado (`Solicitante`):** entrar como `solicitante`, acessar `/solicitante/novo/` e registrar um novo chamado com título, local, descrição e urgência.
2. **H4 + Recusa 1 — Comentários (`Solicitante`):** comentar em `Ar-condicionado sem gelar` e mostrar que o formulário fica indisponível em `Lâmpada queimada no corredor` (Concluído).
3. **H5 + Recusa 2 — Avaliação (`Solicitante`):** mostrar que a avaliação está indisponível em `Ar-condicionado sem gelar` e registrar uma nota em `Lâmpada queimada no corredor`.
4. **H6 e H7 — Fila por urgência e assumir chamado (`Técnico`):** entrar como `tecnico`, visualizar a fila ordenada por urgência (Alta antes de Média e Baixa) e assumir um chamado aberto.
5. **H9 + Recusa 3 e H10 — Concluir com solução obrigatória e Dashboard (`Técnico`):** tentar concluir sem solução (Recusa 3), concluir preenchendo a solução aplicada e conferir os totais atualizados no dashboard por status e urgência.

Os testes de integração também verificam as três recusas diretamente no servidor, incluindo que uma tentativa recusada deixa os dados intactos.

As ações usam POST nas rotas abaixo. Substitua `<id>` pelo identificador do chamado.

| Recusa | View | Rota |
| --- | --- | --- |
| 1 | `views.comentar_chamado` | `/solicitante/chamados/<id>/comentar/` |
| 1, na área técnica | `views.atualizar_chamado_tecnico` | `/tecnico/chamados/<id>/atualizar/` |
| 2 | `views.avaliar_chamado` | `/solicitante/chamados/<id>/avaliar/` |
| 3 | `views.concluir_chamado_tecnico` | `/tecnico/chamados/<id>/concluir/` |

Para ver a mensagem do servidor na Recusa 3, digite apenas espaços na solução. O navegador bloqueia o envio com o campo completamente vazio.

## Testes, cobertura e esteira de CI

```powershell
uv run python manage.py test --shuffle
uv run python -m coverage run manage.py test --shuffle
uv run python -m coverage report
```

- A cobertura mínima está configurada com `branch = true` e `fail_under = 95` em `pyproject.toml`.
- Cobertura medida na auditoria de 7 de dezembro de 2026: **100% de linhas e ramificações no app `chamados`**.
- Para executar a suíte na ordem padrão, use `uv run python manage.py test`. Com `--shuffle`, o Django embaralha a ordem e informa a seed para reproduzir a execução.
- Hooks locais (`.pre-commit-config.yaml`): `ruff-check`, `ruff-format`, `pip-audit`, `conventional-pre-commit`, `manage.py check`, `manage.py makemigrations --check` e `coverage`.
- O hook `pip-audit` recebe `.` para auditar as dependências do projeto declaradas em `pyproject.toml`. A instalação reproduzível continua sendo feita pelo `uv` com `uv.lock`. A auditoria consulta fontes externas de vulnerabilidades.
- **Esteira no GitHub Actions (`.github/workflows/ci.yml`):** executada em todo `push` e `pull_request` na job `qualidade` (`ubuntu-latest`), instalando dependências travadas (`uv sync --locked`), rodando `pre-commit run --all-files`, validando testes com `--shuffle` + limite de 95% de cobertura e verificando todas as mensagens de commit com `conventional-pre-commit` via `git rev-list`.
- Todas as integrantes assinam seus commits com chave SSH (`Verified` no GitHub).

### Hooks locais no Windows

```powershell
uv run python -m pre_commit install --install-hooks
uv run python -m pre_commit run --all-files
```

## Links e rastreabilidade de IA

- Repositório público: [FixIt no GitHub](https://github.com/marisarinho/fixit)
- Proposta aprovada (Google Docs): **[PENDENTE: inserir link compartilhável da proposta aprovada]**
- Instruções para assistentes de IA: `AGENTS.md`
- Registro de prompts mantidos: `PROMPTS.md`
- Documentação técnica em `docs/`: `docs/planejamento-inicial.md`, `docs/autenticacao.md` e `docs/fluxo-tecnico.md`
