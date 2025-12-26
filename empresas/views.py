# ============================================================================
# ARQUIVO: empresas/views.py - VERSÃO "GOLDEN MASTER" (COMPLETA)
# ============================================================================

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Count, Avg
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from datetime import timedelta

# Importação dos Models
from .models import (
    Usuario,
    Empresa,
    Produto,
    Sorteio,
    Categoria,
    ParticipacaoSorteio,
    Cupom,
    Avaliacao,
    PontoUsuario,
    ControleCliqueProduto,
    LogConsentimentoLGPD,
)

# Importação do Formulário de Edição (Certifique-se que criou o forms.py)
from .forms import EmpresaForm


def home(request):
    """
    RN1: Página principal conectando clientes às empresas
    RN7: Banner gigante para empresa patrocinadora do sorteio principal
    """
    sorteio_destaque = Sorteio.objects.filter(status="ativo").first()

    empresas_destaque = Empresa.objects.filter(
        destaque=True, ativa=True, patrocinando_sorteio_principal=True
    )[:3]

    if not empresas_destaque.exists():
        empresas_destaque = Empresa.objects.filter(destaque=True, ativa=True)[:6]

    categorias = Categoria.objects.filter(ativa=True)

    if request.user.is_authenticated:
        request.user.verificar_inatividade()

    context = {
        "sorteio_destaque": sorteio_destaque,
        "empresas_destaque": empresas_destaque,
        "categorias": categorias,
    }
    return render(request, "empresas/home.html", context)


def guia_empresas(request):
    """
    RN1: Guia completo de empresas com filtros
    """
    empresas = Empresa.objects.filter(ativa=True, conteudo_aprovado=True)

    categoria_id = request.GET.get("categoria")
    bairro = request.GET.get("bairro")
    busca = request.GET.get("busca")

    if categoria_id:
        empresas = empresas.filter(categoria_id=categoria_id)
    if bairro:
        empresas = empresas.filter(bairro__icontains=bairro)
    if busca:
        empresas = empresas.filter(
            Q(nome__icontains=busca) | Q(descricao__icontains=busca)
        )

    categorias = Categoria.objects.filter(ativa=True)
    bairros = Empresa.objects.values_list("bairro", flat=True).distinct()

    context = {
        "empresas": empresas,
        "categorias": categorias,
        "bairros": bairros,
    }
    return render(request, "empresas/guia.html", context)


def empresa_detalhe(request, empresa_id):
    """
    RN8: Incrementar visualizações e exibir detalhes
    """
    empresa = get_object_or_404(Empresa, id=empresa_id, ativa=True)

    # Contabiliza visualização
    empresa.visualizacoes += 1
    empresa.save(update_fields=["visualizacoes"])

    produtos = empresa.produtos.filter(ativo=True, foto_e_real=True)
    cupons = empresa.cupons.filter(ativo=True)
    avaliacoes = empresa.avaliacoes.filter(aprovada=True).order_by("-data")[:5]

    context = {
        "empresa": empresa,
        "produtos": produtos,
        "cupons": cupons,
        "avaliacoes": avaliacoes,
    }
    return render(request, "empresas/empresa_detalhe.html", context)


def produto_click(request, produto_id):
    """
    Registra clique no produto e redireciona para WhatsApp
    """
    produto = get_object_or_404(Produto, id=produto_id)

    if request.user.is_authenticated:
        # Verifica Spam
        if ControleCliqueProduto.verificar_spam(request.user, produto):
            messages.error(request, "Aguarde um pouco para clicar novamente.")
            return redirect("empresa_detalhe", empresa_id=produto.empresa.id)

        # LGPD
        if not request.user.aceite_lgpd:
            LogConsentimentoLGPD.objects.create(
                usuario=request.user,
                ip_address=get_client_ip(request),
                aceite=True,
                texto_consentimento="Compartilhamento de dados ao clicar em produto",
            )
            request.user.aceite_lgpd = True
            request.user.save()

        ControleCliqueProduto.objects.create(
            usuario=request.user, produto=produto, ip_address=get_client_ip(request)
        )

        # Gamificação
        pontos, created = PontoUsuario.objects.get_or_create(usuario=request.user)
        pontos.adicionar_pontos(5, f"Clicou no produto: {produto.nome}")

    # Atualiza contadores
    produto.cliques += 1
    produto.save(update_fields=["cliques"])

    produto.empresa.cliques_whatsapp += 1
    produto.empresa.save(update_fields=["cliques_whatsapp"])

    return redirect(produto.link_whatsapp())


def sorteios(request):
    """Lista de sorteios"""
    sorteios_ativos = Sorteio.objects.filter(status="ativo")
    sorteios_breve = Sorteio.objects.filter(status="em_breve")
    sorteios_encerrados = Sorteio.objects.filter(status="encerrado")[:3]

    # Verifica encerramento automático
    for sorteio in sorteios_ativos:
        sorteio.verificar_encerramento_automatico()

    context = {
        "sorteios_ativos": sorteios_ativos,
        "sorteios_breve": sorteios_breve,
        "sorteios_encerrados": sorteios_encerrados,
    }
    return render(request, "empresas/sorteios.html", context)


def sorteio_detalhe(request, sorteio_id):
    """Detalhes do sorteio"""
    sorteio = get_object_or_404(Sorteio, id=sorteio_id)

    participando = False
    participacao = None

    if request.user.is_authenticated:
        try:
            participacao = ParticipacaoSorteio.objects.get(
                sorteio=sorteio, usuario=request.user
            )
            participando = True
        except ParticipacaoSorteio.DoesNotExist:
            pass

    premio_prescrito = sorteio.verificar_prescricao_premio()

    context = {
        "sorteio": sorteio,
        "participando": participando,
        "participacao": participacao,
        "premio_prescrito": premio_prescrito,
    }
    return render(request, "empresas/sorteio_detalhe.html", context)


@login_required
def participar_sorteio(request, sorteio_id):
    """Ação de participar do sorteio"""
    if request.method != "POST":
        return redirect("sorteio_detalhe", sorteio_id=sorteio_id)

    sorteio = get_object_or_404(Sorteio, id=sorteio_id, status="ativo")

    # Verifica duplicidade
    if ParticipacaoSorteio.objects.filter(
        sorteio=sorteio, usuario__cpf=request.user.cpf
    ).exists():
        messages.error(request, "Você já está participando deste sorteio.")
        return redirect("sorteio_detalhe", sorteio_id=sorteio_id)

    segue_portal = request.POST.get("confirma_seguir_portal") == "on"
    segue_instagram = request.POST.get("confirma_seguir_instagram") == "on"
    usuario_instagram = request.POST.get("usuario_instagram", "")

    if sorteio.requer_seguir_portal and not segue_portal:
        messages.error(request, "Você precisa seguir a página oficial para participar.")
        return redirect("sorteio_detalhe", sorteio_id=sorteio_id)

    if sorteio.requer_seguir_instagram and not segue_instagram:
        messages.error(
            request, "Você precisa seguir o Instagram da empresa para participar."
        )
        return redirect("sorteio_detalhe", sorteio_id=sorteio_id)

    participacao = ParticipacaoSorteio.objects.create(
        sorteio=sorteio,
        usuario=request.user,
        cupons=1,
        confirmou_seguir_portal=segue_portal,
        confirmou_seguir_instagram=segue_instagram,
        usuario_instagram=usuario_instagram,
        validacao_instagram_pendente=True if sorteio.requer_seguir_instagram else False,
    )

    participacao.validar_participacao()
    sorteio.verificar_encerramento_automatico()

    pontos, created = PontoUsuario.objects.get_or_create(usuario=request.user)
    pontos.adicionar_pontos(10, f"Participou do sorteio: {sorteio.titulo}")

    messages.success(
        request, f"✅ Você está participando! Seu número da sorte é {participacao.id}."
    )

    if participacao.validacao_instagram_pendente:
        messages.info(
            request, "Sua participação será validada verificando seu Instagram."
        )

    return redirect("sorteio_detalhe", sorteio_id=sorteio_id)


def anuncie(request):
    """Página institucional Anuncie"""
    context = {"fase_isencao": True}
    return render(request, "empresas/anuncie.html", context)


@login_required
def avaliar_empresa(request, empresa_id):
    """Processa avaliação do cliente"""
    if request.method == "POST":
        empresa = get_object_or_404(Empresa, id=empresa_id)
        nota = int(request.POST.get("nota"))
        comentario = request.POST.get("comentario", "")

        avaliacao, created = Avaliacao.objects.update_or_create(
            empresa=empresa,
            usuario=request.user,
            defaults={"nota": nota, "comentario": comentario},
        )

        media = empresa.avaliacoes.filter(aprovada=True).aggregate(Avg("nota"))[
            "nota__avg"
        ]
        empresa.avaliacao_media = media or 0
        empresa.save(update_fields=["avaliacao_media"])

        pontos, created = PontoUsuario.objects.get_or_create(usuario=request.user)
        pontos.adicionar_pontos(3, f"Avaliou empresa: {empresa.nome}")

        messages.success(request, "Avaliação enviada com sucesso!")
        return redirect("empresa_detalhe", empresa_id=empresa_id)

    return redirect("home")


@login_required
def painel_lojista(request):
    """
    RN8: Painel com métricas em tempo real e busca de empresas
    """
    # 1. Filtra empresas do dono logado
    empresas = Empresa.objects.filter(proprietario=request.user)

    # 2. Lógica de Busca no Painel
    busca = request.GET.get("busca")
    if busca:
        empresas = empresas.filter(nome__icontains=busca)

    # 3. Monta as métricas
    metricas = []
    for empresa in empresas:
        metricas.append(
            {
                "empresa": empresa,
                "visualizacoes": empresa.visualizacoes,
                "leads_gerados": empresa.cliques_whatsapp,
                "avaliacao_media": empresa.avaliacao_media,
                "total_avaliacoes": empresa.avaliacoes.count(),
                "produtos_ativos": empresa.produtos.filter(ativo=True).count(),
            }
        )

    context = {"metricas": metricas, "busca_atual": busca}
    return render(request, "empresas/painel_lojista.html", context)


@login_required
def editar_empresa(request, empresa_id):
    """
    View segura para o lojista editar apenas dados básicos da empresa
    """
    empresa = get_object_or_404(Empresa, id=empresa_id)

    # VERIFICAÇÃO DE SEGURANÇA: Só o dono mexe!
    if empresa.proprietario != request.user:
        messages.error(request, "Você não tem permissão para editar esta empresa.")
        return redirect("painel_lojista")

    if request.method == "POST":
        # Processa o formulário enviado
        form = EmpresaForm(request.POST, request.FILES, instance=empresa)
        if form.is_valid():
            form.save()
            messages.success(
                request, f"✅ Empresa {empresa.nome} atualizada com sucesso!"
            )
            return redirect("painel_lojista")
    else:
        # Carrega o formulário preenchido
        form = EmpresaForm(instance=empresa)

    context = {"form": form, "empresa": empresa}
    return render(request, "empresas/editar_empresa.html", context)


@login_required
def solicitar_exclusao_dados(request):
    """LGPD: Direito ao esquecimento"""
    from .models import SolicitacaoExclusaoDados

    if request.method == "POST":
        motivo = request.POST.get("motivo", "")

        SolicitacaoExclusaoDados.objects.create(usuario=request.user, motivo=motivo)

        messages.success(
            request, "Solicitação recebida. Seus dados serão excluídos em até 30 dias."
        )
        return redirect("home")

    return render(request, "empresas/solicitar_exclusao.html")


# ============================================================================
# FUNÇÕES AUXILIARES / AJAX
# ============================================================================


def get_client_ip(request):
    """Obtém o IP real do cliente (útil para logs)"""
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        ip = x_forwarded_for.split(",")[0]
    else:
        ip = request.META.get("REMOTE_ADDR")
    return ip


@login_required
def verificar_requisitos_sorteio(request, sorteio_id):
    """
    AJAX: Valida requisitos antes de abrir modal de participação
    """
    sorteio = get_object_or_404(Sorteio, id=sorteio_id)

    requisitos = {
        "seguir_portal": not sorteio.requer_seguir_portal,
        "seguir_instagram": not sorteio.requer_seguir_instagram,
        "cpf_valido": not ParticipacaoSorteio.objects.filter(
            sorteio=sorteio, usuario__cpf=request.user.cpf
        ).exists(),
    }

    requisitos["pode_participar"] = all(requisitos.values())

    return JsonResponse(requisitos)
