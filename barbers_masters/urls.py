from django.contrib import admin
from django.urls import path
from django.conf.urls.static import static
from agendamento.views import *
from django.conf import settings
# import settings

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', index, name='index'),
    path('login', logar, name='login'),
    path('logout', deslogar, name='logout'),
    path('cadastrar', cadastrar, name='cadastrar'),
    path('cadastrar-barbeiro', cadastrar, {'tipo': 'BARBEIRO'}, name='cadastrar-barbeiro'),
    path('perfil', editarPerfil, name='perfil'),
    path('cliente/<str:pk>/editar', editarPerfil, {'tipo': 'CLIENTE'}, name='editar-cliente'),
    path('barbeiro/<int:pk>/editar', editarPerfil, {'tipo': 'BARBEIRO'}, name='editar-barbeiro'),
    path('servicos', servicos, name='servicos'),
    path('gerenciar-servicos', gerenciarServicos, name='gerenciar-servicos'),
    path('servico/<int:pk>/editar', CadastraServico, name='editar-servico'),
    path('agendamento', agendamento, name='agendamento'),
    path('CadastraCliente', CadastraCliente, name='CadastraCliente'),
    path('consulta-cliente', consultaCliente, name='consulta-cliente' ),
    path('consulta-barbeiro', consultaBarbeiro, name='consulta-barbeiro'),
    path('consulta-agendamento', consultaAgendamento, name='consulta-agendamento' ),
    path('agendamento/<int:pk>/cancelar', cancelarAgendamento, name='cancelar-agendamento'),
    path('agendamento/<int:pk>/editar', agendamento, name='editar-agendamento'),
    path('consulta-galeria', consultaGaleria, name='consulta-galeria' ),
    path('CadastraBarbeiro', CadastraBarbeiro, name='CadastraBarbeiro'),
    path('CadastraServico', CadastraServico, name='CadastraServico'),
    path('CadastraGaleria', CadastraGaleria, name='CadastraGaleria'),
    path('galeria/<int:pk>/editar', CadastraGaleria, name='editar-foto'),
    path('galeria/<int:pk>/excluir', excluirFoto, name='excluir-foto'),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
