import csv
from pathlib import Path

from conexao.db_sqlite import db
from modelo.ies import Ies
from modelo.cursos import Cursos
from dao.cursosDAO import condicao_de_busca_em


RAIZ = Path(__file__).resolve().parent.parent
ARQ_SITES = RAIZ / "dados" / "sites_ies.csv"
PASTA_LOGOS = RAIZ / "static" / "uploads" / "ies"
EXTENSOES_LOGO = (".png", ".jpg", ".jpeg", ".webp", ".svg")


def ler_extras(arq_sites, pasta_logos):
    """Site e logo das instituições, que o INEP não fornece.

    Vêm de dados/sites_ies.csv (só as linhas com REVISADO = sim) e da pasta
    static/uploads/ies/, onde a logo baixada se chama <ID_IES>.png (ou .jpg, .svg...).
    Uma logo na pasta vale mais que o endereço da logo no CSV.
    Devolve {ID_IES: {"site": ..., "logo_url": ..., "logo_arquivo": ...}}.
    """
    extras = {}

    if arq_sites.exists():
        with open(arq_sites, encoding="utf-8", newline="") as arquivo:
            for linha in csv.DictReader(arquivo):
                if (linha.get("REVISADO") or "").strip().lower() != "sim":
                    continue
                id_ies = (linha.get("ID_IES") or "").strip()
                if not id_ies.isdigit():
                    continue
                extras[int(id_ies)] = {
                    "site": (linha.get("SITE") or "").strip(),
                    "logo_url": (linha.get("LOGO_URL") or "").strip(),
                    "logo_arquivo": "",
                }

    if pasta_logos.exists():
        for arquivo in pasta_logos.iterdir():
            if arquivo.stem.isdigit() and arquivo.suffix.lower() in EXTENSOES_LOGO:
                extra = extras.setdefault(int(arquivo.stem), {"site": "", "logo_url": ""})
                extra["logo_arquivo"] = "uploads/ies/" + arquivo.name

    return extras


class IesDAO:

    def __init__(self):
        # Lido uma vez, quando o site abre. Editou o CSV? Reinicie o site.
        self.extras = ler_extras(ARQ_SITES, PASTA_LOGOS)

    def extras_de(self, id_ies):
        return self.extras.get(id_ies, {})

    def listar(self):
        return Ies.query.all()

    def contar(self):
        return Ies.query.count()

    def buscar_por_id(self, id_ies):
        return Ies.query.filter_by(ID_IES=id_ies).first()

    def listar_estados(self):
        pesquisa = Ies.query.with_entities(Ies.SG_UF_IES).distinct().order_by(Ies.SG_UF_IES).all()

        return [uf[0] for uf in pesquisa]

    def listar_tipos(self):
        """Universidade, Centro Universitário, Faculdade, Instituto Federal, Cefet."""
        pesquisa = Ies.query.with_entities(Ies.TP_ORG_ACADEMICA).distinct().order_by(Ies.TP_ORG_ACADEMICA).all()
        return [tipo[0] for tipo in pesquisa]

    def listar_cidades_por_estado(self, estado):
        pesquisa = (
            Ies.query.with_entities(Ies.NO_MUNICIPIO_IES)
            .filter(Ies.SG_UF_IES == estado)
            .distinct()
            .order_by(Ies.NO_MUNICIPIO_IES)
            .all()
        )

        return [cidade[0] for cidade in pesquisa]

    def buscar(self, busca=None, estado=None, cidade=None, rede=None, tipo=None, pagina=1, por_pagina=24):
        """Instituições de uma página, com quantos cursos cada uma tem; as maiores primeiro.

        Devolve (lista de (instituição, quantidade de cursos), total de instituições encontradas).
        """
        query = Ies.query

        if busca:
            # NOME_BUSCA da instituição = "nome + sigla", sem acento
            query = query.filter(condicao_de_busca_em(Ies.NOME_BUSCA, busca))

        if estado:
            query = query.filter(Ies.SG_UF_IES == estado)

        if cidade:
            query = query.filter(Ies.NO_MUNICIPIO_IES == cidade)

        if rede:
            query = query.filter(Ies.TP_REDE == rede)

        if tipo:
            query = query.filter(Ies.TP_ORG_ACADEMICA == tipo)

        total = query.count()

        quantidade = db.func.count(Cursos.ID_CURSO)
        pesquisa = (
            query.join(Cursos, Cursos.ID_IES == Ies.ID_IES)
            .with_entities(Ies, quantidade)
            .group_by(Ies.ID_IES)
            .order_by(quantidade.desc(), Ies.NOME_IES)
            .offset((pagina - 1) * por_pagina)
            .limit(por_pagina)
            .all()
        )

        resultado = []
        for ies, qtd in pesquisa:
            resultado.append((ies, qtd))
        return resultado, total
