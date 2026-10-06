//materiais.js
// Substitui o JS genérico de ".sea-filter-group" para a página de materiais
// (aquele não encontrava o "Todas" de Matéria, que tem value="1", não "").

document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('form-filtros');
    const campoBusca = document.querySelector('input[name="busca"]');
    const todasMaterias = document.querySelector('input[name="todas_materias"]');
    const materias = Array.from(document.querySelectorAll('input[name="macromateria"]'));
    const radiosModalidade = document.querySelectorAll('input[name="modalidade"]');

    if (!form || !todasMaterias) return;

    function marcarTodasAsMaterias() {
        materias.forEach(cb => cb.checked = false);
        todasMaterias.checked = true;
    }

    function limparBusca() {
        if (campoBusca) campoBusca.value = '';
    }

    /* ---------- MANTER A POSIÇÃO DA PÁGINA ---------- */

    // Os filtros recarregam a página. Guardamos a rolagem antes de enviar e
    // voltamos ao mesmo ponto quando a página carrega de novo.
    const CHAVE_SCROLL = 'scroll:' + location.pathname;

    function enviarFiltro() {
        try { sessionStorage.setItem(CHAVE_SCROLL, String(window.scrollY)); } catch (e) {}
        form.submit();
    }

    try {
        const y = sessionStorage.getItem(CHAVE_SCROLL);
        if (y !== null) {
            sessionStorage.removeItem(CHAVE_SCROLL);
            requestAnimationFrame(() => window.scrollTo(0, parseInt(y, 10) || 0));
        }
    } catch (e) {}



    /* ---------- MATÉRIA: filtra automaticamente ---------- */

    materias.forEach(checkbox => {
        checkbox.addEventListener('change', () => {

            if (checkbox.checked) {
                // Marcou uma matéria: desmarca o "Todas"
                todasMaterias.checked = false;

                // Se todas as matérias ficaram marcadas, volta para "Todas"
                if (materias.every(cb => cb.checked)) {
                    marcarTodasAsMaterias();
                }
            } else if (!materias.some(cb => cb.checked)) {
                // Desmarcou a última matéria: volta para "Todas"
                todasMaterias.checked = true;
            }

            // Escolher uma matéria é outro "modo" de procurar: o texto é limpo
            // para não se misturar com a busca.
            limparBusca();
            enviarFiltro();
        });
    });

    todasMaterias.addEventListener('change', () => {
        if (todasMaterias.checked) {
            materias.forEach(cb => cb.checked = false);
            limparBusca();
            enviarFiltro();
        } else {
            // "Todas" não pode ficar desmarcado sem outra opção escolhida
            todasMaterias.checked = true;
        }
    });


    /* ---------- MODALIDADE: filtra automaticamente ---------- */

    // A modalidade refina a busca (não limpa o texto digitado).
    radiosModalidade.forEach(radio => {
        radio.addEventListener('change', () => enviarFiltro());
    });


    /* ---------- PESQUISAR (botão ou Enter) ---------- */

    // Quando há texto, a busca manda: as matérias marcadas na lateral são
    // zeradas (ficam em "Todas"). form.submit() não dispara este evento,
    // então o clique nos filtros não é afetado.
    form.addEventListener('submit', () => {
        if (campoBusca && campoBusca.value.trim() !== '') {
            marcarTodasAsMaterias();
        }
    });
});

//fim do materiais.js