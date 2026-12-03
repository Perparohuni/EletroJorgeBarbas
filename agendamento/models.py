from datetime import datetime, timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from stdimage.models import StdImageField

class Usuario(AbstractUser):
    TIPO_USUARIO_CHOICES = [
        ('CLIENTE', 'Cliente'),
        ('BARBEIRO', 'Barbeiro'),
        ('ACIONISTA', 'Acionista'),
    ]
    tipo_usuario = models.CharField('Tipo de usuário', max_length=20, choices=TIPO_USUARIO_CHOICES, null=False, blank=False)

    def __str__(self):
        return self.username

class Servico(models.Model):
    SERVICO_CHOICES = [
        ('CABELO', 'Cabelo'),
        ('BARBA', 'Barba'),
        ('HIDRATACAO', 'Hidratação'),
        ('DEPILACAO_NASAL', 'Depilaçao nasal'),
        ('DEPILCACAO_COMPLETA', 'Depilaçao completa'),
        ('SOBRANCELHA', 'Sobrancelha'),
    ]
    tipo = models.CharField('Serviço', max_length=25, choices=SERVICO_CHOICES, null=False, blank=False)
    duracao = models.PositiveIntegerField('Duração', help_text='Tempo em minutos', validators=[MinValueValidator(1)])
    preco = models.DecimalField('Preço', max_digits=5, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    ativo = models.BooleanField('Ativo', default=True)

    def __str__(self):
        return f'{self.tipo}'

class Barbeiro(models.Model):
    ESPECIALIDADE_CHOICES = [
        ('CABELO', 'Cabelo'),
        ('BARBA', 'Barba'),
        ('HIDRATACAO', 'Hidratação'),
        ('DEPILACAO_NASAL', 'Depilaçao nasal'),
        ('DEPLICACAO_COMPLETA', 'Depilaçao completa'),
        ('SOBRANCELHA', 'Sobrancelha'),
    ]
    especialidade = models.CharField('Especialidade', choices=ESPECIALIDADE_CHOICES, max_length=25, null=False, blank=False)
    telefone = models.CharField('Telefone', max_length=13, null=False, unique=True, blank=False)
    usuario = models.OneToOneField(Usuario, on_delete=models.CASCADE, related_name='Barbeiro')

    def __str__(self):
        return f'{self.usuario.username}'

class Cliente(models.Model):
    FAIXA_ETARIA_CHOICES = [
        ('CRIANCA', 'Criança'),
        ('ADOLESCENTE', 'Adolescente'),
        ('ADULTO', 'Adulto'),
        ('IDOSO', 'Idoso'),
        ('ANCIAO', 'Ancião'),
        ('ENTIDADE', 'Entidade'),
    ]
    SEXO = [
        ('M', 'Masculino'),
        ('F', 'Feminino'), 
        ('O', 'Outro'),
    ]
    cpf = models.CharField('CPF', primary_key=True, max_length=11)
    telefone = models.CharField('Telefone', max_length=13, null=False, unique=True, blank=False)
    faixa_etaria = models.CharField('Faixa etária', max_length=41, choices=FAIXA_ETARIA_CHOICES, null=False, blank=False)
    sexo = models.CharField('Sexo', choices=SEXO, max_length=2, null=False, blank=False)
    usuario = models.OneToOneField(Usuario, on_delete=models.CASCADE, related_name='Cliente')

    def __str__(self):
        return f'{self.usuario.username}'

class Agendamento(models.Model):
    class Status(models.TextChoices):
        AGENDADO = 'AGENDADO', 'Agendado'
        CANCELADO = 'CANCELADO', 'Cancelado'
        CONCLUIDO = 'CONCLUIDO', 'Concluído'

    cliente = models.ForeignKey(Cliente, null=False, on_delete=models.PROTECT, related_name='agendamentos')
    barbeiro = models.ForeignKey(Barbeiro, null=False, on_delete=models.PROTECT, related_name='agendamentos')
    servico = models.ForeignKey(Servico, null=False, on_delete=models.PROTECT, related_name='agendamentos')
    id = models.BigAutoField('Identificador', primary_key=True, unique=True, blank=False)
    data_agendamento = models.DateField('Data de agentamento')
    horario = models.TimeField("Horário do agendamento")
    observacao = models.TextField('Observações', blank=True)
    total = models.DecimalField('Valor total', max_digits=6, decimal_places=2)
    duracao = models.PositiveIntegerField('Duração reservada', editable=False)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.AGENDADO)

    def __str__(self):
        return f'{self.cliente} com {self.barbeiro}'

    @property
    def inicio(self):
        return datetime.combine(self.data_agendamento, self.horario)

    @property
    def futuro(self):
        return self.inicio > timezone.localtime().replace(tzinfo=None)

    @property
    def status_exibicao(self):
        if self.status == self.Status.AGENDADO:
            if self.inicio + timedelta(minutes=self.duracao) <= timezone.localtime().replace(tzinfo=None):
                return self.Status.CONCLUIDO.label
        return self.get_status_display()

    def validar_horario(self):
        if not self.futuro:
            raise ValidationError('Escolha uma data e um horário futuros.')

        inicio = self.inicio
        try:
            fim = inicio + timedelta(minutes=self.duracao)
        except OverflowError as erro:
            raise ValidationError('A data e a duração do atendimento ultrapassam o limite do calendário.') from erro
        reservas = Agendamento.objects.filter(
            models.Q(barbeiro_id=self.barbeiro_id) | models.Q(cliente_id=self.cliente_id),
            data_agendamento__lte=fim.date(),
        ).exclude(status=self.Status.CANCELADO).exclude(pk=self.pk)

        for reserva in reservas.only('data_agendamento', 'horario', 'duracao', 'barbeiro_id').iterator():
            inicio_reserva = reserva.inicio
            fim_reserva = inicio_reserva + timedelta(minutes=reserva.duracao)
            if inicio == inicio_reserva or (inicio < fim_reserva and inicio_reserva < fim):
                if reserva.barbeiro_id == self.barbeiro_id:
                    raise ValidationError('O barbeiro já tem um atendimento nesse intervalo.')
                raise ValidationError('O cliente já tem um atendimento nesse intervalo.')
    
class Galeria(models.Model):
    barbeiro = models.ForeignKey(Barbeiro, on_delete=models.PROTECT, related_name='fotos_serviços')
    foto = StdImageField('Foto do serviço', upload_to='fotos_servicos', variations={'thumb':(250, 250)})
    descricao = models.CharField(("Descrição do serviço"), max_length=255, blank=False, null=False)
    data = models.DateField(("Data da publicação"), blank=False, null=False, auto_now_add=True)

    def __str__(self):
        return self.descricao
