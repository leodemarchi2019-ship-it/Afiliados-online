import json
import os
# ACRESCENTE esta linha no topo:
from pesquisa_amazon import executar_raspagem

# Tenta ler o arquivo que já existe

diretorio_atual = os.path.dirname(os.path.abspath(__file__))
arquivo_json = os.path.join(diretorio_atual, "..", "sites_afiliados", "dados.json")

def atualizar_dashboard(status, lista_produtos, erros):
    dados = {
        "status": status,
        "produtos_monitorados": len(lista_produtos),
        "lista": lista_produtos, # A nova chave com os nomes e preços
        "alertas": erros
    }
    with open(arquivo_json, 'w', encoding='utf-8') as f:
        json.dump(dados, f, indent=4)

if __name__ == "__main__":
    # SUBSTITUA o valor fixo por isso:
    print("Iniciando robô...")
    resultado_real = executar_raspagem() 
    
    atualizar_dashboard("Online", resultado_real, 0)
    print(resultado_real)
    print("Tudo pronto!")
    

    
