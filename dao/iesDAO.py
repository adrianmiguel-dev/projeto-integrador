from conexao.db_sqlite import db
from modelo.ies import Ies


class IesDAO:

    def listar(self):
        return Ies.query.all()

    def contar(self):
        return Ies.query.count()

    def buscar_por_id(self, id_ies):
        return Ies.query.filter_by(ID_IES=id_ies).first()

    def listar_estados(self):
        pesquisa = Ies.query.with_entities(Ies.SG_UF_IES).distinct().order_by(Ies.SG_UF_IES).all()
        
        return [uf[0] for uf in pesquisa]

    def listar_cidades_por_estado(self, estado):
        pesquisa = (
            Ies.query.with_entities(Ies.NO_MUNICIPIO_IES)
            .filter(Ies.SG_UF_IES == estado)
            .distinct()
            .order_by(Ies.NO_MUNICIPIO_IES)
            .all()
        )

        return [cidade[0] for cidade in pesquisa]   