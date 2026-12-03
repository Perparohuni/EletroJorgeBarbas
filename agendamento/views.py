from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import AgendamentoForms, BarbeiroForms, ClienteForms, EmailForms, GaleriaForms, ServicoForms, UsuarioForms
from .models import Agendamento, Barbeiro, Cliente, Galeria, Servico


def verificar_acesso(request, *tipos):
    if not request.user.is_authenticated:
        messages.error(request, 'Entre na sua conta para acessar esta página.')
        return redirect('login')
    if request.user.tipo_usuario != 'ACIONISTA' and request.user.tipo_usuario not in tipos:
        messages.error(request, 'Seu perfil não tem permissão para acessar esta página.')
        return redirect('index')
    return None


def index(request):
    return render(request, 'index.html')


def servicos(request):
    pode_editar = request.user.is_authenticated and request.user.tipo_usuario in ('BARBEIRO', 'ACIONISTA')
    servicos = Servico.objects.order_by('tipo')
    if not pode_editar:
        servicos = servicos.filter(ativo=True)
    return render(request, 'servicos.html', {'servicos': servicos, 'pode_editar': pode_editar})


def CadastraServico(request, pk=None):
    resposta = verificar_acesso(request, 'BARBEIRO')
    if resposta:
        return resposta
    servico = get_object_or_404(Servico, pk=pk) if pk is not None else None
    form = ServicoForms(request.POST if request.method == 'POST' else None, instance=servico)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Serviço salvo com sucesso.')
        return redirect('servicos')
    return render(request, 'cadastro-servico.html', {'form': form})


def agendamentosDoUsuario(usuario):
    reservas = Agendamento.objects.select_related('cliente__usuario', 'barbeiro__usuario', 'servico')
    if usuario.tipo_usuario == 'ACIONISTA':
        return reservas
    if usuario.tipo_usuario == 'BARBEIRO':
        return reservas.filter(barbeiro__usuario=usuario)
    return reservas.filter(cliente__usuario=usuario)


def consultaAgendamento(request):
    resposta = verificar_acesso(request, 'CLIENTE', 'BARBEIRO')
    if resposta:
        return resposta
    reservas = agendamentosDoUsuario(request.user).order_by('data_agendamento', 'horario', 'pk')
    return render(request, 'consulta-agendamentos.html', {'agendamentos': reservas})


def agendamento(request, pk=None):
    resposta = verificar_acesso(request, 'CLIENTE')
    if resposta:
        return resposta
    reserva = None
    cliente = None
    if pk is not None:
        resposta = verificar_acesso(request)
        if resposta:
            return resposta
        reserva = get_object_or_404(Agendamento, pk=pk, status=Agendamento.Status.AGENDADO)
        if not reserva.futuro:
            messages.error(request, 'Só é possível reagendar atendimentos futuros.')
            raise PermissionDenied('Só é possível reagendar atendimentos futuros.')
    if request.user.tipo_usuario != 'ACIONISTA':
        cliente = Cliente.objects.filter(usuario=request.user).first()
        if cliente is None:
            messages.info(request, 'Preencha seu perfil antes de realizar um agendamento.')
            return redirect('perfil')

    form = AgendamentoForms(
        request.POST if request.method == 'POST' else None, cliente=cliente, instance=reserva,
    )
    if request.method == 'POST' and form.is_valid():
        try:
            with transaction.atomic():
                if reserva is not None:
                    atual = Agendamento.objects.select_for_update().get(pk=pk)
                    if atual.status != Agendamento.Status.AGENDADO or not atual.futuro:
                        raise ValidationError('Este agendamento não está disponível para alteração.')
                form.salvar_reserva()
        except ValidationError as erro:
            form.add_error(None, erro)
        except (Agendamento.DoesNotExist, Cliente.DoesNotExist, Barbeiro.DoesNotExist, Servico.DoesNotExist, IntegrityError):
            form.add_error(None, 'Não foi possível salvar o agendamento. Confira os dados e tente novamente.')
        else:
            messages.success(request, 'Agendamento salvo com sucesso.')
            return redirect('consulta-agendamento')
    return render(request, 'agendamento.html', {'form': form})


def cancelarAgendamento(request, pk):
    resposta = verificar_acesso(request, 'CLIENTE', 'BARBEIRO')
    if resposta:
        return resposta
    reservas = agendamentosDoUsuario(request.user)
    reserva = get_object_or_404(reservas, pk=pk)
    if request.method == 'POST':
        with transaction.atomic():
            reserva = get_object_or_404(Agendamento.objects.select_for_update(), pk=pk)
            get_object_or_404(reservas, pk=pk)
            if reserva.status != Agendamento.Status.AGENDADO or not reserva.futuro:
                messages.error(request, 'Somente agendamentos futuros e ativos podem ser cancelados.')
            else:
                reserva.status = Agendamento.Status.CANCELADO
                reserva.save(update_fields=['status'])
                messages.success(request, 'Agendamento cancelado.')
        return redirect('consulta-agendamento')
    return render(request, 'confirmar-operacao.html', {'titulo': 'Cancelar agendamento', 'objeto': reserva})


def consultaGaleria(request):
    galerias = Galeria.objects.select_related('barbeiro__usuario').order_by('-data', '-pk')
    return render(request, 'consulta-galeria.html', {'galerias': galerias})


def fotosDoUsuario(usuario):
    if usuario.tipo_usuario == 'ACIONISTA':
        return Galeria.objects.all()
    return Galeria.objects.filter(barbeiro__usuario=usuario)


def CadastraGaleria(request, pk=None):
    resposta = verificar_acesso(request, 'BARBEIRO')
    if resposta:
        return resposta
    foto = get_object_or_404(fotosDoUsuario(request.user), pk=pk) if pk is not None else None
    barbeiro = None if request.user.tipo_usuario == 'ACIONISTA' else get_object_or_404(Barbeiro, usuario=request.user)
    form = GaleriaForms(
        request.POST if request.method == 'POST' else None,
        request.FILES if request.method == 'POST' else None,
        instance=foto,
        barbeiro=barbeiro,
    )
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Foto salva com sucesso.')
        return redirect('consulta-galeria')
    return render(request, 'cadastro-galeria.html', {'form': form})


@require_POST
def excluirFoto(request, pk):
    resposta = verificar_acesso(request, 'BARBEIRO')
    if resposta:
        return resposta
    foto = get_object_or_404(fotosDoUsuario(request.user), pk=pk)
    foto.delete()
    messages.success(request, 'Foto removida da galeria.')
    return redirect('consulta-galeria')


def logar(request):
    if request.user.is_authenticated:
        return redirect('index')
    form = AuthenticationForm(request, data=request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        return redirect('index')
    return render(request, 'login.html', {'form': form})


@require_POST
def deslogar(request):
    resposta = verificar_acesso(request, 'CLIENTE', 'BARBEIRO')
    if resposta:
        return resposta
    logout(request)
    return redirect('index')


def cadastroPerfil(request, tipo):
    dados = request.POST if request.method == 'POST' else None
    form_usuario = UsuarioForms(dados)
    form_perfil = ClienteForms(dados) if tipo == 'CLIENTE' else BarbeiroForms(dados)
    if dados is not None and all([form_usuario.is_valid(), form_perfil.is_valid()]):
        try:
            with transaction.atomic():
                usuario = form_usuario.save(commit=False)
                usuario.tipo_usuario = tipo
                usuario.save()
                perfil = form_perfil.save(commit=False)
                perfil.usuario = usuario
                perfil.save()
        except IntegrityError:
            form_usuario.add_error(None, 'O cadastro contém dados já utilizados por outra conta.')
        else:
            messages.success(request, 'Conta cadastrada com sucesso.')
            if request.user.is_authenticated:
                return redirect('consulta-cliente' if tipo == 'CLIENTE' else 'consulta-barbeiro')
            return redirect('login')
    return render(request, 'cadastrar.html', {
        'form_usuario': form_usuario,
        'form_perfil': form_perfil,
        'tipo_perfil': 'Cliente' if tipo == 'CLIENTE' else 'Barbeiro',
    })


def cadastrar(request):
    if request.user.is_authenticated:
        return redirect('index')
    return cadastroPerfil(request, 'CLIENTE')


def CadastraCliente(request):
    resposta = verificar_acesso(request, 'BARBEIRO')
    if resposta:
        return resposta
    return cadastroPerfil(request, 'CLIENTE')


def CadastraBarbeiro(request):
    resposta = verificar_acesso(request)
    if resposta:
        return resposta
    return cadastroPerfil(request, 'BARBEIRO')


def consultaCliente(request):
    resposta = verificar_acesso(request, 'BARBEIRO')
    if resposta:
        return resposta
    return render(request, 'consulta-clientes.html', {'clientes': Cliente.objects.select_related('usuario')})


def consultaBarbeiro(request):
    resposta = verificar_acesso(request)
    if resposta:
        return resposta
    return render(request, 'consulta-barbeiros.html', {'barbeiros': Barbeiro.objects.select_related('usuario')})


def editarPerfil(request, tipo=None, pk=None):
    resposta = verificar_acesso(request, 'CLIENTE', 'BARBEIRO')
    if resposta:
        return resposta
    tipo = tipo or request.user.tipo_usuario
    if pk is not None and request.user.tipo_usuario != 'ACIONISTA' and not (
        request.user.tipo_usuario == 'BARBEIRO' and tipo == 'CLIENTE'
    ):
        messages.error(request, 'Você não tem permissão para editar este perfil.')
        return redirect('index')

    if pk is None and tipo == 'ACIONISTA':
        dados = request.POST if request.method == 'POST' else None
        form_usuario = EmailForms(dados, instance=request.user)
        if dados is not None and form_usuario.is_valid():
            try:
                with transaction.atomic():
                    form_usuario.save()
            except IntegrityError:
                form_usuario.add_error(None, 'Os dados informados já estão em uso.')
            else:
                messages.success(request, 'Dados cadastrais atualizados.')
                return redirect(request.path)
        return render(request, 'perfil.html', {
            'usuario_perfil': request.user,
            'titulo': 'Acionista',
            'form': None,
            'form_usuario': form_usuario,
        })

    modelo, formulario, titulo = (
        (Cliente, ClienteForms, 'Cliente') if tipo == 'CLIENTE'
        else (Barbeiro, BarbeiroForms, 'Barbeiro')
    )
    perfis = modelo.objects.select_related('usuario')
    if pk is not None:
        perfil = get_object_or_404(perfis, pk=pk)
    else:
        perfil = perfis.filter(usuario=request.user).first() or modelo(usuario=request.user)
    dados = request.POST if request.method == 'POST' else None
    form = formulario(dados, instance=perfil)
    form_usuario = EmailForms(dados, instance=perfil.usuario)
    if dados is not None and all([form.is_valid(), form_usuario.is_valid()]):
        try:
            with transaction.atomic():
                form_usuario.save()
                form.save()
        except IntegrityError:
            form.add_error(None, 'Os dados informados já estão em uso.')
        else:
            messages.success(request, 'Dados cadastrais atualizados.')
            return redirect(request.path)
    return render(request, 'perfil.html', {
        'perfil': perfil,
        'usuario_perfil': perfil.usuario,
        'titulo': titulo,
        'form': form,
        'form_usuario': form_usuario,
    })
