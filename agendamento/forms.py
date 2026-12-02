from django import forms
from .models import *
from django.contrib.auth.forms import UserCreationForm

class ClienteForms(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ['usuario', 'cpf', 'nome', 'telefone', 'email', 'faixa_etaria', 'sexo']

class BarbeiroForms(forms.ModelForm):
    class Meta:
        model = Barbeiro
        fields = ['usuario', 'nome', 'especialidade', 'telefone']

class ServicoForms(forms.ModelForm):
    class Meta:
        model = Servico
        fields = ['tipo', 'duracao', 'preco', 'ativo']

class AgendamentoForms(forms.ModelForm):
    class Meta:
        model = Agendamento
        fields = ['data_agendamento', 'horario', 'observacao', 'cliente', 'servico', 'barbeiro', 'total']
    
    def __init__(self, *args, usuario_logado=None, **kwargs):
        super().__init__(*args, **kwargs)
        if usuario_logado:
            if usuario_logado.tipo_usuario == 'USUARIO':
                cliente = Cliente.objects.get(usuario=usuario_logado)
                self.fields['cliente'].queryset = Cliente.objects.filter(
                    pk=cliente.pk
                ) if cliente else Cliente.objects.none()
                self.fields['cliente'].initial = cliente
                self.fields['cliente'].disabled = True
            else:
                self.fields['cliente'].queryset = Cliente.objects.all()

class LoginForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ['username', 'password']

class GaleriaForms(forms.ModelForm):
    class Meta:
        model = Galeria
        fields = '__all__'

class UsuarioForms(UserCreationForm):
    class Meta:
        model = Usuario
        fields = ['username', 'first_name', 'last_name', 'email']


class ClienteCadastroForms(forms.ModelForm):
    class Meta:
        model = Cliente
        exclude = ['usuario', 'email']