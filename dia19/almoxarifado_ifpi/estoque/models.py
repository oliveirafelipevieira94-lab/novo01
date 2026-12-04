from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator


class Setor(models.Model):
    nome = models.CharField(max_length=100, unique=True)
    sigla = models.CharField(max_length=20, unique=True)

    class Meta:
        verbose_name = 'Setor'
        verbose_name_plural = 'Setores'
        ordering = ['nome']

    def __str__(self):
        return f"{self.sigla} - {self.nome}"


class Perfil(models.Model):
    TIPO_CHOICES = [
        ('GERENCIA', 'Gerência'),
        ('SOLICITANTE', 'Solicitante'),
    ]
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    setor = models.ForeignKey(Setor, on_delete=models.PROTECT, related_name='servidores')
    tipo = models.CharField(max_length=15, choices=TIPO_CHOICES, default='SOLICITANTE')

    class Meta:
        verbose_name = 'Perfil de Usuário'
        verbose_name_plural = 'Perfis de Usuários'

    def __str__(self):
        return f"{self.usuario.get_full_name() or self.usuario.username} ({self.setor.sigla})"

    @property
    def is_gerencia(self):
        return self.tipo == 'GERENCIA' or self.usuario.is_superuser


class Material(models.Model):
    codigo = models.CharField('Código', max_length=30, unique=True)
    nome = models.CharField('Nome', max_length=150)
    categoria = models.CharField('Categoria', max_length=80)
    unidade_medida = models.CharField('Unidade de Medida', max_length=30, help_text='Ex: Unidade, Resma, Caixa, Pacote')
    saldo = models.PositiveIntegerField('Saldo Atual', default=0)

    class Meta:
        verbose_name = 'Material'
        verbose_name_plural = 'Materiais'
        ordering = ['nome']

    def __str__(self):
        return f"[{self.codigo}] {self.nome} ({self.saldo} {self.unidade_medida})"

    @property
    def status_texto(self):
        return "Disponível" if self.saldo > 0 else "Sem estoque"


class Pedido(models.Model):
    STATUS_CHOICES = [
        ('PENDENTE', 'Pendente'),
        ('ATENDIDO', 'Atendido'),
        ('RECUSADO', 'Recusado'),
    ]
    material = models.ForeignKey(Material, on_delete=models.PROTECT, related_name='pedidos')
    quantidade = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    justificativa = models.TextField('Justificativa')

    solicitante = models.ForeignKey(User, on_delete=models.PROTECT, related_name='pedidos_feitos')
    setor_solicitante = models.ForeignKey(Setor, on_delete=models.PROTECT, related_name='pedidos_setor')
    data_solicitacao = models.DateTimeField(auto_now_add=True)

    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='PENDENTE')
    decidido_por = models.ForeignKey(
        User, on_delete=models.PROTECT, null=True, blank=True, related_name='pedidos_decididos'
    )
    data_decisao = models.DateTimeField(null=True, blank=True)
    motivo_recusa = models.TextField('Motivo da Recusa', blank=True)

    class Meta:
        verbose_name = 'Pedido'
        verbose_name_plural = 'Pedidos'
        ordering = ['-data_solicitacao']

    def __str__(self):
        return f"Pedido #{self.id} - {self.material.nome} ({self.quantidade}) - {self.get_status_display()}"


class Movimentacao(models.Model):
    TIPO_CHOICES = [
        ('ENTRADA', 'Entrada'),
        ('SAIDA', 'Saída'),
    ]
    material = models.ForeignKey(Material, on_delete=models.PROTECT, related_name='movimentacoes')
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES)
    quantidade = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    data = models.DateTimeField(auto_now_add=True)
    responsavel = models.ForeignKey(User, on_delete=models.PROTECT, related_name='movimentacoes_registradas')
    pedido = models.OneToOneField(Pedido, on_delete=models.SET_NULL, null=True, blank=True, related_name='movimentacao')
    observacao = models.CharField(max_length=255, blank=True)

    class Meta:
        verbose_name = 'Movimentação'
        verbose_name_plural = 'Movimentações'
        ordering = ['-data']

    def __str__(self):
        return f"{self.get_tipo_display()} | {self.material.codigo} | Qtd: {self.quantidade}"
