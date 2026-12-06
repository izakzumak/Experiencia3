from django import forms
from django.core.validators import RegexValidator
from django.utils import timezone

from .models import Turma

FORMATOS_DATA = ["%d/%m/%Y", "%Y-%m-%d"]


class MatriculaForm(forms.Form):
    nome_crianca = forms.CharField(label="Nome da criança", max_length=150)
    data_nascimento = forms.DateField(label="Data de nascimento", input_formats=FORMATOS_DATA)
    nome_responsavel = forms.CharField(label="Nome do responsável", max_length=150)
    telefone = forms.CharField(
        label="Telefone",
        max_length=20,
        validators=[RegexValidator(r"^[\d\s()+\-]{8,20}$", "Informe um telefone válido, com DDD.")],
    )
    parentesco = forms.CharField(label="Parentesco (por exemplo, mãe ou avó)", max_length=50)
    turma = forms.ModelChoiceField(label="Turma", queryset=Turma.objects.none(), empty_label="Escolha a turma")
    consentimento = forms.BooleanField(
        label="O responsável autoriza o uso dos dados da criança",
        error_messages={"required": "Marque a autorização do responsável."},
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["turma"].queryset = Turma.objects.filter(ativa=True)
        for campo in self.fields.values():
            if not isinstance(campo.widget, forms.CheckboxInput):
                campo.widget.attrs["class"] = "form-control" if not isinstance(campo, forms.ModelChoiceField) else "form-select"
        self.fields["data_nascimento"].widget.attrs["placeholder"] = "dd/mm/aaaa"
        self.fields["consentimento"].widget.attrs["class"] = "form-check-input"

    def clean_data_nascimento(self):
        valor = self.cleaned_data["data_nascimento"]
        if valor > timezone.localdate():
            raise forms.ValidationError("A data de nascimento não pode ser futura.")
        return valor


class RelatorioForm(forms.Form):
    turma = forms.ModelChoiceField(label="Turma", queryset=Turma.objects.none(), empty_label=None)
    inicio = forms.DateField(label="De", input_formats=FORMATOS_DATA, widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"))
    fim = forms.DateField(label="Até", input_formats=FORMATOS_DATA, widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["turma"].queryset = Turma.objects.filter(ativa=True)
        self.fields["turma"].widget.attrs["class"] = "form-select"
        self.fields["inicio"].widget.attrs["class"] = "form-control"
        self.fields["fim"].widget.attrs["class"] = "form-control"

    def clean(self):
        dados = super().clean()
        inicio, fim = dados.get("inicio"), dados.get("fim")
        if inicio and fim and fim < inicio:
            raise forms.ValidationError("A data final não pode ser anterior à data inicial.")
        return dados
