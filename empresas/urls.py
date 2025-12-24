from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('guia/', views.guia_empresas, name='guia_empresas'),
    path('empresa/<int:empresa_id>/', views.empresa_detalhe, name='empresa_detalhe'),
    path('produto/<int:produto_id>/click/', views.produto_click, name='produto_click'),
    path('sorteios/', views.sorteios, name='sorteios'),
    path('sorteio/<int:sorteio_id>/', views.sorteio_detalhe, name='sorteio_detalhe'),
    path('sorteio/<int:sorteio_id>/participar/', views.participar_sorteio, name='participar_sorteio'),
    path('anuncie/', views.anuncie, name='anuncie'),
    path('empresa/<int:empresa_id>/avaliar/', views.avaliar_empresa, name='avaliar_empresa'),
            ]