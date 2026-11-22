//auth.js (login e cadastro na mesma página)
// Substitui login.js e cadastro.js: as duas telas agora são uma só.

document.addEventListener('DOMContentLoaded', () => {

    /* ---------- ABAS: a barrinha desliza até a aba clicada ---------- */

    const abas = document.querySelector('.auth-tabs');
    const linksAbas = document.querySelectorAll('.auth-tab');
    const paineis = {
        login: document.getElementById('painel-login'),
        cadastro: document.getElementById('painel-cadastro'),
    };
    const titulos = { login: 'Login - SEA', cadastro: 'Cadastro - SEA' };

    function trocarAba(aba, url) {
        // O CSS move a barrinha com base neste atributo (transição em auth.css)
        abas.dataset.aba = aba;

        linksAbas.forEach(link => {
            link.classList.toggle('is-active', link.dataset.aba === aba);
        });

        Object.keys(paineis).forEach(nome => {
            paineis[nome].classList.toggle('is-active', nome === aba);
        });

        document.title = titulos[aba];

        // Mantém a URL certa (/login ou /cadastro) sem recarregar a página
        try {
            history.replaceState(history.state, '', url); // mantém a posição usada pelo "Voltar"
        } catch (e) { /* sem problema se o navegador não permitir */ }
    }

    linksAbas.forEach(link => {
        link.addEventListener('click', event => {
            event.preventDefault(); // sem JS, o link ainda leva para a outra rota
            trocarAba(link.dataset.aba, link.getAttribute('href'));
        });
    });


    /* ---------- MOSTRAR / OCULTAR SENHA ---------- */

    document.querySelectorAll('[data-toggle-senha]').forEach(botao => {
        botao.addEventListener('click', () => {
            const input = document.getElementById(botao.dataset.toggleSenha);
            const mostrar = input.type === 'password';

            input.type = mostrar ? 'text' : 'password';
            botao.classList.toggle('is-visible', mostrar);
            botao.setAttribute('aria-label', mostrar ? 'Ocultar senha' : 'Mostrar senha');
        });
    });


    /* ---------- VALIDAÇÃO ---------- */

    const regras = {
        nome: valor => valor.trim().length > 0,
        email: valor => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(valor.trim()),
        senha: valor => valor.length >= 6,
        confirmar: (valor, form) => {
            const senha = form.querySelector('[data-regra="senha"]');
            return valor.length >= 6 && valor === senha.value;
        },
    };

    // Ao digitar, o erro daquele campo some
    document.querySelectorAll('.auth-field input').forEach(input => {
        input.addEventListener('input', () => {
            input.closest('.auth-field').classList.remove('err');
        });
    });

    // Aviso rápido (toast)
    let temporizador;
    function mostrarToast(mensagem) {
        const toast = document.getElementById('auth-toast');
        document.getElementById('auth-toast-text').textContent = mensagem;
        toast.classList.add('show');
        clearTimeout(temporizador);
        temporizador = setTimeout(() => toast.classList.remove('show'), 3000);
    }

    document.querySelectorAll('.auth-form form').forEach(form => {
        form.addEventListener('submit', event => {
            let tudoCerto = true;

            form.querySelectorAll('[data-regra]').forEach(input => {
                const valido = regras[input.dataset.regra](input.value, form);
                input.closest('.auth-field').classList.toggle('err', !valido);
                if (!valido) tudoCerto = false;
            });

            if (!tudoCerto) {
                event.preventDefault();
                form.querySelector('.auth-field.err input').focus();
                mostrarToast('Revise os campos destacados.');
                return;
            }

            // Tudo certo: mostra o spinner enquanto o servidor responde
            form.querySelector('.auth-submit').classList.add('loading');
        });
    });

    // Se o usuário voltar para a página (botão "voltar"), tira o spinner
    window.addEventListener('pageshow', () => {
        document.querySelectorAll('.auth-submit.loading').forEach(botao => {
            botao.classList.remove('loading');
        });
    });
});

//fim do auth.js