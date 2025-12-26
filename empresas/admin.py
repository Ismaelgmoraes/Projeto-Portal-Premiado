# ============================================================================
# ARQUIVO: empresas/admin.py
# ============================================================================

from django.contrib import admin
from .models import (
    Categoria,
    Plano,
    Empresa,
    Produto,
    Sorteio,
    ParticipacaoSorteio,
    Cupom,
    Avaliacao,
    PontoUsuario,
)


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ["nome", "icone"]


@admin.register(Plano)
class PlanoAdmin(admin.ModelAdmin):
    list_display = ["get_nome_display", "preco", "max_fotos", "destaque_busca"]


@admin.register(Empresa)
class EmpresaAdmin(admin.ModelAdmin):
    list_display = [
        "nome",
        "categoria",
        "plano",
        "cidade",
        "ativa",
        "destaque",
        "visualizacoes",
        "cliques_whatsapp",
    ]
    list_filter = ["categoria", "plano", "ativa", "destaque", "cidade"]
    search_fields = ["nome", "descricao"]


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ["nome", "empresa", "preco", "destaque", "cliques", "ativo"]
    list_filter = ["empresa", "destaque", "ativo"]


@admin.register(Sorteio)
class SorteioAdmin(admin.ModelAdmin):
    list_display = [
        "titulo",
        "status",
        "data_inicio",
        "data_fim",
        "total_participantes",
    ]
    list_filter = ["status"]


@admin.register(ParticipacaoSorteio)
class ParticipacaoSorteioAdmin(admin.ModelAdmin):
    list_display = ["usuario", "sorteio", "cupons", "data_participacao"]


@admin.register(Cupom)
class CupomAdmin(admin.ModelAdmin):
    list_display = ["codigo", "empresa", "desconto", "validade", "ativo", "usos"]


@admin.register(Avaliacao)
class AvaliacaoAdmin(admin.ModelAdmin):
    list_display = ["usuario", "empresa", "nota", "data"]


@admin.register(PontoUsuario)
class PontoUsuarioAdmin(admin.ModelAdmin):
    list_display = ["usuario", "pontos"]
