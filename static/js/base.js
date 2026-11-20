// Navbar do site: muda de aparência ao rolar, abre os menus e o painel do celular.

const topo = document.getElementById("topo");
const nav = topo.querySelector(".nav");
const hamburguer = document.getElementById("nav-hamburguer");
const menus = topo.querySelectorAll(".tem-menu");

const botaoTopo = document.getElementById("voltar-topo");

// ---------- aparência ao rolar ----------
function aoRolar() {
    topo.classList.toggle("rolou", window.scrollY > 24);
    // na página inicial, a busca da navbar só aparece depois da busca grande sair da tela
    topo.classList.toggle("mostrar-busca", window.scrollY > 420);
    // botão de voltar ao topo: aparece depois de rolar mais ou menos uma tela
    const visivel = window.scrollY > 600;
    // na primeira vez que aparece, mostra o texto por alguns segundos para a pessoa ver o que é
    if (visivel && !botaoTopo.classList.contains("visivel") && !botaoTopo.dataset.jaMostrou) {
        botaoTopo.dataset.jaMostrou = "sim";
        botaoTopo.classList.add("aberto");
        setTimeout(function () {
            botaoTopo.classList.remove("aberto");
        }, 2800);
    }
    botaoTopo.classList.toggle("visivel", visivel);
}

window.addEventListener("scroll", aoRolar, { passive: true });
aoRolar();


// ---------- realce que desliza entre os itens da navbar ----------
const listaLinks = topo.querySelector(".nav-links");
const realce = document.createElement("li");
realce.className = "nav-realce";
realce.setAttribute("aria-hidden", "true");
listaLinks.appendChild(realce);

function moverRealce(link) {
    // distância do item até o começo da lista
    const distancia = link.getBoundingClientRect().left - listaLinks.getBoundingClientRect().left;
    realce.style.width = link.offsetWidth + "px";
    realce.style.transform = "translateX(" + distancia + "px)";
    realce.classList.add("visivel");
}

listaLinks.querySelectorAll(".nav-link").forEach(function (link) {
    link.addEventListener("mouseenter", function () {
        moverRealce(link);
    });
    link.addEventListener("focus", function () {
        moverRealce(link);
    });
});

listaLinks.addEventListener("mouseleave", function () {
    realce.classList.remove("visivel");
});


// ---------- menus (Explorar e conta) ----------
function fecharMenus() {
    menus.forEach(function (menu) {
        menu.classList.remove("aberto");
        menu.querySelector(".menu-botao").setAttribute("aria-expanded", "false");
    });
}

menus.forEach(function (menu) {
    const botao = menu.querySelector(".menu-botao");

    botao.addEventListener("click", function () {
        const abrir = !menu.classList.contains("aberto");
        fecharMenus();
        if (abrir) {
            menu.classList.add("aberto");
            botao.setAttribute("aria-expanded", "true");
        }
    });
});

// clicar fora fecha
document.addEventListener("click", function (evento) {
    if (!evento.target.closest(".tem-menu")) {
        fecharMenus();
    }
});


// ---------- painel do celular ----------
function fecharPainel() {
    nav.classList.remove("aberta");
    hamburguer.setAttribute("aria-expanded", "false");
}

hamburguer.addEventListener("click", function () {
    const abrir = !nav.classList.contains("aberta");
    nav.classList.toggle("aberta", abrir);
    hamburguer.setAttribute("aria-expanded", abrir ? "true" : "false");
});

document.addEventListener("keydown", function (evento) {
    if (evento.key === "Escape") {
        fecharMenus();
        fecharPainel();
    }
});


// ---------- barras de pesquisa (navbar, página inicial e página Conteúdo) ----------
document.querySelectorAll("form[data-busca]").forEach(function (formulario) {
    formulario.addEventListener("submit", function (evento) {
        const campo = formulario.querySelector("input[name='q']");

        // pesquisa vazia não é enviada
        if (campo.value.trim() === "") {
            evento.preventDefault();
            campo.focus();
            return;
        }

        // enquanto a página de resultados carrega
        formulario.classList.add("buscando");
    });
});

// ao voltar pelo botão "voltar" do navegador, tira o estado de carregamento
window.addEventListener("pageshow", function () {
    document.querySelectorAll("form.buscando").forEach(function (formulario) {
        formulario.classList.remove("buscando");
    });
});


// ---------- entrada dos blocos ao rolar a página ----------
// Cada bloco começa invisível e aparece subindo quando entra na tela.
const SELETORES_REVELAR = [
    ".numeros-lista", ".recurso-card", ".categoria-card", ".area-card", ".cta-final",
    ".sea-course-card", ".material-card", ".chamada-squad", ".resultado",
    ".squad-item", ".squad-duas > div", ".squad-logo-caixa",
    ".detalhe-topo", ".detalhe-dado", ".detalhe-secao", ".detalhe-onde",
    ".stat-card", ".visao-bloco", ".perfil-atalho", ".rodape-caixa"
].join(",");

if ("IntersectionObserver" in window) {
    const observador = new IntersectionObserver(function (entradas) {
        let ordem = 0;

        entradas.forEach(function (entrada) {
            if (!entrada.isIntersecting) {
                return;
            }
            const bloco = entrada.target;
            observador.unobserve(bloco);

            // os que aparecem juntos entram um depois do outro
            const atraso = Math.min(ordem, 8) * 70;
            ordem = ordem + 1;

            setTimeout(function () {
                bloco.classList.add("visivel");
            }, atraso);

            // depois da entrada, tira as classes para o hover do próprio bloco voltar ao normal
            setTimeout(function () {
                bloco.classList.remove("revelar", "visivel");
            }, atraso + 700);
        });
    }, { rootMargin: "0px 0px -40px 0px" });

    document.querySelectorAll(SELETORES_REVELAR).forEach(function (bloco) {
        // blocos escondidos (como as matérias atrás de "Mostrar mais") ficam de fora
        if (bloco.offsetParent === null) {
            return;
        }
        bloco.classList.add("revelar");
        observador.observe(bloco);
    });
}


// ---------- filtros que se aplicam sozinhos ----------
// Um <select data-enviar-ao-mudar> envia o formulário dele assim que muda.
document.querySelectorAll("select[data-enviar-ao-mudar]").forEach(function (campo) {
    campo.addEventListener("change", function () {
        campo.form.submit();
    });
});


// ---------- voltar ao topo ----------
botaoTopo.addEventListener("click", function () {
    window.scrollTo({ top: 0, behavior: "smooth" });
});


// ---------- links "Voltar" ----------
// Se a pessoa veio de outra página do site, volta no histórico: assim a página
// anterior reaparece com os filtros e a rolagem como estavam. Se abriu o link
// direto (sem página anterior do site), o link segue para o endereço de reserva.
document.querySelectorAll("a[data-voltar]").forEach(function (link) {
    link.addEventListener("click", function (evento) {
        let anterior = null;
        try {
            anterior = new URL(document.referrer);
        } catch (erro) {
            return;
        }

        const mesmoSite = anterior.origin === location.origin;
        const outraPagina = anterior.href !== location.href;
        // depois de entrar ou criar conta, voltar para o formulário não faz sentido
        const telaDeConta = anterior.pathname === "/login" || anterior.pathname === "/cadastro";

        if (mesmoSite && outraPagina && !telaDeConta && history.length > 1) {
            evento.preventDefault();
            history.back();
        }
    });
});
