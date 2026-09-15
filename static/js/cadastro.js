function SenhaOculta(inputId, button) {
    const input = document.getElementById(inputId);

    if (input.type === "password") {
        input.type = "text";
        button.setAttribute("aria-label", "Ocultar senha");
    } else {
        input.type = "password";
        button.setAttribute("aria-label", "Mostrar senha");
    }
}


function verificarSenhas() {
    const senha = document.getElementById("inp-pw").value;
    const confirmacao = document.getElementById("inp-confirm-pw").value;

    const campo = document.getElementById("fg-confirm-pw");

    if (confirmacao === "") {
        campo.classList.remove("ok", "err");
        return false;
    }

    if (senha === confirmacao) {
        campo.classList.remove("err");
        campo.classList.add("ok");
        return true;
    }

    campo.classList.remove("ok");
    campo.classList.add("err");

    return false;
}


function clearField(fieldId) {
    const field = document.getElementById(fieldId);

    if (field) {
        field.classList.remove("err", "ok");
    }

    if (
        fieldId === "fg-pw" ||
        fieldId === "fg-confirm-pw"
    ) {
        verificarSenhas();
    }
}


document
    .getElementById("inp-pw")
    .addEventListener("input", verificarSenhas);

document
    .getElementById("inp-confirm-pw")
    .addEventListener("input", verificarSenhas);


document
    .getElementById("cadastro-form")
    .addEventListener("submit", function (event) {

        if (!this.checkValidity()) {
            return;
        }

        if (!verificarSenhas()) {
            event.preventDefault();

            document
                .getElementById("inp-confirm-pw")
                .focus();

            return;
        }

        event.preventDefault();

        console.log("Cadastro válido!");
    });