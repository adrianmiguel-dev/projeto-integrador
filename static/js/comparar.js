// Comparar cursos (só para quem está logado; o base.html só carrega este arquivo nesse caso).
// A escolha fica guardada no servidor, na sessão da pessoa (rota /comparar/alternar).
// Atenção: os scripts da página dividem os mesmos nomes. Por isso as funções daqui
// têm nomes próprios (um "atualizarBotao" aqui substituía o do favoritos.js e o coração dava erro).

const ENDERECO_COMPARAR = "/comparar";

function mostrarAvisoComparar(texto, comLink) {
    // mesmo visual dos avisos do servidor (base.css); some sozinho
    const caixa = document.createElement("div");
    caixa.className = "avisos";
    caixa.setAttribute("role", "status");
    const aviso = document.createElement("p");
    aviso.className = "aviso";
    aviso.textContent = texto;
    if (comLink) {
        const link = document.createElement("a");
        link.href = ENDERECO_COMPARAR;
        link.textContent = "Ver comparação";
        aviso.appendChild(link);
    }
    caixa.appendChild(aviso);
    document.body.appendChild(caixa);
    setTimeout(function () {
        caixa.remove();
    }, 6500);
}

function atualizarBotaoComparar(botao, comparando) {
    botao.classList.toggle("ativo", comparando);
    botao.setAttribute("aria-pressed", comparando ? "true" : "false");
    botao.querySelector(".texto-comparar").textContent = comparando ? "Comparando" : "Comparar";
}

function atualizarMenuDaConta(total) {
    const item = document.querySelector(".conta-comparar");
    if (item) {
        item.hidden = total === 0;
        item.querySelector(".conta-contador").textContent = total;
    }
}

function alternarComparar(idCurso) {
    return fetch("/comparar/alternar", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id: idCurso })
    }).then(function (resposta) {
        return resposta.json().then(function (dados) {
            // sessão expirou: manda para o login
            if (resposta.status === 401) {
                window.location.href = dados.login;
                return null;
            }
            if (resposta.status !== 200) {
                throw new Error(dados.erro);
            }
            return dados;
        });
    });
}

// botão "Comparar" dos cards e da página do curso
document.addEventListener("click", function (evento) {
    const botao = evento.target.closest("[data-comparar]");
    if (!botao) {
        return;
    }

    botao.disabled = true;
    alternarComparar(Number(botao.dataset.comparar))
        .then(function (dados) {
            if (!dados) {
                return;
            }
            if (dados.cheio) {
                mostrarAvisoComparar("Você já escolheu 3 cursos. Tire um deles para escolher outro.", true);
                return;
            }
            atualizarBotaoComparar(botao, dados.comparando);
            atualizarMenuDaConta(dados.total);
            if (dados.comparando) {
                mostrarAvisoComparar("Curso adicionado à comparação (" + dados.total + " de 3).", true);
            }
        })
        .catch(function () {
            mostrarAvisoComparar("Não foi possível atualizar a comparação. Tente novamente.", false);
        })
        .finally(function () {
            botao.disabled = false;
        });
});

// "Remover" na página /comparar
document.querySelectorAll("[data-remover]").forEach(function (botao) {
    botao.addEventListener("click", function () {
        botao.disabled = true;
        alternarComparar(Number(botao.dataset.remover)).then(function (dados) {
            if (dados) {
                window.location.href = ENDERECO_COMPARAR;
            }
        }).catch(function () {
            botao.disabled = false;
            mostrarAvisoComparar("Não foi possível remover. Tente novamente.", false);
        });
    });
});
