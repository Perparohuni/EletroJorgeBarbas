# Eletro Jorge Barbas

Sistema de barbearia para gerenciar clientes, barbeiros, serviços, agendamentos e fotos de atendimentos. O app `agendamento` reúne os modelos, formulários, views, templates e arquivos estáticos. O pacote `barbers_masters` contém a configuração e as URLs do projeto.

## Tecnologias

- Python 3.13, Django 4.2 e autenticação com o modelo `Usuario`.
- MySQL 8 como banco de dados.
- Bootstrap 5 para a interface e o modal da galeria.
- Pillow e django-stdimage para imagens e miniaturas em `media/fotos_servicos/`.

## Instalação no Windows

No PowerShell, na raiz do projeto:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Crie o banco MySQL abaixo se ele ainda não existir. A conexão fica em `DATABASES`, no arquivo `barbers_masters/settings.py`. Se o usuário ou a senha do seu MySQL forem diferentes, ajuste os valores nesse arquivo.

```sql
CREATE DATABASE barbers CHARACTER SET utf8mb4;
```

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

Acesse `http://127.0.0.1:8000/`. Crie um superusuário com `createsuperuser` e entre no painel padrão do Django em `/admin/`. Em **Usuários**, edite essa conta e selecione **Acionista** no campo **Tipo de usuário** para habilitar o perfil nas páginas da barbearia. Defina `DJANGO_SECRET_KEY` no ambiente para usar uma chave própria. A interface carrega o Bootstrap por CDN.

A migração `0006_regras_agendamento` converte o tipo legado `USUARIO` em `CLIENTE` e preenche a duração de cada reserva existente com a duração registrada no serviço associado. Nas novas reservas, preço e duração são gravados no momento da reserva.

As páginas da barbearia usam `tipo_usuario` para verificar o perfil. O painel `/admin/` usa as permissões padrão do Django.

## Perfis e roteiro de demonstração

| Perfil | Operações |
| --- | --- |
| Visitante | Consulta serviços ativos e fotos da galeria. Pode abrir a tela de login e cadastrar uma conta de cliente ou barbeiro. |
| Cliente | Consulta e atualiza o próprio perfil. Agenda um serviço ativo, lista seus atendimentos e cancela reservas futuras. |
| Barbeiro | Consulta e atualiza o próprio perfil, gerencia serviços, lista e cancela seus atendimentos futuros e gerencia suas próprias fotos. |
| Acionista | Acessa o painel Django, gerencia cadastros e galeria e consulta todos os agendamentos. Pode criar reservas em nome de clientes e editar ou cancelar reservas futuras. |

1. Como visitante, crie um cliente e um barbeiro. Tente cadastrar um usuário repetido e entrar com senha incorreta.
2. Entre como barbeiro, cadastre um serviço de 45 minutos e publique uma foto. Abra a galeria em uma janela deslogada e clique na miniatura. Confira a imagem ampliada, a descrição, o barbeiro e o botão de fechar.
3. Como cliente, marque o serviço para uma data futura às 14h. Tente reservar o mesmo barbeiro às 14h30 usando outro cliente. Confira a recusa e tente novamente às 14h45.
4. Confira a listagem com cada conta. Entre como acionista para ver todas as reservas. Com o cliente original, confirme o cancelamento e confira o status no histórico.
5. Desative o serviço como barbeiro. Confira que ele saiu do catálogo público e das opções de novas reservas.

## Evidências de testes

Com o MySQL configurado, a conta de banco usada pelos testes precisa poder criar e remover o banco temporário do Django.

```powershell
.\.venv\Scripts\python.exe manage.py test -v 2
```

| Cenário automatizado | Resultado |
| --- | --- |
| Cadastro, senha, login e perfil | Rejeitou usuário, e-mail, CPF e telefone duplicados, senhas divergentes e login incorreto. Vinculou os perfis corretos. |
| Acesso direto às URLs | Bloqueou cliente no cadastro de serviços e barbeiro na criação de agendamento. Liberou o painel ao acionista. |
| Consulta e cancelamento | Filtrou a lista pelo participante, negou acesso a reservas alheias e recusou cancelamento passado ou sem CSRF. |
| Regras de agendamento | Bloqueou serviço inativo, data passada e choques de horário do cliente ou barbeiro, inclusive intervalos que atravessam a meia-noite. |
| Concorrência | Duas requisições simultâneas para o mesmo barbeiro e horário produziram uma única reserva no MySQL. |
| Serviços e galeria | Validou preço e duração, permitiu desativação, vinculou a foto ao barbeiro logado e verificou a miniatura e a marcação do modal na página pública. |

Resultado da execução em banco de teste MySQL 8. **16 testes passaram**. Em SQLite, **15 testes passaram** e o teste de bloqueio de linha foi ignorado por depender do MySQL. Uma verificação adicional migrou um usuário e uma reserva legados em um banco isolado e conferiu o novo tipo, a duração e o status. A interação com o modal no navegador está no roteiro manual.

## Identificação

Autores identificados no histórico do repositório pelos nomes de usuário **PedroHBaron** e **Perparohuni**.
