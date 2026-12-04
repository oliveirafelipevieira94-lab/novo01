from django import forms
from django.contrib.auth.models import User
from .models import Material, Pedido, Movimentacao, Setor, Perfil


class MaterialForm(forms.ModelForm):
    class Meta:
        model = Material
        fields = ['codigo', 'nome', 'categoria', 'unidade_medida']
        widgets = {
            'codigo': forms.TextInput(attrs={'placeholder': 'Ex: MAT-001'}),
            'nome': forms.TextInput(attrs={'placeholder': 'Ex: Resma de papel A4'}),
            'categoria': forms.TextInput(attrs={'placeholder': 'Ex: Expediente'}),
            'unidade_medida': forms.TextInput(attrs={'placeholder': 'Ex: Unidade / Resma'}),
        }


class EntradaForm(forms.ModelForm):
    class Meta:
        model = Movimentacao
        fields = ['material', 'quantidade', 'observacao']
        labels = {
            'material': 'Material',
            'quantidade': 'Quantidade de Entrada',
            'observacao': 'Observação / Nota Fiscal (opcional)',
        }

    def clean_quantidade(self):
        qtd = self.cleaned_data.get('quantidade')
        if qtd is None or qtd <= 0:
            raise forms.ValidationError("A quantidade de entrada deve ser maior que zero.")
        return qtd


class PedidoForm(forms.ModelForm):
    class Meta:
        model = Pedido
        fields = ['material', 'quantidade', 'justificativa']
        widgets = {
            'justificativa': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Descreva a finalidade do material para o setor...'}),
        }

    def clean_quantidade(self):
        qtd = self.cleaned_data.get('quantidade')
        if qtd is None or qtd <= 0:
            raise forms.ValidationError("A quantidade solicitada deve ser maior que zero.")
        return qtd


class CadastroSolicitanteForm(forms.Form):
    nome_completo = forms.CharField(label='Nome Completo', max_length=150)
    username = forms.CharField(label='Usuário de Acesso (Login)', max_length=150)
    senha = forms.CharField(label='Senha Inicial', widget=forms.PasswordInput)
    setor = forms.ModelChoiceField(label='Setor de Lotação', queryset=Setor.objects.all())
    tipo = forms.ChoiceField(label='Perfil de Acesso', choices=Perfil.TIPO_CHOICES, initial='SOLICITANTE')

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Este nome de usuário já está em uso.")
        return username
