from django.contrib.auth.models import Group, User
from django.core.exceptions import ValidationError
from django.test import Client, TestCase
from django.urls import reverse

from chamados.models import Chamado


class FluxoTecnicoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.solicitante = User.objects.create_user(username="solicitante")
        cls.tecnico = User.objects.create_user(username="tecnico")
        cls.outro_tecnico = User.objects.create_user(username="outro-tecnico")
        cls.solicitante.groups.add(Group.objects.get(name="Solicitante"))
        Group.objects.get(name="Técnico").user_set.add(cls.tecnico, cls.outro_tecnico)
        cls.baixa = cls.criar_chamado("Baixa", Chamado.Urgencia.BAIXA)
        cls.alta = cls.criar_chamado("Alta", Chamado.Urgencia.ALTA)
        cls.media = cls.criar_chamado("Média", Chamado.Urgencia.MEDIA)
        cls.atendimento = cls.criar_chamado(
            "Atendimento",
            Chamado.Urgencia.ALTA,
            status=Chamado.Status.EM_ANDAMENTO,
            tecnico=cls.tecnico,
        )

    @classmethod
    def criar_chamado(cls, titulo, urgencia, **campos):
        return Chamado.objects.create(
            titulo=titulo,
            local="Laboratório",
            descricao="Reparar equipamento",
            urgencia=urgencia,
            solicitante=cls.solicitante,
            **campos,
        )

    def setUp(self):
        self.client.force_login(self.tecnico)

    def rota(self, nome, chamado=None):
        return reverse(nome, args=[(chamado or self.atendimento).pk])

    def test_fila_traz_apenas_abertos_por_urgencia_e_antiguidade(self):
        alta_recente = self.criar_chamado("Alta recente", Chamado.Urgencia.ALTA)
        resposta = self.client.get(reverse("area_tecnico"))

        self.assertContains(resposta, "Fila de chamados abertos")
        self.assertQuerySetEqual(
            resposta.context["chamados"], [self.alta, alta_recente, self.media, self.baixa]
        )

    def test_protecao_de_todas_as_rotas_tecnicas(self):
        rotas = [
            ("get", reverse("area_tecnico")),
            ("get", reverse("atendimentos_tecnico")),
            ("get", reverse("dashboard_tecnico")),
            ("get", self.rota("detalhe_chamado_tecnico")),
            ("post", self.rota("assumir_chamado", self.alta)),
            ("post", self.rota("atualizar_chamado_tecnico")),
            ("post", self.rota("concluir_chamado_tecnico")),
        ]
        self.client.force_login(self.solicitante)
        anonimo = Client()
        for metodo, url in rotas:
            with self.subTest(url=url):
                self.assertEqual(getattr(self.client, metodo)(url).status_code, 403)
                self.assertRedirects(
                    getattr(anonimo, metodo)(url), f"{reverse('login')}?next={url}"
                )

    def test_assumir_exige_post_e_csrf_e_grava_responsavel(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.tecnico)
        url = self.rota("assumir_chamado", self.alta)
        self.assertEqual(client.get(url).status_code, 405)
        self.assertEqual(client.post(url).status_code, 403)
        client.get(reverse("area_tecnico"))

        resposta = client.post(url, {"csrfmiddlewaretoken": client.cookies["csrftoken"].value})

        self.assertRedirects(resposta, self.rota("detalhe_chamado_tecnico", self.alta))
        self.alta.refresh_from_db()
        self.assertEqual(self.alta.tecnico, self.tecnico)
        self.assertEqual(self.alta.status, Chamado.Status.EM_ANDAMENTO)

    def test_outro_tecnico_nao_pode_reassumir_chamado(self):
        url = self.rota("assumir_chamado", self.alta)
        self.client.post(url)
        self.client.force_login(self.outro_tecnico)

        resposta = self.client.post(url, follow=True)

        self.assertContains(resposta, "Este chamado não está mais disponível")
        self.alta.refresh_from_db()
        self.assertEqual(self.alta.tecnico, self.tecnico)

    def test_cancelamento_com_estado_antigo_nao_sobrescreve_atribuicao(self):
        self.client.post(self.rota("assumir_chamado", self.alta))

        with self.assertRaisesMessage(ValidationError, "Somente chamados abertos"):
            self.alta.cancelar()

        self.alta.refresh_from_db()
        self.assertEqual(self.alta.status, Chamado.Status.EM_ANDAMENTO)
        self.assertEqual(self.alta.tecnico, self.tecnico)

    def test_outro_tecnico_nao_acessa_nem_altera_atendimento(self):
        self.client.force_login(self.outro_tecnico)
        resposta = self.client.get(reverse("atendimentos_tecnico"))
        self.assertContains(resposta, "Meus atendimentos")
        self.assertQuerySetEqual(resposta.context["chamados"], [])
        self.assertEqual(self.client.get(self.rota("detalhe_chamado_tecnico")).status_code, 404)
        for rota, dados in (
            ("atualizar_chamado_tecnico", {"mensagem": "Tentativa sem autorização"}),
            ("concluir_chamado_tecnico", {"solucao": "Tentativa sem autorização"}),
        ):
            with self.subTest(rota=rota):
                self.assertEqual(self.client.post(self.rota(rota), dados).status_code, 404)
        self.atendimento.refresh_from_db()
        self.assertEqual(self.atendimento.tecnico, self.tecnico)
        self.assertEqual(self.atendimento.status, Chamado.Status.EM_ANDAMENTO)
        self.assertEqual(self.atendimento.solucao, "")
        self.assertFalse(self.atendimento.historico.exists())

    def test_registra_atualizacao_no_historico_compartilhado(self):
        resposta = self.client.post(
            self.rota("atualizar_chamado_tecnico"), {"mensagem": "Peça substituída."}
        )

        self.assertRedirects(resposta, self.rota("detalhe_chamado_tecnico"))
        registro = self.atendimento.historico.get()
        self.assertEqual(registro.autor, self.tecnico)
        self.assertEqual(registro.mensagem, "Peça substituída.")
        detalhe = self.client.get(self.rota("detalhe_chamado_tecnico"))
        self.assertContains(detalhe, "Peça substituída.")
        self.assertContains(detalhe, self.tecnico.username)
        self.client.force_login(self.solicitante)
        self.assertContains(
            self.client.get(self.rota("detalhe_chamado_solicitante")), "Peça substituída."
        )

    def test_atualizacao_vazia_e_recusada(self):
        resposta = self.client.post(self.rota("atualizar_chamado_tecnico"), {"mensagem": ""})

        self.assertEqual(resposta.status_code, 400)
        self.assertTrue(resposta.context["comentario_form"].errors)
        self.assertFalse(self.atendimento.historico.exists())

    def test_conclui_com_solucao_e_bloqueia_novas_atualizacoes(self):
        resposta = self.client.post(
            self.rota("concluir_chamado_tecnico"), {"solucao": "  Trocado o fusível.  "}
        )

        self.assertRedirects(resposta, self.rota("detalhe_chamado_tecnico"))
        self.atendimento.refresh_from_db()
        self.assertEqual(self.atendimento.solucao, "Trocado o fusível.")
        self.assertEqual(self.atendimento.status, Chamado.Status.CONCLUIDO)
        self.assertEqual(self.client.post(self.rota("atualizar_chamado_tecnico")).status_code, 404)

    def test_recusa_tres_bloqueia_conclusao_sem_solucao(self):
        for dados in ({}, {"solucao": ""}, {"solucao": "   "}):
            with self.subTest(dados=dados):
                resposta = self.client.post(self.rota("concluir_chamado_tecnico"), dados)

                self.assertContains(
                    resposta, "Informe a solução antes de concluir o chamado.", status_code=400
                )
                self.atendimento.refresh_from_db()
                self.assertEqual(self.atendimento.status, Chamado.Status.EM_ANDAMENTO)
                self.assertEqual(self.atendimento.solucao, "")

    def test_conclusao_recusa_caractere_nulo(self):
        resposta = self.client.post(self.rota("concluir_chamado_tecnico"), {"solucao": "\x00"})

        self.assertEqual(resposta.status_code, 400)
        self.assertTrue(resposta.context["solucao_form"].errors)

    def test_dashboard_conta_chamados_por_status_e_urgencia(self):
        self.criar_chamado("Cancelado", Chamado.Urgencia.BAIXA, status=Chamado.Status.CANCELADO)

        resposta = self.client.get(reverse("dashboard_tecnico"))

        self.assertContains(resposta, "Dashboard do técnico")
        self.assertEqual(
            dict(resposta.context["contagens_status"]),
            {"Aberto": 3, "Em andamento": 1, "Concluído": 0, "Cancelado": 1},
        )
        self.assertEqual(
            dict(resposta.context["contagens_urgencia"]), {"Alta": 2, "Média": 1, "Baixa": 2}
        )
