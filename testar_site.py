import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

# Configuração do Robô
print("🤖 Iniciando o Robô de Testes v3 - Portal Premiado...")
options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")
# options.add_argument("--incognito") # Usa aba anônima para garantir que não tenha login salvo
driver = webdriver.Chrome(options=options)


def esperar(segundos=2):
    time.sleep(segundos)


try:
    # ==============================================================================
    # TESTE 1: HOME (VISITANTE)
    # ==============================================================================
    print("\n[1/5] 🏠 Testando a Home...")
    driver.get("http://127.0.0.1:8000/")
    esperar()

    try:
        banner = driver.find_element(By.CLASS_NAME, "banner-patrocinador")
        print("   ✅ Banner Gigante encontrado!")
    except:
        print("   ⚠️ Banner Gigante não visível (ok se não houver patrocinador).")

    try:
        sorteio = driver.find_element(By.CLASS_NAME, "sorteio-destaque")
        print("   ✅ Sorteio em Destaque encontrado!")
    except:
        print("   ❌ Sorteio em Destaque NÃO encontrado.")

    # ==============================================================================
    # TESTE 2: LINK INTELIGENTE (TRACKING)
    # ==============================================================================
    print("\n[2/5] 🏢 Testando Link de Rastreamento...")

    # 1. Vai para o guia
    driver.get("http://127.0.0.1:8000/guia/")
    esperar()

    # 2. Clica na primeira empresa para ver os produtos
    try:
        empresas = driver.find_elements(By.CLASS_NAME, "empresa-item")
        if empresas:
            empresas[0].click()  # Entra na página da empresa
            esperar()
            print("   ✅ Entrou na página da empresa.")

            # 3. Procura link de produto (/click/)
            links_produtos = driver.find_elements(
                By.XPATH, "//a[contains(@href, '/click/')]"
            )

            if len(links_produtos) > 0:
                link_encontrado = links_produtos[0].get_attribute("href")
                print(f"   ✅ Link de Rastreamento validado: {link_encontrado}")
            else:
                print("   ⚠️ Nenhum produto encontrado nesta empresa.")
        else:
            print("   ❌ Nenhuma empresa encontrada no Guia.")

    except Exception as e:
        print(f"   ❌ Erro ao navegar: {e}")

    # ==============================================================================
    # TESTE 3: BLOQUEIO DE LOGIN
    # ==============================================================================
    print("\n[3/5] 🔒 Testando Segurança (Acesso Negado)...")
    # Tenta acessar o painel sem estar logado
    driver.get("http://127.0.0.1:8000/painel/")
    esperar()

    if "admin/login" in driver.current_url:
        print("   ✅ Segurança ativa! Redirecionou para login corretamente.")
    else:
        print(f"   ❌ Falha de segurança: URL atual é {driver.current_url}")
        print("      (Deveria ter ido para /admin/login/)")

    # ==============================================================================
    # TESTE 4: LOGIN REAL (COM SENHA CORRETA)
    # ==============================================================================
    print("\n[4/5] 🔑 Realizando Login...")
    driver.get("http://127.0.0.1:8000/admin/login/")
    esperar()

    try:
        # Preencher Login
        user_input = driver.find_element(By.NAME, "username")
        user_input.clear()
        user_input.send_keys("31994182219")

        pass_input = driver.find_element(By.NAME, "password")
        pass_input.clear()
        pass_input.send_keys("Us12662009*")  # <--- SENHA CORRIGIDA AQUI

        driver.find_element(By.XPATH, '//input[@type="submit"]').click()
        esperar(4)  # Espera mais tempo

        # Verifica se saiu da página de login
        if "login" not in driver.current_url:
            print("   ✅ Login realizado com sucesso!")
        else:
            print("   ❌ Falha no login. O sistema recusou a senha ou usuário.")
            try:
                erro = driver.find_element(By.CLASS_NAME, "errornote").text
                print(f"      Mensagem: {erro}")
            except:
                pass

    except Exception as e:
        print(f"   ❌ Erro ao tentar logar: {e}")

    # ==============================================================================
    # TESTE 5: PAINEL DO LOJISTA
    # ==============================================================================
    print("\n[5/5] 📊 Acessando Painel do Lojista...")
    driver.get("http://127.0.0.1:8000/painel/")
    esperar()

    if "Painel de Controle" in driver.page_source:
        print("   ✅ SUCESSO TOTAL! O Painel abriu.")

        # Procura por números grandes (métricas)
        metricas = driver.find_elements(By.TAG_NAME, "strong")
        if metricas:
            print(f"   📈 Exemplo de métrica: {metricas[0].text}")
    else:
        print("   ❌ Não foi possível ver o painel.")

    print("\n" + "=" * 50)
    print("🚀 FIM DOS TESTES")
    print("=" * 50)
    esperar(5)

except Exception as e:
    print(f"\n❌ Erro fatal no script: {e}")

finally:
    driver.quit()
