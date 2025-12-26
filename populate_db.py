# ============================================================================
# ARQUIVO: populate_db.py (criar na raiz do projeto, ao lado de manage.py)
# ============================================================================
#
# COMO USAR:
# 1. Salve este arquivo como: populate_db.py
# 2. Execute: python populate_db.py
# 3. Aguarde a mensagem de sucesso!
#

import os
import django
import random
from datetime import datetime, timedelta

# Configurar Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "portal_premios.settings")
django.setup()

from empresas.models import (
    Usuario,
    Categoria,
    Plano,
    Empresa,
    Produto,
    Sorteio,
    Cupom,
    Avaliacao,
    PontoUsuario,
)
from django.utils import timezone


def limpar_dados():
    """Limpa dados antigos (cuidado!)"""
    print("🗑️  Limpando dados antigos...")
    Avaliacao.objects.all().delete()
    Cupom.objects.all().delete()
    Sorteio.objects.all().delete()
    Produto.objects.all().delete()
    Empresa.objects.all().delete()
    Plano.objects.all().delete()
    Categoria.objects.all().delete()
    print("✅ Dados limpos!")


def criar_categorias():
    """Cria categorias realistas"""
    print("\n📂 Criando categorias...")

    categorias_data = [
        # Alimentação
        ("🍕 Pizzarias", "🍕"),
        ("🍔 Hamburguerias", "🍔"),
        ("🍰 Confeitarias e Docerias", "🍰"),
        ("☕ Cafeterias", "☕"),
        ("🍜 Restaurantes", "🍜"),
        ("🥗 Comida Saudável", "🥗"),
        ("🍺 Bares e Petiscarias", "🍺"),
        ("🍦 Sorveterias", "🍦"),
        ("🥖 Padarias", "🥖"),
        # Moda e Beleza
        ("👗 Lojas de Roupas Femininas", "👗"),
        ("👔 Lojas de Roupas Masculinas", "👔"),
        ("👟 Calçados", "👟"),
        ("👶 Moda Infantil", "👶"),
        ("💄 Cosméticos e Perfumaria", "💄"),
        ("💇 Salões de Beleza", "💇"),
        ("💅 Manicure e Pedicure", "💅"),
        ("✂️ Barbearias", "✂️"),
        # Saúde e Bem-estar
        ("🏥 Clínicas Médicas", "🏥"),
        ("🦷 Odontologia", "🦷"),
        ("💊 Farmácias", "💊"),
        ("🏋️ Academias", "🏋️"),
        ("🧘 Pilates e Yoga", "🧘"),
        ("💆 Spas e Estética", "💆"),
        ("🩺 Fisioterapia", "🩺"),
        # Serviços
        ("🔧 Assistência Técnica", "🔧"),
        ("🚗 Oficinas Mecânicas", "🚗"),
        ("🏠 Decoração e Móveis", "🏠"),
        ("🔨 Construção e Reformas", "🔨"),
        ("🧹 Limpeza", "🧹"),
        ("📸 Fotografia", "📸"),
        ("🎉 Festas e Eventos", "🎉"),
        ("💐 Floricultura", "💐"),
        # Tecnologia
        ("💻 Informática", "💻"),
        ("📱 Celulares e Acessórios", "📱"),
        ("🎮 Games", "🎮"),
        # Educação
        ("📚 Cursos e Escolas", "📚"),
        ("🎨 Cursos de Arte", "🎨"),
        ("🎸 Escolas de Música", "🎸"),
        ("🗣️ Idiomas", "🗣️"),
        # Pet
        ("🐕 Pet Shop", "🐕"),
        ("🐾 Veterinária", "🐾"),
        # Automotivo
        ("🚙 Autopeças", "🚙"),
        ("🧼 Lava-Rápido", "🧼"),
        ("🛞 Pneus", "🛞"),
        # Outros
        ("🎁 Presentes e Artesanato", "🎁"),
        ("📖 Livrarias e Papelarias", "📖"),
        ("🏪 Mercados e Mercearias", "🏪"),
        ("🔑 Chaveiro", "🔑"),
        ("⚡ Elétrica", "⚡"),
        ("🌳 Jardinagem", "🌳"),
    ]

    categorias = []
    for nome, icone in categorias_data:
        cat, created = Categoria.objects.get_or_create(
            nome=nome, defaults={"icone": icone, "ativa": True}
        )
        categorias.append(cat)
        if created:
            print(f"  ✓ {nome}")

    print(f"✅ {len(categorias)} categorias criadas!")
    return categorias


def criar_planos():
    """Cria os 3 planos do sistema"""
    print("\n💳 Criando planos...")

    planos_data = [
        {
            "nome": "gratis",
            "preco": 0.00,
            "max_fotos": 1,
            "destaque_busca": False,
            "sorteios_mes": 0,
            "botao_whatsapp": False,
            "banner_home": False,
            "ativo_fase": True,
        },
        {
            "nome": "bronze",
            "preco": 49.00,
            "max_fotos": 5,
            "destaque_busca": True,
            "sorteios_mes": 1,
            "botao_whatsapp": False,
            "banner_home": False,
            "ativo_fase": True,
        },
        {
            "nome": "ouro",
            "preco": 99.00,
            "max_fotos": 999,
            "destaque_busca": True,
            "sorteios_mes": 999,
            "botao_whatsapp": True,
            "banner_home": True,
            "ativo_fase": True,
        },
    ]

    planos = []
    for data in planos_data:
        plano, created = Plano.objects.get_or_create(nome=data["nome"], defaults=data)
        planos.append(plano)
        if created:
            print(f"  ✓ {plano.get_nome_display()}")

    print(f"✅ {len(planos)} planos criados!")
    return planos


def criar_empresas(categorias, planos, usuario):
    """Cria empresas realistas"""
    print("\n🏢 Criando empresas...")

    bairros_ipatinga = [
        "Centro",
        "Cidade Nobre",
        "Cariru",
        "Bom Retiro",
        "Horto",
        "Bethânia",
        "Veneza",
        "Iguaçu",
        "Bela Vista",
        "Esperança",
        "Vila Celeste",
        "Canaã",
        "Imbaúbas",
        "Limoeiro",
        "Jardim Panorama",
    ]

    empresas_data = [
        # Pizzarias
        {
            "nome": "Pizzaria Bella Napoli",
            "cat": "🍕 Pizzarias",
            "desc": "As melhores pizzas artesanais da cidade com massa fermentada naturalmente",
            "whats": "31999001001",
        },
        {
            "nome": "Don Giovanni Pizzaria",
            "cat": "🍕 Pizzarias",
            "desc": "Pizza no forno a lenha desde 1995",
            "whats": "31999001002",
        },
        {
            "nome": "Pizza & Cia",
            "cat": "🍕 Pizzarias",
            "desc": "Rodízio de pizzas todos os dias",
            "whats": "31999001003",
        },
        # Hamburguerias
        {
            "nome": "Burger House",
            "cat": "🍔 Hamburguerias",
            "desc": "Hambúrgueres artesanais com blend especial da casa",
            "whats": "31999002001",
        },
        {
            "nome": "Smash Burger Ipatinga",
            "cat": "🍔 Hamburguerias",
            "desc": "Especialistas em smash burger e batatas rústicas",
            "whats": "31999002002",
        },
        # Confeitarias
        {
            "nome": "Doce Sabor Confeitaria",
            "cat": "🍰 Confeitarias e Docerias",
            "desc": "Bolos, doces e salgados para festas e eventos",
            "whats": "31999003001",
        },
        {
            "nome": "Tentação Doce",
            "cat": "🍰 Confeitarias e Docerias",
            "desc": "Brownies, cupcakes e tortas artesanais",
            "whats": "31999003002",
        },
        # Cafeterias
        {
            "nome": "Café Aroma",
            "cat": "☕ Cafeterias",
            "desc": "Cafés especiais e brunch",
            "whats": "31999004001",
        },
        {
            "nome": "Cafeteria do Centro",
            "cat": "☕ Cafeterias",
            "desc": "Café expresso, cappuccino e lanches naturais",
            "whats": "31999004002",
        },
        # Moda Feminina
        {
            "nome": "Boutique Elegance",
            "cat": "👗 Lojas de Roupas Femininas",
            "desc": "Moda feminina sofisticada para todas as ocasiões",
            "whats": "31999005001",
        },
        {
            "nome": "Closet da Moda",
            "cat": "👗 Lojas de Roupas Femininas",
            "desc": "Roupas casuais e festa com preços acessíveis",
            "whats": "31999005002",
        },
        {
            "nome": "Estilo Único",
            "cat": "👗 Lojas de Roupas Femininas",
            "desc": "Vestidos, blusas e acessórios",
            "whats": "31999005003",
        },
        # Moda Masculina
        {
            "nome": "Homem Moderno",
            "cat": "👔 Lojas de Roupas Masculinas",
            "desc": "Roupas sociais e casuais masculinas",
            "whats": "31999006001",
        },
        {
            "nome": "King's Fashion",
            "cat": "👔 Lojas de Roupas Masculinas",
            "desc": "Camisas, calças e tênis",
            "whats": "31999006002",
        },
        # Salões
        {
            "nome": "Studio Hair & Beauty",
            "cat": "💇 Salões de Beleza",
            "desc": "Corte, coloração, escova e tratamentos capilares",
            "whats": "31999007001",
        },
        {
            "nome": "Espaço Beleza",
            "cat": "💇 Salões de Beleza",
            "desc": "Salão completo com manicure, cabeleireiro e estética",
            "whats": "31999007002",
        },
        {
            "nome": "Glamour Hair",
            "cat": "💇 Salões de Beleza",
            "desc": "Especialista em luzes, mechas e alisamentos",
            "whats": "31999007003",
        },
        # Barbearias
        {
            "nome": "Barber Shop Premium",
            "cat": "✂️ Barbearias",
            "desc": "Cortes modernos, barba e sobrancelha",
            "whats": "31999008001",
        },
        {
            "nome": "Old School Barbearia",
            "cat": "✂️ Barbearias",
            "desc": "Estilo clássico com atendimento diferenciado",
            "whats": "31999008002",
        },
        # Academias
        {
            "nome": "BodyFit Academia",
            "cat": "🏋️ Academias",
            "desc": "Musculação, aeróbica e personal trainer",
            "whats": "31999009001",
        },
        {
            "nome": "Forma Fitness",
            "cat": "🏋️ Academias",
            "desc": "Academia completa com crossfit e pilates",
            "whats": "31999009002",
        },
        # Pet Shop
        {
            "nome": "Pet Mania",
            "cat": "🐕 Pet Shop",
            "desc": "Rações, acessórios e banho e tosa",
            "whats": "31999010001",
        },
        {
            "nome": "Mundo Pet",
            "cat": "🐕 Pet Shop",
            "desc": "Tudo para seu pet com os melhores preços",
            "whats": "31999010002",
        },
        # Informática
        {
            "nome": "TechInfo Assistência",
            "cat": "💻 Informática",
            "desc": "Manutenção de notebooks, PCs e instalação de redes",
            "whats": "31999011001",
        },
        {
            "nome": "Digital Store",
            "cat": "💻 Informática",
            "desc": "Venda de computadores, periféricos e suporte técnico",
            "whats": "31999011002",
        },
        # Celulares
        {
            "nome": "Cell Phone Express",
            "cat": "📱 Celulares e Acessórios",
            "desc": "Smartphones, capinhas, películas e consertos",
            "whats": "31999012001",
        },
        {
            "nome": "Mobile Tech",
            "cat": "📱 Celulares e Acessórios",
            "desc": "Assistência técnica especializada em iPhone e Samsung",
            "whats": "31999012002",
        },
        # Farmácias
        {
            "nome": "Farmácia Saúde Total",
            "cat": "💊 Farmácias",
            "desc": "Medicamentos, manipulação e produtos de beleza",
            "whats": "31999013001",
        },
        {
            "nome": "Drogaria Popular",
            "cat": "💊 Farmácias",
            "desc": "Preços baixos e entrega rápida",
            "whats": "31999013002",
        },
        # Odontologia
        {
            "nome": "Clínica OdontoVida",
            "cat": "🦷 Odontologia",
            "desc": "Tratamentos dentários, ortodontia e implantes",
            "whats": "31999014001",
        },
        {
            "nome": "Sorriso Perfeito",
            "cat": "🦷 Odontologia",
            "desc": "Clareamento, lentes e tratamento de canal",
            "whats": "31999014002",
        },
        # Oficinas
        {
            "nome": "Auto Mecânica Silva",
            "cat": "🚗 Oficinas Mecânicas",
            "desc": "Revisão, manutenção preventiva e injeção eletrônica",
            "whats": "31999015001",
        },
        {
            "nome": "Oficina do João",
            "cat": "🚗 Oficinas Mecânicas",
            "desc": "Freios, suspensão, alinhamento e balanceamento",
            "whats": "31999015002",
        },
        # Decoração
        {
            "nome": "Casa & Estilo Móveis",
            "cat": "🏠 Decoração e Móveis",
            "desc": "Móveis planejados para todos os ambientes",
            "whats": "31999016001",
        },
        {
            "nome": "Decorar Decor",
            "cat": "🏠 Decoração e Móveis",
            "desc": "Objetos decorativos, quadros e almofadas",
            "whats": "31999016002",
        },
    ]

    empresas = []
    cat_dict = {cat.nome: cat for cat in categorias}

    for i, data in enumerate(empresas_data):
        categoria = cat_dict.get(data["cat"])
        if not categoria:
            continue

        # Distribuir planos (mais grátis, alguns bronze, poucos ouro)
        if i % 10 == 0:
            plano = planos[2]  # Ouro
            destaque = True
        elif i % 3 == 0:
            plano = planos[1]  # Bronze
            destaque = random.choice([True, False])
        else:
            plano = planos[0]  # Grátis
            destaque = False

        empresa = Empresa.objects.create(
            nome=data["nome"],
            descricao=data["desc"],
            categoria=categoria,
            plano=plano,
            telefone=f"(31) 3333-{random.randint(1000, 9999)}",
            whatsapp=data["whats"],
            email=f"contato@{data['nome'].lower().replace(' ', '')}.com.br",
            endereco=f"Rua {random.choice(['das Flores', 'Principal', 'do Comércio', 'Central', 'da Paz'])}, {random.randint(100, 999)}",
            bairro=random.choice(bairros_ipatinga),
            cidade="Ipatinga",
            estado="MG",
            horario_funcionamento="Segunda a Sexta: 9h às 18h\nSábado: 9h às 13h",
            proprietario=usuario,
            ativa=True,
            destaque=destaque,
            conteudo_aprovado=True,
            visualizacoes=random.randint(50, 500),
            cliques_whatsapp=random.randint(10, 100),
            avaliacao_media=round(random.uniform(3.5, 5.0), 1),
            patrocinando_sorteio_principal=(i == 0),  # Primeira empresa patrocina
        )
        empresas.append(empresa)
        print(f"  ✓ {empresa.nome}")

    print(f"✅ {len(empresas)} empresas criadas!")
    return empresas


def criar_produtos(empresas):
    """Cria produtos para as empresas"""
    print("\n🛍️ Criando produtos...")

    produtos_por_categoria = {
        "Pizzarias": [
            (
                "Pizza Margherita",
                "Molho de tomate, mussarela e manjericão",
                45.00,
                "PIZZA001",
            ),
            ("Pizza Calabresa", "Calabresa, cebola e azeitonas", 48.00, "PIZZA002"),
            (
                "Pizza Quatro Queijos",
                "Mussarela, parmesão, gorgonzola e catupiry",
                52.00,
                "PIZZA003",
            ),
        ],
        "Hamburguerias": [
            (
                "Burger Classic",
                "180g de carne, queijo, alface e tomate",
                28.00,
                "BURG001",
            ),
            (
                "Bacon Burger",
                "200g de carne, bacon, cheddar e cebola caramelizada",
                35.00,
                "BURG002",
            ),
            ("Smash Duplo", "Dois smash burgers com queijo especial", 38.00, "BURG003"),
        ],
        "Confeitarias": [
            (
                "Bolo de Chocolate",
                "Bolo de chocolate com recheio de brigadeiro",
                80.00,
                "BOLO001",
            ),
            ("Torta de Limão", "Torta cremosa de limão siciliano", 65.00, "TORT001"),
            (
                "Kit Festa - 100 salgados",
                "Coxinha, risoles e empadas",
                120.00,
                "SALG001",
            ),
        ],
        "Cafeterias": [
            ("Café Expresso", "Café expresso italiano", 8.00, "CAFE001"),
            ("Cappuccino", "Cappuccino cremoso com canela", 12.00, "CAFE002"),
            ("Brunch Completo", "Pães, frios, frutas e sucos", 45.00, "BRUN001"),
        ],
        "Roupas Femininas": [
            ("Vestido Floral", "Vestido midi em viscose estampada", 129.00, "VEST001"),
            ("Blusa Básica", "Blusa de malha em várias cores", 49.00, "BLUS001"),
            ("Calça Jeans", "Calça jeans skinny cintura alta", 159.00, "CALC001"),
        ],
        "Salões": [
            ("Corte Feminino", "Corte + Lavagem + Escova", 80.00, "CORT001"),
            ("Coloração Completa", "Tintura + Hidratação", 180.00, "COLO001"),
            ("Manicure + Pedicure", "Esmaltação com qualidade", 45.00, "MANI001"),
        ],
        "Barbearias": [
            ("Corte Social", "Corte masculino + finalização", 45.00, "CORT002"),
            ("Barba Completa", "Design de barba + hidratação", 35.00, "BARB001"),
            ("Corte + Barba", "Pacote completo", 70.00, "PACK001"),
        ],
        "Academias": [
            ("Plano Mensal", "Acesso ilimitado à academia", 99.00, "PLAN001"),
            ("Plano Trimestral", "3 meses com desconto", 270.00, "PLAN002"),
            (
                "Personal Trainer - 10 aulas",
                "Acompanhamento individual",
                450.00,
                "PERS001",
            ),
        ],
        "Pet Shop": [
            (
                "Ração Premium 15kg",
                "Ração super premium para cães adultos",
                180.00,
                "RACA001",
            ),
            ("Banho e Tosa Pequeno Porte", "Para cães até 10kg", 70.00, "BANH001"),
            ("Kit Higiene Pet", "Shampoo, condicionador e perfume", 85.00, "KITH001"),
        ],
        "Informática": [
            ("Formatação Completa", "Windows + drivers + antivírus", 120.00, "FORM001"),
            ("Troca de HD por SSD", "Instalação e clonagem", 80.00, "HARD001"),
            (
                "Limpeza Interna",
                "Limpeza e aplicação de pasta térmica",
                60.00,
                "LIMP001",
            ),
        ],
    }

    contador = 0
    for empresa in empresas:
        # Encontrar produtos baseado na categoria
        produtos_lista = None
        for key in produtos_por_categoria.keys():
            if key in empresa.categoria.nome:
                produtos_lista = produtos_por_categoria[key]
                break

        if not produtos_lista:
            continue

        # Criar 2-3 produtos por empresa
        for prod_data in random.sample(produtos_lista, min(2, len(produtos_lista))):
            Produto.objects.create(
                empresa=empresa,
                nome=prod_data[0],
                descricao=prod_data[1],
                preco=prod_data[2],
                codigo_referencia=prod_data[3],
                foto_e_real=True,  # Marcar como foto real
                destaque=random.choice([True, False]),
                ativo=True,
                cliques=random.randint(0, 50),
            )
            contador += 1

    print(f"✅ {contador} produtos criados!")


def criar_sorteios(empresas):
    """Cria sorteios ativos"""
    print("\n🎁 Criando sorteios...")

    sorteios_data = [
        {
            "titulo": "Sorteio de Natal 2024",
            "descricao": "Participe e concorra a um vale-compras de R$ 500,00!",
            "premio": "Vale-compras R$ 500",
            "dias_duracao": 30,
        },
        {
            "titulo": "Mega Sorteio Ano Novo",
            "descricao": "Comece 2025 com tudo! Concorra a prêmios incríveis.",
            "premio": "Kit completo de produtos",
            "dias_duracao": 15,
        },
    ]

    for i, data in enumerate(sorteios_data):
        empresa_patrocinadora = empresas[i] if i < len(empresas) else empresas[0]

        data_inicio = timezone.now()
        data_fim = data_inicio + timedelta(days=data["dias_duracao"])
        data_sorteio = data_fim + timedelta(days=1)

        Sorteio.objects.create(
            titulo=data["titulo"],
            descricao=data["descricao"],
            premio=data["premio"],
            data_inicio=data_inicio,
            data_fim=data_fim,
            data_sorteio=data_sorteio,
            status="ativo",
            empresa_patrocinadora=empresa_patrocinadora,
            meta_participantes=1000,
            max_participantes=5000,
            regras="1. Seguir o Instagram do Portal\n2. Seguir o Instagram da empresa patrocinadora\n3. Ter 18 anos ou mais",
            requer_seguir_portal=True,
            requer_seguir_instagram=True,
        )
        print(f"  ✓ {data['titulo']}")

    print(f"✅ Sorteios criados!")


def criar_cupons(empresas):
    """Cria cupons de desconto"""
    print("\n🎟️ Criando cupons...")

    cupons_templates = [
        ("BEMVINDO10", "10% de desconto na primeira compra", "10% OFF"),
        ("NATAL2024", "Desconto especial de Natal", "15% OFF"),
        ("FRETEGRATIS", "Frete grátis para Ipatinga", "Frete Grátis"),
    ]

    contador = 0
    for empresa in random.sample(empresas, min(10, len(empresas))):
        for codigo, desc, desconto in random.sample(cupons_templates, 1):
            Cupom.objects.create(
                empresa=empresa,
                codigo=f"{codigo}_{empresa.id}",
                descricao=desc,
                desconto=desconto,
                validade=timezone.now().date() + timedelta(days=60),
                ativo=True,
                max_usos=100,
            )
            contador += 1

    print(f"✅ {contador} cupons criados!")


def main():
    """Função principal"""
    print("=" * 60)
    print("🚀 POPULANDO BANCO DE DADOS - PORTAL PREMIADO")
    print("=" * 60)

    # Verificar se existe usuário
    usuario = Usuario.objects.first()
    if not usuario:
        print("❌ Erro: Nenhum usuário encontrado!")
        print("   Crie um superusuário primeiro: python manage.py createsuperuser")
        return

    print(f"👤 Usando usuário: {usuario.whatsapp}")

    # Perguntar se quer limpar dados antigos
    resposta = input("\n⚠️  Limpar dados antigos? (s/N): ").lower()
    if resposta == "s":
        limpar_dados()

    # Criar dados
    categorias = criar_categorias()
    planos = criar_planos()
    empresas = criar_empresas(categorias, planos, usuario)
    criar_produtos(empresas)
    criar_sorteios(empresas)
    criar_cupons(empresas)

    print("\n" + "=" * 60)
    print("✅ BANCO DE DADOS POPULADO COM SUCESSO!")
    print("=" * 60)
    print(
        f"""
📊 Resumo:
   • {Categoria.objects.count()} categorias
   • {Plano.objects.count()} planos
   • {Empresa.objects.count()} empresas
   • {Produto.objects.count()} produtos
   • {Sorteio.objects.count()} sorteios
   • {Cupom.objects.count()} cupons
   
🌐 Acesse: http://127.0.0.1:8000/
🔐 Admin: http://127.0.0.1:8000/admin/
    """
    )


if __name__ == "__main__":
    main()
