from conexao.db_sqlite import db


class Usuario(db.Model):

    __bind_key__ = "usuarios"

    ID_USER = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    NOME_USER = db.Column(
        db.String(50),
        nullable=False
    )

    EMAIL_USER = db.Column(
        db.String(100),
        nullable=False,
        unique=True
    )

    SEN_USER = db.Column(
        db.String(255),
        nullable=False
    )