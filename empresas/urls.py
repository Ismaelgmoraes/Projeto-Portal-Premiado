# ============================================================================
# ARQUIVO: empresas/urls.py
# ============================================================================

from django.urls import path
from . import views

urlpatterns = [
    # Área Pública
    path("", views.home, name="home"),
    path("guia/", views.guia_empresas, name="guia_empresas"),
    path("empresa/<int:empresa_id>/", views.empresa_detalhe, name="empresa_detalhe"),
    path(
        "empresa/<int:empresa_id>/avaliar/",
        views.avaliar_empresa,
        name="avaliar_empresa",
    ),
    path("produto/<int:produto_id>/click/", views.produto_click, name="produto_click"),
    path("anuncie/", views.anuncie, name="anuncie"),
    # Sorteios
    path("sorteios/", views.sorteios, name="sorteios"),
    path("sorteio/<int:sorteio_id>/", views.sorteio_detalhe, name="sorteio_detalhe"),
    path(
        "sorteio/<int:sorteio_id>/participar/",
        views.participar_sorteio,
        name="participar_sorteio",
    ),
    path(
        "sorteio/<int:sorteio_id>/verificar-requisitos/",
        views.verificar_requisitos_sorteio,
        name="verificar_requisitos_sorteio",
    ),
    # Área do Lojista (Painel e Edição)
    path("painel/", views.painel_lojista, name="painel_lojista"),
    # --- A ROTA QUE FALTAVA ESTÁ AQUI --- ⬇️
    path(
        "empresa/<int:empresa_id>/editar/", views.editar_empresa, name="editar_empresa"
    ),
    # LGPD
    path(
        "lgpd/excluir-dados/",
        views.solicitar_exclusao_dados,
        name="solicitar_exclusao_dados",
    ),
]
