from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.shortcuts import render

SOLICITANTE = "Solicitante"
TECNICO = "Técnico"


def health(request):
    return HttpResponse("FixIt está no ar.")


def inicio(request):
    return render(request, "chamados/inicio.html")


@login_required
def area(request, grupo):
    if not request.user.groups.filter(name=grupo).exists():
        raise PermissionDenied
    return render(request, "chamados/area.html", {"grupo": grupo})
