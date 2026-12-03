from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserChangeForm
from django.shortcuts import redirect

from agendamento.forms import EmailForms, UsuarioForms
from agendamento.models import *


@admin.register(Agendamento)
class AgendamentoAdmin(admin.ModelAdmin):
    list_display = ('id', 'data_agendamento', 'horario', 'cliente', 'servico', 'barbeiro', 'status')
    readonly_fields = ('cliente', 'barbeiro', 'servico', 'data_agendamento', 'horario', 'observacao', 'total', 'duracao', 'status')

    def add_view(self, request, form_url='', extra_context=None):
        return redirect('agendamento')

    def has_change_permission(self, request, obj=None):
        return False

@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('cpf', 'telefone', 'faixa_etaria', 'sexo')

@admin.register(Barbeiro)
class BarbeiroAdmin(admin.ModelAdmin):
    list_display = ('especialidade', 'telefone')

@admin.register(Servico)
class ServicoAdmin(admin.ModelAdmin):
    list_display = ('tipo', 'duracao', 'preco', 'ativo')

class UsuarioEdicaoAdminForms(UserChangeForm, EmailForms):
    class Meta(UserChangeForm.Meta):
        model = Usuario


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    form = UsuarioEdicaoAdminForms
    add_form = UsuarioForms
    list_display = ('perfil', 'username', 'email')
    readonly_fields = ('is_superuser',)

    @admin.display(description='Perfil')
    def perfil(self, usuario):
        if usuario.tipo_usuario == 'ACIONISTA':
            return 'Acionista'
        if usuario.tipo_usuario in ('CLIENTE', 'BARBEIRO'):
            return usuario.get_tipo_usuario_display()
        return '—'

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        campo_tipo = form.base_fields.get('tipo_usuario')
        if campo_tipo is not None and (obj is None or not obj.is_superuser):
            campo_tipo.choices = [
                (valor, rotulo) for valor, rotulo in campo_tipo.choices
                if valor in ('CLIENTE', 'BARBEIRO')
            ]
        return form

    fieldsets = UserAdmin.fieldsets + (
        ('Informações adicionais', {
            'fields': ('tipo_usuario',)
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Informações adicionais', {
            'fields': ('email', 'tipo_usuario')
        }),
    )


@admin.register(Galeria)
class GaleriaAdmin(admin.ModelAdmin):
    list_display = ('barbeiro', 'foto', 'descricao', 'data')
