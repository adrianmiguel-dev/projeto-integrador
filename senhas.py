"""Senhas guardadas como hash (nunca o texto da senha).

O hash é uma "impressão digital" da senha: dá para conferir se a senha digitada
bate com ela, mas não dá para voltar dela para a senha. Quem usa isto:
- dao/usuarioDAO.py, no cadastro e no login;
- preparar_banco.py, que converte as senhas antigas, que estavam em texto puro.

As funções vêm do Werkzeug, que já é instalado junto com o Flask.
"""

from werkzeug.security import check_password_hash, generate_password_hash

# Começo dos hashes que o Werkzeug gera (ex.: "scrypt:32768:8:1$sal$hash").
METODOS = ("scrypt:", "pbkdf2:")


def gerar_hash(senha):
    return generate_password_hash(senha)


def eh_hash(guardada):
    """True se o que está no banco já é um hash; False se ainda é a senha em texto puro."""
    return bool(guardada) and guardada.startswith(METODOS) and guardada.count("$") == 2


def senha_confere(guardada, digitada):
    """Confere a senha digitada com a que está no banco.

    Aceita também senha antiga em texto puro, para nenhuma conta deixar de entrar.
    """
    if not guardada or not digitada:
        return False
    if eh_hash(guardada):
        return check_password_hash(guardada, digitada)
    return guardada == digitada
