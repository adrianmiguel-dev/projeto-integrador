from modelo.livro import Livro


class LivroDAO:

    def listar_por_materias(self, materias, por_materia):
        """Livros das matérias escolhidas, no máximo `por_materia` de cada uma.
        Devolve uma lista de (matéria, [livros]) na ordem das matérias."""
        grupos = []
        for materia in materias:
            livros = (
                Livro.query.filter(Livro.macromateria == materia, Livro.ATIVO == 1)
                .order_by(Livro.ID_LIVRO)
                .limit(por_materia)
                .all()
            )
            if livros:
                grupos.append((materia, livros))
        return grupos

    def buscar_por_id(self, id_livro):
        """Acha o livro mesmo escondido (ATIVO = 0): quem já salvou continua vendo."""
        return Livro.query.filter_by(ID_LIVRO=id_livro).first()

    def buscar_por_ids(self, ids):
        """Livros salvos no perfil, em ordem de título."""
        if not ids:
            return []
        return (
            Livro.query.filter(Livro.ID_LIVRO.in_(list(ids)))
            .order_by(Livro.TITULO)
            .all()
        )

    def contar(self):
        """Quantos livros aparecem no site (entra na soma de materiais de estudo)."""
        return Livro.query.filter(Livro.ATIVO == 1).count()
