from conexao.db_sqlite import db


class TesteVocacional(db.Model):
    """Resultado do teste vocacional que o usuário escolheu salvar no perfil."""

    __bind_key__ = "app"
    __tablename__ = "teste_vocacional"

    ID_TESTE = db.Column(db.Integer, primary_key=True)
    ID_USER = db.Column(db.Integer, db.ForeignKey("usuario.ID_USER"), nullable=False)
    # as 3 áreas do resultado, em JSON: [{"id": ..., "nome": ..., "afinidade": 45}, ...]
    AREAS = db.Column(db.Text, nullable=False)
    FEITO_EM = db.Column(db.Text, nullable=False, server_default=db.text("(datetime('now'))"))
