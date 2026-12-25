# Portal Premiado

Plataforma em Django que conecta empresas locais e clientes por meio de sorteios e gamificação. Clientes acumulam pontos, empresas acompanham resultados pelo painel do lojista e o contato é facilitado pela integração com WhatsApp.

## Funcionalidades

- Sistema de pontos e sorteios para clientes.
- Painel do lojista com métricas.
- Integração com WhatsApp para geração de leads.

## Tecnologias

- Python
- Django
- HTML/CSS
- SQLite

## Como executar

```bash
git clone https://github.com/Ismaelgmoraes/portal-premiado.git
cd portal-premiado
python -m venv .venv
```

Ative o ambiente virtual, instale o Django e rode as migrações:

```bash
pip install django
python manage.py migrate
python manage.py runserver
```

Depois, acesse o endereço exibido no terminal.

## Dados de demonstração

O script `populate_db.py` popula o banco com dados de demonstração.

> **Atenção:** ele limpa os dados existentes antes de inserir os dados de demonstração. Use apenas em ambiente de desenvolvimento.

```bash
python populate_db.py
```

## Estrutura

- `empresas/` — aplicativo principal da plataforma.
- `portal_premios/` — configurações do projeto Django.
- `media/` — arquivos de mídia.
- `populate_db.py` — script de dados de demonstração.

## Autor

Ismael Moraes — Engenharia de Software, logística industrial e SAP MM. [LinkedIn](https://www.linkedin.com/in/ismael-de-moraes-b7aa79222/)
