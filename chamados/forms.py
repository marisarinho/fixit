from django import forms

from .models import Chamado


class ChamadoForm(forms.ModelForm):
    class Meta:
        model = Chamado
        fields = ["titulo", "local", "descricao", "urgencia"]


class ComentarioForm(forms.Form):
    mensagem = forms.CharField(
        label="Comentário",
        widget=forms.Textarea(attrs={"rows": 3}),
    )


class AvaliacaoForm(forms.Form):
    nota = forms.IntegerField(
        label="Nota (1 a 5)",
        min_value=1,
        max_value=5,
    )


class SolucaoForm(forms.Form):
    solucao = forms.CharField(
        label="Solução aplicada",
        required=False,
        widget=forms.Textarea(attrs={"rows": 3, "required": True}),
    )
