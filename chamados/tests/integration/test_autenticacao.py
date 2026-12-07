from django.contrib.auth.models import Group, User
from django.test import Client, TestCase
from django.urls import reverse


class AutenticacaoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.senha = "senha-de-teste"
        cls.solicitante = User.objects.create_user(username="solicitante", password=cls.senha)
        cls.tecnico = User.objects.create_user(username="tecnico", password=cls.senha)
        cls.sem_grupo = User.objects.create_user(username="sem-grupo")
        cls.solicitante.groups.add(Group.objects.get(name="Solicitante"))
        cls.tecnico.groups.add(Group.objects.get(name="Técnico"))

    def test_login_valido_redireciona_para_inicio(self):
        response = self.client.post(
            reverse("login"), {"username": self.solicitante.username, "password": self.senha}
        )

        self.assertRedirects(response, reverse("inicio"))
        self.assertEqual(response.wsgi_request.user, self.solicitante)

    def test_login_invalido_mostra_erros(self):
        response = self.client.post(
            reverse("login"), {"username": self.solicitante.username, "password": "incorreta"}
        )

        self.assertContains(response, "Entrar no FixIt")
        self.assertTrue(response.context["form"].non_field_errors())
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_login_retorna_para_area_solicitada(self):
        area = reverse("area_tecnico")
        response = self.client.post(
            reverse("login"),
            {"username": self.tecnico.username, "password": self.senha, "next": area},
        )

        self.assertRedirects(response, area)

    def test_logout_exige_post_com_csrf_e_encerra_sessao(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.solicitante)
        sair = reverse("logout")
        area = reverse("area_solicitante")

        self.assertEqual(client.get(sair).status_code, 405)
        self.assertEqual(client.post(sair).status_code, 403)
        self.assertEqual(client.get(area).status_code, 200)

        response = client.post(sair, {"csrfmiddlewaretoken": client.cookies["csrftoken"].value})

        self.assertRedirects(response, reverse("inicio"))
        self.assertRedirects(client.get(area), f"{reverse('login')}?next={area}")

    def test_anonimo_e_redirecionado_das_areas_para_login(self):
        for rota in ("area_solicitante", "area_tecnico"):
            with self.subTest(rota=rota):
                area = reverse(rota)
                self.assertRedirects(self.client.get(area), f"{reverse('login')}?next={area}")

    def test_solicitante_acessa_apenas_sua_area(self):
        self.client.force_login(self.solicitante)

        self.assertContains(self.client.get(reverse("area_solicitante")), "<h1>Solicitante</h1>")
        self.assertEqual(self.client.get(reverse("area_tecnico")).status_code, 403)

    def test_tecnico_acessa_apenas_sua_area(self):
        self.client.force_login(self.tecnico)

        self.assertContains(self.client.get(reverse("area_tecnico")), "<h1>Técnico</h1>")
        self.assertEqual(self.client.get(reverse("area_solicitante")).status_code, 403)

    def test_usuario_sem_grupo_nao_acessa_as_areas(self):
        self.client.force_login(self.sem_grupo)

        for rota in ("area_solicitante", "area_tecnico"):
            with self.subTest(rota=rota):
                self.assertEqual(self.client.get(reverse(rota)).status_code, 403)

    def test_menu_reflete_sessao_e_grupos(self):
        inicio = reverse("inicio")
        link_login = f'href="{reverse("login")}"'
        acao_logout = f'action="{reverse("logout")}"'
        response = self.client.get(inicio)
        self.assertContains(response, link_login)
        self.assertNotContains(response, acao_logout)

        for usuario, permitida, bloqueada in (
            (self.solicitante, "area_solicitante", "area_tecnico"),
            (self.tecnico, "area_tecnico", "area_solicitante"),
        ):
            with self.subTest(usuario=usuario.username):
                self.client.force_login(usuario)
                response = self.client.get(inicio)
                self.assertContains(response, f'href="{reverse(permitida)}"')
                self.assertNotContains(response, f'href="{reverse(bloqueada)}"')
                self.assertContains(response, acao_logout)
                self.assertNotContains(response, link_login)
