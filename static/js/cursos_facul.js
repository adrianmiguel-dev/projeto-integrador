//cursos_facul.js

document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('form-filtros-cursos');
    const campoBusca = document.querySelector('input[name="busca"]');
    const areaCheckboxes = document.querySelectorAll('input[name="area"]');
    // Isola o checkbox "Todas as áreas" (aquele que tem o value vazio "")
    const checkboxTodas = document.querySelector('input[name="area"][value=""]');
    // Opções específicas (sem a opção "Todas")
    const specificCheckboxes = Array.from(areaCheckboxes).filter(cb => cb !== checkboxTodas);

    function marcarTodasAsAreas() {
        specificCheckboxes.forEach(cb => cb.checked = false);
        checkboxTodas.checked = true;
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



    /* ---------- ÁREA DE INTERESSE: filtra automaticamente ---------- */

    areaCheckboxes.forEach(checkbox => {
        checkbox.addEventListener('change', function() {

            // Só envia o formulário se algo realmente mudou
            let deveFiltrar = true;

            // 1. Se o usuário clicou em "Todas as áreas"
            if (this === checkboxTodas) {
                if (this.checked) {
                    // Desmarca todas as outras áreas
                    specificCheckboxes.forEach(cb => cb.checked = false);
                } else {
                    // Impede que o "Todas" seja desmarcado se não houver outra opção selecionada
                    this.checked = true;
                    deveFiltrar = false;
                }
            }

            // 2. Se o usuário clicou em uma área específica
            else {
                if (this.checked) {
                    // Desmarca o botão "Todas as áreas"
                    checkboxTodas.checked = false;

                    // Se todas as específicas ficaram marcadas, volta para "Todas"
                    if (specificCheckboxes.every(cb => cb.checked)) {
                        marcarTodasAsAreas();
                    }
                } else {
                    // Se o usuário desmarcou a última área, marca o "Todas"
                    if (!specificCheckboxes.some(cb => cb.checked)) {
                        checkboxTodas.checked = true;
                    }
                }
            }

            // 3. Filtra automaticamente. Escolher uma área é outro "modo" de
            //    procurar, então o texto digitado é limpo para não se misturar.
            if (deveFiltrar) {
                if (campoBusca) campoBusca.value = '';
                enviarFiltro();
            }
        });
    });


    /* ---------- PESQUISAR (botão ou Enter) ---------- */

    // Quando há texto, a busca manda: as áreas marcadas na lateral são zeradas
    // para não atrapalhar o resultado (ficam em "Todas as áreas").
    // (form.submit() não dispara este evento, então não afeta o clique nas áreas.)
    form.addEventListener('submit', () => {
        if (campoBusca && campoBusca.value.trim() !== '') {
            marcarTodasAsAreas();
        }
    });


    /* ---------- LOCALIZAÇÃO, GRAU, MODALIDADE E REDE: filtram sozinhos ---------- */

    // Ao trocar qualquer um desses campos a página já é filtrada, sem precisar
    // clicar em Pesquisar. É nesse recarregamento que as cidades do estado chegam.
    const selectEstado = document.getElementById('select-estado');
    const selectCidade = document.getElementById('select-cidade');

    document.querySelectorAll('.sea-select-filter').forEach(campo => {
        campo.addEventListener('change', () => {
            // trocou o estado: a cidade antiga não vale mais (campo desabilitado não é enviado)
            if (campo === selectEstado && selectCidade) {
                selectCidade.innerHTML = '<option value="">Carregando cidades...</option>';
                selectCidade.disabled = true;
            }
            enviarFiltro();
        });
    });
});

//fim do cursos_facul.js