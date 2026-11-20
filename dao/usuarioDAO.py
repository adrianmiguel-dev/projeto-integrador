from conexao.db_sqlite import db
from modelo.usuario import Usuario
from modelo.favorito import Favorito
from modelo.acesso import Acesso
from modelo.teste_vocacional import TesteVocacional
from senhas import gerar_hash, eh_hash, senha_confere


class UsuarioDAO:
    def cadastrar(self, nome, email, senha):

        usuario = Usuario(
            NOME_USER=nome,
            EMAIL_USER=email,
            SEN_USER=gerar_hash(senha)  # guarda o hash, nunca a senha
        )
        db.session.add(usuario)
        db.session.commit()

        return usuario

    def conferir_senha(self, usuario, senha):
        """True se a senha está certa. Se a conta ainda tinha a senha em texto puro,
        aproveita o login certo para trocar pelo hash."""
        if not senha_confere(usuario.SEN_USER, senha):
            return False
        if not eh_hash(usuario.SEN_USER):
            usuario.SEN_USER = gerar_hash(senha)
            db.session.commit()
        return True

    def buscar_por_email(self, email):
        return Usuario.query.filter_by(EMAIL_USER=email).first()
        
    def buscar_por_id(self, id_user):
        return Usuario.query.get(id_user)

    def atualizar(self, id_user, nome, email):
        usuario = self.buscar_por_id(id_user)
        usuario.NOME_USER = nome
        usuario.EMAIL_USER = email
        db.session.commit()

    def excluir(self, id_user):
        # O site não liga a conferência de chaves estrangeiras do SQLite, então os
        # favoritos e o histórico do usuário são apagados aqui, antes da conta.
        Favorito.query.filter_by(ID_USER=id_user).delete()
        Acesso.query.filter_by(ID_USER=id_user).delete()
        TesteVocacional.query.filter_by(ID_USER=id_user).delete()
        Usuario.query.filter_by(ID_USER=id_user).delete()
        db.session.commit()

    def salvar_foto(self, id_user, nome_arquivo):
        usuario = self.buscar_por_id(id_user)
        usuario.FOTO = nome_arquivo
        db.session.commit()
