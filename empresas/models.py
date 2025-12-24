# ============================================================================
# ARQUIVO: empresas/models.py - COM TODAS AS REGRAS DE NEGÓCIO
# ============================================================================

from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.utils import timezone
from django.core.exceptions import ValidationError
from datetime import datetime, timedelta
import re

# ============================================================================
# MANAGER CUSTOMIZADO PARA USUÁRIO
# ============================================================================

class UsuarioManager(BaseUserManager):
    """Manager customizado para o modelo Usuario"""
    
    def create_user(self, whatsapp, cpf, data_nascimento, password=None, **extra_fields):
        """Cria e salva um usuário comum"""
        if not whatsapp:
            raise ValueError('O WhatsApp é obrigatório')
        if not cpf:
            raise ValueError('O CPF é obrigatório')
        if not data_nascimento:
            raise ValueError('A data de nascimento é obrigatória')
        
        # Usar whatsapp como username também
        extra_fields.setdefault('username', whatsapp)
        
        user = self.model(
            whatsapp=whatsapp,
            cpf=cpf,
            data_nascimento=data_nascimento,
            **extra_fields
        )
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, whatsapp, cpf, data_nascimento, password=None, **extra_fields):
        """Cria e salva um superusuário"""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        
        return self.create_user(whatsapp, cpf, data_nascimento, password, **extra_fields)


# ============================================================================
# RN1, RN6, RN9 - USUÁRIO PERSONALIZADO COM LOGIN VIA WHATSAPP
# ============================================================================

class Usuario(AbstractUser):
    """
    RN6: Login obrigatório via WhatsApp (não usa email/senha tradicional)
    RN9: Apenas um cadastro por CPF (unicidade e antifraude)
    """
    whatsapp = models.CharField(
        max_length=15, 
        unique=True,
        help_text="Formato: 31999999999"
    )
    cpf = models.CharField(
        max_length=11, 
        unique=True,
        help_text="CPF sem pontuação"
    )
    data_nascimento = models.DateField()
    aceite_lgpd = models.BooleanField(
        default=False,
        help_text="LGPD: Consentimento para compartilhamento de dados"
    )
    ultima_atividade = models.DateTimeField(auto_now=True)
    conta_ativa = models.BooleanField(default=True)
    
    # Instagram para RN4
    instagram_usuario = models.CharField(max_length=100, blank=True)
    segue_instagram_portal = models.BooleanField(default=False)
    
    # Usar o manager customizado
    objects = UsuarioManager()
    
    USERNAME_FIELD = 'whatsapp'
    REQUIRED_FIELDS = ['cpf', 'data_nascimento']
    
    def clean(self):
        """Validação de maioridade"""
        if self.data_nascimento:
            idade = (timezone.now().date() - self.data_nascimento).days / 365.25
            if idade < 18:
                raise ValidationError("RN9: Apenas maiores de 18 anos podem se cadastrar")
    
    def verificar_inatividade(self):
        """RN: Contas inativas há mais de 12 meses"""
        if self.ultima_atividade:
            inativo_ha = timezone.now() - self.ultima_atividade
            if inativo_ha.days > 365:
                self.conta_ativa = False
                self.save()
                return True
        return False
    
    def save(self, *args, **kwargs):
        # Se username não foi definido, usar whatsapp
        if not self.username:
            self.username = self.whatsapp
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.whatsapp}"


class Categoria(models.Model):
    nome = models.CharField(max_length=100)
    icone = models.CharField(max_length=50, blank=True)
    ativa = models.BooleanField(default=True)
    
    class Meta:
        verbose_name_plural = "Categorias"
    
    def __str__(self):
        return self.nome


class Plano(models.Model):
    """RN11: Fase inicial sem cobrança"""
    TIPOS = [
        ('gratis', 'Grátis'),
        ('bronze', 'Bronze'),
        ('ouro', 'Ouro VIP'),
    ]
    
    nome = models.CharField(max_length=50, choices=TIPOS, unique=True)
    preco = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        help_text="RN11: Sem cobrança na Fase 1"
    )
    max_fotos = models.IntegerField()
    destaque_busca = models.BooleanField(default=False)
    sorteios_mes = models.IntegerField(default=0)
    botao_whatsapp = models.BooleanField(default=False)
    banner_home = models.BooleanField(
        default=False,
        help_text="RN7: Banner gigante na home para patrocinador"
    )
    ativo_fase = models.BooleanField(
        default=True,
        help_text="RN11: Ativo apenas na fase correta do projeto"
    )
    
    def __str__(self):
        return self.get_nome_display()


class Empresa(models.Model):
    """RN1: Conexão entre clientes e empresas"""
    nome = models.CharField(max_length=200)
    descricao = models.TextField()
    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, null=True)
    plano = models.ForeignKey(Plano, on_delete=models.SET_NULL, null=True)
    
    # Contato
    telefone = models.CharField(max_length=20)
    whatsapp = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    instagram = models.CharField(max_length=100, blank=True)
    
    # Localização
    endereco = models.CharField(max_length=300)
    bairro = models.CharField(max_length=100)
    cidade = models.CharField(max_length=100)
    estado = models.CharField(max_length=2)
    
    # Horário
    horario_funcionamento = models.TextField(blank=True)
    
    # Mídia - RN10: Fotos reais dos produtos
    logo = models.ImageField(upload_to='empresas/logos/', blank=True)
    banner = models.ImageField(upload_to='empresas/banners/', blank=True)
    
    # RN8: Métricas em tempo real para painel do lojista
    visualizacoes = models.IntegerField(default=0)
    cliques_whatsapp = models.IntegerField(
        default=0,
        help_text="RN8: Leads gerados (cliques no WhatsApp)"
    )
    avaliacao_media = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    
    # Controle
    proprietario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='empresas')
    ativa = models.BooleanField(default=True)
    destaque = models.BooleanField(default=False)
    
    # RN7: Patrocínio de sorteio
    patrocinando_sorteio_principal = models.BooleanField(
        default=False,
        help_text="RN7: Banner gigante na home durante sorteio"
    )
    
    data_cadastro = models.DateTimeField(auto_now_add=True)
    
    # Validação de conteúdo proibido
    conteudo_verificado = models.BooleanField(default=False)
    conteudo_aprovado = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-destaque', '-avaliacao_media']
    
    def clean(self):
        """Validação de conteúdo proibido"""
        palavras_proibidas = ['arma', 'drogas', 'ilegal', 'adulto']
        texto_completo = f"{self.nome} {self.descricao}".lower()
        
        for palavra in palavras_proibidas:
            if palavra in texto_completo:
                raise ValidationError(
                    f"Conteúdo proibido detectado. Não é permitido cadastrar: {palavra}"
                )
    
    def __str__(self):
        return self.nome


class Produto(models.Model):
    """RN10: Fotos reais dos produtos mais vendidos"""
    empresa = models.ForeignKey(Empresa, on_delete=models.CASCADE, related_name='produtos')
    nome = models.CharField(max_length=200)
    descricao = models.TextField(blank=True)
    preco = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # RN10: Foto real obrigatória
    foto = models.ImageField(
        upload_to='produtos/',
        help_text="RN10: Use fotos reais, não imagens genéricas"
    )
    foto_e_real = models.BooleanField(
        default=False,
        help_text="Confirmar que é foto real do produto"
    )
    
    destaque = models.BooleanField(default=False)
    cliques = models.IntegerField(default=0)
    ativo = models.BooleanField(default=True)
    data_cadastro = models.DateTimeField(auto_now_add=True)
    
    # Referência para RN5
    codigo_referencia = models.CharField(max_length=50, blank=True)
    
    class Meta:
        ordering = ['-destaque', '-data_cadastro']
    
    def __str__(self):
        return f"{self.nome} - {self.empresa.nome}"
    
    # Em empresas/models.py, dentro da classe Produto:

   # Em empresas/models.py

    def link_whatsapp(self):
        """
        Gera link direto para API do WhatsApp com mensagem codificada.
        """
        from urllib.parse import quote_plus
        
        # 1. Limpeza: Mantém APENAS números
        whatsapp_limpo = "".join(filter(str.isdigit, self.empresa.whatsapp))
        
        # 2. Correção Inteligente do código do país (Brasil)
        # Se tiver 10 ou 11 dígitos (ex: 31 99999-9999), adiciona 55
        # Se tiver 12 ou 13 dígitos, assume que já tem o 55
        if 10 <= len(whatsapp_limpo) <= 11:
            whatsapp_limpo = f"55{whatsapp_limpo}"
            
        # 3. Monta a mensagem
        mensagem = (
            f"Olá! 👋\n"
            f"Vi este produto no *Portal Premiado* e tenho interesse:\n\n"
            f"🛍️ *{self.nome}*\n"
        )
        
        if self.preco:
            mensagem += f"💰 Preço: R$ {self.preco}\n"
            
        if self.codigo_referencia:
            mensagem += f"🔢 Ref: {self.codigo_referencia}\n"
            
        mensagem += f"\n🔗 Link: portalpremiado.com.br"
        
        # 4. Codifica usando quote_plus (espaços viram +)
        texto_codificado = quote_plus(mensagem)
        
        # 5. Retorna URL completa
        return f"https://api.whatsapp.com/send?phone={whatsapp_limpo}&text={texto_codificado}"


class ControleCliqueProduto(models.Model):
    """RN: Anti-spam - máximo 3 cliques por minuto no mesmo produto"""
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    produto = models.ForeignKey(Produto, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    
    class Meta:
        ordering = ['-timestamp']
    
    @staticmethod
    def verificar_spam(usuario, produto):
        """Retorna True se excedeu limite de cliques"""
        um_minuto_atras = timezone.now() - timedelta(minutes=1)
        cliques_recentes = ControleCliqueProduto.objects.filter(
            usuario=usuario,
            produto=produto,
            timestamp__gte=um_minuto_atras
        ).count()
        
        return cliques_recentes >= 3


class Sorteio(models.Model):
    """RN2, RN3, RN4: Mecânica de sorteios"""
    STATUS = [
        ('ativo', 'Ativo'),
        ('encerrado', 'Encerrado'),
        ('em_breve', 'Em Breve'),
    ]
    
    titulo = models.CharField(max_length=200)
    descricao = models.TextField()
    premio = models.CharField(max_length=200)
    imagem = models.ImageField(upload_to='sorteios/')
    
    data_inicio = models.DateTimeField()
    data_fim = models.DateTimeField()
    data_sorteio = models.DateTimeField()
    
    status = models.CharField(max_length=20, choices=STATUS, default='em_breve')
    
    # RN2, RN7: Sorteio vinculado a empresa patrocinadora
    empresa_patrocinadora = models.ForeignKey(
        Empresa, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=False,
        help_text="RN2: Sorteio deve estar vinculado a patrocinador"
    )
    
    meta_participantes = models.IntegerField(default=1000)
    max_participantes = models.IntegerField(
        null=True, 
        blank=True,
        help_text="Gatilho de encerramento automático"
    )
    premio_progressivo = models.TextField(
        blank=True, 
        help_text="Descrição dos prêmios progressivos"
    )
    
    regras = models.TextField()
    
    # RN3: Requisito de seguir página oficial
    requer_seguir_portal = models.BooleanField(
        default=True,
        help_text="RN3: Cliente deve seguir página do Guia Premiado"
    )
    
    # RN4: Requisito Instagram
    requer_seguir_instagram = models.BooleanField(
        default=True,
        help_text="RN4: Cliente deve seguir Instagram da empresa/portal"
    )
    
    # Prescrição de prêmio
    prazo_reclame_dias = models.IntegerField(
        default=180,
        help_text="Prazo para reclamar prêmio antes da prescrição"
    )
    
    ganhador = models.ForeignKey(
        Usuario, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='sorteios_ganhos'
    )
    data_sorteio_realizado = models.DateTimeField(null=True, blank=True)
    premio_reclamado = models.BooleanField(default=False)
    data_reclame_premio = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return self.titulo
    
    def total_participantes(self):
        return self.participantes.count()
    
    def verificar_encerramento_automatico(self):
        """Gatilho: encerra se atingir max_participantes"""
        if self.max_participantes and self.total_participantes() >= self.max_participantes:
            self.status = 'encerrado'
            self.save()
            return True
        return False
    
    def verificar_prescricao_premio(self):
        """Verifica se prêmio prescreveu (180 dias)"""
        if self.ganhador and not self.premio_reclamado and self.data_sorteio_realizado:
            dias_passados = (timezone.now() - self.data_sorteio_realizado).days
            return dias_passados > self.prazo_reclame_dias
        return False


class ParticipacaoSorteio(models.Model):
    """RN3, RN4, RN9: Participação com validações"""
    sorteio = models.ForeignKey(Sorteio, on_delete=models.CASCADE, related_name='participantes')
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    cupons = models.IntegerField(default=1)
    data_participacao = models.DateTimeField(auto_now_add=True)
    
    # RN3: Verificação de seguir portal
    confirmou_seguir_portal = models.BooleanField(default=False)
    
    # RN4: Verificação Instagram
    confirmou_seguir_instagram = models.BooleanField(default=False)
    usuario_instagram = models.CharField(max_length=100, blank=True)
    
    # Validação manual para Instagram (API restrita)
    validacao_instagram_pendente = models.BooleanField(default=True)
    validacao_instagram_aprovada = models.BooleanField(default=False)
    
    participacao_valida = models.BooleanField(
        default=False,
        help_text="Validada após conferência das regras"
    )
    
    class Meta:
        unique_together = ['sorteio', 'usuario']
        verbose_name = "Participação em Sorteio"
        verbose_name_plural = "Participações em Sorteios"
    
    def clean(self):
        """RN9: Validação de unicidade por CPF"""
        if ParticipacaoSorteio.objects.filter(
            sorteio=self.sorteio,
            usuario__cpf=self.usuario.cpf
        ).exclude(pk=self.pk).exists():
            raise ValidationError(
                "RN9: Apenas uma participação por CPF é permitida"
            )
    
    def validar_participacao(self):
        """Valida se todos os requisitos foram atendidos"""
        requisitos_ok = True
        
        if self.sorteio.requer_seguir_portal and not self.confirmou_seguir_portal:
            requisitos_ok = False
        
        if self.sorteio.requer_seguir_instagram and not self.confirmou_seguir_instagram:
            requisitos_ok = False
        
        self.participacao_valida = requisitos_ok
        self.save()
        return requisitos_ok
    
    def __str__(self):
        return f"{self.usuario.username} - {self.sorteio.titulo}"


class Cupom(models.Model):
    empresa = models.ForeignKey(Empresa, on_delete=models.CASCADE, related_name='cupons')
    codigo = models.CharField(max_length=50)
    descricao = models.CharField(max_length=200)
    desconto = models.CharField(max_length=100)
    validade = models.DateField()
    ativo = models.BooleanField(default=True)
    usos = models.IntegerField(default=0)
    max_usos = models.IntegerField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.codigo} - {self.empresa.nome}"
    
    def esta_valido(self):
        """Verifica se cupom ainda é válido"""
        if not self.ativo:
            return False
        if self.validade < timezone.now().date():
            return False
        if self.max_usos and self.usos >= self.max_usos:
            return False
        return True


class Avaliacao(models.Model):
    empresa = models.ForeignKey(Empresa, on_delete=models.CASCADE, related_name='avaliacoes')
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    nota = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    comentario = models.TextField(blank=True)
    data = models.DateTimeField(auto_now_add=True)
    
    # Moderação
    aprovada = models.BooleanField(default=True)
    denunciada = models.BooleanField(default=False)
    
    class Meta:
        unique_together = ['empresa', 'usuario']
        verbose_name = "Avaliação"
        verbose_name_plural = "Avaliações"
    
    def __str__(self):
        return f"{self.usuario.username} - {self.empresa.nome} - {self.nota}★"


class PontoUsuario(models.Model):
    """Gamificação: Sistema de pontos"""
    usuario = models.OneToOneField(Usuario, on_delete=models.CASCADE)
    pontos = models.IntegerField(default=0)
    nivel = models.IntegerField(default=1)
    
    def adicionar_pontos(self, quantidade, motivo=""):
        """Adiciona pontos ao usuário"""
        self.pontos += quantidade
        self.calcular_nivel()
        self.save()
        
        # Registrar histórico
        HistoricoPontos.objects.create(
            usuario_pontos=self,
            quantidade=quantidade,
            motivo=motivo
        )
    
    def calcular_nivel(self):
        """Calcula nível baseado nos pontos"""
        if self.pontos >= 1000:
            self.nivel = 5
        elif self.pontos >= 500:
            self.nivel = 4
        elif self.pontos >= 200:
            self.nivel = 3
        elif self.pontos >= 50:
            self.nivel = 2
        else:
            self.nivel = 1
    
    def __str__(self):
        return f"{self.usuario.username} - {self.pontos} pontos (Nível {self.nivel})"


class HistoricoPontos(models.Model):
    """Histórico de ganho de pontos"""
    usuario_pontos = models.ForeignKey(PontoUsuario, on_delete=models.CASCADE)
    quantidade = models.IntegerField()
    motivo = models.CharField(max_length=200)
    data = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-data']
        verbose_name_plural = "Histórico de Pontos"


class LogConsentimentoLGPD(models.Model):
    """LGPD: Log de consentimentos"""
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    data_consentimento = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField()
    aceite = models.BooleanField()
    texto_consentimento = models.TextField()
    
    class Meta:
        verbose_name = "Log Consentimento LGPD"
        verbose_name_plural = "Logs Consentimento LGPD"


class SolicitacaoExclusaoDados(models.Model):
    """LGPD: Direito ao esquecimento"""
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    data_solicitacao = models.DateTimeField(auto_now_add=True)
    motivo = models.TextField(blank=True)
    processada = models.BooleanField(default=False)
    data_processamento = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Solicitação de Exclusão de Dados"
        verbose_name_plural = "Solicitações de Exclusão de Dados"