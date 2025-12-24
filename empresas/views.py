# ============================================================================
# ARQUIVO: empresas/views.py - COM TODAS AS REGRAS DE NEGÓCIO IMPLEMENTADAS
# ============================================================================

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Count, Avg
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from datetime import timedelta

from .models import (
    Usuario, Empresa, Produto, Sorteio, Categoria,
    ParticipacaoSorteio, Cupom, Avaliacao, PontoUsuario,
    ControleCliqueProduto, LogConsentimentoLGPD
)


def home(request):
    """
    RN1: Página principal conectando clientes às empresas
    RN7: Banner gigante para empresa patrocinadora do sorteio principal
    """
    sorteio_destaque = Sorteio.objects.filter(status='ativo').first()
    
    # DEBUG: Vamos ver o que tem aqui
    print("="*50)
    print(f"Sorteio Destaque: {sorteio_destaque}")
    if sorteio_destaque:
        print(f"Empresa Patrocinadora: {sorteio_destaque.empresa_patrocinadora}")
        if sorteio_destaque.empresa_patrocinadora:
            print(f"Patrocinando?: {sorteio_destaque.empresa_patrocinadora.patrocinando_sorteio_principal}")
    print("="*50)
    
    # RN7: Empresas com banner gigante (patrocinando sorteio principal)
    empresas_destaque = Empresa.objects.filter(
        destaque=True, 
        ativa=True,
        patrocinando_sorteio_principal=True
    )[:3]
    
    # Se não houver patrocinadoras, mostra empresas destaque normais
    if not empresas_destaque.exists():
        empresas_destaque = Empresa.objects.filter(destaque=True, ativa=True)[:6]
    
    categorias = Categoria.objects.filter(ativa=True)
    
    # Verificar inatividade do usuário (RN: 12 meses)
    if request.user.is_authenticated:
        request.user.verificar_inatividade()
    
    context = {
        'sorteio_destaque': sorteio_destaque,
        'empresas_destaque': empresas_destaque,
        'categorias': categorias,
    }
    return render(request, 'empresas/home.html', context)


def guia_empresas(request):
    """
    RN1: Guia completo de empresas
    RN8: Exibição com métricas de popularidade
    """
    empresas = Empresa.objects.filter(ativa=True, conteudo_aprovado=True)
    
    # Filtros
    categoria_id = request.GET.get('categoria')
    bairro = request.GET.get('bairro')
    busca = request.GET.get('busca')
    
    if categoria_id:
        empresas = empresas.filter(categoria_id=categoria_id)
    if bairro:
        empresas = empresas.filter(bairro__icontains=bairro)
    if busca:
        empresas = empresas.filter(
            Q(nome__icontains=busca) | Q(descricao__icontains=busca)
        )
    
    categorias = Categoria.objects.filter(ativa=True)
    bairros = Empresa.objects.values_list('bairro', flat=True).distinct()
    
    context = {
        'empresas': empresas,
        'categorias': categorias,
        'bairros': bairros,
    }
    return render(request, 'empresas/guia.html', context)


def empresa_detalhe(request, empresa_id):
    """
    RN8: Incrementar visualizações para painel do lojista
    RN10: Exibir fotos reais dos produtos
    """
    empresa = get_object_or_404(Empresa, id=empresa_id, ativa=True)
    
    # RN8: Incrementar visualizações (métrica em tempo real)
    empresa.visualizacoes += 1
    empresa.save(update_fields=['visualizacoes'])
    
    # RN10: Produtos com fotos reais
    produtos = empresa.produtos.filter(ativo=True, foto_e_real=True)
    cupons = empresa.cupons.filter(ativo=True)
    avaliacoes = empresa.avaliacoes.filter(aprovada=True).order_by('-data')[:5]
    
    context = {
        'empresa': empresa,
        'produtos': produtos,
        'cupons': cupons,
        'avaliacoes': avaliacoes,
    }
    return render(request, 'empresas/empresa_detalhe.html', context)


@login_required
def produto_click(request, produto_id):
    """
    RN5: Link para WhatsApp com mensagem pré-formatada
    RN8: Incrementar cliques (leads gerados)
    RN: Anti-spam - máximo 3 cliques por minuto
    LGPD: Consentimento ao compartilhar dados
    """
    produto = get_object_or_404(Produto, id=produto_id)
    
    # Verificar anti-spam
    if ControleCliqueProduto.verificar_spam(request.user, produto):
        messages.error(
            request, 
            "Você já clicou neste produto 3 vezes no último minuto. Aguarde um pouco."
        )
        return redirect('empresa_detalhe', empresa_id=produto.empresa.id)
    
    # Verificar consentimento LGPD
    if not request.user.aceite_lgpd:
        messages.warning(
            request,
            "LGPD: Ao clicar em 'Ver na Loja', seus dados serão compartilhados com a empresa."
        )
        # Registrar log LGPD
        LogConsentimentoLGPD.objects.create(
            usuario=request.user,
            ip_address=get_client_ip(request),
            aceite=True,
            texto_consentimento="Compartilhamento de dados ao clicar em produto"
        )
        request.user.aceite_lgpd = True
        request.user.save()
    
    # Registrar clique para anti-spam
    ControleCliqueProduto.objects.create(
        usuario=request.user,
        produto=produto,
        ip_address=get_client_ip(request)
    )
    
    # RN8: Incrementar contadores (métricas do painel)
    produto.cliques += 1
    produto.save(update_fields=['cliques'])
    
    produto.empresa.cliques_whatsapp += 1
    produto.empresa.save(update_fields=['cliques_whatsapp'])
    
    # Gamificação: dar pontos ao usuário
    pontos, created = PontoUsuario.objects.get_or_create(usuario=request.user)
    pontos.adicionar_pontos(5, f"Clicou no produto: {produto.nome}")
    
    # RN5: Redirecionar para WhatsApp com mensagem pré-formatada
    return redirect(produto.link_whatsapp())


def sorteios(request):
    """Lista de todos os sorteios"""
    sorteios_ativos = Sorteio.objects.filter(status='ativo')
    sorteios_breve = Sorteio.objects.filter(status='em_breve')
    sorteios_encerrados = Sorteio.objects.filter(status='encerrado')[:3]
    
    # Verificar encerramentos automáticos
    for sorteio in sorteios_ativos:
        sorteio.verificar_encerramento_automatico()
    
    context = {
        'sorteios_ativos': sorteios_ativos,
        'sorteios_breve': sorteios_breve,
        'sorteios_encerrados': sorteios_encerrados,
    }
    return render(request, 'empresas/sorteios.html', context)


def sorteio_detalhe(request, sorteio_id):
    """
    RN2: Exibir patrocinador
    RN3, RN4: Mostrar requisitos de participação
    """
    sorteio = get_object_or_404(Sorteio, id=sorteio_id)
    
    participando = False
    participacao = None
    
    if request.user.is_authenticated:
        try:
            participacao = ParticipacaoSorteio.objects.get(
                sorteio=sorteio, 
                usuario=request.user
            )
            participando = True
        except ParticipacaoSorteio.DoesNotExist:
            pass
    
    # Verificar prescrição de prêmio
    premio_prescrito = sorteio.verificar_prescricao_premio()
    
    context = {
        'sorteio': sorteio,
        'participando': participando,
        'participacao': participacao,
        'premio_prescrito': premio_prescrito,
    }
    return render(request, 'empresas/sorteio_detalhe.html', context)


@login_required
def participar_sorteio(request, sorteio_id):
    """
    RN3: Verificar se segue página do portal
    RN4: Verificar Instagram
    RN9: Apenas um cadastro por CPF
    """
    if request.method != 'POST':
        return redirect('sorteio_detalhe', sorteio_id=sorteio_id)
    
    sorteio = get_object_or_404(Sorteio, id=sorteio_id, status='ativo')
    
    # RN9: Verificar se já existe participação com este CPF
    if ParticipacaoSorteio.objects.filter(
        sorteio=sorteio,
        usuario__cpf=request.user.cpf
    ).exists():
        messages.error(
            request,
            "RN9: Você já está participando deste sorteio. Apenas uma participação por CPF é permitida."
        )
        return redirect('sorteio_detalhe', sorteio_id=sorteio_id)
    
    # RN3: Verificar requisito de seguir portal
    segue_portal = request.POST.get('confirma_seguir_portal') == 'on'
    
    # RN4: Verificar Instagram
    segue_instagram = request.POST.get('confirma_seguir_instagram') == 'on'
    usuario_instagram = request.POST.get('usuario_instagram', '')
    
    if sorteio.requer_seguir_portal and not segue_portal:
        messages.error(
            request,
            "RN3: Você precisa seguir a página oficial do Guia Premiado para participar."
        )
        return redirect('sorteio_detalhe', sorteio_id=sorteio_id)
    
    if sorteio.requer_seguir_instagram and not segue_instagram:
        messages.error(
            request,
            "RN4: Você precisa seguir o Instagram da empresa patrocinadora para participar."
        )
        return redirect('sorteio_detalhe', sorteio_id=sorteio_id)
    
    # Criar participação
    participacao = ParticipacaoSorteio.objects.create(
        sorteio=sorteio,
        usuario=request.user,
        cupons=1,
        confirmou_seguir_portal=segue_portal,
        confirmou_seguir_instagram=segue_instagram,
        usuario_instagram=usuario_instagram,
        validacao_instagram_pendente=True if sorteio.requer_seguir_instagram else False
    )
    
    # Validar participação
    participacao.validar_participacao()
    
    # Verificar encerramento automático
    sorteio.verificar_encerramento_automatico()
    
    # Gamificação: dar pontos
    pontos, created = PontoUsuario.objects.get_or_create(usuario=request.user)
    pontos.adicionar_pontos(10, f"Participou do sorteio: {sorteio.titulo}")
    
    messages.success(
        request,
        f"✅ Você está participando! Seu número da sorte é {participacao.id}. Boa sorte!"
    )
    
    if participacao.validacao_instagram_pendente:
        messages.info(
            request,
            "⏳ RN4: Sua participação será validada manualmente verificando seu Instagram."
        )
    
    return redirect('sorteio_detalhe', sorteio_id=sorteio_id)


def anuncie(request):
    """
    RN11: Informar sobre isenção de cobrança na Fase 1
    """
    context = {
        'fase_isencao': True,  # RN11: Fase 1 sem cobrança
    }
    return render(request, 'empresas/anuncie.html', context)


@login_required
def avaliar_empresa(request, empresa_id):
    """Avaliação de empresas pelos clientes"""
    if request.method == 'POST':
        empresa = get_object_or_404(Empresa, id=empresa_id)
        nota = int(request.POST.get('nota'))
        comentario = request.POST.get('comentario', '')
        
        avaliacao, created = Avaliacao.objects.update_or_create(
            empresa=empresa,
            usuario=request.user,
            defaults={'nota': nota, 'comentario': comentario}
        )
        
        # RN8: Recalcular média para painel do lojista
        media = empresa.avaliacoes.filter(aprovada=True).aggregate(Avg('nota'))['nota__avg']
        empresa.avaliacao_media = media or 0
        empresa.save(update_fields=['avaliacao_media'])
        
        # Gamificação: dar pontos
        pontos, created = PontoUsuario.objects.get_or_create(usuario=request.user)
        pontos.adicionar_pontos(3, f"Avaliou empresa: {empresa.nome}")
        
        messages.success(request, 'Avaliação enviada com sucesso!')
        return redirect('empresa_detalhe', empresa_id=empresa_id)
    
    return redirect('home')


@login_required
def painel_lojista(request):
    """
    RN8: Painel com métricas em tempo real
    - Cliques no perfil (visualizações)
    - Leads gerados (cliques no WhatsApp)
    """
    empresas = request.user.empresas.all()
    
    metricas = []
    for empresa in empresas:
        metricas.append({
            'empresa': empresa,
            'visualizacoes': empresa.visualizacoes,
            'leads_gerados': empresa.cliques_whatsapp,
            'avaliacao_media': empresa.avaliacao_media,
            'total_avaliacoes': empresa.avaliacoes.count(),
            'produtos_ativos': empresa.produtos.filter(ativo=True).count(),
        })
    
    context = {
        'metricas': metricas,
    }
    return render(request, 'empresas/painel_lojista.html', context)


@login_required
def solicitar_exclusao_dados(request):
    """LGPD: Direito ao esquecimento"""
    from .models import SolicitacaoExclusaoDados
    
    if request.method == 'POST':
        motivo = request.POST.get('motivo', '')
        
        SolicitacaoExclusaoDados.objects.create(
            usuario=request.user,
            motivo=motivo
        )
        
        messages.success(
            request,
            "Sua solicitação de exclusão de dados foi registrada. "
            "Processaremos em até 30 dias conforme a LGPD."
        )
        return redirect('home')
    
    return render(request, 'empresas/solicitar_exclusao.html')


# Funções auxiliares

def get_client_ip(request):
    """Obtém o IP real do cliente"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


@login_required
def verificar_requisitos_sorteio(request, sorteio_id):
    """
    AJAX: Verifica se usuário atende requisitos do sorteio
    RN3, RN4: Validação de seguir portal/Instagram
    """
    sorteio = get_object_or_404(Sorteio, id=sorteio_id)
    
    requisitos = {
        'seguir_portal': not sorteio.requer_seguir_portal,
        'seguir_instagram': not sorteio.requer_seguir_instagram,
        'cpf_valido': not ParticipacaoSorteio.objects.filter(
            sorteio=sorteio,
            usuario__cpf=request.user.cpf
        ).exists(),
    }
    
    requisitos['pode_participar'] = all(requisitos.values())
    
    return JsonResponse(requisitos)