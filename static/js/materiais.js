//materiais.js
// Substitui o JS genérico de ".sea-filter-group" para a página de materiais
// (aquele não encontrava o "Todas" de Matéria, que tem value="1", não "").

document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('form-filtros');
    const todasMaterias = document.querySelector('input[name="todas_materias"]');
    const materias = Array.from(document.querySelectorAll('input[name="macromateria"]'));
    const radiosModalidade = document.querySelectorAll('input[name="modalidade"]');
    const todosTipos = document.querySelector('input[name="todos_tipos"]');
    const tipos = Array.from(document.querySelectorAll('input[name="tipo"]'));

    if (!form || !todasMaterias) return;

    function marcarTodasAsMaterias() {
        materias.forEach(cb => cb.checked = false);
        todasMaterias.checked = true;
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

            // Filtra mantendo o texto digitado e a modalidade.
            enviarFiltro();
        });
    });

    todasMaterias.addEventListener('change', () => {
        if (todasMaterias.checked) {
            materias.forEach(cb => cb.checked = false);
            enviarFiltro();
        } else {
            // "Todas" não pode ficar desmarcado sem outra opção escolhida
            todasMaterias.checked = true;
        }
    });


    /* ---------- TIPO: igual à Matéria (vários ao mesmo tempo) ---------- */

    if (todosTipos) {
        tipos.forEach(checkbox => {
            checkbox.addEventListener('change', () => {
                if (checkbox.checked) {
                    todosTipos.checked = false;
                    // marcou todos os tipos: volta para "Todos"
                    if (tipos.every(cb => cb.checked)) {
                        tipos.forEach(cb => cb.checked = false);
                        todosTipos.checked = true;
                    }
                } else if (!tipos.some(cb => cb.checked)) {
                    // desmarcou o último: volta para "Todos"
                    todosTipos.checked = true;
                }
                enviarFiltro();
            });
        });

        todosTipos.addEventListener('change', () => {
            if (todosTipos.checked) {
                tipos.forEach(cb => cb.checked = false);
                enviarFiltro();
            } else {
                // "Todos" não pode ficar desmarcado sem outro tipo escolhido
                todosTipos.checked = true;
            }
        });
    }


    /* ---------- MODALIDADE: filtra automaticamente ---------- */

    // Refina a busca (não limpa o texto digitado).
    radiosModalidade.forEach(radio => {
        radio.addEventListener('change', () => enviarFiltro());
    });

});

//fim do materiais.js