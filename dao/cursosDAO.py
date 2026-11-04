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

    # Estado e cidade são do LOCAL DO CURSO (em ~20% dos cursos presenciais isso
    # é diferente da cidade da sede da faculdade).
    @staticmethod
    def listar_estados():
        return [
            uf[0] for uf in
            Cursos.query.with_entities(Cursos.SG_UF_CURSO)
            .distinct()
            .order_by(Cursos.SG_UF_CURSO)
            .all()
        ]

    @staticmethod
    def listar_cidades_por_estado(estado):
        return [
            c[0] for c in
            Cursos.query.with_entities(Cursos.NO_MUNICIPIO_CURSO)
            .filter(Cursos.SG_UF_CURSO == estado)
            .distinct()
            .order_by(Cursos.NO_MUNICIPIO_CURSO)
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
        modalidade=None
    ):
        query = Cursos.query

        if rede:
            query = query.join(Ies, Cursos.ID_IES == Ies.ID_IES)
            query = query.filter(Ies.TP_REDE == rede)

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

        if modalidade:
            query = query.filter(
                Cursos.MODALIDADE == modalidade
            )

        if estado:
            query = query.filter(
                Cursos.SG_UF_CURSO == estado
            )

        if cidade:
            query = query.filter(
                Cursos.NO_MUNICIPIO_CURSO == cidade
            )

        return query.order_by(Cursos.NOME_CURSO, Cursos.ID_CURSO).all()
