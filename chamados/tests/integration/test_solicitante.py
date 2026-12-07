from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from chamados.models import Chamado, HistoricoChamado


class SolicitanteFluxoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.solicitante = User.objects.create_user(username="solicitante1", password="senha")
        cls.outro_solicitante = User.objects.create_user(username="solicitante2", password="senha")
        cls.tecnico = User.objects.create_user(username="tecnico1", password="senha")
        cls.sem_grupo = User.objects.create_user(username="semgrupo", password="senha")

        grupo_solicitante = Group.objects.get(name="Solicitante")
        grupo_tecnico = Group.objects.get(name="Técnico")
        cls.solicitante.groups.add(grupo_solicitante)
        cls.outro_solicitante.groups.add(grupo_solicitante)
        cls.tecnico.groups.add(grupo_tecnico)

    def setUp(self):
        self.chamado_aberto = Chamado.objects.create(
            titulo="Ar-condicionado pingando",
            local="Sala 101",
            descricao="Água escorrendo pela parede.",
            urgencia=Chamado.Urgencia.ALTA,
            status=Chamado.Status.ABERTO,
            solicitante=self.solicitante,
        )
        self.chamado_em_andamento = Chamado.objects.create(
            titulo="Ventilador com ruído",
            local="Sala 202",
            descricao="Barulho forte ao ligar.",
            urgencia=Chamado.Urgencia.MEDIA,
            status=Chamado.Status.EM_ANDAMENTO,
            solicitante=self.solicitante,
            tecnico=self.tecnico,
        )
        self.chamado_concluido = Chamado.objects.create(
            titulo="Tomada solta",
            local="Laboratório 3",
            descricao="Tomada sem fixação na parede.",
            urgencia=Chamado.Urgencia.BAIXA,
            status=Chamado.Status.CONCLUIDO,
            solicitante=self.solicitante,
            tecnico=self.tecnico,
            solucao="Espelho e suporte substituídos.",
        )
        self.chamado_cancelado = Chamado.objects.create(
            titulo="Cadeira quebrada",
            local="Auditório",
            descricao="Encosto solto.",
            urgencia=Chamado.Urgencia.BAIXA,
            status=Chamado.Status.CANCELADO,
            solicitante=self.solicitante,
        )
        self.chamado_outro = Chamado.objects.create(
            titulo="Porta emperrada",
            local="Biblioteca",
            descricao="Fechadura travando.",
            urgencia=Chamado.Urgencia.MEDIA,
            status=Chamado.Status.ABERTO,
            solicitante=self.outro_solicitante,
        )

    def test_anonimo_e_redirecionado_para_login_nas_rotas_do_solicitante(self):
        rotas = (
            reverse("area_solicitante"),
            reverse("abrir_chamado"),
            reverse("detalhe_chamado_solicitante", args=[self.chamado_aberto.pk]),
        )
        for rota in rotas:
            with self.subTest(rota=rota):
                response = self.client.get(rota)
                self.assertRedirects(response, f"{reverse('login')}?next={rota}")

    def test_tecnico_e_usuario_sem_grupo_recebem_403_nas_rotas_do_solicitante(self):
        rotas_get = (
            reverse("area_solicitante"),
            reverse("abrir_chamado"),
            reverse("detalhe_chamado_solicitante", args=[self.chamado_aberto.pk]),
        )
        rotas_post = (
            (reverse("cancelar_chamado", args=[self.chamado_aberto.pk]), {}),
            (
                reverse("comentar_chamado", args=[self.chamado_aberto.pk]),
                {"mensagem": "Tentativa sem autorização"},
            ),
            (reverse("avaliar_chamado", args=[self.chamado_concluido.pk]), {"nota": 5}),
        )
        for usuario in (self.tecnico, self.sem_grupo):
            self.client.force_login(usuario)
            for rota in rotas_get:
                with self.subTest(usuario=usuario.username, rota=rota):
                    self.assertEqual(self.client.get(rota).status_code, 403)
            for rota, dados in rotas_post:
                with self.subTest(usuario=usuario.username, rota=rota):
                    self.assertEqual(self.client.post(rota, dados).status_code, 403)
            self.chamado_aberto.refresh_from_db()
            self.chamado_concluido.refresh_from_db()
            self.assertEqual(self.chamado_aberto.status, Chamado.Status.ABERTO)
            self.assertFalse(self.chamado_aberto.historico.exists())
            self.assertIsNone(self.chamado_concluido.nota_avaliacao)

    def test_solicitante_nao_acessa_area_do_tecnico(self):
        self.client.force_login(self.solicitante)

        response = self.client.get(reverse("area_tecnico"))

        self.assertEqual(response.status_code, 403)

    def test_solicitante_nao_acessa_nem_altera_chamado_de_outro_usuario(self):
        self.client.force_login(self.solicitante)
        self.chamado_concluido.solicitante = self.outro_solicitante
        self.chamado_concluido.save(update_fields=["solicitante"])

        detalhe = self.client.get(
            reverse("detalhe_chamado_solicitante", args=[self.chamado_outro.pk])
        )
        cancelar = self.client.post(reverse("cancelar_chamado", args=[self.chamado_outro.pk]))
        comentar = self.client.post(
            reverse("comentar_chamado", args=[self.chamado_outro.pk]),
            {"mensagem": "Tentativa"},
        )
        avaliar = self.client.post(
            reverse("avaliar_chamado", args=[self.chamado_concluido.pk]),
            {"nota": 5},
        )

        self.assertEqual(detalhe.status_code, 404)
        self.assertEqual(cancelar.status_code, 404)
        self.assertEqual(comentar.status_code, 404)
        self.assertEqual(avaliar.status_code, 404)
        self.chamado_outro.refresh_from_db()
        self.chamado_concluido.refresh_from_db()
        self.assertEqual(self.chamado_outro.status, Chamado.Status.ABERTO)
        self.assertFalse(self.chamado_outro.historico.exists())
        self.assertIsNone(self.chamado_concluido.nota_avaliacao)

    def test_abrir_chamado_cria_registro_e_redireciona_para_detalhe(self):
        self.client.force_login(self.solicitante)

        get_response = self.client.get(reverse("abrir_chamado"))
        self.assertEqual(get_response.status_code, 200)
        self.assertContains(get_response, "<h1>Abrir chamado</h1>")

        post_response = self.client.post(
            reverse("abrir_chamado"),
            {
                "titulo": "Lâmpada queimada",
                "local": "Corredor B",
                "descricao": "Luminária apagada perto da escada.",
                "urgencia": Chamado.Urgencia.ALTA,
            },
        )

        novo = Chamado.objects.get(titulo="Lâmpada queimada")
        self.assertEqual(novo.solicitante, self.solicitante)
        self.assertEqual(novo.status, Chamado.Status.ABERTO)
        self.assertRedirects(
            post_response,
            reverse("detalhe_chamado_solicitante", args=[novo.pk]),
        )

    def test_abrir_chamado_com_dados_invalidos_mantem_formulario(self):
        self.client.force_login(self.solicitante)
        total_antes = Chamado.objects.count()

        response = self.client.post(
            reverse("abrir_chamado"),
            {
                "titulo": "",
                "local": "",
                "descricao": "",
                "urgencia": "invalida",
            },
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Chamado.objects.count(), total_antes)
        self.assertTrue(response.context["form"].errors)

    def test_lista_exibe_apenas_proprios_chamados_e_filtra_por_status(self):
        self.client.force_login(self.solicitante)

        response_todos = self.client.get(reverse("area_solicitante"))
        self.assertContains(response_todos, "<h1>Solicitante</h1>")
        self.assertContains(response_todos, self.chamado_aberto.titulo)
        self.assertContains(response_todos, self.chamado_concluido.titulo)
        self.assertNotContains(response_todos, self.chamado_outro.titulo)

        response_abertos = self.client.get(
            reverse("area_solicitante"), {"status": Chamado.Status.ABERTO}
        )
        self.assertContains(response_abertos, self.chamado_aberto.titulo)
        self.assertNotContains(response_abertos, self.chamado_concluido.titulo)

        response_invalido = self.client.get(reverse("area_solicitante"), {"status": "desconhecido"})
        self.assertContains(response_invalido, self.chamado_aberto.titulo)
        self.assertContains(response_invalido, self.chamado_concluido.titulo)

    def test_detalhe_exibe_dados_completos_do_chamado(self):
        self.client.force_login(self.solicitante)

        response = self.client.get(
            reverse("detalhe_chamado_solicitante", args=[self.chamado_concluido.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.chamado_concluido.titulo)
        self.assertContains(response, self.chamado_concluido.solucao)
        self.assertContains(response, self.tecnico.username)
        self.assertContains(response, "Comentários encerrados para este chamado.")

    def test_cancelar_chamado_aberto_atualiza_status(self):
        self.client.force_login(self.solicitante)

        response = self.client.post(reverse("cancelar_chamado", args=[self.chamado_aberto.pk]))

        self.assertRedirects(
            response,
            reverse("detalhe_chamado_solicitante", args=[self.chamado_aberto.pk]),
        )
        self.chamado_aberto.refresh_from_db()
        self.assertEqual(self.chamado_aberto.status, Chamado.Status.CANCELADO)

    def test_recusa_cancelar_chamado_que_nao_esta_aberto(self):
        self.client.force_login(self.solicitante)
        chamados = (
            self.chamado_em_andamento,
            self.chamado_concluido,
            self.chamado_cancelado,
        )
        for chamado in chamados:
            status_anterior = chamado.status
            with self.subTest(status=status_anterior):
                response = self.client.post(reverse("cancelar_chamado", args=[chamado.pk]))
                self.assertEqual(response.status_code, 400)
                self.assertContains(
                    response,
                    "Somente chamados abertos podem ser cancelados.",
                    status_code=400,
                )
                chamado.refresh_from_db()
                self.assertEqual(chamado.status, status_anterior)

    def test_comentar_chamado_aberto_ou_em_andamento_registra_historico(self):
        self.client.force_login(self.solicitante)

        for chamado, texto in (
            (self.chamado_aberto, "Barulho aumentou hoje."),
            (self.chamado_em_andamento, "Sala liberada após as 14h."),
        ):
            with self.subTest(status=chamado.status):
                response = self.client.post(
                    reverse("comentar_chamado", args=[chamado.pk]),
                    {"mensagem": texto},
                )
                self.assertRedirects(
                    response,
                    reverse("detalhe_chamado_solicitante", args=[chamado.pk]),
                )
                detalhe = self.client.get(reverse("detalhe_chamado_solicitante", args=[chamado.pk]))
                self.assertContains(detalhe, texto)
                self.assertTrue(
                    HistoricoChamado.objects.filter(
                        chamado=chamado,
                        autor=self.solicitante,
                        mensagem=texto,
                    ).exists()
                )

    def test_comentar_chamado_com_mensagem_em_branco_nao_registra(self):
        self.client.force_login(self.solicitante)
        total_antes = HistoricoChamado.objects.count()

        response = self.client.post(
            reverse("comentar_chamado", args=[self.chamado_aberto.pk]),
            {"mensagem": "   "},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(HistoricoChamado.objects.count(), total_antes)
        self.assertTrue(response.context["comentario_form"].errors)

    def test_recusa_1_bloqueia_comentario_em_chamado_concluido_ou_cancelado(self):
        self.client.force_login(self.solicitante)
        total_antes = HistoricoChamado.objects.count()

        for chamado in (self.chamado_concluido, self.chamado_cancelado):
            with self.subTest(status=chamado.status):
                response = self.client.post(
                    reverse("comentar_chamado", args=[chamado.pk]),
                    {"mensagem": "Informação extra."},
                )
                self.assertEqual(response.status_code, 400)
                self.assertContains(
                    response,
                    "Não é possível comentar um chamado concluído ou cancelado.",
                    status_code=400,
                )

        self.assertEqual(HistoricoChamado.objects.count(), total_antes)

    def test_avaliar_chamado_concluido_registra_nota(self):
        self.client.force_login(self.solicitante)

        for nota in (1, 5):
            with self.subTest(nota=nota):
                response = self.client.post(
                    reverse("avaliar_chamado", args=[self.chamado_concluido.pk]),
                    {"nota": nota},
                )
                self.assertRedirects(
                    response,
                    reverse("detalhe_chamado_solicitante", args=[self.chamado_concluido.pk]),
                )
                self.chamado_concluido.refresh_from_db()
                self.assertEqual(self.chamado_concluido.nota_avaliacao, nota)
                detalhe = self.client.get(
                    reverse("detalhe_chamado_solicitante", args=[self.chamado_concluido.pk])
                )
                self.assertContains(detalhe, f"Avaliação atual: {nota}/5.")

    def test_avaliar_chamado_com_nota_invalida_nao_altera_registro(self):
        self.client.force_login(self.solicitante)

        for nota in (0, 6, ""):
            with self.subTest(nota=nota):
                response = self.client.post(
                    reverse("avaliar_chamado", args=[self.chamado_concluido.pk]),
                    {"nota": nota},
                )
                self.assertEqual(response.status_code, 400)
                self.assertTrue(response.context["avaliacao_form"].errors)
                self.chamado_concluido.refresh_from_db()
                self.assertIsNone(self.chamado_concluido.nota_avaliacao)

    def test_recusa_2_bloqueia_avaliacao_antes_da_conclusao(self):
        self.client.force_login(self.solicitante)
        chamados = (
            self.chamado_aberto,
            self.chamado_em_andamento,
            self.chamado_cancelado,
        )
        for chamado in chamados:
            with self.subTest(status=chamado.status):
                response = self.client.post(
                    reverse("avaliar_chamado", args=[chamado.pk]),
                    {"nota": 4},
                )
                self.assertEqual(response.status_code, 400)
                self.assertContains(
                    response,
                    "A avaliação só pode ser registrada após a conclusão.",
                    status_code=400,
                )
                chamado.refresh_from_db()
                self.assertIsNone(chamado.nota_avaliacao)

    def test_acoes_do_solicitante_exigem_post(self):
        self.client.force_login(self.solicitante)

        for rota in ("cancelar_chamado", "comentar_chamado", "avaliar_chamado"):
            with self.subTest(rota=rota):
                response = self.client.get(reverse(rota, args=[self.chamado_aberto.pk]))
                self.assertEqual(response.status_code, 405)
