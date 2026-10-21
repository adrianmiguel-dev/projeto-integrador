import os
from flask import Flask
from conexao.db_sqlite import db
from modelo.usuario import Usuario
from dao.usuarioDAO import UsuarioDAO
from dao.cursosDAO import CursosDAO
from dao.materiaisDAO import MateriaisDAO
from dao.iesDAO import IesDAO

def estrutura():
    app = Flask(__name__)
    app.secret_key = "chave-do-sea"

    basedir = os.path.abspath(os.path.dirname(__file__))
    pasta_bancos = os.path.join(basedir, 'var', 'utils-instance')

    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(pasta_bancos, "_default.db")
    app.config["SQLALCHEMY_BINDS"] = {
        "usuarios": "sqlite:///" + os.path.join(pasta_bancos, "usuarios.db"),
        "materiais": "sqlite:///" + os.path.join(pasta_bancos, "materiais_didaticos.db"),
        "cursos_faculdades": "sqlite:///" + os.path.join(pasta_bancos, "cursos_faculdades_app.db"),
    }

    db.init_app(app)

    usuarioDAO = UsuarioDAO()
    cursosDAO = CursosDAO()
    materiaisDAO = MateriaisDAO()
    iesDAO = IesDAO()

    return app, usuarioDAO, cursosDAO, materiaisDAO, iesDAO