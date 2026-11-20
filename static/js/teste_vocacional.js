(() => {
    "use strict";

    const banco = window.SEA_VOCACIONAL;
    const respostas = {};
    let fluxo = [...banco.iniciais];
    let indiceAtual = 0;
    let selecionadas = [];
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

    const ESCALA = banco.escala;

    // Deve fazer a mesma conta de _somar_respostas() e _descontar_acaso() em
    // teste_vocacional.py, em números inteiros: cada pergunta vale ESCALA no
    // total (cada alternativa marcada vale ESCALA / quantidade marcada) e
    // desconta-se o que a área somaria, em média, ao acaso. Se uma conta mudar,
    // a outra também.
    function pontuar(perguntas) {
        const pontos = Object.fromEntries(banco.areas.map((area) => [area.id, 0]));

        perguntas.forEach((pergunta) => {
            const marcadas = respostas[pergunta.id] || [];
            const peso = marcadas.length ? ESCALA / marcadas.length : 0;
            const escalaOpcoes = ESCALA / pergunta.opcoes.length;

            banco.areas.forEach((area) => {
                let soma = 0;
                pergunta.opcoes.forEach((opcao) => {
                    const valor = opcao.pontos[area.id] || 0;
                    soma += valor;
                    if (marcadas.includes(opcao.id)) pontos[area.id] += valor * peso;
                });
                pontos[area.id] -= soma * escalaOpcoes;
            });
        });

        return pontos;
    }

    function ranking(pontos, quantidade) {
        return banco.areas
            .filter((area) => pontos[area.id] > 0)
            .sort((a, b) => pontos[b.id] - pontos[a.id]) // estável: empate segue a ordem das áreas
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

    const respondida = (pergunta) => (respostas[pergunta.id] || []).length > 0;

    // Recalcula as etapas sempre que uma resposta muda. Isso permite voltar,
    // alterar uma escolha e receber outro conjunto de perguntas adaptativas.
    function reconstruirFluxo() {
        const novoFluxo = [...banco.iniciais];

        if (banco.iniciais.every(respondida)) {
            const aprofundamento = ranking(pontuar(banco.iniciais), banco.qtd_aprofundar)
                .map((areaId) => banco.adaptativas[areaId].aprofundar);
            apagarRespostasAntigas("aprofundar_", new Set(aprofundamento.map((pergunta) => pergunta.id)));
            novoFluxo.push(...aprofundamento);

            if (aprofundamento.every(respondida)) {
                const refinamento = ranking(pontuar([...banco.iniciais, ...aprofundamento]), banco.qtd_refinar)
                    .map((areaId) => banco.adaptativas[areaId].refinar);
                apagarRespostasAntigas("refinar_", new Set(refinamento.map((pergunta) => pergunta.id)));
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
        if (!pergunta || !selecionadas.length) return false;
        respostas[pergunta.id] = [...selecionadas];
        return true;
    }

    function limparErro() {
        mensagemErro.hidden = true;
        mensagemErro.textContent = "";
    }

    function renderizarPergunta() {
        const pergunta = fluxo[indiceAtual];
        if (!pergunta) return;

        selecionadas = [...(respostas[pergunta.id] || [])];
        const maximo = pergunta.multipla ? (pergunta.max || 1) : 1;
        titulo.textContent = pergunta.pergunta;
        ajuda.textContent = [
            pergunta.apoio,
            pergunta.multipla ? `Você pode marcar até ${maximo} alternativas.` : "Escolha uma alternativa.",
        ].filter(Boolean).join(" ");
        opcoes.dataset.tipo = pergunta.multipla ? "multipla" : "unica";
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

        const inputs = [];
        const atualizarLimite = () => {
            // Ao atingir o máximo, as demais ficam desabilitadas (desmarcar libera de novo).
            inputs.forEach((input) => {
                input.disabled = pergunta.multipla && selecionadas.length >= maximo && !input.checked;
                input.closest("label").classList.toggle("is-disabled", input.disabled);
            });
            botaoAvancar.disabled = !selecionadas.length || enviando;
        };

        pergunta.opcoes.forEach((opcao) => {
            const label = document.createElement("label");
            label.className = "voc-option";

            const input = document.createElement("input");
            input.type = pergunta.multipla ? "checkbox" : "radio";
            input.name = pergunta.id;
            input.value = opcao.id;
            input.checked = selecionadas.includes(opcao.id);
            input.id = `${pergunta.id}_${opcao.id}`;
            input.addEventListener("change", () => {
                if (pergunta.multipla) {
                    selecionadas = input.checked
                        ? [...selecionadas, opcao.id]
                        : selecionadas.filter((id) => id !== opcao.id);
                } else {
                    selecionadas = [opcao.id];
                }
                atualizarLimite();
                limparErro();
            });
            inputs.push(input);

            const texto = document.createElement("span");
            texto.textContent = opcao.texto;
            label.htmlFor = input.id;
            label.append(input, texto);
            opcoes.append(label);
        });
        atualizarLimite();

        botaoVoltar.hidden = indiceAtual === 0;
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

        prepararBotaoSalvar();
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
            if (resposta.status === 401 && dados.login) {
                window.location.href = dados.login; // sessão expirou: volta ao login
                return;
            }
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

    // ---------------- salvar o resultado no perfil ----------------
    const botaoSalvar = elemento("voc-save");
    const statusSalvar = elemento("voc-save-status");

    function prepararBotaoSalvar() {
        // a cada resultado novo o botão volta ao começo
        botaoSalvar.hidden = false;
        botaoSalvar.disabled = false;
        botaoSalvar.textContent = "Salvar no perfil";
        statusSalvar.hidden = true;
        statusSalvar.replaceChildren();
    }

    botaoSalvar.addEventListener("click", async () => {
        botaoSalvar.disabled = true;
        botaoSalvar.textContent = "Salvando...";
        statusSalvar.hidden = true;

        try {
            // não manda o resultado: o servidor salva o que ele mesmo calculou
            const resposta = await fetch("/teste-vocacional/salvar", { method: "POST" });
            const dados = await resposta.json();
            if (resposta.status === 401 && dados.login) {
                window.location.href = dados.login;
                return;
            }
            if (!resposta.ok) {
                throw new Error(dados.erro || "Não foi possível salvar o resultado.");
            }

            botaoSalvar.hidden = true;
            const link = document.createElement("a");
            link.href = dados.perfil;
            link.textContent = "Ver no meu perfil";
            statusSalvar.append("Resultado salvo. ", link);
            statusSalvar.classList.remove("voc-save-erro");
            statusSalvar.hidden = false;
        } catch (erro) {
            botaoSalvar.disabled = false;
            botaoSalvar.textContent = "Salvar no perfil";
            statusSalvar.textContent = erro.message || "Não foi possível salvar o resultado.";
            statusSalvar.classList.add("voc-save-erro");
            statusSalvar.hidden = false;
        }
    });

    elemento("voc-restart").addEventListener("click", () => {
        Object.keys(respostas).forEach((chave) => delete respostas[chave]);
        fluxo = [...banco.iniciais];
        indiceAtual = 0;
        selecionadas = [];
        enviando = false;
        resultados.hidden = true;
        quiz.hidden = false;
        renderizarPergunta();
        quiz.scrollIntoView({ behavior: "smooth", block: "start" });
    });

    reconstruirFluxo();
    renderizarPergunta();
})();