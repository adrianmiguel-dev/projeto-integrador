let faixa = document.getElementById('faixa');
let slides = document.querySelectorAll('.slide');
let atual = 0;

function mudarSlide() {

    // Avança para o próximo slide
    atual = (atual + 1) % slides.length;

    // Desloca a faixa lateralmente baseado em qual slide está ativo

    faixa.style.transform = `translateX(-${atual * 100}%)`;
}
// Muda a imagem a cada 4 segundos
setInterval(mudarSlide, 4000);

function mostrarMais() {
    // Exibe todos os cards extras
    const cardsExtras = document.querySelectorAll('.extra-card');
    cardsExtras.forEach(card => card.classList.remove('oculto'));

    // Oculta o botão "Mostrar Mais" e exibe o "Mostrar Menos"
    document.getElementById('btnMostrarMais').classList.add('oculto');
    document.getElementById('btnMostrarMenos').classList.remove('oculto');
}

function mostrarMenos() {
    // Esconde todos os cards extras
    const cardsExtras = document.querySelectorAll('.extra-card');
    cardsExtras.forEach(card => card.classList.add('oculto'));

    // Exibe o botão "Mostrar Mais" e oculta o "Mostrar Menos"
    document.getElementById('btnMostrarMais').classList.remove('oculto');
    document.getElementById('btnMostrarMenos').classList.add('oculto');
}


// ---------- carrossel "O que você encontra no SEA" ----------
// Passa sozinho a cada 6 segundos, pelas setas ou arrastando.
// Para de passar sozinho enquanto o mouse está em cima ou a pessoa está arrastando.

const trilho = document.querySelector(".vitrine-trilho");

if (trilho) {
    const slidesVitrine = trilho.querySelectorAll(".vitrine-slide");
    let pausado = false;

    function larguraDoPasso() {
        // largura de um slide + o espaço entre eles
        return slidesVitrine[0].offsetWidth + parseFloat(getComputedStyle(trilho).columnGap || 0);
    }

    function slideAtual() {
        return Math.round(trilho.scrollLeft / larguraDoPasso());
    }

    function irPara(numero) {
        // depois do último volta para o primeiro, e vice-versa
        if (numero >= slidesVitrine.length) {
            numero = 0;
        }
        if (numero < 0) {
            numero = slidesVitrine.length - 1;
        }
        trilho.scrollTo({ left: numero * larguraDoPasso() });
    }

    document.querySelector('[data-vitrine="anterior"]').addEventListener("click", function () {
        irPara(slideAtual() - 1);
    });
    document.querySelector('[data-vitrine="proximo"]').addEventListener("click", function () {
        irPara(slideAtual() + 1);
    });

    // passar sozinho (não passa para quem pediu menos movimento no sistema)
    const menosMovimento = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (!menosMovimento) {
        setInterval(function () {
            if (!pausado && !document.hidden) {
                irPara(slideAtual() + 1);
            }
        }, 6000);
    }
    trilho.addEventListener("mouseenter", function () { pausado = true; });
    trilho.addEventListener("mouseleave", function () { pausado = false; });
    trilho.addEventListener("focusin", function () { pausado = true; });
    trilho.addEventListener("focusout", function () { pausado = false; });
    trilho.addEventListener("touchstart", function () { pausado = true; }, { passive: true });

    // arrastar com o mouse (no celular o próprio navegador já arrasta com o dedo)
    let inicioX = 0;
    let inicioScroll = 0;
    let arrastou = false;

    trilho.addEventListener("pointerdown", function (evento) {
        if (evento.pointerType !== "mouse") {
            return;
        }
        inicioX = evento.clientX;
        inicioScroll = trilho.scrollLeft;
        arrastou = false;
        trilho.classList.add("arrastando");
    });

    window.addEventListener("pointermove", function (evento) {
        if (!trilho.classList.contains("arrastando")) {
            return;
        }
        const distancia = evento.clientX - inicioX;
        if (Math.abs(distancia) > 5) {
            arrastou = true;
        }
        trilho.scrollLeft = inicioScroll - distancia;
    });

    window.addEventListener("pointerup", function (evento) {
        if (!trilho.classList.contains("arrastando")) {
            return;
        }
        trilho.classList.remove("arrastando");
        // solta: encaixa no slide para o lado em que arrastou
        const distancia = evento.clientX - inicioX;
        let alvo = Math.round(inicioScroll / larguraDoPasso());
        if (distancia < -60) {
            alvo = alvo + 1;
        } else if (distancia > 60) {
            alvo = alvo - 1;
        }
        irPara(Math.max(0, Math.min(alvo, slidesVitrine.length - 1)));
    });

    // depois de arrastar, o clique que vem junto não abre o botão do slide
    trilho.addEventListener("click", function (evento) {
        if (arrastou) {
            evento.preventDefault();
            arrastou = false;
        }
    }, true);
}
