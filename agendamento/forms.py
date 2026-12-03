from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Agendamento, Barbeiro, Cliente, Galeria, Servico, Usuario


class SelectComDados(forms.Select):
    def __init__(self, *args, valores, **kwargs):
        self.valores = valores
        super().__init__(*args, **kwargs)

    def create_option(self, name, value, label, selected, index, subindex=None, attrs=None):
        option = super().create_option(name, value, label, selected, index, subindex, attrs)
        dados = self.valores.get(str(value), {})
        for atributo, valor in dados.items():
            option['attrs'][atributo] = valor
        return option


class EmailForms(forms.ModelForm):
    email = forms.EmailField(label='E-mail')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'Nome de usuário'

    def clean_email(self):
        email = self.cleaned_data['email']
        if Usuario.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Este e-mail já está cadastrado.')
        return email

    def clean_username(self):
        username = self.cleaned_data['username']
        if Usuario.objects.filter(username__iexact=username).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Este nome de usuário já está em uso.')
        return username

    class Meta:
        model = Usuario
        fields = ['username', 'email']


class UsuarioForms(UserCreationForm, EmailForms):
    class Meta(UserCreationForm.Meta):
        model = Usuario
        fields = ['username', 'email']


class ClienteForms(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ['cpf', 'telefone', 'faixa_etaria', 'sexo']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance._state.adding:
            self.fields['cpf'].disabled = True


class BarbeiroForms(forms.ModelForm):
    class Meta:
        model = Barbeiro
        fields = ['especialidade', 'telefone']


class ServicoForms(forms.ModelForm):
    class Meta:
        model = Servico
        fields = ['tipo', 'duracao', 'preco', 'ativo']


class AgendamentoForms(forms.ModelForm):
    class Meta:
        model = Agendamento
        fields = ['cliente', 'barbeiro', 'servico', 'data_agendamento', 'horario', 'observacao']
        widgets = {
            'data_agendamento': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
            'horario': forms.TimeInput(format='%H:%M:%S', attrs={'type': 'time', 'step': '1'}),
        }

    def __init__(self, *args, cliente=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.cliente = cliente
        barbeiros = Barbeiro.objects.select_related('usuario').all()
        servicos = Servico.objects.filter(ativo=True)
        self.fields['barbeiro'].queryset = barbeiros
        self.fields['servico'].queryset = servicos
        campo_barbeiro = self.fields['barbeiro']
        campo_barbeiro.widget = SelectComDados(
            valores={
                str(barbeiro.pk): {'data-especialidade': barbeiro.especialidade}
                for barbeiro in barbeiros
            },
        )
        campo_barbeiro.widget.choices = campo_barbeiro.choices

        campo_servico = self.fields['servico']
        campo_servico.widget = SelectComDados(
            valores={
                str(servico.pk): {
                    'data-tipo': servico.tipo,
                    'data-preco': str(servico.preco),
                }
                for servico in servicos
            },
        )
        campo_servico.widget.choices = campo_servico.choices
        if cliente is not None:
            del self.fields['cliente']

    def clean(self):
        dados = super().clean()
        barbeiro = dados.get('barbeiro')
        servico = dados.get('servico')
        if barbeiro and servico and barbeiro.especialidade != servico.tipo:
            self.add_error('servico', 'Escolha um serviço correspondente à especialidade do barbeiro.')
        return dados

    def salvar_reserva(self):
        reserva = self.save(commit=False)
        if self.cliente is not None:
            reserva.cliente = self.cliente

        # Serializa pedidos que compartilham cliente ou barbeiro no MySQL.
        Barbeiro.objects.select_for_update().get(pk=reserva.barbeiro_id)
        Cliente.objects.select_for_update().get(pk=reserva.cliente_id)
        servico = Servico.objects.select_for_update().get(pk=reserva.servico_id)
        if not servico.ativo or servico.preco <= 0 or servico.duracao <= 0:
            raise forms.ValidationError('Este serviço está indisponível para agendamento.')

        reserva.total = servico.preco
        reserva.duracao = servico.duracao
        reserva.validar_horario()
        reserva.save()
        return reserva


class GaleriaForms(forms.ModelForm):
    class Meta:
        model = Galeria
        fields = ['barbeiro', 'foto', 'descricao']

    def __init__(self, *args, barbeiro=None, **kwargs):
        super().__init__(*args, **kwargs)
        if barbeiro is not None:
            self.instance.barbeiro = barbeiro
            del self.fields['barbeiro']
