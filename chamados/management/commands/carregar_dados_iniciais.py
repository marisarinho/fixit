import os

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand

from chamados.models import Chamado, HistoricoChamado


class Command(BaseCommand):
    help = "Popula grupos, usuários de demonstração e chamados iniciais do FixIt."

    def _garantir_usuario(self, username, nome, sobrenome, email, grupo, senha):
        usuario_model = get_user_model()
        usuario, criado = usuario_model.objects.get_or_create(
            username=username,
            defaults={
                "first_name": nome,
                "last_name": sobrenome,
                "email": email,
            },
        )
        if criado:
            usuario.set_password(senha)
            usuario.save(update_fields=["password"])
        usuario.groups.add(grupo)
        return usuario

    def handle(self, *args, **options):
        senha_padrao = os.environ.get("FIXIT_DEMO_PASSWORD", "fixit1234")
        grupo_solicitante, _ = Group.objects.get_or_create(name="Solicitante")
        grupo_tecnico, _ = Group.objects.get_or_create(name="Técnico")

        solicitante = self._garantir_usuario(
            "solicitante",
            "Ana",
            "Solicitante",
            "solicitante@fixit.local",
            grupo_solicitante,
            senha_padrao,
        )
        solicitante2 = self._garantir_usuario(
            "solicitante2",
            "Bruno",
            "Colaborador",
            "solicitante2@fixit.local",
            grupo_solicitante,
            senha_padrao,
        )
        tecnico = self._garantir_usuario(
            "tecnico",
            "Carlos",
            "Técnico",
            "tecnico@fixit.local",
            grupo_tecnico,
            senha_padrao,
        )

        chamados_iniciais = [
            {
                "titulo": "Vazamento na torneira do refeitório",
                "solicitante": solicitante,
                "defaults": {
                    "local": "Refeitório — 1º andar",
                    "descricao": "Torneira da pia central pingando continuamente.",
                    "urgencia": Chamado.Urgencia.ALTA,
                    "status": Chamado.Status.ABERTO,
                },
                "mensagem_inicial": "",
            },
            {
                "titulo": "Projetor sem sinal HDMI",
                "solicitante": solicitante,
                "defaults": {
                    "local": "Sala de Reuniões 2",
                    "descricao": "Projetor liga, mas não reconhece cabos HDMI.",
                    "urgencia": Chamado.Urgencia.MEDIA,
                    "status": Chamado.Status.ABERTO,
                },
                "mensagem_inicial": "",
            },
            {
                "titulo": "Dobradiça da porta rangendo",
                "solicitante": solicitante2,
                "defaults": {
                    "local": "Almoxarifado",
                    "descricao": "Porta principal precisa de lubrificação ou ajuste.",
                    "urgencia": Chamado.Urgencia.BAIXA,
                    "status": Chamado.Status.ABERTO,
                },
                "mensagem_inicial": "",
            },
            {
                "titulo": "Ar-condicionado sem gelar",
                "solicitante": solicitante,
                "defaults": {
                    "local": "Laboratório de Informática 1",
                    "descricao": "Equipamento ventilando em temperatura ambiente.",
                    "urgencia": Chamado.Urgencia.ALTA,
                    "status": Chamado.Status.EM_ANDAMENTO,
                    "tecnico": tecnico,
                },
                "mensagem_inicial": "Inspeção inicial realizada; verificando carga de gás e filtro.",
            },
            {
                "titulo": "Lâmpada queimada no corredor",
                "solicitante": solicitante,
                "defaults": {
                    "local": "Bloco B — 2º andar",
                    "descricao": "Luminária próxima às escadas não acende.",
                    "urgencia": Chamado.Urgencia.MEDIA,
                    "status": Chamado.Status.CONCLUIDO,
                    "tecnico": tecnico,
                    "solucao": "Substituída a lâmpada LED tubular de 18W e testado o interruptor.",
                },
                "mensagem_inicial": "Atendimento concluído após troca da lâmpada.",
            },
            {
                "titulo": "Troca de pilha do relógio de parede",
                "solicitante": solicitante,
                "defaults": {
                    "local": "Recepção",
                    "descricao": "Relógio parou durante a manhã.",
                    "urgencia": Chamado.Urgencia.BAIXA,
                    "status": Chamado.Status.CANCELADO,
                },
                "mensagem_inicial": "",
            },
        ]

        for dados in chamados_iniciais:
            chamado, criado = Chamado.objects.get_or_create(
                titulo=dados["titulo"],
                solicitante=dados["solicitante"],
                defaults=dados["defaults"],
            )
            if criado and dados["mensagem_inicial"]:
                HistoricoChamado.objects.create(
                    chamado=chamado,
                    autor=tecnico,
                    mensagem=dados["mensagem_inicial"],
                )

        self.stdout.write(self.style.SUCCESS("Dados iniciais do FixIt prontos."))
