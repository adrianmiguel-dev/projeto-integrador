from conexao.db_sqlite import db
from modelo.favorito import Favorito


class FavoritoDAO:

    def ids_do_usuario(self, id_user, tipo):
        """Conjunto com os ids dos cursos (ou materiais) que o usuário salvou."""
        favoritos = Favorito.query.filter_by(ID_USER=id_user, TIPO=tipo).all()

        ids = set()
        for favorito in favoritos:
            ids.add(favorito.ID_ITEM)
        return ids

    def buscar(self, id_user, tipo, id_item):
        return Favorito.query.filter_by(ID_USER=id_user, TIPO=tipo, ID_ITEM=id_item).first()

    def alternar(self, id_user, tipo, id_item):
        """Salva se ainda não estava salvo; remove se já estava.
        Devolve True quando o item ficou salvo e False quando foi removido."""
        favorito = self.buscar(id_user, tipo, id_item)

        if favorito:
            db.session.delete(favorito)
            db.session.commit()
            return False

        db.session.add(Favorito(ID_USER=id_user, TIPO=tipo, ID_ITEM=id_item))
        db.session.commit()
        return True

    def recentes(self, id_user, limite):
        """Os últimos itens salvos pelo usuário, do mais novo para o mais antigo."""
        return (
            Favorito.query.filter_by(ID_USER=id_user)
            .order_by(Favorito.ID_FAVORITO.desc())
            .limit(limite)
            .all()
        )
