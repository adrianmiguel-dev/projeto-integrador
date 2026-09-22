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

    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///_default.db"

    app.config["SQLALCHEMY_BINDS"] = {
        "usuarios": "sqlite:///usuarios.db",
        "materiais": "sqlite:///materiais_didaticos.db",
        "cursos_faculdades": "sqlite:///cursos_faculdades_app.db",
    }

    db.init_app(app)

    with app.app_context():
        db.create_all()

    usuarioDAO = UsuarioDAO()
    cursosDAO = CursosDAO()
    materiaisDAO = MateriaisDAO()
    iesDAO = IesDAO()

    return app, usuarioDAO, cursosDAO, materiaisDAO, iesDAO