from .views import SOLICITANTE, TECNICO


def papeis(request):
    if not request.user.is_authenticated:
        return {}

    grupos = set(request.user.groups.values_list("name", flat=True))
    return {
        "eh_solicitante": SOLICITANTE in grupos,
        "eh_tecnico": TECNICO in grupos,
    }
