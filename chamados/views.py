from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ChamadoForm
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


def health(request):
    return HttpResponse("FixIt está no ar.")


def inicio(request):
    return render(request, "chamados/inicio.html")


@login_required
def area(request, grupo):
    if not request.user.groups.filter(name=grupo).exists():
        raise PermissionDenied
    return render(request, "chamados/area.html", {"grupo": grupo})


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
    return render(request, "chamados/solicitante_detalhe.html", {"chamado": chamado})
