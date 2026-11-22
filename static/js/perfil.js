// ---------------- abas ----------------
function abrirAba(nome) {
    const abas = document.querySelectorAll(".perfil-aba");
    const paineis = document.querySelectorAll(".perfil-painel");

    // se o nome não existir, volta para a primeira aba
    let existe = false;
    abas.forEach(function (aba) {
        if (aba.dataset.aba === nome) {
            existe = true;
        }
    });
    if (!existe) {
        nome = "visao";
    }

    abas.forEach(function (aba) {
        aba.classList.toggle("ativa", aba.dataset.aba === nome);
    });
    paineis.forEach(function (painel) {
        painel.hidden = painel.dataset.painel !== nome;
    });
}

document.querySelectorAll(".perfil-aba").forEach(function (aba) {
    aba.addEventListener("click", function () {
        abrirAba(aba.dataset.aba);
    });
});

abrirAba(ABA_INICIAL);

// atalhos da visão geral que levam para outra aba
document.querySelectorAll("[data-ir-aba]").forEach(function (botao) {
    botao.addEventListener("click", function () {
        abrirAba(botao.dataset.irAba);
        window.scrollTo({ top: 0 });
    });
});


// ---------------- foto de perfil ----------------
// avisa do tamanho antes de enviar (o servidor confere de novo)
document.getElementById("form-foto").addEventListener("submit", function (evento) {
    const arquivo = document.getElementById("campo-foto").files[0];
    if (arquivo && arquivo.size > 2 * 1024 * 1024) {
        evento.preventDefault();
        alert("A imagem passa de 2 MB. Escolha um arquivo menor.");
    }
});


// ---------------- editar nome e e-mail ----------------
let editing = false;

function toggleEdit() {
    const rotulo = document.getElementById("btn-label");

    if (!editing) {
        editing = true;
        document.body.classList.add("editing");
        rotulo.textContent = "Salvar";
        return;
    }

    const name = document.getElementById("input-name").value.trim();
    const email = document.getElementById("input-email").value.trim();

    fetch("/perfil/editar", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ nome: name, email: email })
    })
        .then(resposta => resposta.json().then(dados => ({ status: resposta.status, dados })))
        .then(({ status, dados }) => {
            if (status === 401) {
                window.location.href = dados.login;
                return;
            }
            if (status !== 200) {
                alert(dados.erro);
                return;
            }

            document.getElementById("view-name").textContent = dados.nome;
            document.getElementById("view-email").textContent = dados.email;
            document.getElementById("display-name").textContent = dados.nome;
            document.getElementById("display-email").textContent = dados.email;
            // quem não tem foto mostra a inicial do nome, que pode ter mudado
            const inicial = document.querySelector("#avatar-letra span.foto-usuario");
            if (inicial) {
                inicial.textContent = dados.nome.charAt(0).toUpperCase();
            }

            editing = false;
            document.body.classList.remove("editing");
            rotulo.textContent = "Editar";
        })
        .catch(() => alert("Não foi possível salvar. Tente novamente."));
}


// ---------------- excluir conta ----------------
const formExcluir = document.getElementById("form-excluir");

document.getElementById("btn-mostrar-excluir").addEventListener("click", function () {
    formExcluir.hidden = false;
    document.getElementById("senha-excluir").focus();
});

document.getElementById("btn-cancelar-excluir").addEventListener("click", function () {
    formExcluir.hidden = true;
});

formExcluir.addEventListener("submit", function (evento) {
    const certeza = confirm("Tem certeza? Sua conta e seus itens salvos serão apagados e isso não pode ser desfeito.");
    if (!certeza) {
        evento.preventDefault();
    }
});


// ---------------- itens salvos ----------------
// chamada pelo favoritos.js quando um item é removido da lista de salvos
function aoRemoverSalvo(tipo, lista) {
    const restantes = lista.querySelectorAll("[data-item-salvo]").length;
    if (restantes === 0) {
        document.getElementById(lista.dataset.vazio).hidden = false;
    }

    // o cartão "Materiais salvos" soma materiais e livros
    if (tipo === "curso") {
        document.getElementById("total-cursos").textContent = restantes;
    } else {
        const total = document.querySelectorAll("[data-conta-materiais] [data-item-salvo]").length;
        document.getElementById("total-materiais").textContent = total;
    }
}
