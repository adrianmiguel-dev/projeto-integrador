"""
Script de seed: popula o banco da aplicação (models Ies e Cursos, bind
"cursos_faculdades" -> cursos_faculdades_app.db) a partir de um único
arquivo sqlite de origem que tem as tabelas brutas do censo INEP
('faculdades' e 'cursos').

IMPORTANTE - LIMITAÇÃO DOS DADOS DE ORIGEM:
O arquivo do censo NÃO traz nome, sigla, endereço, cidade, UF, região
nem CEP das instituições - só códigos (CO_IES). Por isso este script usa
placeholders ("IES 417", "Não informado") nesses campos. Se você conseguir
o cadastro oficial de IES do INEP (com nome/endereço reais por CO_IES),
troque a função `montar_ies()` para ler de lá em vez de gerar o placeholder.

O campo GRAU_ACADEMICO também não existe nos dados de origem - fica como
"Não informado" até você ter essa coluna na fonte.

Como rodar (na raiz do projeto, com o venv ativado):
    python seed_dados.py caminho/para/cursos_faculdades.db
"""

import sys
import sqlite3

from utils import estrutura
from modelo.ies import Ies
from modelo.cursos import Cursos
from conexao.db_sqlite import db


# --- Tabelas de tradução dos códigos do INEP para texto -------------------

TP_REDE = {
    1: "publica",
    2: "privada",
}

TP_ORGANIZACAO_ACADEMICA = {
    1: "Universidade",
    2: "Centro Universitário",
    3: "Faculdade",
    4: "Instituto Federal",
    5: "Cefet",
}

TP_MODALIDADE_ENSINO = {
    1: "presencial",
    2: "ead",
}


def montar_ies(row_faculdade):
    """
    row_faculdade: tupla (NU_ANO_CENSO, CO_IES, TP_ORGANIZACAO_ACADEMICA,
                           TP_REDE, TP_CATEGORIA_ADMINISTRATIVA,
                           IN_COMUNITARIA, IN_CONFESSIONAL)
    """
    (nu_ano_censo, co_ies, tp_org, tp_rede,     
     tp_categoria, in_comunitaria, in_confessional) = row_faculdade

    return Ies(
        ID_IES=co_ies,  # usa o próprio código do censo como PK
        NOME_IES=f"IES {co_ies}",              # TODO: substituir por nome real
        SG_IES=f"IES{co_ies}",                 # TODO: substituir por sigla real
        TP_REDE=TP_REDE.get(tp_rede, "Não informado"),
        TP_ORG_ACADEMICA=TP_ORGANIZACAO_ACADEMICA.get(tp_org, "Não informado"),
        NO_REGIAO_IES="Não informado",         # TODO
        NO_UF_IES="Não informado",             # TODO
        SG_UF_IES="Não informado",             # TODO
        NO_MUNICIPIO_IES="Não informado",      # TODO
        DS_ENDERECO_IES="Não informado",       # TODO
        NU_CEP_IES="00000-000",                # TODO
    )


def montar_curso(row_curso, ies_ids_validos):
    co_curso, co_ies, no_curso, no_cine_area_geral, tp_modalidade = row_curso

    if co_ies not in ies_ids_validos:
        return None  # curso de uma IES que não veio no arquivo - pula

    return Cursos(
        GRAU_ACADEMICO="Não informado",  # TODO: fonte não traz essa coluna
        AREA_CURSO=no_cine_area_geral or "Não informado",
        NOME_CURSO=no_curso,
        ID_IES=co_ies,
    )


def main(path_origem, limite_cursos=None):
    app, *_ = estrutura()   

    with app.app_context():
        # zera as tabelas antes de popular de novo (evita duplicar em re-execuções)
        Cursos.query.delete()
        Ies.query.delete()
        db.session.commit()

        con = sqlite3.connect(path_origem)
        cur = con.cursor()

        # --- Popula IES ---
        cur.execute("""
            SELECT NU_ANO_CENSO, CO_IES, TP_ORGANIZACAO_ACADEMICA, TP_REDE,
                   TP_CATEGORIA_ADMINISTRATIVA, IN_COMUNITARIA, IN_CONFESSIONAL
            FROM faculdades
        """)
        linhas_fac = cur.fetchall()

        ies_ids_validos = set()
        for row in linhas_fac:
            co_ies = row[1]
            if co_ies in ies_ids_validos:
                continue
            ies_ids_validos.add(co_ies)
            db.session.add(montar_ies(row))

        db.session.commit()
        print(f"IES inseridas: {len(ies_ids_validos)}")

        # --- Popula Cursos ---
        query = """
            SELECT CO_CURSO, CO_IES, NO_CURSO, NO_CINE_AREA_GERAL, TP_MODALIDADE_ENSINO
            FROM cursos
        """
        if limite_cursos:
            query += f" LIMIT {int(limite_cursos)}"
        cur.execute(query)

        total_inserido = 0
        while True:
            lote = cur.fetchmany(500)
            if not lote:
                break
            for row in lote:
                curso = montar_curso(row, ies_ids_validos)
                if curso is not None:
                    db.session.add(curso)
                    total_inserido += 1
            db.session.commit()

        con.close()
        print(f"Cursos inseridos: {total_inserido}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python seed_dados.py <cursos_faculdades.db> [limite_cursos]")
        sys.exit(1)

    caminho_origem = sys.argv[1]
    limite = int(sys.argv[2]) if len(sys.argv) > 2 else None

    main(caminho_origem, limite)