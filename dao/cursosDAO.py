from conexao.db_sqlite import db
from modelo.cursos import Cursos
from modelo.ies import Ies


class CursosDAO:

    @staticmethod
    def listar():
        return Cursos.query.all()

    @staticmethod
    def listar_areas():
        return [
            a[0] for a in
            Cursos.query.with_entities(Cursos.AREA_CURSO)
            .distinct()
            .order_by(Cursos.AREA_CURSO)
            .all()
        ]

    @staticmethod
    def buscar(
        busca=None,
        area=None,
        grau=None,
        estado=None,
        cidade=None,
        rede=None,
    ):
        query = Cursos.query

        if estado or cidade or rede:
            query = query.join(Ies, Cursos.ID_IES == Ies.ID_IES)

        if busca:
            query = query.filter(
                Cursos.NOME_CURSO.ilike(f"%{busca}%")
            )

        if area:
            if isinstance(area, list):
                query = query.filter(
                    Cursos.AREA_CURSO.in_(area)
                )
            else:
                query = query.filter(
                    Cursos.AREA_CURSO == area
                )

        if grau:
            query = query.filter(
                Cursos.GRAU_ACADEMICO == grau
            )

        if estado:
            query = query.filter(
                Ies.SG_UF_IES == estado
            )

        if cidade:
            query = query.filter(
                Ies.NO_MUNICIPIO_IES == cidade
            )

        if rede:
            query = query.filter(
                Ies.TP_REDE == rede
            )

        return query.all()