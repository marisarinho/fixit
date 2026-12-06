# Fluxo do Técnico

- H6. Mostrar os chamados abertos por urgência alta, média e baixa. Dentro de cada urgência, priorizar os mais antigos.
- H7. Assumir por POST com CSRF. A atualização no banco exige que o chamado esteja aberto e sem responsável e grava o técnico e o novo status juntos.
- H8. Mostrar os atendimentos atribuídos ao técnico autenticado. Permitir atualizações durante o atendimento usando o histórico compartilhado com o solicitante.
- H9. Encaminhar o texto ao método `Chamado.concluir`. A Recusa 3 vem do próprio modelo, e a tela mostra o erro quando o método recusa a solução.
- H10. Mostrar contagens globais por status e urgência, com zero nas categorias vazias.
- Reusar a proteção por grupo do Solicitante para as rotas técnicas e restringir o detalhe e as alterações ao responsável.
