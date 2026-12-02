from django.db import models
from django.contrib.auth.models import AbstractUser
from stdimage.models import StdImageField

class Usuario(AbstractUser):
    TIPO_USUARIO_CHOICES = [
        ('USUARIO', 'Usuário'),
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
        ('DEPLICACAO_COMPLETA', 'Depilaçao completa'),
        ('SOBRANCELHA', 'Sobrancelha'),
    ]
    tipo = models.CharField('Serviço', max_length=25, choices=SERVICO_CHOICES, null=False, blank=False)
    duracao = models.PositiveIntegerField('Duração', null=False, blank=False, help_text='Tempo em minutos')
    preco = models.DecimalField("Preço", max_digits=5, decimal_places=2, null=False, blank=False)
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
    nome = models.CharField('Nome', max_length=65, null=False, blank=False)
    especialidade = models.CharField('Especialidade', choices=ESPECIALIDADE_CHOICES, max_length=25, null=False, blank=False)
    telefone = models.CharField('Telefone', max_length=13, null=False, unique=True, blank=False)
    usuario = models.OneToOneField(Usuario, on_delete=models.CASCADE, related_name='Barbeiro')

    def __str__(self):
        return f'{self.nome}'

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
    nome = models.CharField('Nome', max_length=65, null=False, blank=False)
    telefone = models.CharField('Telefone', max_length=13, null=False, unique=True, blank=False)
    email = models.EmailField('E-mail', unique=True, null=False, blank=False)
    faixa_etaria = models.CharField('Faixa etária', max_length=41, choices=FAIXA_ETARIA_CHOICES, null=False, blank=False)
    sexo = models.CharField('Sexo', choices=SEXO, max_length=2, null=False, blank=False)
    usuario = models.OneToOneField(Usuario, on_delete=models.CASCADE, related_name='Cliente')

    def __str__(self):
        return f'{self.nome}'

class Agendamento(models.Model):
    cliente = models.ForeignKey(Cliente, null=False, on_delete=models.PROTECT, related_name='agendamentos')
    barbeiro = models.ForeignKey(Barbeiro, null=False, on_delete=models.PROTECT, related_name='agendamentos')
    servico = models.ForeignKey(Servico, null=False, on_delete=models.PROTECT, related_name='agendamentos')
    id = models.BigAutoField('Identificador', primary_key=True, unique=True, blank=False)
    data_agendamento = models.DateField('Data de agentamento')
    horario = models.TimeField("Horário do agendamento")
    observacao = models.TextField('Observações')
    total = models.DecimalField('Valor total', max_digits=6, decimal_places=2)

    def __str__(self):
        return f'{self.cliente.nome} com {self.barbeiro.nome}'
    
class Galeria(models.Model):
    barbeiro = models.ForeignKey(Barbeiro, on_delete=models.PROTECT, related_name='fotos_serviços')
    foto = StdImageField('Foto do serviço', upload_to='fotos_servicos', variations={'thumb':(250, 250)})
    descricao = models.CharField(("Descrição do serviço"), max_length=255, blank=False, null=False)
    data = models.DateField(("Data da publicação"), blank=False, null=False, auto_now_add=True)

    def __str__(self):
        return self.descricao