import json
import os
import re
import time
from playwright.sync_api import sync_playwright

def executar_raspagem():

    resultado = []
    historico_precos = {} # Garante que comece vazio se der erro
        

    # --- PASSO 0: FUNÇÃO AUXILIAR E CAMINHOS ---
    def limpar_preco(valor_str):
        if not valor_str: return 0.0
        apenas_numeros = re.sub(r'[^\d,]', '', valor_str)
        try:
            return float(apenas_numeros.replace('.', '').replace(',', '.'))
        except:
            return 0.0

    caminho_atual = os.path.dirname(os.path.abspath(__file__))
    caminho_projeto = os.path.dirname(caminho_atual) 
    diretorio_script = os.path.join(caminho_projeto, 'sites_afiliados', 'dados_amazon.json')

    # --- PASSO 1: CARREGAR MEMÓRIA (DADOS ANTIGOS) ---
    
    try:
        with open(diretorio_script, 'r', encoding='utf-8') as f:
            conteudo = json.load(f)
            
            # Ajuste crucial: Pegar a lista de dentro do objeto
            # Se o arquivo for um dicionário e tiver a chave 'lista'
            if isinstance(conteudo, dict) and 'lista' in conteudo:
                dados_velhos = conteudo['lista']
            else:
                dados_velhos = conteudo # Caso seja uma lista direta

            if isinstance(dados_velhos, list):
                for item in dados_velhos:
                    if isinstance(item, dict) and 'nome' in item:
                        historico_precos[item['nome']] = item['preco']
    except Exception as e:
        print(f"Aviso: Criando novo histórico (O antigo estava com erro: {e})")
        
    # --- PASSO 2: COLETA COM PLAYWRIGHT ---
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=False)
        page = browser.new_page(user_agent="Mozilla/5.0...", viewport={"width": 1280, "height": 800})

        try:
            page.goto('https://www.amazon.com.br/gp/bestsellers/kitchen/', wait_until="load")
            # Faz um scroll suave de 600 em 600 pixels (ajuste o range se precisar de mais)
            for i in range(10):  # Vai rolar 5 vezes
                page.mouse.wheel(0, 600) # Rola 600 pixels para baixo
                page.wait_for_timeout(2000) # Espera quase 1 segundo para carregar as imagens
                page.wait_for_selector('div#gridItemRoot', timeout=15000)
                # Volta para o topo se quiser garantir que o primeiro item seja visto
                #page.evaluate("window.scrollTo(0, 5)")
                itens = page.query_selector_all('div#gridItemRoot')

            for item in itens:
                try:
                    # Captura Nome
                    nome_el = item.query_selector('img')
                    nome = nome_el.get_attribute('alt') if nome_el else "Produto sem nome"

                    # Captura Preço
                    
                    preco = "0,00"
                    preco_el = item.query_selector('._cDEzb_p13n-sc-price_3mJ9Z')
                    if preco_el:
                        texto_sujo = preco_el.inner_text()
                        preco = re.sub(r'[^0-9,.]', '', texto_sujo).strip('.')

                    # --- PASSO 3: INTELIGÊNCIA DE COMPARAÇÃO ---
                    
                    status_preco = "igual"
                    preco_antigo_salvo = "0,00"
                    if nome in historico_precos:
                        p_antigo = limpar_preco(historico_precos[nome])
                        p_novo = limpar_preco(preco)
                        
                        preco_antigo_salvo = historico_precos[nome] # Guarda para exibir no dashboard
                        
                        if p_novo < p_antigo:
                            status_preco = "baixou"
                        elif p_novo > p_antigo:
                            status_preco = "subiu"
                   
                    # Captura Link
                    link_el = item.query_selector('a.a-link-normal')
                    link_url = link_el.get_attribute('href') if link_el else ""
                    link_final = "#"
                    if link_url and '/dp/' in link_url:
                        asin = link_url.split('/dp/')[1].split('/')[0].split('?')[0]
                        link_final = f"https://www.amazon.com.br/dp/{asin}?tag=leonardodemar-20"

                    if nome and nome != "Produto sem nome":
                        resultado.append({
                            "nome": nome.strip(),
                            "preco": preco.strip(),
                            "link": link_final.strip(),
                            "status": status_preco,
                            "preco_antigo": preco_antigo_salvo.strip(),
                        })

                except Exception as e:
                    print(f"Erro no item: {e}")
                    continue

        finally:
            browser.close() # O navegador fecha aqui, DEPOIS do loop for

    # --- PASSO 4: SALVAR O ARQUIVO FINAL ---

    # Verifica se 'resultado' existe e é uma lista antes de tentar medir o tamanho
    quantidade = len(resultado) if resultado is not None else 0

    dados_para_salvar = {
        "lista": resultado if resultado is not None else [], 
        "ultima_atualizacao": time.strftime("%H:%M:%S")
    }

    # ... código de salvamento com 'with open' ...

    print(f"✅ Processado! {quantidade} itens encontrados.")
    return resultado