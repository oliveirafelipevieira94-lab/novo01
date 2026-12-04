from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('login/', auth_views.LoginView.as_view(template_name='estoque/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    path('', views.catalogo, name='catalogo'),
    path('pedidos/novo/', views.criar_pedido, name='criar_pedido'),
    path('meus-pedidos/', views.meus_pedidos, name='meus_pedidos'),

    path('gerencia/pedidos/', views.gerenciar_pedidos, name='gerenciar_pedidos'),
    path('gerencia/pedidos/<int:pk>/atender/', views.atender_pedido, name='atender_pedido'),
    path('gerencia/pedidos/<int:pk>/recusar/', views.recusar_pedido, name='recusar_pedido'),
    path('gerencia/materiais/novo/', views.cadastrar_material, name='cadastrar_material'),
    path('gerencia/materiais/<int:pk>/editar/', views.editar_material, name='editar_material'),
    path('gerencia/entradas/nova/', views.registrar_entrada, name='registrar_entrada'),
    path('gerencia/solicitantes/', views.gerenciar_solicitantes, name='gerenciar_solicitantes'),
    path('gerencia/historico/', views.historico_movimentacoes, name='historico_movimentacoes'),
]
