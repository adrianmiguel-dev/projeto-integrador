from conexao.db_sqlite import db


class Materiais(db.Model):

    __bind_key__ = "app"
    __tablename__ = "materiais"

    # ID_MATERIAL é a chave estável (usada por favoritos/histórico no futuro).
    ID_MATERIAL = db.Column(db.Integer, primary_key=True, autoincrement=True)
    macromateria = db.Column(db.Text, nullable=False)
    material = db.Column(db.Text, nullable=False)
    modalidade = db.Column(db.Text, nullable=False)
    url = db.Column(db.Text, nullable=False)
    # o que é o material (migração 4): Curso, Videoaulas e exercícios ou Leitura
    TIPO = db.Column(db.Text)
    FONTE = db.Column(db.Text)
    DESCRICAO = db.Column(db.Text)
    # 0 = saiu do materiais.csv: some do site, mas continua no banco
    ATIVO = db.Column(db.Integer, nullable=False, default=1)