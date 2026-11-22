from conexao.db_sqlite import db


class Livro(db.Model):
    """Livro indicado para uma matéria (vem do Google Books, ver importar_livros.py)."""

    __bind_key__ = "app"
    __tablename__ = "livros"

    ID_LIVRO = db.Column(db.Integer, primary_key=True)
    macromateria = db.Column(db.Text, nullable=False)
    GOOGLE_ID = db.Column(db.Text, nullable=False)
    TITULO = db.Column(db.Text, nullable=False)
    AUTORES = db.Column(db.Text)
    EDITORA = db.Column(db.Text)
    ANO = db.Column(db.Text)
    DESCRICAO = db.Column(db.Text)
    CAPA_URL = db.Column(db.Text)
    LINK = db.Column(db.Text, nullable=False)
    # 0 = escondido (por exemplo, livro fora do tema): some do site
    ATIVO = db.Column(db.Integer, nullable=False, default=1)
