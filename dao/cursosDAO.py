from conexao.db_sqlite import db
from modelo.cursos import Cursos
from modelo.ies import Ies
from palavras_chave import termos_da_busca, normalizar


def condicao_de_busca_em(coluna, busca):
    """Filtro de texto feito pelo banco, com a mesma regra de palavras_chave.corresponde().

    A coluna (NOME_BUSCA) já guarda o texto sem acento e em minúsculas. Com um espaço
    em cada ponta, toda palavra fica entre espaços e dá para procurar palavra inteira
    ("% ti %") ou começo de palavra ("% comput%").
    """
    texto = db.literal(" ").concat(coluna).concat(" ")

    alternativas = []
    for palavras in termos_da_busca(busca):
        exigidas = []
        for palavra in palavras:
            if len(palavra) < 3:
                exigidas.append(texto.like("% " + palavra + " %"))
            else:
                exigidas.append(texto.like("% " + palavra + "%"))
        alternativas.append(db.and_(*exigidas))

    if not alternativas:
        return db.false()
    return db.or_(*alternativas)


class CursosDAO:

    def listar(self):
        return Cursos.query.all()

    def buscar_por_ids(self, ids):
        if not ids:
            return []
        return Cursos.query.filter(Cursos.ID_CURSO.in_(ids)).order_by(Cursos.NOME_CURSO).all()

    def contar(self):
        return Cursos.query.count()

    def contar_por_area(self, id_ies=None, busca=None, grau=None, modalidade=None, estado=None, cidade=None):
        """Lista de (área, quantidade de cursos), em ordem alfabética. Com id_ies, só daquela instituição.

        Os outros filtros fazem os números acompanharem o que a pessoa escolheu
        (ex.: só os cursos daquela cidade). A área não entra: é ela que está sendo contada.
        """
        query = Cursos.query
        if id_ies is not None:
            query = query.filter(Cursos.ID_IES == id_ies)
        if busca and id_ies is not None:
            query = query.filter(self.condicao_de_busca_na_ies(busca, id_ies))
        elif busca:
            query = query.filter(self.condicao_de_busca(busca))
        if grau:
            query = query.filter(Cursos.GRAU_ACADEMICO == grau)
        if modalidade:
            query = query.filter(Cursos.MODALIDADE == modalidade)
        if estado:
            query = query.filter(Cursos.SG_UF_CURSO == estado)
        if cidade:
            query = query.filter(Cursos.NO_MUNICIPIO_CURSO == cidade)
        pesquisa = (
            query.with_entities(Cursos.AREA_CURSO, db.func.count(Cursos.ID_CURSO))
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

    def resumo_por_area(self, area):
        """Cada curso diferente da área: (subárea, nome, quantas vezes é ofertado)."""
        return (
            Cursos.query.with_entities(
                Cursos.AREA_ESPECIFICA,
                Cursos.NOME_CURSO,
                db.func.count(Cursos.ID_CURSO),
            )
            .filter(Cursos.AREA_CURSO == area)
            .group_by(Cursos.AREA_ESPECIFICA, Cursos.NOME_CURSO)
            .all()
        )

    def listar_locais_da_ies(self, id_ies):
        """Cidades onde a instituição oferece cursos: lista de (UF, cidade), em ordem."""
        pesquisa = (
            Cursos.query.with_entities(Cursos.SG_UF_CURSO, Cursos.NO_MUNICIPIO_CURSO)
            .filter(Cursos.ID_IES == id_ies)
            .distinct()
            .order_by(Cursos.SG_UF_CURSO, Cursos.NO_MUNICIPIO_CURSO)
            .all()
        )
        return [(uf, cidade) for uf, cidade in pesquisa]

    def ofertas_do_curso(self, area, nome, limite=10):
        """Ofertas de um curso na área: presenciais primeiro, depois as mais procuradas.

        No EAD o INEP soma os inscritos de todos os polos, então um curso a distância
        pareceria sempre o mais procurado; por isso o presencial vem antes.
        """
        return (
            Cursos.query.filter(Cursos.AREA_CURSO == area, Cursos.NOME_CURSO == nome)
            .order_by(Cursos.MODALIDADE == "EAD", Cursos.QT_INSCRITOS.desc(), Cursos.ID_CURSO)
            .limit(limite)
            .all()
        )

    def instituicoes_do_curso(self, nome, fora_ies, pagina=1, por_pagina=24):
        """Instituições que oferecem um curso com este nome exato, cada uma uma vez só,
        sem a instituição fora_ies (a que a pessoa já está vendo).

        Devolve ([(ies, ofertas, cidades, estados, cidade, uf)], total). cidade e uf só
        servem quando a instituição oferece o curso numa cidade só. Quem tem mais
        ofertas vem primeiro.
        """
        # mesmo jeito do iesDAO.buscar: parte da instituição e junta os cursos dela
        query = (
            Ies.query.join(Cursos, Cursos.ID_IES == Ies.ID_IES)
            .filter(Cursos.NOME_CURSO == nome, Ies.ID_IES != fora_ies)
        )
        total = query.with_entities(Ies.ID_IES).distinct().count()

        ofertas = db.func.count(Cursos.ID_CURSO)
        # "UF/Cidade": há cidades com o mesmo nome em estados diferentes
        local = Cursos.SG_UF_CURSO + "/" + Cursos.NO_MUNICIPIO_CURSO
        pesquisa = (
            query.with_entities(
                Ies,
                ofertas,
                db.func.count(db.distinct(local)),
                db.func.count(db.distinct(Cursos.SG_UF_CURSO)),
                db.func.min(Cursos.NO_MUNICIPIO_CURSO),
                db.func.min(Cursos.SG_UF_CURSO),
            )
            .group_by(Ies.ID_IES)
            .order_by(ofertas.desc(), Ies.NOME_IES)
            .offset((pagina - 1) * por_pagina)
            .limit(por_pagina)
            .all()
        )
        return [tuple(linha) for linha in pesquisa], total

    def condicao_de_busca(self, busca):
        """NOME_BUSCA do curso = "nome do curso + faculdade + sigla"."""
        return condicao_de_busca_em(Cursos.NOME_BUSCA, busca)

    def condicao_de_busca_na_ies(self, busca, id_ies):
        """Busca dentro de uma instituição: olha só o nome do curso.

        O NOME_BUSCA termina com " nome da instituição sigla". Aqui esse final é cortado;
        senão, buscar "tecnologia" na Faculdade de Tecnologia trazia todos os cursos dela.
        """
        ies = Ies.query.filter(Ies.ID_IES == id_ies).first()
        if ies is None:
            return self.condicao_de_busca(busca)
        final = " " + normalizar(ies.NOME_IES + " " + (ies.SG_IES or ""))
        so_o_curso = db.func.substr(Cursos.NOME_BUSCA, 1, db.func.length(Cursos.NOME_BUSCA) - len(final))
        return condicao_de_busca_em(so_o_curso, busca)

    def buscar(
        self,
        busca=None,
        area=None,
        grau=None,
        estado=None,
        cidade=None,
        rede=None,
        modalidade=None,
        id_ies=None,
        fora_da_busca=None,
        pagina=None,
        por_pagina=24
    ):
        query = Cursos.query

        if rede:
            query = query.join(Ies, Cursos.ID_IES == Ies.ID_IES)
            query = query.filter(Ies.TP_REDE == rede)

        if busca and id_ies is not None:
            query = query.filter(self.condicao_de_busca_na_ies(busca, id_ies))
        elif busca:
            query = query.filter(self.condicao_de_busca(busca))

        # usado nos "cursos relacionados": tira quem já apareceu no resultado da busca
        if fora_da_busca:
            query = query.filter(db.not_(self.condicao_de_busca(fora_da_busca)))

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

        if id_ies is not None:
            query = query.filter(Cursos.ID_IES == id_ies)

        termos = termos_da_busca(busca)
        if termos:
            # Quanto mais no começo a palavra aparece, mais acima o curso fica. Como NOME_BUSCA
            # começa pelo nome do curso, quem tem a palavra no nome vem antes de quem só a tem
            # no nome da faculdade. Posição 0 = não tem essa palavra (casou por outro termo).
            posicao = db.func.instr(db.literal(" ").concat(Cursos.NOME_BUSCA), " " + termos[0][0])
            ordenada = query.order_by(posicao == 0, posicao, Cursos.NOME_CURSO, Cursos.ID_CURSO)
        else:
            ordenada = query.order_by(Cursos.NOME_CURSO, Cursos.ID_CURSO)

        # Sem página: devolve tudo.
        if pagina is None:
            return ordenada.all()

        # Com página: conta o total e pede ao banco só os cursos daquela página.
        total = query.count()
        total_ies = query.with_entities(Cursos.ID_IES).distinct().count()
        inicio = (pagina - 1) * por_pagina
        cursos = ordenada.offset(inicio).limit(por_pagina).all()
        return cursos, total, total_ies

    def buscar_por_id(self, id_curso):
        return Cursos.query.filter_by(ID_CURSO=id_curso).first()