from modelo.materiais import Materiais


class MateriaisDAO:
    
    def listar(self):
        return Materiais.query.all()

    def buscar(self, busca=None, macromateria=None, modalidade=None):
        query = Materiais.query

        if busca:
            query = query.filter(Materiais.material.ilike(f"%{busca}%"))

        if macromateria:
            if isinstance(macromateria, list):
                query = query.filter(Materiais.macromateria.in_(macromateria))
            else:
                query = query.filter(Materiais.macromateria == macromateria)

        if modalidade:
            query = query.filter(Materiais.modalidade == modalidade)

        return query.all()