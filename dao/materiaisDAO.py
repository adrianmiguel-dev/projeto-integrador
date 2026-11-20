from modelo.materiais import Materiais


class MateriaisDAO:
    
    def listar(self):
        return Materiais.query.all()

    def contar(self):
        return Materiais.query.count()

    def listar_materias(self):
        pesquisa = (
            Materiais.query.with_entities(Materiais.macromateria)
            .distinct()
            .order_by(Materiais.macromateria)
            .all()
        )
        return [m[0] for m in pesquisa]

    def buscar_por_id(self, id_material):
        return Materiais.query.filter_by(ID_MATERIAL=id_material).first()

    def buscar_por_ids(self, ids):
        if not ids:
            return []
        return Materiais.query.filter(Materiais.ID_MATERIAL.in_(ids)).order_by(Materiais.material).all()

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