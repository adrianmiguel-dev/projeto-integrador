// Salvar e remover favoritos sem recarregar a página.
// Funciona em qualquer botão com a classe "btn-favorito".

document.addEventListener("click", function (evento) {
    const botao = evento.target.closest(".btn-favorito");
    // sem botão, ou coração do visitante (é um link comum para o login)
    if (!botao || botao.hasAttribute("data-entrar")) {
        return;
    }

    botao.disabled = true;

    fetch("/favoritos/alternar", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            tipo: botao.dataset.tipo,
            id: Number(botao.dataset.id)
        })
    })
        .then(function (resposta) {
            return resposta.json().then(function (dados) {
                return { status: resposta.status, dados: dados };
            });
        })
        .then(function (resultado) {
            // sessão expirou: manda para o login e volta para esta página depois
            if (resultado.status === 401) {
                window.location.href = resultado.dados.login;
                return;
            }
            if (resultado.status !== 200) {
                alert(resultado.dados.erro || "Não foi possível salvar. Tente novamente.");
                return;
            }
            atualizarBotao(botao, resultado.dados.salvo);
        })
        .catch(function () {
            alert("Não foi possível salvar. Tente novamente.");
        })
        .finally(function () {
            botao.disabled = false;
        });
});

function atualizarBotao(botao, salvo) {
    botao.classList.toggle("ativo", salvo);
    botao.setAttribute("aria-pressed", salvo ? "true" : "false");
    const rotulo = salvo ? "Remover dos salvos" : "Salvar";
    botao.setAttribute("aria-label", rotulo);
    botao.setAttribute("title", rotulo);

    // pequeno "pulo" do ícone quando o item acaba de ser salvo
    botao.classList.remove("acabou-de-salvar");
    if (salvo) {
        botao.classList.add("acabou-de-salvar");
    }

    // na página do perfil, o item removido some da lista de salvos
    const item = botao.closest("[data-item-salvo]");
    if (item && !salvo) {
        const lista = item.parentElement;
        item.remove();
        if (typeof aoRemoverSalvo === "function") {
            aoRemoverSalvo(botao.dataset.tipo, lista);
        }
    }
}
