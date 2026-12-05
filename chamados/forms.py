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
