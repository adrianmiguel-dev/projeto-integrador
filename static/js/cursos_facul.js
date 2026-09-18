document.addEventListener('DOMContentLoaded', () => {
    // Seleciona todos os checkboxes do grupo de matérias (name="area")
    const areaCheckboxes = document.querySelectorAll('input[name="area"]');
    // Isola o checkbox "Todas as áreas" (aquele que tem o value vazio "")
    const checkboxTodas = document.querySelector('input[name="area"][value=""]');

    areaCheckboxes.forEach(checkbox => {
        checkbox.addEventListener('change', function() {
            
            // Cria um array apenas com as opções específicas (removendo a opção "Todas")
            const specificCheckboxes = Array.from(areaCheckboxes).filter(cb => cb !== checkboxTodas);

            // 1. Se o usuário clicou em "Todas as áreas"
            if (this === checkboxTodas) {
                if (this.checked) {
                    // Desmarca todas as outras matérias
                    specificCheckboxes.forEach(cb => cb.checked = false);
                } else {
                    // Impede que o "Todas" seja desmarcado se não houver outra opção selecionada
                    this.checked = true; 
                }
            } 
            
            // 2. Se o usuário clicou em uma matéria específica
            else {
                if (this.checked) {
                    // Desmarca o botão "Todas as áreas"
                    checkboxTodas.checked = false;

                    // NOVO: Verifica se todas as opções específicas estão marcadas agora
                    const todasEstaoMarcadas = specificCheckboxes.every(cb => cb.checked);
                    
                    if (todasEstaoMarcadas) {
                        // Desmarca todas as específicas e marca apenas o botão "Todas as áreas"
                        specificCheckboxes.forEach(cb => cb.checked = false);
                        checkboxTodas.checked = true;
                    }
                } else {
                    // Verifica se ainda sobrou alguma matéria específica marcada
                    const temAlgumaMarcada = specificCheckboxes.some(cb => cb.checked);
                    
                    // Se o usuário desmarcou a última matéria e não sobrou nenhuma, marca o "Todas"
                    if (!temAlgumaMarcada) {
                        checkboxTodas.checked = true;
                    }
                }
            }
        });
    });
});