document.addEventListener("DOMContentLoaded", function() {
    
    async function carregarDados() {
        try {
            const resposta = await fetch('./dados.json?v=' + Date.now());
            const dados = await resposta.json(); 
            const listaDeProdutos = dados.lista; // Aqui pegamos a lista do objeto

            const tabela = document.getElementById('tabela-corpo');

            if (!tabela) {
                console.error("ERRO: Não encontrei o ID 'tabela-corpo'!");
                return;
            }
            
            // CORREÇÃO 1: Verificamos se listaDeProdutos é o array
            if (listaDeProdutos && Array.isArray(listaDeProdutos)) {    
                tabela.innerHTML = ""; 
                let totalPromocoes = 0;

                listaDeProdutos.forEach(prod => {
                    let estiloLinha = "";
                    let seta = "";

                    if (prod.status === "baixou") {
                        estiloLinha = "background-color: #d4edda; color: #155724;"; 
                        seta = "⬇️ ";
                        totalPromocoes++;
                    } else if (prod.status === "subiu") {
                        estiloLinha = "background-color: #f70418; color: #721c24;";
                        seta = "⬆️ ";
                    }

                    const linha = ` 
                        <tr style="${estiloLinha}">
                            <td>${seta} <a href="${prod.link}" target="_blank">${prod.nome}</a></td>
                            <td style="text-decoration: line-through; color: #888;">R$ ${prod.preco_antigo}</td> <td style="font-weight: bold;">R$ ${prod.preco}</td> <td>
                                <button class="btn-copiar" data-link="${prod.link}">
                                    Copiar
                                </button>
                            </td>
                        </tr>
                    `;
                    tabela.innerHTML += linha;
                });

                // Attach event listeners to copy buttons
                document.querySelectorAll('.btn-copiar').forEach(btn => {
                    btn.addEventListener('click', () => {
                        copiarLink(btn.dataset.link);
                    });
                });

                // --- ATUALIZAÇÃO DOS CARDS ---

                // Alertas
                const elementoAlerta = document.getElementById('total-alertas');
                if (elementoAlerta) {
                    elementoAlerta.innerText = totalPromocoes;
                    const cardAlerta = document.getElementById('card-alertas');
                    if (cardAlerta) {
                        cardAlerta.style.backgroundColor = totalPromocoes > 0 ? "#2ecc71" : "#40E0D0";
                    }
                }

                // CORREÇÃO 2: Total de Produtos
                const elementoProdutos = document.getElementById('total-produtos');
                if (elementoProdutos) {
                    elementoProdutos.innerText = listaDeProdutos.length;
                }

                // Status
                const elementoStatus = document.getElementById('status-dashboard'); 
                if (elementoStatus) {
                    elementoStatus.innerText = dados.status || "Online";
                }

            } else {
                console.warn("Aviso: O JSON não tem uma 'lista' válida.");
            }

        } catch (erro) {
            console.error("Erro ao carregar dados:", erro);
        }
    }

    carregarDados();
    setInterval(carregarDados, 5000); 
});

function copiarLink(link) {
    navigator.clipboard.writeText(link).then(() => {
        alert("Link de afiliado copiado!");
    });
}


