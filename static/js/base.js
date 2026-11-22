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
// O "Voltar" leva para a PÁGINA anterior do site, e não para o filtro anterior.
// Trocar um filtro abre o mesmo endereço (/materiais, /cursos_facul...) com
// outros parâmetros, e cada troca vira um passo no histórico do navegador.
// Por isso cada página anota a sua posição no histórico (history.state) e o
// sessionStorage guarda o caminho de cada posição. Ao clicar em "Voltar",
// procuramos para trás a primeira posição com outro caminho e pulamos direto
// até ela: a página reaparece com os filtros e a rolagem como estavam.
// Sem página anterior do site (link aberto direto), segue o endereço de reserva.
const TRILHA = "sea_trilha";
const POSICAO = "sea_posicao";
// depois de entrar ou criar conta, voltar para o formulário não faz sentido
const TELAS_DE_CONTA = ["/login", "/cadastro"];

function lerTrilha() {
    try {
        return JSON.parse(sessionStorage.getItem(TRILHA)) || [];
    } catch (erro) {
        return [];
    }
}

function lerPosicaoGuardada() {
    try {
        const valor = sessionStorage.getItem(POSICAO);
        return valor === null ? null : Number(valor);
    } catch (erro) {
        return null;
    }
}

function marcarPosicao() {
    const estado = history.state || {};
    let posicao = estado.seaPosicao;
    const trilha = lerTrilha();

    if (typeof posicao !== "number") {
        // página nova no histórico: fica logo depois da última que foi aberta
        const anterior = lerPosicaoGuardada();
        posicao = anterior === null || !Number.isFinite(anterior) ? 0 : anterior + 1;
        trilha.length = posicao; // o que estava "à frente" deixou de existir
        history.replaceState(Object.assign({}, estado, { seaPosicao: posicao }), "");
    }

    trilha[posicao] = location.pathname;
    try {
        sessionStorage.setItem(TRILHA, JSON.stringify(trilha));
        sessionStorage.setItem(POSICAO, String(posicao));
    } catch (erro) {
        // navegação privada sem armazenamento: o "Voltar" usa o link de reserva
    }
}

marcarPosicao();
// página que volta do cache do navegador (botão voltar/avançar)
window.addEventListener("pageshow", function (evento) {
    if (evento.persisted) {
        marcarPosicao();
    }
});
// link com # também cria um passo no histórico
window.addEventListener("hashchange", marcarPosicao);

document.querySelectorAll("a[data-voltar]").forEach(function (link) {
    link.addEventListener("click", function (evento) {
        const posicao = (history.state || {}).seaPosicao;
        if (typeof posicao !== "number") {
            return;
        }

        const trilha = lerTrilha();
        for (let i = posicao - 1; i >= 0; i--) {
            const caminho = trilha[i];
            if (!caminho) {
                return; // sem registro dessa posição: vai para o link de reserva
            }
            if (caminho === location.pathname || TELAS_DE_CONTA.includes(caminho)) {
                continue; // mesma página com outro filtro, ou tela de login
            }
            const passos = posicao - i;
            if (passos >= history.length) {
                return; // a aba não tem esse passo (ex.: aba nova)
            }
            evento.preventDefault();
            history.go(-passos);
            return;
        }
    });
});
