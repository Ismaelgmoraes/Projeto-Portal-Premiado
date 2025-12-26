"""
Django settings for portal_premios project.

Arquivo gerado e ajustado para o Portal Premiado.
"""

from pathlib import Path
import os

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# ==============================================================================
# CONFIGURAÇÃO DO USUÁRIO PERSONALIZADO (CRUCIAL)
# ==============================================================================
# Define que vamos usar o modelo de usuário do app 'empresas' (com CPF e Zap)
AUTH_USER_MODEL = "empresas.Usuario"


# ==============================================================================
# SEGURANÇA E DEBUG
# ==============================================================================
# Mantenha em segredo em produção!
SECRET_KEY = "django-insecure-&s@!exemplo-portal-premiado-chave-secreta"

# Mude para False quando colocar o site na internet (produção)
DEBUG = True

ALLOWED_HOSTS = ["*"]  # Aceita qualquer host em modo desenvolvimento


# ==============================================================================
# APLICATIVOS INSTALADOS
# ==============================================================================
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Seus Apps
    "empresas",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "portal_premios.urls"


# ==============================================================================
# TEMPLATES (HTML)
# ==============================================================================
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        # Aqui o Django vai procurar por templates na pasta do app E na raiz
        "DIRS": [BASE_DIR / "empresas" / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "portal_premios.wsgi.application"


# ==============================================================================
# BANCO DE DADOS
# ==============================================================================
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}


# ==============================================================================
# VALIDAÇÃO DE SENHA
# ==============================================================================
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


# ==============================================================================
# INTERNACIONALIZAÇÃO
# ==============================================================================
LANGUAGE_CODE = "pt-br"

TIME_ZONE = "America/Sao_Paulo"

USE_I18N = True

USE_TZ = True


# ==============================================================================
# ARQUIVOS ESTÁTICOS E MÍDIA (CSS, JS, IMAGENS)
# ==============================================================================
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

# Onde as imagens de upload (produtos, logos) serão salvas
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"


# ==============================================================================
# CONFIGURAÇÕES DE ID DA CHAVE PRIMÁRIA PADRÃO
# ==============================================================================
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# ==============================================================================
# CONFIGURAÇÕES DE LOGIN E REDIRECIONAMENTO (CRUCIAL)
# ==============================================================================
# Se o usuário tentar acessar uma página restrita, vai para o login do admin
LOGIN_URL = "/admin/login/"

# Para onde o usuário é enviado após fazer login
LOGIN_REDIRECT_URL = "/"

# Para onde o usuário vai após sair (logout)
LOGOUT_REDIRECT_URL = "/"


# ==============================================================================
# CONFIGURAÇÕES DE SESSÃO
# ==============================================================================
# A sessão expira ao fechar o navegador? False = "Lembrar-me"
SESSION_EXPIRE_AT_BROWSER_CLOSE = False

# Tempo de vida da sessão em segundos (60 * 60 * 24 * 7 = 1 semana)
SESSION_COOKIE_AGE = 604800

# Renova a sessão a cada clique (evita deslogar enquanto usa)
SESSION_SAVE_EVERY_REQUEST = True
