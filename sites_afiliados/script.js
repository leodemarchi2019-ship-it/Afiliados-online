// --- PARTE 1: Configurações ---
const URL_AMAZON = 'dados_amazon.json';
const URL_ML = 'dados_ml.json';

// --- PARTE 2: O Motor (Função que cria a tabela) ---
function renderizarTabela(lista, containerId, badgeId) {
    const container = document.getElementById(containerId);
    const badge = document.getElementById(badgeId);
    
    // Atualiza o contador na barra (badge)
    if (badge) badge.innerText = lista ? lista.length : 0;
    
    if (!lista || lista.length === 0) {
        container.innerHTML = "<p>Aguardando dados desta loja...</p>";
        return;
    }

    let tabelaHtml = `
        <table class="tabela-vendas">
            <thead>
                <tr>
                    <th>Produto</th>
                    <th>Preço Antigo</th> <th>Preço Atual</th>
                    <th>Ação</th>
                </tr>
            </thead>
            <tbody>
    `;

    lista.forEach(item => {
    let icone = "";
    let classeStatus = "";
    let decoracaoAntigo = "";

    if (item.status === 'baixou') {
        icone = '<i class="fas fa-arrow-down" style="color: #27ae60;"></i> '; // Seta verde para baixo
        classeStatus = 'preco-baixo';
        decoracaoAntigo = 'style="text-decoration: line-through; opacity: 0.6;"';
    } else if (item.status === 'subiu') {
        icone = '<i class="fas fa-arrow-up" style="color: #e74c3c;"></i> '; // Seta vermelha para cima
        classeStatus = 'preco-alto';
    }

    tabelaHtml += `
        <tr>
            <td>${item.nome}</td>
            <td ${decoracaoAntigo}>R$ ${item.preco_antigo}</td>
            <td class="${classeStatus}">
                <strong>${icone}R$ ${item.preco}</strong>
            </td>
            <td><a href="${item.link}" target="_blank" class="btn-link">Ver</a></td>
        </tr>
    `;
    });

    container.innerHTML = tabelaHtml + `
            </tbody>
        </table>
    `;
}

// --- PARTE 3: O Comandante (Busca os dados e distribui) ---
async function atualizarDashboard() {
    try {
        // Buscamos os dois arquivos JSON ao mesmo tempo
        const [resAmazon, resML] = await Promise.all([
            fetch(URL_AMAZON).catch(() => null),
            fetch(URL_ML).catch(() => null)
        ]);

        // Processa Amazon
        let dadosA = { lista: [] };
        if (resAmazon && resAmazon.ok) {
            dadosA = await resAmazon.json();
        }
        renderizarTabela(dadosA.lista, 'tabela-amazon-container', 'count-amazon');

        // Processa Mercado Livre
        let dadosM = { lista: [] };
        if (resML && resML.ok) {
            dadosM = await resML.json();
        }
        renderizarTabela(dadosM.lista, 'tabela-ml-container', 'count-ml');

        const total = (dadosA.lista ? dadosA.lista.length : 0) + (dadosM.lista ? dadosM.lista.length : 0);
        document.getElementById('total-produtos').innerText = total;
    } catch (erro) {
        console.error("Erro crítico ao carregar lojas:", erro);
    }
}

window.onload = atualizarDashboard;
