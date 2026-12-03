from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import migrations, models


def preencher_registros(apps, schema_editor):
    banco = schema_editor.connection.alias
    Usuario = apps.get_model('agendamento', 'Usuario')
    Agendamento = apps.get_model('agendamento', 'Agendamento')
    Servico = apps.get_model('agendamento', 'Servico')

    Usuario.objects.using(banco).filter(tipo_usuario='USUARIO').update(tipo_usuario='CLIENTE')
    for servico in Servico.objects.using(banco).all().iterator():
        Agendamento.objects.using(banco).filter(servico_id=servico.pk).update(duracao=servico.duracao)


class Migration(migrations.Migration):
    dependencies = [('agendamento', '0005_alter_usuario_tipo_usuario')]

    operations = [
        migrations.AlterField(
            model_name='servico',
            name='duracao',
            field=models.PositiveIntegerField(
                'Duração', help_text='Tempo em minutos', validators=[MinValueValidator(1)],
            ),
        ),
        migrations.AlterField(
            model_name='servico',
            name='preco',
            field=models.DecimalField(
                'Preço', max_digits=5, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))],
            ),
        ),
        migrations.AlterField(
            model_name='agendamento',
            name='observacao',
            field=models.TextField('Observações', blank=True),
        ),
        migrations.AddField(
            model_name='agendamento',
            name='status',
            field=models.CharField(
                max_length=10, default='AGENDADO',
                choices=[('AGENDADO', 'Agendado'), ('CANCELADO', 'Cancelado'), ('CONCLUIDO', 'Concluído')],
            ),
        ),
        migrations.AddField(
            model_name='agendamento',
            name='duracao',
            field=models.PositiveIntegerField('Duração reservada', editable=False, null=True),
        ),
        migrations.RunPython(preencher_registros, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='agendamento',
            name='duracao',
            field=models.PositiveIntegerField('Duração reservada', editable=False),
        ),
    ]
