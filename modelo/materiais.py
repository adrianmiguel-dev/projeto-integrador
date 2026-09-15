from conexao.db_sqlite import db


class Materiais(db.Model):

    __bind_key__ = "materiais"

    __tablename__ = "materiais"

    macromateria = db.Column(
        db.Text,
        primary_key=True
    )

    material = db.Column(
        db.Text,
        primary_key=True
    )

    modalidade = db.Column(
        db.Text,
        primary_key=True
    )

    url = db.Column(
        db.Text,
        nullable=False
    )
