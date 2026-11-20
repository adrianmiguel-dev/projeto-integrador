from pathlib import Path

from flask import Flask
from conexao.db_sqlite import db
from modelo.favorito import Favorito
from modelo.usuario import Usuario
from dao.usuarioDAO import UsuarioDAO
from dao.cursosDAO import CursosDAO
from dao.materiaisDAO import MateriaisDAO
from dao.iesDAO import IesDAO
from preparar_banco import verificar_banco


RAIZ = Path(__file__).resolve().parent
PASTA_DADOS = RAIZ / "dados"
# Usa a base completa do INEP (46 mil cursos). Se ela não estiver na pasta,
# cai para a de demonstração, para o site abrir em qualquer computador.
ARQ_CATALOGO = PASTA_DADOS / "catalogo_completo.db"
if not ARQ_CATALOGO.exists():
    ARQ_CATALOGO = PASTA_DADOS / "catalogo.db"
ARQ_APP = PASTA_DADOS / "app.db"


def _uri(caminho):
    return "sqlite:///" + caminho.as_posix()


def estrutura():
    if not ARQ_CATALOGO.exists():
        raise RuntimeError(f"Banco do catálogo não encontrado: {ARQ_CATALOGO}\n""Gere-o com:  python importar_dados.py")
    problema = verificar_banco(ARQ_APP)
    if problema:
        raise RuntimeError(problema)

    print("Catálogo em uso:", ARQ_CATALOGO.name)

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
