from modelo.materiais import Materiais


class MateriaisDAO:
    
    def _ativos(self):
        # só o que está no materiais.csv (ATIVO = 1) aparece no site
        return Materiais.query.filter(Materiais.ATIVO == 1)

    def listar(self):
        return self._ativos().all()

    def contar(self):
        return self._ativos().count()

    def listar_tipos(self):
        pesquisa = (
            self._ativos().with_entities(Materiais.TIPO)
            .filter(Materiais.TIPO.isnot(None))
            .distinct()
            .order_by(Materiais.TIPO)
            .all()
        )
        return [t[0] for t in pesquisa]

    def listar_materias(self):
        pesquisa = (
            self._ativos().with_entities(Materiais.macromateria)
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

    def buscar(self, busca=None, macromateria=None, modalidade=None, tipo=None):
        query = self._ativos()

        if busca:
            query = query.filter(Materiais.material.ilike(f"%{busca}%"))

        if macromateria:
            if isinstance(macromateria, list):
                query = query.filter(Materiais.macromateria.in_(macromateria))
            else:
                query = query.filter(Materiais.macromateria == macromateria)

        if modalidade:
            query = query.filter(Materiais.modalidade == modalidade)

        if tipo:
            # aceita um tipo ("Curso") ou uma lista (["Curso", "Leitura"])
            tipos = [tipo] if isinstance(tipo, str) else list(tipo)
            query = query.filter(Materiais.TIPO.in_(tipos))

        return query.all()