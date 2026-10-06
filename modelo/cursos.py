from conexao.db_sqlite import db


class Cursos(db.Model):
    
    __bind_key__ = "cursos_faculdades"

    ID_CURSO = db.Column(db.Integer, primary_key=True, autoincrement=True)
    GRAU_ACADEMICO = db.Column(db.String(50), nullable=False)
    AREA_CURSO = db.Column(db.String(50), nullable=False)
    NOME_CURSO = db.Column(db.String(50), nullable=False)
    ID_IES = db.Column(db.Integer, db.ForeignKey('ies.ID_IES'), nullable=False)

    ies = db.relationship('Ies', backref='cursos', lazy='joined')