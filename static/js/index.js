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
