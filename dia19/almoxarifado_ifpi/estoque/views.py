from functools import wraps
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from .models import Material, Pedido, Movimentacao, Perfil
from .forms import (
    MaterialForm, EntradaForm, PedidoForm,
    CadastroSolicitanteForm
)


def gerencia_required(view_func):
    """Bloqueia acesso direto por URL caso o usuário não seja da gerência."""
    @wraps(view_func)
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        perfil = getattr(request.user, 'perfil', None)
        if not (request.user.is_superuser or (perfil and perfil.is_gerencia)):
            raise PermissionDenied("Acesso restrito à gerência do almoxarifado.")
        return view_func(request, *args, **kwargs)
    return _wrapped_view


@login_required
def catalogo(request):
    busca = request.GET.get('q', '').strip()
    materiais = Material.objects.all()
    if busca:
        materiais = materiais.filter(
            Q(nome__icontains=busca) | Q(codigo__icontains=busca)
        )
    return render(request, 'estoque/catalogo.html', {
        'materiais': materiais,
        'busca': busca,
    })


@login_required
def criar_pedido(request):
    perfil = getattr(request.user, 'perfil', None)
    if not perfil:
        messages.error(request, "Seu usuário não possui um setor vinculado. Contate a gerência.")
        return redirect('catalogo')

    material_id = request.GET.get('material')
    initial = {'material': material_id} if material_id else {}

    if request.method == 'POST':
        form = PedidoForm(request.POST)
        if form.is_valid():
            pedido = form.save(commit=False)
            pedido.solicitante = request.user
            pedido.setor_solicitante = perfil.setor
            pedido.status = 'PENDENTE'
            pedido.save()
            messages.success(
                request,
                f"Solicitação #{pedido.id} registrada com sucesso! O saldo só será baixado após aprovação da gerência."
            )
            return redirect('meus_pedidos')
    else:
        form = PedidoForm(initial=initial)

    return render(request, 'estoque/pedido_form.html', {'form': form})


@login_required
def meus_pedidos(request):
    pedidos = Pedido.objects.filter(solicitante=request.user).select_related('material', 'decidido_por')
    return render(request, 'estoque/meus_pedidos.html', {'pedidos': pedidos})


@gerencia_required
def cadastrar_material(request):
    if request.method == 'POST':
        form = MaterialForm(request.POST)
        if form.is_valid():
            material = form.save()
            messages.success(request, f"Material '{material.nome}' cadastrado com saldo inicial 0.")
            return redirect('catalogo')
    else:
        form = MaterialForm()
    return render(request, 'estoque/material_form.html', {'form': form, 'titulo': 'Cadastrar Novo Material'})


@gerencia_required
def editar_material(request, pk):
    material = get_object_or_404(Material, pk=pk)
    if request.method == 'POST':
        form = MaterialForm(request.POST, instance=material)
        if form.is_valid():
            form.save()
            messages.success(request, f"Material '{material.nome}' atualizado com sucesso.")
            return redirect('catalogo')
    else:
        form = MaterialForm(instance=material)
    return render(request, 'estoque/material_form.html', {'form': form, 'titulo': f'Editar Material: {material.codigo}'})


@gerencia_required
def registrar_entrada(request):
    if request.method == 'POST':
        form = EntradaForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                mov = form.save(commit=False)
                mov.tipo = 'ENTRADA'
                mov.responsavel = request.user
                mov.save()

                material = Material.objects.select_for_update().get(pk=mov.material.pk)
                material.saldo += mov.quantidade
                material.save()

            messages.success(
                request,
                f"Entrada de {mov.quantidade} {material.unidade_medida}(s) de '{material.nome}' registrada. Saldo atual: {material.saldo}."
            )
            return redirect('catalogo')
    else:
        form = EntradaForm()
    return render(request, 'estoque/entrada_form.html', {'form': form})


@gerencia_required
def gerenciar_pedidos(request):
    pendentes = Pedido.objects.filter(status='PENDENTE').select_related('material', 'solicitante', 'setor_solicitante')
    finalizados = Pedido.objects.exclude(status='PENDENTE').select_related(
        'material', 'solicitante', 'setor_solicitante', 'decidido_por'
    )[:20]
    return render(request, 'estoque/gerencia_pedidos.html', {
        'pendentes': pendentes,
        'finalizados': finalizados,
    })


@gerencia_required
def atender_pedido(request, pk):
    if request.method != 'POST':
        return redirect('gerenciar_pedidos')

    with transaction.atomic():
        pedido = get_object_or_404(Pedido.objects.select_for_update(), pk=pk)
        material = Material.objects.select_for_update().get(pk=pedido.material.pk)

        if pedido.status != 'PENDENTE':
            messages.warning(request, f"O pedido #{pedido.id} já foi processado anteriormente.")
            return redirect('gerenciar_pedidos')

        if pedido.quantidade > material.saldo:
            messages.error(
                request,
                f"Saldo insuficiente para atender o pedido #{pedido.id} ({material.nome}). "
                f"Solicitado: {pedido.quantidade} | Disponível em estoque: {material.saldo}. "
                f"O pedido foi mantido como PENDENTE."
            )
            return redirect('gerenciar_pedidos')

        material.saldo -= pedido.quantidade
        material.save()

        pedido.status = 'ATENDIDO'
        pedido.decidido_por = request.user
        pedido.data_decisao = timezone.now()
        pedido.save()

        Movimentacao.objects.create(
            material=material,
            tipo='SAIDA',
            quantidade=pedido.quantidade,
            responsavel=request.user,
            pedido=pedido,
            observacao=f"Atendimento ao Pedido #{pedido.id} ({pedido.setor_solicitante.sigla} - {pedido.solicitante.get_full_name() or pedido.solicitante.username})"
        )

        messages.success(
            request,
            f"Pedido #{pedido.id} ATENDIDO! Saída registrada por {request.user.get_full_name() or request.user.username}. "
            f"Novo saldo de '{material.nome}': {material.saldo}."
        )
    return redirect('gerenciar_pedidos')


@gerencia_required
def recusar_pedido(request, pk):
    if request.method != 'POST':
        return redirect('gerenciar_pedidos')

    pedido = get_object_or_404(Pedido, pk=pk)
    if pedido.status != 'PENDENTE':
        messages.warning(request, f"O pedido #{pedido.id} já foi processado.")
        return redirect('gerenciar_pedidos')

    motivo = request.POST.get('motivo_recusa', '').strip()
    if not motivo:
        messages.error(request, f"Para recusar o pedido #{pedido.id}, é obrigatório informar o motivo.")
        return redirect('gerenciar_pedidos')

    pedido.status = 'RECUSADO'
    pedido.motivo_recusa = motivo
    pedido.decidido_por = request.user
    pedido.data_decisao = timezone.now()
    pedido.save()

    messages.info(request, f"Pedido #{pedido.id} foi RECUSADO. O saldo do material não foi alterado.")
    return redirect('gerenciar_pedidos')


@gerencia_required
def gerenciar_solicitantes(request):
    if request.method == 'POST':
        form = CadastroSolicitanteForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                nome_partes = form.cleaned_data['nome_completo'].strip().split(' ', 1)
                first_name = nome_partes[0]
                last_name = nome_partes[1] if len(nome_partes) > 1 else ''

                user = User.objects.create_user(
                    username=form.cleaned_data['username'],
                    password=form.cleaned_data['senha'],
                    first_name=first_name,
                    last_name=last_name,
                )
                Perfil.objects.create(
                    usuario=user,
                    setor=form.cleaned_data['setor'],
                    tipo=form.cleaned_data['tipo']
                )
            messages.success(request, f"Conta '{user.username}' cadastrada com sucesso!")
            return redirect('gerenciar_solicitantes')
    else:
        form = CadastroSolicitanteForm()

    perfis = Perfil.objects.select_related('usuario', 'setor').all()
    return render(request, 'estoque/solicitante_form.html', {
        'form': form,
        'perfis': perfis,
    })


@gerencia_required
def historico_movimentacoes(request):
    movimentacoes = Movimentacao.objects.select_related(
        'material', 'responsavel', 'pedido', 'pedido__solicitante', 'pedido__setor_solicitante'
    ).all()
    return render(request, 'estoque/historico.html', {'movimentacoes': movimentacoes})
