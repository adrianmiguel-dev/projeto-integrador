from conexao.db_sqlite import db
from modelo.cursos import Cursos
from modelo.ies import Ies


class CursosDAO:

    def listar(self):
        return Cursos.query.all()

    def buscar_por_ids(self, ids):
        if not ids:
            return []
        return Cursos.query.filter(Cursos.ID_CURSO.in_(ids)).order_by(Cursos.NOME_CURSO).all()

    def contar(self):
        return Cursos.query.count()

    def contar_por_area(self):
        """Lista de (área, quantidade de cursos), em ordem alfabética."""
        pesquisa = (
            Cursos.query.with_entities(Cursos.AREA_CURSO, db.func.count(Cursos.ID_CURSO))
            .group_by(Cursos.AREA_CURSO)
            .order_by(Cursos.AREA_CURSO)
            .all()
        )
        return [(area, quantidade) for area, quantidade in pesquisa]

    def listar_areas(self):
        pesquisa = (
            Cursos.query.with_entities(Cursos.AREA_CURSO)
            .distinct()
            .order_by(Cursos.AREA_CURSO)
            .all()
        )
        return [a[0] for a in pesquisa]

    def listar_estados(self):
        pesquisa = (
            Cursos.query.with_entities(Cursos.SG_UF_CURSO)
            .distinct()
            .order_by(Cursos.SG_UF_CURSO)
            .all()
        )
        return [uf[0] for uf in pesquisa]

    def listar_cidades_por_estado(self, estado):
        pesquisa = (
            Cursos.query.with_entities(Cursos.NO_MUNICIPIO_CURSO)
            .filter(Cursos.SG_UF_CURSO == estado)
            .distinct()
            .order_by(Cursos.NO_MUNICIPIO_CURSO)
            .all()
        )
        return [c[0] for c in pesquisa]

    def buscar(
        self,
        busca=None,
        area=None,
        grau=None,
        estado=None,
        cidade=None,
        rede=None,
        modalidade=None,
        pagina=None,
        por_pagina=24
    ):
        query = Cursos.query

        if rede:
            query = query.join(Ies, Cursos.ID_IES == Ies.ID_IES)
            query = query.filter(Ies.TP_REDE == rede)

        if busca:
            query = query.filter(Cursos.NOME_CURSO.ilike(f"%{busca}%"))

        if area:
            if isinstance(area, list):
                query = query.filter(Cursos.AREA_CURSO.in_(area))
            else:
                query = query.filter(Cursos.AREA_CURSO == area)

        if grau:
            query = query.filter(Cursos.GRAU_ACADEMICO == grau)

        if modalidade:
            query = query.filter(Cursos.MODALIDADE == modalidade)

        if estado:
            query = query.filter(Cursos.SG_UF_CURSO == estado)

        if cidade:
            query = query.filter(Cursos.NO_MUNICIPIO_CURSO == cidade)

        query = query.order_by(Cursos.NOME_CURSO, Cursos.ID_CURSO)

        # Sem página: devolve tudo (usado na pesquisa e no teste vocacional).
        if pagina is None:
            return query.all()

        # Com página: conta o total e pede ao banco só os cursos daquela página.
        total = query.count()
        total_ies = query.with_entities(Cursos.ID_IES).distinct().count()
        inicio = (pagina - 1) * por_pagina
        cursos = query.offset(inicio).limit(por_pagina).all()
        return cursos, total, total_ies
    
    def buscar_por_id(self, id_curso):
        return Cursos.query.filter_by(ID_CURSO=id_curso).first()