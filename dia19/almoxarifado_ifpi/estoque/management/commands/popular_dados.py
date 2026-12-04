from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from estoque.models import Setor, Perfil, Material, Movimentacao


class Command(BaseCommand):
    help = 'Popula o banco de dados com setores, usuários fictícios e materiais iniciais.'

    def handle(self, *args, **kwargs):
        setor_almox, _ = Setor.objects.get_or_create(sigla='ALMOX', defaults={'nome': 'Almoxarifado Central'})
        setor_coord, _ = Setor.objects.get_or_create(sigla='COINFO', defaults={'nome': 'Coordenação de Informática'})
        setor_sec, _ = Setor.objects.get_or_create(sigla='SECAD', defaults={'nome': 'Secretaria Acadêmica'})

        gerente, created = User.objects.get_or_create(
            username='gerente',
            defaults={'first_name': 'Carlos', 'last_name': 'Almeida (Gerência)'}
        )
        if created:
            gerente.set_password('ifpi1234')
            gerente.save()
        Perfil.objects.get_or_create(usuario=gerente, defaults={'setor': setor_almox, 'tipo': 'GERENCIA'})

        sol1, created = User.objects.get_or_create(
            username='solicitante1',
            defaults={'first_name': 'Mariana', 'last_name': 'Silva'}
        )
        if created:
            sol1.set_password('ifpi1234')
            sol1.save()
        Perfil.objects.get_or_create(usuario=sol1, defaults={'setor': setor_coord, 'tipo': 'SOLICITANTE'})

        sol2, created = User.objects.get_or_create(
            username='solicitante2',
            defaults={'first_name': 'João', 'last_name': 'Pereira'}
        )
        if created:
            sol2.set_password('ifpi1234')
            sol2.save()
        Perfil.objects.get_or_create(usuario=sol2, defaults={'setor': setor_sec, 'tipo': 'SOLICITANTE'})

        mat_pincel, _ = Material.objects.get_or_create(
            codigo='MAT-010',
            defaults={
                'nome': 'Pincel para Quadro Branco Azul',
                'categoria': 'Material Didático',
                'unidade_medida': 'Unidade',
                'saldo': 15
            }
        )
        if not Movimentacao.objects.filter(material=mat_pincel).exists():
            Movimentacao.objects.create(
                material=mat_pincel,
                tipo='ENTRADA',
                quantidade=15,
                responsavel=gerente,
                observacao='Carga inicial fictícia'
            )

        Material.objects.get_or_create(
            codigo='MAT-020',
            defaults={
                'nome': 'Cabo de Rede Patch Cord Cat6 2m',
                'categoria': 'TI e Redes',
                'unidade_medida': 'Unidade',
                'saldo': 0
            }
        )

        self.stdout.write(self.style.SUCCESS('Dados fictícios carregados com sucesso!'))
