from concurrent.futures import ThreadPoolExecutor
from datetime import time, timedelta
from io import BytesIO
from tempfile import TemporaryDirectory
from threading import Barrier
from unittest import skipUnless

from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import connection, connections
from django.test import Client as Navegador, TestCase, TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from .models import Agendamento, Barbeiro, Cliente, Galeria, Servico, Usuario


class FluxosBarbeariaTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.cliente = cls.criar_cliente('cliente-a', '00000000001', '11900000001')
        cls.outro_cliente = cls.criar_cliente('cliente-b', '00000000002', '11900000002')
        cls.barbeiro = cls.criar_barbeiro('barbeiro-a', '11900000003')
        cls.outro_barbeiro = cls.criar_barbeiro('barbeiro-b', '11900000004')
        cls.acionista = Usuario.objects.create_superuser('acionista', tipo_usuario='ACIONISTA')
        cls.servico = Servico.objects.create(tipo='CABELO', duracao=45, preco='30.00')
        cls.inativo = Servico.objects.create(tipo='BARBA', duracao=30, preco='15.00', ativo=False)
        cls.amanha = timezone.localdate() + timedelta(days=1)

    @staticmethod
    def criar_cliente(nome, cpf, telefone):
        usuario = Usuario.objects.create_user(nome, tipo_usuario='CLIENTE', email=f'{nome}@example.com')
        return Cliente.objects.create(usuario=usuario, cpf=cpf, telefone=telefone, faixa_etaria='ADULTO', sexo='O')

    @staticmethod
    def criar_barbeiro(nome, telefone):
        usuario = Usuario.objects.create_user(nome, tipo_usuario='BARBEIRO')
        return Barbeiro.objects.create(usuario=usuario, telefone=telefone, especialidade='CABELO')

    def postar_agendamento(self, usuario=None, **dados):
        self.client.force_login(usuario or self.cliente.usuario)
        formulario = {
            'barbeiro': self.barbeiro.pk,
            'servico': self.servico.pk,
            'data_agendamento': self.amanha.isoformat(),
            'horario': '14:00',
            'observacao': 'Atendimento de teste',
        }
        formulario.update(dados)
        return self.client.post(reverse('agendamento'), formulario)

    def criar_reserva(self, cliente=None, barbeiro=None, data=None, horario=time(14)):
        return Agendamento.objects.create(
            cliente=cliente or self.cliente,
            barbeiro=barbeiro or self.barbeiro,
            servico=self.servico,
            data_agendamento=data or self.amanha,
            horario=horario,
            total=self.servico.preco,
            duracao=self.servico.duracao,
        )

    def test_cadastro_cliente_vincula_perfil_e_protege_senha(self):
        dados = {
            'username': 'nova-cliente', 'email': 'nova@example.com',
            'password1': 'Senha-Forte2026', 'password2': 'Senha-Forte2026',
            'cpf': '00000000003', 'telefone': '11900000005', 'faixa_etaria': 'ADULTO',
            'sexo': 'O', 'tipo_usuario': 'ACIONISTA',
        }
        self.assertRedirects(self.client.post(reverse('cadastrar'), dados), reverse('login'))
        usuario = Usuario.objects.get(username='nova-cliente')
        self.assertEqual(usuario.tipo_usuario, 'CLIENTE')
        self.assertTrue(usuario.check_password(dados['password1']))
        self.assertEqual(Cliente.objects.get(usuario=usuario).cpf, dados['cpf'])

    def test_cadastro_rejeita_username_email_e_senhas_invalidos(self):
        resposta = self.client.post(reverse('cadastrar'), {
            'username': self.cliente.usuario.username,
            'email': self.outro_cliente.usuario.email.upper(),
            'password1': 'Senha-Forte2026', 'password2': 'Diferente',
            'cpf': self.cliente.pk, 'telefone': self.cliente.telefone,
            'faixa_etaria': 'ADULTO', 'sexo': 'O',
        })
        self.assertEqual(set(resposta.context['form_usuario'].errors), {'username', 'email', 'password2'})
        self.assertEqual(set(resposta.context['form_perfil'].errors), {'cpf', 'telefone'})

    def test_cadastro_barbeiro_vincula_perfil(self):
        resposta = self.client.post(reverse('cadastrar-barbeiro'), {
            'username': 'novo-barbeiro', 'email': 'barbeiro@example.com',
            'password1': 'Senha-Forte2026', 'password2': 'Senha-Forte2026',
            'telefone': '11900000005', 'especialidade': 'BARBA',
        })
        self.assertRedirects(resposta, reverse('login'))
        perfil = Barbeiro.objects.get(usuario__username='novo-barbeiro')
        self.assertEqual(perfil.usuario.tipo_usuario, 'BARBEIRO')

    def test_login_incorreto_e_logout_por_post(self):
        self.cliente.usuario.set_password('Senha-Forte2026')
        self.cliente.usuario.save()
        resposta = self.client.post(reverse('login'), {'username': self.cliente.usuario.username, 'password': 'errada'})
        self.assertTrue(resposta.context['form'].errors)
        self.assertFalse(resposta.wsgi_request.user.is_authenticated)
        self.assertRedirects(
            self.client.post(reverse('login'), {'username': self.cliente.usuario.username, 'password': 'Senha-Forte2026'}),
            reverse('index'),
        )
        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)
        self.assertRedirects(self.client.post(reverse('logout')), reverse('index'))

    def test_visitante_ve_catalogo_e_galeria_publicos(self):
        resposta = self.client.get(reverse('servicos'))
        self.assertQuerySetEqual(resposta.context['servicos'], [self.servico])
        self.assertEqual(self.client.get(reverse('consulta-galeria')).status_code, 200)
        self.assertRedirects(self.client.get(reverse('agendamento')), reverse('login'))

    def test_permissoes_por_url_e_painel_do_acionista(self):
        self.client.force_login(self.cliente.usuario)
        self.assertEqual(self.client.get(reverse('CadastraServico')).status_code, 403)
        self.assertEqual(self.client.get(reverse('CadastraGaleria')).status_code, 403)
        self.assertEqual(self.client.get(reverse('admin:index')).status_code, 302)
        self.client.force_login(self.barbeiro.usuario)
        self.assertEqual(self.client.get(reverse('agendamento')).status_code, 403)
        legado = Usuario.objects.create_user('legado', tipo_usuario='ACIONISTA')
        self.client.force_login(legado)
        self.assertEqual(self.client.get(reverse('consulta-agendamento')).status_code, 200)
        self.assertEqual(self.client.get(reverse('admin:index')).status_code, 302)
        self.assertEqual(self.acionista.tipo_usuario, 'ACIONISTA')
        self.acionista.set_password('Senha-Forte2026')
        self.acionista.save()
        self.client.logout()
        pagina_login = self.client.get(reverse('admin:login'))
        self.assertRedirects(self.client.post(reverse('admin:login'), {
            'username': self.acionista.username, 'password': 'Senha-Forte2026',
            'next': pagina_login.context['next'],
        }), reverse('admin:index'))
        self.assertEqual(self.client.get(reverse('admin:index')).status_code, 200)
        cadastro = self.client.get(reverse('admin:agendamento_usuario_add'))
        self.assertNotIn('ACIONISTA', dict(cadastro.context['adminform'].form.fields['tipo_usuario'].choices))

        superusuario = Usuario.objects.create_superuser('novo-admin')
        self.assertEqual(superusuario.tipo_usuario, '')
        editar = reverse('admin:agendamento_usuario_change', args=[superusuario.pk])
        self.assertRedirects(self.client.post(editar, {
            'username': superusuario.username,
            'email': 'novo-admin@example.com',
            'is_active': 'on',
            'is_staff': 'on',
            'tipo_usuario': 'ACIONISTA',
            'date_joined_0': '2026-12-02',
            'date_joined_1': '12:00:00',
        }), reverse('admin:agendamento_usuario_changelist'))
        superusuario.refresh_from_db()
        self.assertEqual(superusuario.tipo_usuario, 'ACIONISTA')
        self.assertEqual(self.client.get(reverse('admin:agendamento_agendamento_changelist')).status_code, 200)
        self.assertEqual(self.client.get(reverse('consulta-cliente')).status_code, 200)

    def test_perfil_proprio_pode_ser_atualizado(self):
        self.client.force_login(self.cliente.usuario)
        resposta = self.client.post(reverse('perfil'), {
            'cpf': self.outro_cliente.pk, 'telefone': '11900000006',
            'faixa_etaria': 'ADULTO', 'sexo': 'O', 'email': 'atualizado@example.com',
        })
        self.assertRedirects(resposta, reverse('perfil'))
        self.cliente.refresh_from_db()
        self.assertEqual(self.cliente.telefone, '11900000006')
        self.assertEqual(self.cliente.usuario.email, 'atualizado@example.com')
        self.assertEqual(self.client.get(reverse('editar-cliente', args=[self.outro_cliente.pk])).status_code, 403)

    def test_servico_valida_preco_duracao_e_permite_desativacao(self):
        self.client.force_login(self.barbeiro.usuario)
        resposta = self.client.post(reverse('CadastraServico'), {'tipo': 'BARBA', 'preco': '0', 'duracao': 0})
        self.assertEqual(set(resposta.context['form'].errors), {'preco', 'duracao'})
        resposta = self.client.post(
            reverse('editar-servico', args=[self.servico.pk]), {'tipo': 'CABELO', 'preco': '30', 'duracao': 45},
        )
        self.assertRedirects(resposta, reverse('gerenciar-servicos'))
        self.servico.refresh_from_db()
        self.assertFalse(self.servico.ativo)

    def test_agendamento_identifica_cliente_e_calcula_preco(self):
        resposta = self.postar_agendamento(cliente=self.outro_cliente.pk, total='0.01')
        self.assertRedirects(resposta, reverse('consulta-agendamento'))
        reserva = Agendamento.objects.get()
        self.assertEqual(reserva.cliente, self.cliente)
        self.assertEqual(str(reserva.total), '30.00')
        self.assertEqual(reserva.duracao, 45)

    def test_agendamento_recusa_servico_inativo_e_horario_passado(self):
        resposta = self.postar_agendamento(servico=self.inativo.pk)
        self.assertIn('servico', resposta.context['form'].errors)
        ontem = timezone.localdate() - timedelta(days=1)
        resposta = self.postar_agendamento(data_agendamento=ontem.isoformat())
        self.assertContains(resposta, 'Escolha uma data e um horário futuros.')
        self.assertFalse(Agendamento.objects.exists())

    def test_agendamento_impede_conflitos_de_ambos_os_participantes(self):
        self.criar_reserva()
        resposta = self.postar_agendamento(self.outro_cliente.usuario)
        self.assertContains(resposta, 'O barbeiro já tem um atendimento nesse intervalo.')
        resposta = self.postar_agendamento(self.outro_cliente.usuario, horario='14:30')
        self.assertContains(resposta, 'O barbeiro já tem um atendimento nesse intervalo.')
        resposta = self.postar_agendamento(barbeiro=self.outro_barbeiro.pk)
        self.assertContains(resposta, 'O cliente já tem um atendimento nesse intervalo.')
        self.assertRedirects(self.postar_agendamento(horario='14:45'), reverse('consulta-agendamento'))

    def test_agendamento_usa_duracao_reservada_ao_cruzar_meia_noite(self):
        self.criar_reserva(horario=time(23, 45))
        Servico.objects.filter(pk=self.servico.pk).update(duracao=15)
        resposta = self.postar_agendamento(
            self.outro_cliente.usuario, horario='00:15',
            data_agendamento=(self.amanha + timedelta(days=1)).isoformat(),
        )
        self.assertContains(resposta, 'O barbeiro já tem um atendimento nesse intervalo.')

    def test_listagem_e_cancelamento_respeitam_os_participantes(self):
        propria = self.criar_reserva()
        alheia = self.criar_reserva(self.outro_cliente, self.outro_barbeiro, horario=time(15))
        consulta = reverse('consulta-agendamento')
        cancelar = reverse('cancelar-agendamento', args=[alheia.pk])

        for usuario in (self.cliente.usuario, self.barbeiro.usuario):
            self.client.force_login(usuario)
            self.assertQuerySetEqual(self.client.get(consulta).context['agendamentos'], [propria])
            self.assertEqual(self.client.post(cancelar).status_code, 404)

        self.client.force_login(self.acionista)
        self.assertQuerySetEqual(self.client.get(consulta).context['agendamentos'], [propria, alheia])
        self.client.force_login(self.cliente.usuario)
        cancelar_propria = reverse('cancelar-agendamento', args=[propria.pk])
        self.assertContains(self.client.get(cancelar_propria), 'Confirma a operação')
        propria.refresh_from_db()
        self.assertEqual(propria.status, Agendamento.Status.AGENDADO)

        navegador = Navegador(enforce_csrf_checks=True)
        navegador.force_login(self.cliente.usuario)
        self.assertEqual(navegador.post(cancelar_propria).status_code, 403)
        self.assertRedirects(self.client.post(cancelar_propria), consulta)
        propria.refresh_from_db()
        self.assertEqual(propria.status, Agendamento.Status.CANCELADO)
        self.assertRedirects(self.postar_agendamento(), consulta)

    def test_cliente_nao_cancela_agendamento_passado(self):
        reserva = self.criar_reserva(data=timezone.localdate() - timedelta(days=1))
        self.client.force_login(self.cliente.usuario)
        resposta = self.client.post(reverse('cancelar-agendamento', args=[reserva.pk]), follow=True)
        self.assertContains(resposta, 'Somente agendamentos futuros e ativos podem ser cancelados.')
        reserva.refresh_from_db()
        self.assertEqual(reserva.status, Agendamento.Status.AGENDADO)

    def test_upload_galeria_modal_e_propriedade_da_foto(self):
        imagem = BytesIO()
        Image.new('RGB', (300, 300)).save(imagem, format='JPEG')
        with TemporaryDirectory() as pasta, self.settings(MEDIA_ROOT=pasta):
            self.client.force_login(self.barbeiro.usuario)
            resposta = self.client.post(reverse('CadastraGaleria'), {
                'barbeiro': self.outro_barbeiro.pk, 'descricao': 'Corte clássico',
                'foto': SimpleUploadedFile('corte.jpg', imagem.getvalue(), content_type='image/jpeg'),
            })
            self.assertRedirects(resposta, reverse('consulta-galeria'))
            foto = Galeria.objects.get()
            self.assertEqual(foto.barbeiro, self.barbeiro)
            self.assertTrue(foto.foto.storage.exists(foto.foto.thumb.name))

            editar = reverse('editar-foto', args=[foto.pk])
            excluir = reverse('excluir-foto', args=[foto.pk])
            self.client.force_login(self.outro_barbeiro.usuario)
            self.assertEqual(self.client.get(editar).status_code, 404)
            self.assertEqual(self.client.post(excluir).status_code, 404)
            self.client.logout()
            resposta = self.client.get(reverse('consulta-galeria'))
            self.assertContains(resposta, f'data-bs-target="#foto-{foto.pk}"')
            self.assertContains(resposta, f'id="foto-{foto.pk}"')
            self.assertContains(resposta, 'data-bs-dismiss="modal"')
            self.assertContains(resposta, foto.foto.thumb.url)
            self.assertContains(resposta, foto.foto.url)
            self.assertContains(resposta, self.barbeiro.usuario.username)
            self.assertContains(resposta, foto.descricao)

            self.client.force_login(self.barbeiro.usuario)
            self.assertRedirects(self.client.post(excluir), reverse('consulta-galeria'))
            self.assertFalse(Galeria.objects.exists())


@skipUnless(connection.vendor == 'mysql', 'Este teste verifica bloqueios de linha do MySQL.')
class AgendamentoConcorrenteTests(TransactionTestCase):
    def test_duas_requisicoes_concorrentes_reservam_o_horario_uma_vez(self):
        cliente_a = FluxosBarbeariaTests.criar_cliente('concorrente-a', '00000000001', '11900000001')
        cliente_b = FluxosBarbeariaTests.criar_cliente('concorrente-b', '00000000002', '11900000002')
        barbeiro = FluxosBarbeariaTests.criar_barbeiro('barbeiro-concorrencia', '11900000003')
        servico = Servico.objects.create(tipo='CABELO', duracao=45, preco='30.00')
        dados = {
            'barbeiro': barbeiro.pk,
            'servico': servico.pk,
            'data_agendamento': (timezone.localdate() + timedelta(days=1)).isoformat(),
            'horario': '14:00',
        }
        inicio = Barrier(2)

        def enviar(conta):
            try:
                navegador = Navegador()
                navegador.force_login(conta)
                inicio.wait(timeout=10)
                return navegador.post(reverse('agendamento'), dados).status_code
            finally:
                connections.close_all()

        contas = [cliente_a.usuario, cliente_b.usuario]
        with ThreadPoolExecutor(max_workers=2) as executor:
            respostas = list(executor.map(enviar, contas))

        self.assertCountEqual(respostas, [200, 302])
        self.assertEqual(Agendamento.objects.count(), 1)
