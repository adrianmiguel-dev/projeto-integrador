from conexao.db_sqlite import db
from modelo.ies import url_google_maps
from urllib.parse import quote_plus
import re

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

    ies = db.relationship("Ies", back_populates="cursos", lazy="joined")

    @property
    def nome_exibicao(self):
        """Nome sem o prefixo "Abi" que o INEP usa em Área Básica de Ingresso.

        "Abi - Educação Física" vira "Educação Física"; o grau do curso já informa
        que é área básica de ingresso. O nome original continua no banco e na busca.
        """
        return re.sub(r"^abi\s*-?\s*", "", self.NOME_CURSO, flags=re.IGNORECASE)

    @property
    def busca_mapa(self):
        ies = self.ies
        if self.NO_MUNICIPIO_CURSO == ies.NO_MUNICIPIO_IES and self.SG_UF_CURSO == ies.SG_UF_IES and ies.ENDERECO_COMPLETO:
            busca = ies.ENDERECO_COMPLETO
        else:
            busca = f"{ies.NOME_IES}, {self.NO_MUNICIPIO_CURSO} - {self.SG_UF_CURSO}"
        return busca

    @property
    def maps_url(self):
        return url_google_maps(self.busca_mapa)

    @property
    def maps_embed_url(self):
        return "https://maps.google.com/maps?q=" + quote_plus(self.busca_mapa) + "&hl=pt-BR&z=15&output=embed"
