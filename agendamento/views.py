from django.shortcuts import render, redirect
from .forms import *
from .models import *
from django.db import transaction
from django.db.models import *
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm

def index(request):
    return render (request, 'index.html')

def servicos(request):
    if request.user.is_authenticated:
        return render(request, 'servicos.html')
    else:
        messages.error(request, 'Quem tu pensas que eres meu caro brozito!')
        return redirect('admin/login/?next=/admin/')

def consultaCliente(request):
    if request.user.is_authenticated and (request.user.tipo_usuario == 'ACIONISTA' or request.user.tipo_usuario == 'BARBEIRO'):
        context =  {'clientes': Cliente.objects.all()}
        return render(request, 'consulta-clientes.html', context)
    else:
        messages.error(request, 'Quem tu pensas que eres meu caro brozito!')
        return redirect('admin/login/?next=/admin/')

def CadastraCliente(request):
    if request.user.is_authenticated and (request.user.tipo_usuario == 'ACIONISTA' or request.user.tipo_usuario == 'BARBEIRO'):
        if request.method == 'POST':
            form = ClienteForms(request.POST, request.FILES)
            if form.is_valid():
                form.save()
                messages.success(request,'Cliente cadastrado com sucesso!')
                form = ClienteForms()
            else:
                messages.error(request, 'Deu erro meu parceirinho, tudo errado esse formulário aí, faz melhor')
        else:
            form = ClienteForms()
        context = {'form':form}
        return render(request, 'cadastro-cliente.html', context)
    else:
        messages.error(request, 'Quem tu pensas que eres meu caro brozito!')
        return redirect('admin/login/?next=/admin/')

def CadastraBarbeiro(request):
    if request.user.is_authenticated and (request.user.tipo_usuario == 'ACIONISTA'):
        if request.method == 'POST':
            form = BarbeiroForms(request.POST, request.FILES)
            if form.is_valid():
                form.save()
                messages.success(request,'Barbeiro cadastrado com sucesso!')
                form = BarbeiroForms()
            else:
                messages.error(request, 'Deu erro meu parceirinho, tudo errado esse formulário aí, faz melhor')
        else:
            form = BarbeiroForms()
        context = {'form':form}
        return render(request, 'cadastro-barbeiro.html', context)
    else:
        messages.error(request, 'Quem tu pensas que eres meu caro brozito!')
        return redirect('admin/login/?next=/admin/')

def CadastraServico(request):
    if request.user.is_authenticated and (request.user.tipo_usuario == 'ACIONISTA' or request.user.tipo_usuario == 'BARBEIRO'):
        if request.method == 'POST':
            form = ServicoForms(request.POST, request.FILES)
            if form.is_valid():
                form.save()
                messages.success(request,'Serviço cadastrado com sucesso!')
                form = ServicoForms()
            else:
                messages.error(request, 'Deu erro meu parceirinho, tudo errado esse formulário aí, faz melhor')
        else:
            form = ServicoForms()
        context = {'form':form}
        return render(request, 'cadastro-servico.html', context)
    else:
        messages.error(request, 'Quem tu pensas que eres meu caro brozito!')
        return redirect('admin/login/?next=/admin/')

def consultaAgendamento(request):
    if request.user.is_authenticated:
        agendamentos = []
        if request.user.tipo_usuario == 'ACIONISTA':
            agendamentos = Agendamento.objects.all()
        elif request.user.tipo_usuario == 'BARBEIRO':
            barbeiro_logado = Barbeiro.objects.get(usuario=request.user)
            agendamentos = Agendamento.objects.filter(barbeiro=barbeiro_logado)
        elif request.user.tipo_usuario == 'USUARIO':
            cliente_logado = Cliente.objects.get(usuario=request.user)
            agendamentos = Agendamento.objects.filter(cliente_id=cliente_logado.pk)
            print(agendamentos)

        
        context =  {'agendamentos': agendamentos}
        return render(request, 'consulta-agendamentos.html', context)
    else:
        messages.error(request, 'Quem tu pensas que eres meu caro brozito!')
        return redirect('admin/login/?next=/admin/')

def agendamento(request):
    if str(request.user) != 'AnonymousUser':
        if request.method == 'POST':
            form = AgendamentoForms(request.POST, request.FILES, usuario_logado=request.user)
            if form.is_valid():
                agendamento = form.save(commit=False)
                if request.user.tipo_usuario == 'USUARIO':
                    agendamento.cliente = Cliente.objects.get(usuario=request.user)
                agendamento.save()
                messages.success(request,'Agendamento cadastrado com sucesso!')
                form = AgendamentoForms(usuario_logado=request.user)
            else:
                messages.error(request, 'Deu erro meu parceirinho, tudo errado esse formulário aí, faz melhor')
        else:
            form = AgendamentoForms(usuario_logado=request.user)
        context = {'form':form}
        return render(request, 'agendamento.html', context)
    else:
        messages.error(request, 'Quem tu pensas que eres meu caro brozito!')
        return redirect('admin/login/?next=/admin/')

def consultaGaleria(request):
    if request.user.is_authenticated and (request.user.tipo_usuario == 'ACIONISTA' or request.user.tipo_usuario == 'BARBEIRO'):
        context =  {'galerias': Galeria.objects.all()}
        return render(request, 'consulta-galeria.html', context)
    else:
        messages.error(request, 'Quem tu pensas que eres meu caro brozito!')
        return redirect('admin/login/?next=/admin/')

def CadastraGaleria(request):
    if request.user.is_authenticated and (request.user.tipo_usuario == 'ACIONISTA' or request.user.tipo_usuario == 'BARBEIRO'):
        if request.method == 'POST':
            form = GaleriaForms(request.POST, request.FILES)
            if form.is_valid():
                form.save()
                messages.success(request,'Foto cadastrada com sucesso!')
                form = GaleriaForms()
            else:
                messages.error(request, 'Deu erro meu parceirinho, tudo errado esse formulário aí, faz melhor')
        else:
            form = GaleriaForms()
        context = {'form':form}
        return render(request, 'cadastro-galeria.html', context)
    else:
        messages.error(request, 'Quem tu pensas que eres meu caro brozito!')
        return redirect('admin/login/?next=/admin/')
    
def logar(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            usuario = form.get_user()
            login(request, usuario)
            return redirect('/')
    else:
        form = AuthenticationForm()

    return render(request, 'login.html', {'form': form})

def deslogar(request):
    logout(request)
    return redirect('/')

def cadastrar(request):
    if request.method == 'POST':
        form_usuario = UsuarioForms(request.POST)
        form_cliente = ClienteCadastroForms(request.POST)

        if form_usuario.is_valid() and form_cliente.is_valid():
            with transaction.atomic():
                usuario = form_usuario.save(commit=False)
                usuario.tipo_usuario = 'USUARIO'
                usuario.save()

                cliente = form_cliente.save(commit=False)
                cliente.usuario = usuario
                cliente.email = usuario.email
                cliente.save()

            return redirect('login')

    else:
        form_usuario = UsuarioForms()
        form_cliente = ClienteCadastroForms()

    return render(request, 'cadastrar.html', {
        'form_usuario': form_usuario,
        'form_cliente': form_cliente,
    })