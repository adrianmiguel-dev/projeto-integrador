from conexao.db_sqlite import db
from modelo.ies import url_google_maps


class Cursos(db.Model):
    """Um curso (um registro por CO_CURSO do INEP). Gerada por importar_dados.py."""

    __bind_key__ = "catalogo"
    __tablename__ = "cursos"

    ID_CURSO = db.Column(db.Integer, primary_key=True)        # = CO_CURSO do INEP
    ID_IES = db.Column(db.Integer, db.ForeignKey("ies.ID_IES"), nullable=False)
    NOME_CURSO = db.Column(db.Text, nullable=False)
    AREA_CURSO = db.Column(db.Text, nullable=False)
    AREA_ESPECIFICA = db.Column(db.Text, nullable=False, default="")
    GRAU_ACADEMICO = db.Column(db.Text, nullable=False)       # Bacharelado / Licenciatura / Tecnólogo / Área básica de ingresso
    MODALIDADE = db.Column(db.Text, nullable=False)           # Presencial / EAD
    SG_UF_CURSO = db.Column(db.Text, nullable=False)          # onde o curso é oferecido (pode ser != sede)
    NO_MUNICIPIO_CURSO = db.Column(db.Text, nullable=False)
    QT_POLOS_EAD = db.Column(db.Integer, nullable=False, default=0)
    QT_VAGAS = db.Column(db.Integer, nullable=False, default=0)
    QT_INSCRITOS = db.Column(db.Integer, nullable=False, default=0)
    QT_MATRICULADOS = db.Column(db.Integer, nullable=False, default=0)
    QT_INGRESSANTES = db.Column(db.Integer, nullable=False, default=0)
    QT_CONCLUINTES = db.Column(db.Integer, nullable=False, default=0)
    NOME_BUSCA = db.Column(db.Text, nullable=False)

    ies = db.relationship("Ies", backref="cursos", lazy="joined")

    @property
    def maps_url(self):
        """Mapa do local do curso: endereço da sede se o curso é na cidade da sede;
        senão, busca pelo nome da faculdade na cidade do curso (o INEP só traz o
        endereço da sede)."""
        ies = self.ies
        na_sede = (self.NO_MUNICIPIO_CURSO == ies.NO_MUNICIPIO_IES
                   and self.SG_UF_CURSO == ies.SG_UF_IES)
        if na_sede and ies.ENDERECO_COMPLETO:
            return url_google_maps(ies.ENDERECO_COMPLETO)
        return url_google_maps(f"{ies.NOME_IES}, {self.NO_MUNICIPIO_CURSO} - {self.SG_UF_CURSO}")
