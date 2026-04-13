from playwright.sync_api import sync_playwright
import json
import time
import os

def limpar_preco(preco_str):
    """Remove formatting characters and converts price string to float."""
    if isinstance(preco_str, (int, float)):
        return float(preco_str)
    return float(preco_str.replace('.', '').replace(',', '.').strip())

def buscar_mercado_livre():
    
    historico_ml = {}
    try:
        with open('sites_afiliados/dados_ml.json', 'r', encoding='utf-8') as f:
            conteudo = json.load(f)
            for item in conteudo.get('lista', []):
                historico_ml[item['nome']] = item['preco']
    except:
        print("Iniciando novo histórico para o Mercado Livre")
        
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
        resultado_ml = []

        for prod in produtos:
            try:
                nome_elem = prod.query_selector('.poly-component__title, .ui-search-item__title')
                nome = nome_elem.inner_text() if nome_elem else "Produto sem nome"

                preco_elem = prod.query_selector('.poly-price__number, .andes-money-amount__fraction')
                preco = preco_elem.inner_text() if preco_elem else "0"

                link_elem = prod.query_selector('a')
                link = link_elem.get_attribute('href') if link_elem else "#"
                
                preco_atual = preco
                status = "igual"
                preco_antigo = preco_atual # Valor inicial

                if nome in historico_ml:
                    p_antigo_num = limpar_preco(historico_ml[nome])
                    p_novo_num = limpar_preco(preco_atual)

                    if p_novo_num < p_antigo_num:
                        status = "baixou"
                    elif p_novo_num > p_antigo_num:
                        status = "subiu"
                    
                    preco_antigo = historico_ml[nome]

                # 3. Adicionar ao resultado final
                resultado_ml.append({
                    "nome": nome,
                    "preco": preco_atual,
                    "preco_antigo": preco_antigo,
                    "status": status,
                    "link": link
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
        # --- PARTE FINAL: SALVAMENTO ---
        
        # 1. Ajuste importante: Usar a lista que foi preenchida (resultado_ml)
        dados_salvar = {
            "lista": resultado_ml,  # <--- Aqui estava 'lista_produtos'
            "ultima_atualizacao": time.strftime("%H:%M:%S")
        }
           
        # 2. Salva o arquivo (o caminho_final já está configurado corretamente)
        with open(caminho_final, 'w', encoding='utf-8') as f:
            json.dump(dados_salvar, f, ensure_ascii=False, indent=4)

    print(f"✅ Sucesso! {len(resultado_ml)} itens do Mercado Livre processados.")
    print(f"📁 Arquivo salvo em: {caminho_final}")
    
if __name__ == "__main__":
    buscar_mercado_livre()