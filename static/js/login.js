let SenhaVisivel = false;
function SenhaOculta() {
    SenhaVisivel = !SenhaVisivel;
    const inp = document.getElementById("inp-pw");
    inp.type = SenhaVisivel ? "text" : "password";
    document.getElementById("eye-icon").innerHTML = SenhaVisivel
        ? '<path fill-rule="evenodd" d="M3.707 2.293a1 1 0 00-1.414 1.414l14 14a1 1 0 001.414-1.414l-1.473-1.473A10.014 10.014 0 0019.542 10C18.268 5.943 14.478 3 10 3a9.958 9.958 0 00-4.512 1.074l-1.78-1.781zm4.261 4.26l1.514 1.515a2.003 2.003 0 012.45 2.45l1.514 1.514a4 4 0 00-5.478-5.478z" clip-rule="evenodd"/><path d="M12.454 16.697L9.75 13.992a4 4 0 01-3.742-3.741L2.335 6.578A9.98 9.98 0 00.458 10c1.274 4.057 5.065 7 9.542 7 .847 0 1.669-.105 2.454-.303z"/>'
        : '<path d="M10 12a2 2 0 100-4 2 2 0 000 4z"/><path fill-rule="evenodd" d="M.458 10C1.732 5.943 5.522 3 10 3s8.268 2.943 9.542 7c-1.274 4.057-5.064 7-9.542 7S1.732 14.057.458 10zM14 10a4 4 0 11-8 0 4 4 0 018 0z" clip-rule="evenodd"/>';
}

function clearField(id) {
    document.getElementById(id).classList.remove("err", "ok");
}

function setErr(id, msg) {
    const fg = document.getElementById(id);
    fg.classList.add("err");
    fg.classList.remove("ok");
    if (msg) document.getElementById(id.replace("fg-", "msg-")).textContent = msg;
}
function setOk(id) {
    const fg = document.getElementById(id);
    fg.classList.remove("err");
    fg.classList.add("ok");
}

let toastTimer;
function showToast(msg, icon) {
    const t = document.getElementById("the-toast");
    document.getElementById("toast-text").textContent = msg;
    document.getElementById("toast-icon").textContent = icon || "✓";
    t.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => t.classList.remove("show"), 3200);
}

function handleLogin() {
    const email = document.getElementById("inp-email").value.trim();
    const pw = document.getElementById("inp-pw").value;
    let ok = true;

    clearField("fg-email");
    clearField("fg-pw");

    if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
        setErr("fg-email", "Insira um e-mail válido.");
        ok = false;
    } else {
        setOk("fg-email");
    }

    if (!pw || pw.length < 6) {
        setErr("fg-pw", "Senha muito curta (mínimo 6 caracteres).");
        ok = false;
    } else {
        setOk("fg-pw");
    }

    if (!ok) return;

    const btn = document.getElementById("btn-login");
    btn.classList.add("loading");
    btn.querySelector(".btn-label").textContent = "Entrando…";

    setTimeout(() => {
        btn.classList.remove("loading");
        btn.querySelector(".btn-label").textContent = "Entrar";
        showToast("Login realizado com sucesso!", "🎓");
    }, 1800);
}


