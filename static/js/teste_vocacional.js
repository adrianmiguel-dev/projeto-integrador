(() => {
    "use strict";

    const banco = window.SEA_VOCACIONAL;
    const respostas = {};
    let fluxo = [...banco.iniciais];
    let indiceAtual = 0;
    let alternativaSelecionada = null;
    let enviando = false;

    const elemento = (id) => document.getElementById(id);
    const quiz = elemento("voc-quiz");
    const resultados = elemento("voc-results");
    const titulo = elemento("voc-question-title");
    const ajuda = elemento("voc-question-help");
    const opcoes = elemento("voc-options");
    const botaoVoltar = elemento("voc-back");
    const botaoAvancar = elemento("voc-next");
    const mensagemErro = elemento("voc-error");
    const progresso = elemento("voc-progress-fill");
    const faixaProgresso = elemento("voc-progress-track");

    const perguntasAdaptativas = Object.values(banco.adaptativas).flatMap((etapas) => [
        etapas.aprofundar,
        etapas.refinar,
    ]);

    // Deve fazer a mesma conta de _descontar_acaso() em teste_vocacional.py:
    // pontos somados menos o que a área somaria, em média, com respostas
    // aleatórias, em milésimos (inteiros). Se uma conta mudar, a outra também.
    function pontuar(perguntas) {
        const pontos = Object.fromEntries(banco.areas.map((area) => [area.id, 0]));

        perguntas.forEach((pergunta) => {
            const resposta = respostas[pergunta.id];
            const alternativa = pergunta.opcoes.find((opcao) => opcao.id === resposta);
            if (!alternativa) return;

            Object.entries(alternativa.pontos).forEach(([areaId, valor]) => {
                pontos[areaId] = (pontos[areaId] || 0) + valor;
            });
        });

        return Object.fromEntries(banco.areas.map((area) => {
            let esperado = 0;
            perguntas.forEach((pergunta) => {
                const soma = pergunta.opcoes.reduce((total, opcao) => total + (opcao.pontos[area.id] || 0), 0);
                esperado += soma / pergunta.opcoes.length;
            });
            return [area.id, Math.round((pontos[area.id] - esperado) * 1000)];
        }));
    }

    function ranking(pontos, quantidade) {
        return [...banco.areas]
            .filter((area) => (pontos[area.id] || 0) > 0)
            .sort((a, b) => (pontos[b.id] || 0) - (pontos[a.id] || 0))
            .slice(0, quantidade)
            .map((area) => area.id);
    }

    function apagarRespostasAntigas(prefixo, idsPermitidos) {
        Object.keys(respostas).forEach((id) => {
            if (id.startsWith(prefixo) && !idsPermitidos.has(id)) {
                delete respostas[id];
            }
        });
    }

    // Recalcula as etapas sempre que uma resposta muda. Isso permite voltar,
    // alterar uma escolha e receber outro conjunto de perguntas adaptativas.
    function reconstruirFluxo() {
        const novoFluxo = [...banco.iniciais];
        const iniciaisRespondidas = banco.iniciais.every((pergunta) => Boolean(respostas[pergunta.id]));

        if (iniciaisRespondidas) {
            const rankingInicial = ranking(pontuar(banco.iniciais), 3);
            const aprofundamento = rankingInicial.map((areaId) => banco.adaptativas[areaId].aprofundar);
            const idsAprofundamento = new Set(aprofundamento.map((pergunta) => pergunta.id));
            apagarRespostasAntigas("aprofundar_", idsAprofundamento);
            novoFluxo.push(...aprofundamento);

            const aprofundamentoRespondido = aprofundamento.every((pergunta) => Boolean(respostas[pergunta.id]));
            if (aprofundamentoRespondido) {
                const perguntasRespondidas = [...banco.iniciais, ...aprofundamento];
                const rankingRefinamento = ranking(pontuar(perguntasRespondidas), 2);
                const refinamento = rankingRefinamento.map((areaId) => banco.adaptativas[areaId].refinar);
                const idsRefinamento = new Set(refinamento.map((pergunta) => pergunta.id));
                apagarRespostasAntigas("refinar_", idsRefinamento);
                novoFluxo.push(...refinamento);
            } else {
                apagarRespostasAntigas("refinar_", new Set());
            }
        } else {
            apagarRespostasAntigas("aprofundar_", new Set());
            apagarRespostasAntigas("refinar_", new Set());
        }

        fluxo = novoFluxo;
        indiceAtual = Math.min(indiceAtual, fluxo.length - 1);
    }

    function salvarRespostaAtual() {
        const pergunta = fluxo[indiceAtual];
        if (!pergunta || !alternativaSelecionada) return false;
        respostas[pergunta.id] = alternativaSelecionada;
        return true;
    }

    function limparErro() {
        mensagemErro.hidden = true;
        mensagemErro.textContent = "";
    }

    function renderizarPergunta() {
        const pergunta = fluxo[indiceAtual];
        if (!pergunta) return;

        alternativaSelecionada = respostas[pergunta.id] || null;
        titulo.textContent = pergunta.pergunta;
        ajuda.textContent = pergunta.apoio || "";
        opcoes.replaceChildren();
        limparErro();

        const etapaInfo = {
            inicial: ["ETAPA 1 DE 3", "Interesses gerais"],
            aprofundamento: ["ETAPA 2 DE 3", "Aprofundamento personalizado"],
            refinamento: ["ETAPA 3 DE 3", "Perguntas finais personalizadas"],
        }[pergunta.etapa];

        elemento("voc-step-label").textContent = etapaInfo[0];
        elemento("voc-step-name").textContent = etapaInfo[1];
        const totalPerguntas = fluxo.length;
        elemento("voc-counter").textContent = `${indiceAtual + 1} de ${totalPerguntas}`;
        faixaProgresso.setAttribute("aria-valuemax", String(totalPerguntas));
        const percentual = (indiceAtual / totalPerguntas) * 100;
        progresso.style.width = `${percentual}%`;
        faixaProgresso.setAttribute("aria-valuenow", String(indiceAtual));

        pergunta.opcoes.forEach((opcao, numero) => {
            const label = document.createElement("label");
            label.className = "voc-option";

            const input = document.createElement("input");
            input.type = "radio";
            input.name = pergunta.id;
            input.value = opcao.id;
            input.checked = alternativaSelecionada === opcao.id;
            input.id = `${pergunta.id}_${opcao.id}`;
            input.addEventListener("change", () => {
                alternativaSelecionada = opcao.id;
                botaoAvancar.disabled = false;
                limparErro();
            });

            const texto = document.createElement("span");
            texto.textContent = opcao.texto;
            label.htmlFor = input.id;
            label.append(input, texto);
            opcoes.append(label);
        });

        botaoVoltar.hidden = indiceAtual === 0;
        botaoAvancar.disabled = !alternativaSelecionada || enviando;
        botaoAvancar.textContent = indiceAtual === fluxo.length - 1
            ? "Ver meu resultado"
            : "Continuar";
    }

    function escaparHTML(valor) {
        return String(valor ?? "").replace(/[&<>"']/g, (caractere) => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;",
        })[caractere]);
    }

    function montarResultados(dados) {
        elemento("voc-result-message").textContent = dados.mensagem || "Veja as áreas que mais se aproximaram de suas respostas.";
        elemento("voc-disclaimer").textContent = dados.aviso || "Resultado orientativo; não determina uma profissão.";

        const lista = elemento("voc-area-results");
        lista.replaceChildren();

        dados.areas.forEach((area, indice) => {
            const cursosHTML = area.cursos.length
                ? area.cursos.map((curso) => `
                    <div class="voc-course-item">
                        <strong>${escaparHTML(curso.nome)}</strong>
                        <span>${escaparHTML(curso.instituicao)}</span>
                        <span>${escaparHTML(curso.cidade)} / ${escaparHTML(curso.uf)} · ${escaparHTML(curso.grau)} · ${escaparHTML(curso.modalidade)}</span>
                    </div>
                `).join("")
                : `<p class="voc-question-help">Não encontramos exemplos de cursos cadastrados nessa área no catálogo atual.</p>`;

            const card = document.createElement("article");
            card.className = "voc-area-card";
            card.innerHTML = `
                <span class="voc-area-rank">${indice + 1}ª área de maior afinidade</span>
                <h3>${escaparHTML(area.nome)}</h3>
                <p>${escaparHTML(area.descricao)}</p>
                <div class="voc-affinity" aria-label="Distribuição relativa entre as três áreas destacadas">
                    <div class="voc-affinity-track"><div class="voc-affinity-fill" style="width: ${Number(area.afinidade_relativa) || 0}%"></div></div>
                    <span class="voc-affinity-value">${Number(area.afinidade_relativa) || 0}%</span>
                </div>
                <h4 class="voc-courses-title">Exemplos de cursos no catálogo do S.E.A.</h4>
                <div class="voc-course-list">${cursosHTML}</div>
                <a class="voc-area-link" href="${escaparHTML(area.url_cursos)}">Ver cursos desta área no S.E.A. →</a>
            `;
            lista.append(card);
        });

        quiz.hidden = true;
        resultados.hidden = false;
        resultados.scrollIntoView({ behavior: "smooth", block: "start" });
    }

    async function enviarResultado() {
        enviando = true;
        botaoAvancar.disabled = true;
        botaoAvancar.textContent = "Calculando...";
        limparErro();

        try {
            const resposta = await fetch("/teste-vocacional/resultado", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ respostas }),
            });

            const dados = await resposta.json();
            if (!resposta.ok) {
                throw new Error(dados.erro || "Não foi possível calcular o resultado.");
            }

            montarResultados(dados);
        } catch (erro) {
            mensagemErro.textContent = erro.message || "Ocorreu um erro ao enviar suas respostas. Tente novamente.";
            mensagemErro.hidden = false;
            enviando = false;
            renderizarPergunta();
        }
    }

    botaoAvancar.addEventListener("click", () => {
        if (!salvarRespostaAtual()) return;
        reconstruirFluxo();

        if (indiceAtual < fluxo.length - 1) {
            indiceAtual += 1;
            renderizarPergunta();
        } else {
            enviarResultado();
        }
    });

    botaoVoltar.addEventListener("click", () => {
        salvarRespostaAtual();
        indiceAtual = Math.max(0, indiceAtual - 1);
        renderizarPergunta();
    });

    elemento("voc-restart").addEventListener("click", () => {
        Object.keys(respostas).forEach((chave) => delete respostas[chave]);
        fluxo = [...banco.iniciais];
        indiceAtual = 0;
        alternativaSelecionada = null;
        enviando = false;
        resultados.hidden = true;
        quiz.hidden = false;
        renderizarPergunta();
        quiz.scrollIntoView({ behavior: "smooth", block: "start" });
    });

    reconstruirFluxo();
    renderizarPergunta();
})();