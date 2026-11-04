from pathlib import Path

from flask import Flask
from conexao.db_sqlite import db
from modelo.usuario import Usuario
from dao.usuarioDAO import UsuarioDAO
from dao.cursosDAO import CursosDAO
from dao.materiaisDAO import MateriaisDAO
from dao.iesDAO import IesDAO
from preparar_banco import verificar_banco


RAIZ = Path(__file__).resolve().parent
PASTA_DADOS = RAIZ / "dados"
ARQ_CATALOGO = PASTA_DADOS / "catalogo.db"
ARQ_APP = PASTA_DADOS / "app.db"


def _uri(caminho):
    return "sqlite:///" + caminho.as_posix()


def estrutura():

    # O esquema (as tabelas) é dono dos scripts, não do site. Se um banco faltar ou
    # estiver desatualizado, avisamos com uma mensagem clara em vez de abrir o site
    # vazio ou quebrado. (Por isso não há mais db.create_all().)
    if not ARQ_CATALOGO.exists():
        raise RuntimeError(
            f"Banco do catálogo não encontrado: {ARQ_CATALOGO}\n"
            "Gere-o com:  python importar_dados.py   (veja dados/LEIA-ME.md)"
        )
    problema = verificar_banco(ARQ_APP)
    if problema:
        raise RuntimeError(problema)

    app = Flask(__name__)
    app.secret_key = "chave-do-sea"
    app.config["SQLALCHEMY_DATABASE_URI"] = _uri(ARQ_APP)
    app.config["SQLALCHEMY_BINDS"] = {
        "app": _uri(ARQ_APP),
        "catalogo": _uri(ARQ_CATALOGO),
    }

    db.init_app(app)

    usuarioDAO = UsuarioDAO()
    cursosDAO = CursosDAO()
    materiaisDAO = MateriaisDAO()
    iesDAO = IesDAO()

    return app, usuarioDAO, cursosDAO, materiaisDAO, iesDAO
