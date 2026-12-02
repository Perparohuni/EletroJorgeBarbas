from django.contrib import admin
from django.urls import path
from django.conf.urls.static import static
from agendamento.views import *
from django.conf import settings
# import settings

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', index),
    path('login', logar, name='login'),
    path('logout', deslogar, name='logout'),
    path('cadastrar', cadastrar, name='cadastrar'),
    path('servicos', servicos),
    path('agendamento', agendamento, name='agendamento'),
    path('CadastraCliente', CadastraCliente, name='CadastraCliente'),
    path('consulta-cliente', consultaCliente, name='consulta-cliente' ),
    path('consulta-agendamento', consultaAgendamento, name='consulta-agendamento' ),
    path('consulta-galeria', consultaGaleria, name='consulta-galeria' ),
    path('CadastraBarbeiro', CadastraBarbeiro, name='CadastraBarbeiro'),
    path('CadastraServico', CadastraServico, name='CadastraServico'),
    path('CadastraGaleria', CadastraGaleria, name='CadastraGaleria'),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )