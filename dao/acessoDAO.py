from conexao.db_sqlite import db
from modelo.acesso import Acesso


class AcessoDAO:

    def registrar(self, id_user, tipo, id_item):
        """Anota que o usuário abriu um curso (usado em "Vistos recentemente")."""
        db.session.add(Acesso(ID_USER=id_user, TIPO=tipo, ID_ITEM=id_item))
        db.session.commit()

    def ids_recentes(self, id_user, tipo, limite):
        """Ids dos últimos itens abertos, do mais novo para o mais antigo, sem repetir."""
        acessos = (
            Acesso.query.filter_by(ID_USER=id_user, TIPO=tipo)
            .order_by(Acesso.ID_ACESSO.desc())
            .limit(50)
            .all()
        )

        ids = []
        for acesso in acessos:
            if acesso.ID_ITEM not in ids:
                ids.append(acesso.ID_ITEM)
            if len(ids) == limite:
                break
        return ids
