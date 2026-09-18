document.addEventListener('DOMContentLoaded', () => {
    const grupos = document.querySelectorAll('.sea-filter-group');

    grupos.forEach(grupo => {
        const inputTodas = grupo.querySelector('input[value=""]');
        const inputsEspecificos = grupo.querySelectorAll('input:not([value=""])');

        if (!inputTodas) return;

        inputsEspecificos.forEach(input => {
            input.addEventListener('change', () => {
                if (input.checked) {                    
                    // 1. Se marcou uma específica, desmarca o "Todas"
                    inputTodas.checked = false;
                    
                    // 2. Verifica se TODAS as específicas estão marcadas agora
                    const todosMarcados = Array.from(inputsEspecificos).every(i => i.checked);
                    
                    if (todosMarcados) {
                        // Desmarca todas as opções e marca apenas o "Todas"
                        inputsEspecificos.forEach(i => i.checked = false);
                        inputTodas.checked = true;
                    }
                    
                } else {
                    // 3. Se desmarcou tudo, remarca o "Todas" automaticamente
                    const algumMarcado = Array.from(inputsEspecificos).some(i => i.checked);
                    if (!algumMarcado) {
                        inputTodas.checked = true;
                    }
                }
            });
        });

        // 4. Quando o usuário clica no "Todas"
        inputTodas.addEventListener('change', () => {
            if (inputTodas.checked) {
                // Desmarca todas as outras opções específicas
                inputsEspecificos.forEach(input => input.checked = false);
            }
        });
    });
});