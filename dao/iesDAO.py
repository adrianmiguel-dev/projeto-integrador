from conexao.db_sqlite import db
from modelo.ies import Ies


class IesDAO:

    @staticmethod
    def listar():
        return Ies.query.all()

    @staticmethod
    def buscar_por_id(id_ies):
        return Ies.query.filter_by(ID_IES=id_ies).first()

    @staticmethod
    def listar_estados():
        return [
            uf[0] for uf in
            Ies.query.with_entities(Ies.SG_UF_IES).distinct().order_by(Ies.SG_UF_IES).all()
        ]

    @staticmethod
    def listar_cidades_por_estado(estado):
        return [
            c[0] for c in
            Ies.query.with_entities(Ies.NO_MUNICIPIO_IES)
            .filter(Ies.SG_UF_IES == estado)
            .distinct()
            .order_by(Ies.NO_MUNICIPIO_IES)
            .all()
        ]