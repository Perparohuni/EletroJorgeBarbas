from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from agendamento.models import *

@admin.register(Agendamento)
class AgendamentoAdmin(admin.ModelAdmin):
    list_display = ('id', 'data_agendamento', 'horario', 'observacao', 'cliente', 'servico', 'barbeiro')

@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('cpf', 'nome', 'telefone', 'email', 'faixa_etaria', 'sexo')

@admin.register(Barbeiro)
class BarbeiroAdmin(admin.ModelAdmin):
    list_display = ('nome', 'especialidade', 'telefone')

@admin.register(Servico)
class ServicoAdmin(admin.ModelAdmin):
    list_display = ('tipo', 'duracao', 'preco', 'ativo')

@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = ('tipo_usuario', 'username', 'password', 'first_name', 'last_name')

    fieldsets = UserAdmin.fieldsets + (
        ('Informações adicionais', {
            'fields': ('tipo_usuario',)
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Informações adicionais', {
            'fields': ('tipo_usuario',)
        }),
    )


@admin.register(Galeria)
class GaleriaAdmin(admin.ModelAdmin):
    list_display = ('barbeiro', 'foto', 'descricao', 'data')