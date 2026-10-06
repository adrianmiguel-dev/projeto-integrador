from conexao.db_sqlite import db
from modelo.usuario import Usuario


class UsuarioDAO:
    def cadastrar(self, nome, email, senha):

        usuario = Usuario(
            NOME_USER=nome,
            EMAIL_USER=email,
            SEN_USER=senha
        )
        db.session.add(usuario)
        db.session.commit()

        return usuario

    def buscar_por_email(self, email):

        return Usuario.query.filter_by(
            EMAIL_USER=email).first()
        
    def buscar_por_id(self, id_user):
        return Usuario.query.get(id_user)

    def atualizar(self, id_user, nome, email):
        usuario = self.buscar_por_id(id_user)
        usuario.NOME_USER = nome
        usuario.EMAIL_USER = email
        db.session.commit()

    