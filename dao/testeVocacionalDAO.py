import json

from conexao.db_sqlite import db
from modelo.teste_vocacional import TesteVocacional


class TesteVocacionalDAO:

    def salvar(self, id_user, areas):
        """Guarda as áreas do resultado (lista de dicionários com id, nome e afinidade)."""
        teste = TesteVocacional(ID_USER=id_user, AREAS=json.dumps(areas, ensure_ascii=False))
        db.session.add(teste)
        db.session.commit()
        return teste

    def listar(self, id_user, limite):
        """Os últimos testes salvos, do mais novo para o mais antigo.
        Cada item vem como {"feito_em": "2026-11-20 12:00:00", "areas": [...]}."""
        testes = (
            TesteVocacional.query.filter_by(ID_USER=id_user)
            .order_by(TesteVocacional.ID_TESTE.desc())
            .limit(limite)
            .all()
        )
        lista = []
        for teste in testes:
            lista.append({"feito_em": teste.FEITO_EM, "areas": json.loads(teste.AREAS)})
        return lista

    def contar(self, id_user):
        return TesteVocacional.query.filter_by(ID_USER=id_user).count()
