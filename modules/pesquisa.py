import json
import os
# ACRESCENTE esta linha no topo:
from pesquisa_amazon import executar_raspagem

# Pega o caminho de onde o pesquisa.py está guardado

diretorio_atual = os.path.dirname(os.path.abspath(__file__))
# Define o caminho da pasta onde os dados devem ficar
# Se a pasta 'sites_afiliados' estiver no mesmo nível da pasta do script:
caminho_pasta_dados = os.path.join(os.path.dirname(diretorio_atual), 'sites_afiliados')

def atualizar_dashboard(status, lista_produtos, erros):
    
    # Se lista_produtos vier como None, transforma em lista vazia na hora
    if lista_produtos is None:
        lista_produtos = []
        
    # Se a pasta não existir, o Python cria-a automaticamente para evitar erros
    if not os.path.exists(caminho_pasta_dados):
        os.makedirs(caminho_pasta_dados)
    
    # Define o caminho do arquivo JSON
    caminho_final = os.path.join(caminho_pasta_dados, 'dados_amazon.json')
        
    dados = {
        "status": status,
        "produtos_monitorados": len(lista_produtos),
        "lista": lista_produtos, # A nova chave com os nomes e preços
        "alertas": erros
    }
    with open(caminho_final, 'w', encoding='utf-8') as f:
        json.dump(dados, f, ensure_ascii=False, indent=4)

if __name__ == "__main__":
    print("Iniciando robô...")
    resultado_real = executar_raspagem() 
    
    caminho_final = os.path.join(caminho_pasta_dados, 'dados_amazon.json')
    print(f"Debug: Recebi {len(resultado_real) if resultado_real else 0} itens.")
    print(f"Debug: Tentando salvar em: {os.path.abspath(caminho_final)}")
    
    if resultado_real:
        atualizar_dashboard("Online", resultado_real, 0)
        print("Arquivo atualizado com sucesso!")
    else:
        print("Erro: A lista de resultados veio vazia. O arquivo não foi atualizado.")
    

    
