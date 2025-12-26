from django import forms
from .models import Empresa


class EmpresaForm(forms.ModelForm):
    class Meta:
        model = Empresa
        # AQUI VOCÊ ESCOLHE O QUE ELE PODE MEXER
        fields = [
            "nome",
            "descricao",
            "categoria",
            "telefone",
            "whatsapp",
            "email",
            "instagram",
            "endereco",
            "bairro",
            "cidade",
            "estado",
            "horario_funcionamento",
            "logo",
            "banner",
        ]
        widgets = {
            "descricao": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Vamos adicionar estilo CSS aos campos para ficarem bonitos
        for field in self.fields:
            self.fields[field].widget.attrs.update({"class": "form-input"})
