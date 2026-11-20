from urllib.parse import quote_plus


from conexao.db_sqlite import db


def url_google_maps(consulta):
    """Link de busca do Google Maps. Não precisa de chave de API nem de cadastro."""
    return "https://www.google.com/maps/search/?api=1&query=" + quote_plus(consulta)


class Ies(db.Model):
    """Instituição de ensino superior (sede). Gerada por importar_dados.py."""

    __bind_key__ = "catalogo"
    __tablename__ = "ies"

    ID_IES = db.Column(db.Integer, primary_key=True)          # = CO_IES do INEP
    NOME_IES = db.Column(db.Text, nullable=False)
    SG_IES = db.Column(db.Text, nullable=False, default="")   # 459 IES não têm sigla
    TP_REDE = db.Column(db.Text, nullable=False)              # Pública / Privada
    TP_ORG_ACADEMICA = db.Column(db.Text, nullable=False)
    TP_CATEGORIA = db.Column(db.Text, nullable=False)
    NO_REGIAO_IES = db.Column(db.Text, nullable=False)
    NO_UF_IES = db.Column(db.Text, nullable=False)
    SG_UF_IES = db.Column(db.Text, nullable=False)
    NO_MUNICIPIO_IES = db.Column(db.Text, nullable=False)
    DS_ENDERECO_IES = db.Column(db.Text, nullable=False, default="")
    NU_ENDERECO_IES = db.Column(db.Text, nullable=False, default="")
    DS_COMPLEMENTO_IES = db.Column(db.Text, nullable=False, default="")
    NO_BAIRRO_IES = db.Column(db.Text, nullable=False, default="")
    NU_CEP_IES = db.Column(db.Text, nullable=False, default="")  # 26 IES sem CEP
    ENDERECO_COMPLETO = db.Column(db.Text, nullable=False, default="")
    LATITUDE = db.Column(db.Float)    # reservado: ainda não preenchido
    LONGITUDE = db.Column(db.Float)
    NOME_BUSCA = db.Column(db.Text, nullable=False)

    cursos = db.relationship("Cursos", back_populates="ies")

    @property
    def sigla_exibicao(self):
        """A sigla; se a instituição não tem (459 não têm), as iniciais do nome."""
        if self.SG_IES:
            return self.SG_IES
        ignorar = {"de", "da", "do", "das", "dos", "e", "em", "a", "o"}
        iniciais = ""
        for palavra in self.NOME_IES.split():
            if palavra.lower() not in ignorar and palavra[0].isalpha():
                iniciais += palavra[0].upper()
        return iniciais[:4]

    @property
    def maps_url(self):
        consulta = self.ENDERECO_COMPLETO or f"{self.NOME_IES}, {self.NO_MUNICIPIO_IES} - {self.SG_UF_IES}"
        return url_google_maps(consulta)
