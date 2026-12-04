from django.contrib import admin
from .models import Setor, Perfil, Material, Pedido, Movimentacao


@admin.register(Setor)
class SetorAdmin(admin.ModelAdmin):
    list_display = ('sigla', 'nome')
    search_fields = ('sigla', 'nome')


@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'setor', 'tipo')
    list_filter = ('tipo', 'setor')


@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'nome', 'categoria', 'unidade_medida', 'saldo')
    search_fields = ('codigo', 'nome', 'categoria')


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ('id', 'material', 'quantidade', 'solicitante', 'setor_solicitante', 'status', 'data_solicitacao')
    list_filter = ('status', 'setor_solicitante')


@admin.register(Movimentacao)
class MovimentacaoAdmin(admin.ModelAdmin):
    list_display = ('id', 'tipo', 'material', 'quantidade', 'responsavel', 'data')
    list_filter = ('tipo',)
