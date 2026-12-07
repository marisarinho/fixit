from io import StringIO
from os import environ
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase

from chamados.models import Chamado, HistoricoChamado


class CargaInicialTests(TestCase):
    def test_carregar_dados_iniciais_cria_contas_e_cenarios_das_recusas(self):
        saida = StringIO()

        with patch.dict(environ):
            environ.pop("FIXIT_DEMO_PASSWORD", None)
            call_command("carregar_dados_iniciais", stdout=saida)

        self.assertIn("Dados iniciais do FixIt prontos.", saida.getvalue())

        usuario_model = get_user_model()
        solicitante = usuario_model.objects.get(username="solicitante")
        solicitante2 = usuario_model.objects.get(username="solicitante2")
        tecnico = usuario_model.objects.get(username="tecnico")

        self.assertTrue(solicitante.groups.filter(name="Solicitante").exists())
        self.assertTrue(solicitante2.groups.filter(name="Solicitante").exists())
        self.assertTrue(tecnico.groups.filter(name="Técnico").exists())

        for username in ("solicitante", "solicitante2", "tecnico"):
            with self.subTest(username=username):
                self.assertTrue(self.client.login(username=username, password="fixit1234"))

        self.assertEqual(Chamado.objects.count(), 6)
        self.assertEqual(HistoricoChamado.objects.count(), 2)

        status_presentes = set(Chamado.objects.values_list("status", flat=True))
        self.assertEqual(
            status_presentes,
            {
                Chamado.Status.ABERTO,
                Chamado.Status.EM_ANDAMENTO,
                Chamado.Status.CONCLUIDO,
                Chamado.Status.CANCELADO,
            },
        )

        urgencias_presentes = set(Chamado.objects.values_list("urgencia", flat=True))
        self.assertEqual(
            urgencias_presentes,
            {
                Chamado.Urgencia.ALTA,
                Chamado.Urgencia.MEDIA,
                Chamado.Urgencia.BAIXA,
            },
        )

        chamado_concluido = Chamado.objects.get(status=Chamado.Status.CONCLUIDO)
        self.assertTrue(chamado_concluido.solucao)
        self.assertIsNone(chamado_concluido.nota_avaliacao)

    def test_carregar_dados_iniciais_e_idempotente(self):
        call_command("carregar_dados_iniciais", stdout=StringIO())
        usuario_model = get_user_model()
        total_usuarios = usuario_model.objects.count()

        call_command("carregar_dados_iniciais", stdout=StringIO())

        self.assertEqual(usuario_model.objects.count(), total_usuarios)
        self.assertEqual(Chamado.objects.count(), 6)
        self.assertEqual(HistoricoChamado.objects.count(), 2)
