from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Case, Count, Value, When
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import AvaliacaoForm, ChamadoForm, ComentarioForm, SolucaoForm
from .models import Chamado

SOLICITANTE = "Solicitante"
TECNICO = "Técnico"


def exigir_grupo(grupo):
    def decorador(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            if not request.user.groups.filter(name=grupo).exists():
                raise PermissionDenied
            return view_func(request, *args, **kwargs)

        return wrapper

    return decorador


def _renderizar_detalhe_solicitante(
    request,
    chamado,
    erro_cancelamento="",
    comentario_form=None,
    avaliacao_form=None,
    status=200,
):
    pode_comentar = chamado.status not in (
        Chamado.Status.CONCLUIDO,
        Chamado.Status.CANCELADO,
    )
    pode_avaliar = chamado.status == Chamado.Status.CONCLUIDO
    return render(
        request,
        "chamados/solicitante_detalhe.html",
        {
            "chamado": chamado,
            "erro_cancelamento": erro_cancelamento,
            "historico": chamado.historico.select_related("autor"),
            "comentario_form": comentario_form or ComentarioForm(),
            "avaliacao_form": avaliacao_form or AvaliacaoForm(),
            "pode_comentar": pode_comentar,
            "pode_avaliar": pode_avaliar,
        },
        status=status,
    )


def health(request):
    return HttpResponse("FixIt está no ar.")


def inicio(request):
    return render(request, "chamados/inicio.html")


@exigir_grupo(SOLICITANTE)
def lista_chamados_solicitante(request):
    chamados = Chamado.objects.filter(solicitante=request.user)
    status_selecionado = request.GET.get("status", "")
    status_validos = {valor for valor, _ in Chamado.Status.choices}
    if status_selecionado in status_validos:
        chamados = chamados.filter(status=status_selecionado)
    else:
        status_selecionado = ""
    return render(
        request,
        "chamados/solicitante_lista.html",
        {
            "chamados": chamados,
            "status_opcoes": Chamado.Status.choices,
            "status_selecionado": status_selecionado,
        },
    )


@exigir_grupo(SOLICITANTE)
def abrir_chamado(request):
    if request.method == "POST":
        form = ChamadoForm(request.POST)
        if form.is_valid():
            chamado = form.save(commit=False)
            chamado.solicitante = request.user
            chamado.save()
            messages.success(request, "Chamado aberto com sucesso.")
            return redirect("detalhe_chamado_solicitante", chamado_id=chamado.pk)
        return render(request, "chamados/solicitante_abrir.html", {"form": form}, status=400)
    form = ChamadoForm()
    return render(request, "chamados/solicitante_abrir.html", {"form": form})


@exigir_grupo(SOLICITANTE)
def detalhe_chamado_solicitante(request, chamado_id):
    chamado = get_object_or_404(Chamado, pk=chamado_id, solicitante=request.user)
    return _renderizar_detalhe_solicitante(request, chamado)


@exigir_grupo(SOLICITANTE)
@require_POST
def cancelar_chamado(request, chamado_id):
    chamado = get_object_or_404(Chamado, pk=chamado_id, solicitante=request.user)
    try:
        chamado.cancelar()
    except ValidationError as erro:
        return _renderizar_detalhe_solicitante(
            request,
            chamado,
            erro_cancelamento=" ".join(erro.messages),
            status=400,
        )
    messages.success(request, "Chamado cancelado com sucesso.")
    return redirect("detalhe_chamado_solicitante", chamado_id=chamado.pk)


@exigir_grupo(SOLICITANTE)
@require_POST
def comentar_chamado(request, chamado_id):
    chamado = get_object_or_404(Chamado, pk=chamado_id, solicitante=request.user)
    form = ComentarioForm(request.POST)
    if form.is_valid():
        try:
            chamado.adicionar_comentario(request.user, form.cleaned_data["mensagem"])
        except ValidationError as erro:
            for mensagem in erro.messages:
                form.add_error(None, mensagem)
        else:
            messages.success(request, "Comentário registrado com sucesso.")
            return redirect("detalhe_chamado_solicitante", chamado_id=chamado.pk)
    return _renderizar_detalhe_solicitante(
        request,
        chamado,
        comentario_form=form,
        status=400,
    )


@exigir_grupo(SOLICITANTE)
@require_POST
def avaliar_chamado(request, chamado_id):
    chamado = get_object_or_404(Chamado, pk=chamado_id, solicitante=request.user)
    form = AvaliacaoForm(request.POST)
    if form.is_valid():
        try:
            chamado.registrar_avaliacao(form.cleaned_data["nota"])
        except ValidationError as erro:
            for mensagem in erro.messages:
                form.add_error(None, mensagem)
        else:
            messages.success(request, "Avaliação registrada com sucesso.")
            return redirect("detalhe_chamado_solicitante", chamado_id=chamado.pk)
    return _renderizar_detalhe_solicitante(
        request,
        chamado,
        avaliacao_form=form,
        status=400,
    )


@exigir_grupo(TECNICO)
def fila_tecnico(request):
    prioridade = Case(
        When(urgencia=Chamado.Urgencia.ALTA, then=Value(0)),
        When(urgencia=Chamado.Urgencia.MEDIA, then=Value(1)),
        default=Value(2),
    )
    fila = Chamado.objects.filter(status=Chamado.Status.ABERTO).order_by(
        prioridade, "criado_em", "pk"
    )
    return render(request, "chamados/tecnico_lista.html", {"chamados": fila, "fila": True})


@exigir_grupo(TECNICO)
def atendimentos_tecnico(request):
    chamados = Chamado.objects.filter(tecnico=request.user)
    return render(request, "chamados/tecnico_lista.html", {"chamados": chamados})


@exigir_grupo(TECNICO)
@require_POST
def assumir_chamado(request, chamado_id):
    assumiu = Chamado.objects.filter(
        pk=chamado_id, status=Chamado.Status.ABERTO, tecnico__isnull=True
    ).update(tecnico=request.user, status=Chamado.Status.EM_ANDAMENTO)
    if not assumiu:
        messages.error(request, "Este chamado não está mais disponível para assumir.")
        return redirect("area_tecnico")
    return redirect("detalhe_chamado_tecnico", chamado_id=chamado_id)


def _renderizar_atendimento(request, chamado, comentario_form=None, solucao_form=None, status=200):
    return render(
        request,
        "chamados/tecnico_detalhe.html",
        {
            "chamado": chamado,
            "historico": chamado.historico.select_related("autor"),
            "comentario_form": comentario_form or ComentarioForm(),
            "solucao_form": solucao_form or SolucaoForm(),
            "em_andamento": chamado.status == Chamado.Status.EM_ANDAMENTO,
        },
        status=status,
    )


@exigir_grupo(TECNICO)
def detalhe_chamado_tecnico(request, chamado_id):
    chamado = get_object_or_404(Chamado, pk=chamado_id, tecnico=request.user)
    return _renderizar_atendimento(request, chamado)


@exigir_grupo(TECNICO)
@require_POST
@transaction.atomic
def atualizar_chamado_tecnico(request, chamado_id):
    chamado = get_object_or_404(
        Chamado.objects.select_for_update(),
        pk=chamado_id,
        tecnico=request.user,
        status=Chamado.Status.EM_ANDAMENTO,
    )
    form = ComentarioForm(request.POST)
    if form.is_valid():
        chamado.adicionar_comentario(request.user, form.cleaned_data["mensagem"])
        messages.success(request, "Atualização registrada com sucesso.")
        return redirect("detalhe_chamado_tecnico", chamado_id=chamado_id)
    return _renderizar_atendimento(request, chamado, comentario_form=form, status=400)


@exigir_grupo(TECNICO)
@require_POST
@transaction.atomic
def concluir_chamado_tecnico(request, chamado_id):
    chamado = get_object_or_404(
        Chamado.objects.select_for_update(),
        pk=chamado_id,
        tecnico=request.user,
        status=Chamado.Status.EM_ANDAMENTO,
    )
    form = SolucaoForm(request.POST)
    if not form.is_valid():
        return _renderizar_atendimento(request, chamado, solucao_form=form, status=400)
    try:
        chamado.concluir(form.cleaned_data["solucao"])
    except ValidationError as erro:
        for mensagem in erro.messages:
            form.add_error("solucao", mensagem)
        chamado.refresh_from_db()
        return _renderizar_atendimento(request, chamado, solucao_form=form, status=400)
    messages.success(request, "Chamado concluído com sucesso.")
    return redirect("detalhe_chamado_tecnico", chamado_id=chamado_id)


@exigir_grupo(TECNICO)
def dashboard_tecnico(request):
    por_status = dict(Chamado.objects.order_by().values_list("status").annotate(total=Count("pk")))
    por_urgencia = dict(
        Chamado.objects.order_by().values_list("urgencia").annotate(total=Count("pk"))
    )
    return render(
        request,
        "chamados/tecnico_dashboard.html",
        {
            "contagens_status": [
                (rotulo, por_status.get(valor, 0)) for valor, rotulo in Chamado.Status.choices
            ],
            "contagens_urgencia": [
                (rotulo, por_urgencia.get(valor, 0)) for valor, rotulo in Chamado.Urgencia.choices
            ],
        },
    )
