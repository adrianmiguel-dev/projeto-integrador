from conexao.db_sqlite import db


class Acesso(db.Model):
    """Histórico de itens abertos pelo usuário (a tabela já existe no app.db)."""

    __bind_key__ = "app"
    __tablename__ = "acesso"

    ID_ACESSO = db.Column(db.Integer, primary_key=True)
    ID_USER = db.Column(db.Integer, db.ForeignKey("usuario.ID_USER"), nullable=False)
    TIPO = db.Column(db.Text, nullable=False)
    ID_ITEM = db.Column(db.Integer, nullable=False)
    ACESSADO_EM = db.Column(db.Text, nullable=False, server_default=db.text("(datetime('now'))"))
