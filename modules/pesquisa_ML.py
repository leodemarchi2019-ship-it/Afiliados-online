from playwright.sync_api import sync_playwright
import json
import time
import os

def buscar_mercado_livre():
    # 1. Localização Inteligente
    diretorio_do_script = os.path.dirname(os.path.abspath(__file__))
    pasta_raiz = os.path.abspath(os.path.join(diretorio_do_script, ".."))
    
    # Caminho certeiro para o Dashboard
    caminho_final = os.path.join(pasta_raiz, 'sites_afiliados', 'dados_ml.json')

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        
        url = "https://lista.mercadolivre.com.br/mais-vendidos"
        page.goto(url, wait_until="networkidle")

        # Scroll para carregar os itens
        for i in range(10):
            page.mouse.wheel(0, 800)
            page.wait_for_timeout(500)

        produtos = page.query_selector_all('li.ui-search-layout__item')
        lista_produtos = []

        for prod in produtos:
            try:
                nome_elem = prod.query_selector('.poly-component__title, .ui-search-item__title')
                nome = nome_elem.inner_text() if nome_elem else "Produto sem nome"

                preco_elem = prod.query_selector('.poly-price__number, .andes-money-amount__fraction')
                preco = preco_elem.inner_text() if preco_elem else "0"

                link_elem = prod.query_selector('a')
                link = link_elem.get_attribute('href') if link_elem else "#"

                if nome != "Produto sem nome":
                    lista_produtos.append({
                        "nome": nome,
                        "preco": preco,
                        "link": link,
                        "loja": "Mercado Livre",
                        "status": "novo"
                    })
            except Exception:
                continue

        # --- PARTE FINAL: SALVAMENTO ---
        
        # 1. Descobre onde o script pesquisa_ML.py está localizado
        caminho_script = os.path.dirname(os.path.abspath(__file__))
        
        # 2. Sobe UM nível para chegar na pasta principal "Afiliados_online"
        pasta_raiz = os.path.abspath(os.path.join(caminho_script, ".."))
        
        # 3. Agora aponta para a pasta correta que contém o index.html
        caminho_final = os.path.join(pasta_raiz, "sites_afiliados", "dados_ml.json")

        # Garante que os dados estão prontos
        dados_salvar = {
            "lista": lista_produtos,
            "ultima_atualizacao": time.strftime("%H:%M:%S")
        }
           
        # 4. Salva o arquivo
        with open(caminho_final, 'w', encoding='utf-8') as f:
            json.dump(dados_salvar, f, ensure_ascii=False, indent=4)

    print(f"✅ Sucesso! Arquivo salvo em: {caminho_final}")  
    
if __name__ == "__main__":
    buscar_mercado_livre()