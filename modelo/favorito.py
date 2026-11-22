from conexao.db_sqlite import db


class Favorito(db.Model):
    __bind_key__ = "app"
    __tablename__ = "favorito"

    __table_args__ = (
        db.CheckConstraint("TIPO IN ('curso', 'material', 'livro')"),
        db.UniqueConstraint("ID_USER", "TIPO", "ID_ITEM"),
    )

    ID_FAVORITO = db.Column(db.Integer, primary_key=True)
    ID_USER = db.Column(db.Integer, db.ForeignKey("usuario.ID_USER"), nullable=False)
    TIPO = db.Column(db.Text, nullable=False)
    ID_ITEM = db.Column(db.Integer, nullable=False)
    CRIADO_EM = db.Column(db.Text,nullable=False,server_default=db.text("(datetime('now'))"),
    )

    usuario = db.relationship("Usuario", back_populates="favoritos")