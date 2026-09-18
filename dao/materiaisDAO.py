from modelo.materiais import Materiais


class MateriaisDAO:

    @staticmethod
    def listar():
        return Materiais.query.all()

    @staticmethod
    def buscar(
        busca=None,
        macromateria=None,
        modalidade=None
    ):
        query = Materiais.query

        if busca:
            query = query.filter(
                Materiais.material.ilike(f"%{busca}%")
            )

        if macromateria:
            if isinstance(macromateria, list):
                query = query.filter(
                    Materiais.macromateria.in_(macromateria)
                )
            else:
                query = query.filter(
                    Materiais.macromateria == macromateria
                )

        if modalidade:
            query = query.filter(
                Materiais.modalidade == modalidade
            )

        return query.all()