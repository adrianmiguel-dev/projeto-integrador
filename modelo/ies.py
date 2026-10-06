from conexao.db_sqlite import db


class Ies(db.Model):
    
    __bind_key__ = "cursos_faculdades"

    ID_IES = db.Column(db.Integer, primary_key=True, autoincrement=True)
    NOME_IES = db.Column(db.String(50), nullable=False)
    SG_IES = db.Column(db.String(10), nullable=False)
    TP_REDE = db.Column(db.String(20), nullable=False)
    TP_ORG_ACADEMICA = db.Column(db.String(20), nullable=False)
    NO_REGIAO_IES = db.Column(db.String(50), nullable=False)
    NO_UF_IES = db.Column(db.String(50), nullable=False)
    SG_UF_IES = db.Column(db.String(50), nullable=False)
    NO_MUNICIPIO_IES = db.Column(db.String(50), nullable=False)
    DS_ENDERECO_IES = db.Column(db.String(50), nullable=False)
    NU_CEP_IES = db.Column(db.String(50), nullable=False)