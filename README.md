# Eletro Jorge Barbas

Sistema web para uma barbearia, desenvolvido com Django. Permite cadastrar clientes e barbeiros, consultar serviços, organizar agendamentos e publicar fotos dos atendimentos em uma galeria.

## Tecnologias

- Python e Django 4.2;
- MySQL;
- Bootstrap 5;
- Pillow e django-stdimage para upload e miniaturas de imagens.

As dependências Python estão listadas em `requirements.txt`.

## Perfis de acesso

| Perfil    | Funcionalidades                                                                                                                                                            |
| --------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Visitante | Consultar serviços ativos e a galeria; cadastrar uma conta de cliente; entrar na conta.                                                                                    |
| Cliente   | Consultar e editar o próprio perfil; agendar serviços ativos; consultar e cancelar os próprios agendamentos futuros.                                                       |
| Barbeiro  | Consultar serviços e agendamentos vinculados a si; cadastrar clientes; editar perfis de clientes; cadastrar e alterar os serviços oferecidos; gerenciar as próprias fotos. |
| Acionista | Acesso total                                                                                                                                                               |

O cadastro público cria contas de cliente. O cadastro de barbeiros é feito por um acionista. As permissões são verificadas nas views do servidor.

## Instalação e execução

As instruções abaixo usam Windows e PowerShell. Na raiz do projeto, crie o ambiente virtual e instale as dependências:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Crie um banco MySQL chamado `barbers`:

```sql
CREATE DATABASE barbers;
```

Configure nome do banco, usuário, senha e endereço do servidor em `DATABASES`, no arquivo `barbers_masters/settings.py`. Em seguida, aplique as migrações e inicie o servidor:

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

A aplicação ficará disponível em `http://127.0.0.1:8000/`.

## Criar a conta de acionista

Crie uma conta administrativa do Django:

```powershell
.\.venv\Scripts\python.exe manage.py createsuperuser
```

Inicie o servidor, entre em `/admin/` com essa conta e altere **Tipo de usuário** para **Acionista**. Depois, use a aplicação para cadastrar barbeiros e clientes.

## Demonstração da aplicação

1. Cadastre uma conta de cliente e entre no sistema.
2. Com uma conta acionista, cadastre um barbeiro.
3. Entre como barbeiro, cadastre serviços e uma foto para a galeria; também é possível cadastrar clientes.
4. Como cliente, agende um serviço ativo e consulte o atendimento. O sistema verifica conflitos considerando a duração reservada.
5. Confira os agendamentos conforme o perfil, cancele uma reserva futura e abra uma foto da galeria para visualizar o modal.

## Organização do projeto

- `agendamento/models.py`: usuários, perfis, serviços, agendamentos e galeria;
- `agendamento/forms.py`: formulários e validações;
- `agendamento/views.py`: fluxos da aplicação e controle de acesso;
- `agendamento/templates/`: páginas HTML e componentes compartilhados;
- `agendamento/static/`: estilos e imagens estáticas;
- `agendamento/migrations/`: migrações do banco de dados;
- `barbers_masters/`: configurações e rotas do projeto Django.

## Integrante

Pedro Henrique Baron
