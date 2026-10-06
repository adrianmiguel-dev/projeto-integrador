let editing = false;

const iconEdit = `
    <svg
        width="16"
        height="16"
        fill="none"
        stroke="currentColor"
        stroke-width="2"
        stroke-linecap="round"
        stroke-linejoin="round"
        viewBox="0 0 24 24"
    >
        <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>
        <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/>
    </svg>
`;

const iconSave = `
    <svg
        width="16"
        height="16"
        fill="none"
        stroke="currentColor"
        stroke-width="2"
        stroke-linecap="round"
        stroke-linejoin="round"
        viewBox="0 0 24 24"
    >
        <path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/>
        <polyline points="17 21 17 13 7 13 7 21"/>
        <polyline points="7 3 7 8 15 8"/>
    </svg>
`;

function toggleEdit() {

    const btn = document.getElementById("btn-edit");

    if (!editing) {

        editing = true;

        document.body.classList.add("editing");

        btn.innerHTML =
            iconSave +
            '<span id="btn-label">Salvar</span>';

    }else {
        const name = document.getElementById("input-name").value.trim();
        const email = document.getElementById("input-email").value.trim();

        fetch("/perfil/editar", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ nome: name, email: email })
        })
            .then(resposta => resposta.json().then(dados => ({ ok: resposta.ok, dados })))
            .then(({ ok, dados }) => {
                if (!ok) {
                    alert(dados.erro);
                    return;
                }

                document.getElementById("view-name").textContent = dados.nome;
                document.getElementById("view-email").textContent = dados.email;
                document.getElementById("display-name").textContent = dados.nome;
                document.getElementById("display-email").textContent = dados.email;

                editing = false;
                document.body.classList.remove("editing");
                btn.innerHTML = iconEdit + '<span id="btn-label">Editar Perfil</span>';
            })
            .catch(() => alert("Não foi possível salvar. Tente novamente."));
    }
}

function syncHeader() {

    const name = document
        .getElementById("input-name")
        .value;

    const email = document
        .getElementById("input-email")
        .value;

    document.getElementById("display-name").textContent =
        name;

    document.getElementById("display-email").textContent =
        email;
}