#!/usr/bin/env python3
"""
importar_dados.py  -  gera o banco do catálogo do S.E.A. (dados/catalogo.db)

dados/fonte/:
       MICRODADOS_ED_SUP_IES_2024.CSV        -> uma linha por faculdade (com ENDEREÇO)
       MICRODADOS_CADASTRO_CURSOS_2024.CSV   -> 720 mil linhas, mas só ~46 mil cursos

2. Grava faculdades e cursos em UM arquivo: dados/catalogo.db
   (usuários, materiais, favoritos etc. ficam em OUTRO arquivo, dados/app.db, criado por preparar_banco.py)
"""
import argparse
import csv
import os
import re
import sqlite3
import sys
import time
from datetime import datetime
from pathlib import Path

from palavras_chave import normalizar

PASTA_DADOS = Path(__file__).resolve().parent / "dados"
PASTA_FONTE = PASTA_DADOS / "fonte"

ARQ_IES = "MICRODADOS_ED_SUP_IES_2024.CSV"
ARQ_CURSOS = "MICRODADOS_CADASTRO_CURSOS_2024.CSV"

# Os CSVs do INEP não são UTF-8. Com outra codificação os acentos quebram.
CODIFICACAO = "cp1252"

REDE = {"1": "Pública", "2": "Privada"}

ORGANIZACAO = {
    "1": "Universidade",
    "2": "Centro Universitário",
    "3": "Faculdade",
    "4": "Instituto Federal",
    "5": "Cefet",
}

CATEGORIA = {
    "1": "Pública Federal",
    "2": "Pública Estadual",
    "3": "Pública Municipal",
    "4": "Privada com fins lucrativos",
    "5": "Privada sem fins lucrativos",
    "7": "Especial",
}

GRAU = {"1": "Bacharelado", "2": "Licenciatura", "3": "Tecnólogo"}
GRAU_VAZIO = "Área básica de ingresso"

# Colunas do CSV que o programa lê. Se o INEP mudar o nome de uma, o programa avisa.
COLUNAS_IES = [
    "CO_IES", "NO_IES", "SG_IES", "TP_REDE", "TP_ORGANIZACAO_ACADEMICA",
    "TP_CATEGORIA_ADMINISTRATIVA", "NO_REGIAO_IES", "NO_UF_IES", "SG_UF_IES",
    "NO_MUNICIPIO_IES", "DS_ENDERECO_IES", "DS_NUMERO_ENDERECO_IES",
    "DS_COMPLEMENTO_ENDERECO_IES", "NO_BAIRRO_IES", "NU_CEP_IES",
]

COLUNAS_CURSOS = [
    "CO_CURSO", "CO_IES", "NO_CURSO", "TP_DIMENSAO", "SG_UF", "NO_MUNICIPIO",
    "NO_CINE_AREA_GERAL", "NO_CINE_AREA_ESPECIFICA", "TP_GRAU_ACADEMICO",
    "QT_VG_TOTAL", "QT_INSCRITO_TOTAL", "QT_MAT", "QT_ING", "QT_CONC",
]

DDL = """
CREATE TABLE ies (
    ID_IES              INTEGER PRIMARY KEY,
    NOME_IES            TEXT NOT NULL,
    SG_IES              TEXT NOT NULL DEFAULT '',
    TP_REDE             TEXT NOT NULL,
    TP_ORG_ACADEMICA    TEXT NOT NULL,
    TP_CATEGORIA        TEXT NOT NULL,
    NO_REGIAO_IES       TEXT NOT NULL,
    NO_UF_IES           TEXT NOT NULL,
    SG_UF_IES           TEXT NOT NULL,
    NO_MUNICIPIO_IES    TEXT NOT NULL,
    DS_ENDERECO_IES     TEXT NOT NULL DEFAULT '',
    NU_ENDERECO_IES     TEXT NOT NULL DEFAULT '',
    DS_COMPLEMENTO_IES  TEXT NOT NULL DEFAULT '',
    NO_BAIRRO_IES       TEXT NOT NULL DEFAULT '',
    NU_CEP_IES          TEXT NOT NULL DEFAULT '',
    ENDERECO_COMPLETO   TEXT NOT NULL DEFAULT '',
    LATITUDE            REAL,
    LONGITUDE           REAL,
    NOME_BUSCA          TEXT NOT NULL
);

CREATE TABLE cursos (
    ID_CURSO            INTEGER PRIMARY KEY,
    ID_IES              INTEGER NOT NULL REFERENCES ies (ID_IES),
    NOME_CURSO          TEXT NOT NULL,
    AREA_CURSO          TEXT NOT NULL,
    AREA_ESPECIFICA     TEXT NOT NULL DEFAULT '',
    GRAU_ACADEMICO      TEXT NOT NULL,
    MODALIDADE          TEXT NOT NULL,
    SG_UF_CURSO         TEXT NOT NULL,
    NO_MUNICIPIO_CURSO  TEXT NOT NULL,
    QT_POLOS_EAD        INTEGER NOT NULL DEFAULT 0,
    QT_VAGAS            INTEGER NOT NULL DEFAULT 0,
    QT_INSCRITOS        INTEGER NOT NULL DEFAULT 0,
    QT_MATRICULADOS     INTEGER NOT NULL DEFAULT 0,
    QT_INGRESSANTES     INTEGER NOT NULL DEFAULT 0,
    QT_CONCLUINTES      INTEGER NOT NULL DEFAULT 0,
    NOME_BUSCA          TEXT NOT NULL
);

CREATE TABLE info_dados (
    chave TEXT PRIMARY KEY,
    valor TEXT NOT NULL
);

CREATE INDEX ix_cursos_area  ON cursos (AREA_CURSO);
CREATE INDEX ix_cursos_ies   ON cursos (ID_IES);
CREATE INDEX ix_cursos_local ON cursos (SG_UF_CURSO, NO_MUNICIPIO_CURSO);
CREATE INDEX ix_cursos_grau  ON cursos (GRAU_ACADEMICO);
CREATE INDEX ix_cursos_modal ON cursos (MODALIDADE);
CREATE INDEX ix_ies_rede     ON ies (TP_REDE);
CREATE INDEX ix_ies_local    ON ies (SG_UF_IES, NO_MUNICIPIO_IES);
"""

def inteiro(texto):
    if isinstance(texto, str) and texto.replace('.', '').replace('-', '').isdigit():
        return int(float(texto))
    elif isinstance(texto, (int, float)):
        return int(texto)
    else:
        return 0


def limpar(texto):
    if texto is None:
        return ""
    
    palavras = texto.split()

    texto_limpo = " ".join(palavras)
    
    return texto_limpo


PEQUENAS = {"a", "o", "as", "os", "de", "da", "do", "das", "dos", "e", "em", "na", "no", "nas", "nos", "para", "com", "por", "ao", "aos", "à", "às"}


def tem_vogal(palavra):
    for letra in palavra:
        if letra in "AEIOUÁÀÂÃÉÊÍÓÔÕÚ":
            return True
    return False


def parece_numero_romano(palavra):
    for letra in palavra:
        if letra not in "IVX":
            return False
    return True


def palavra_bonita(palavra, eh_primeira, siglas):
    minuscula = palavra.lower()

    # "de", "da", "e"... ficam em minúscula, menos no começo do nome
    if minuscula in PEQUENAS and not eh_primeira:
        return minuscula

    # siglas, números romanos e palavras sem vogal (FGV, PUC) continuam em maiúscula
    if palavra in siglas or parece_numero_romano(palavra) or not tem_vogal(palavra):
        return palavra

    return minuscula.capitalize()


def bonito(texto, siglas=()):
    texto = limpar(texto)

    # só mexe em textos TODO EM MAIÚSCULA; os outros já estão bons
    if texto == "" or texto != texto.upper() or texto == texto.lower():
        return texto

    resultado = ""
    palavra = ""
    eh_primeira = True

    for caractere in texto:
        if caractere.isalpha():
            palavra = palavra + caractere
        else:
            # chegou um espaço, hífen, parêntese...: a palavra acabou
            if palavra != "":
                resultado = resultado + palavra_bonita(palavra, eh_primeira, siglas)
                eh_primeira = False
                palavra = ""
            resultado = resultado + caractere

    # a última palavra do texto não tem nada depois dela
    if palavra != "":
        resultado = resultado + palavra_bonita(palavra, eh_primeira, siglas)

    return resultado


# Quantos cursos entram no banco de demonstração (o banco completo ignora isto)
PUBLICAS_POR_UF = 2
PRIVADAS_POR_UF = 1
CURSOS_POR_FACULDADE = 20
CURSOS_EAD = 100
MINIMO_POR_AREA = 30

ARQ_SAIDA = PASTA_DADOS / "catalogo.db"


def ajustar_curso(nome):
    # o INEP escreve "Arquitetura E Urbanismo"; aqui vira "Arquitetura e Urbanismo"
    palavras = limpar(nome).split(" ")
    resultado = []
    for posicao, palavra in enumerate(palavras):
        if posicao > 0 and palavra.lower() in PEQUENAS:
            resultado.append(palavra.lower())
        else:
            resultado.append(palavra)
    return " ".join(resultado)


def formatar_cep(cep):
    numeros = ""
    for caractere in (cep or ""):
        if caractere.isdigit():
            numeros = numeros + caractere

    if len(numeros) != 8:
        return ""
    return numeros[:5] + "-" + numeros[5:]


def montar_endereco(logradouro, numero, bairro, municipio, uf, cep):
    if numero.upper() in ("S/N", "SN", "S N"):
        numero = ""

    if municipio != "":
        cidade_uf = municipio + " - " + uf
    else:
        cidade_uf = uf

    partes = []
    for parte in [logradouro, numero, bairro, cidade_uf, cep, "Brasil"]:
        if parte != "":
            partes.append(parte)
    return ", ".join(partes)


def pegar(linha, pos, coluna):
    return linha[pos[coluna]]


def abrir_csv(caminho, colunas_obrigatorias):
    if not caminho.exists():
        sys.exit("ERRO: arquivo não encontrado: " + str(caminho) +
                 "\nColoque os CSVs do INEP na pasta " + str(PASTA_FONTE))

    arquivo = open(caminho, encoding=CODIFICACAO, newline="")
    leitor = csv.reader(arquivo, delimiter=";")
    cabecalho = next(leitor)

    # pos["NO_IES"] diz em qual posição da linha fica a coluna NO_IES
    pos = {}
    for numero, nome in enumerate(cabecalho):
        pos[nome] = numero

    faltando = []
    for coluna in colunas_obrigatorias:
        if coluna not in pos:
            faltando.append(coluna)
    if len(faltando) > 0:
        sys.exit("ERRO: " + caminho.name + " não tem as colunas " + str(faltando) +
                 "\nO INEP mudou o formato? Confira o dicionário de dados.")

    return arquivo, leitor, pos


def ler_ies(caminho):
    arquivo, leitor, pos = abrir_csv(caminho, COLUNAS_IES)
    faculdades = {}

    for linha in leitor:
        codigo = int(pegar(linha, pos, "CO_IES"))
        sigla = limpar(pegar(linha, pos, "SG_IES"))
        siglas = set()
        if sigla != "":
            siglas.add(sigla.upper())

        nome = bonito(pegar(linha, pos, "NO_IES"), siglas)
        municipio = bonito(pegar(linha, pos, "NO_MUNICIPIO_IES"))
        uf = limpar(pegar(linha, pos, "SG_UF_IES"))
        logradouro = bonito(pegar(linha, pos, "DS_ENDERECO_IES"))
        numero = limpar(pegar(linha, pos, "DS_NUMERO_ENDERECO_IES"))
        bairro = bonito(pegar(linha, pos, "NO_BAIRRO_IES"))
        cep = formatar_cep(pegar(linha, pos, "NU_CEP_IES"))

        faculdades[codigo] = {
            "ID_IES": codigo,
            "NOME_IES": nome,
            "SG_IES": sigla,
            "TP_REDE": REDE.get(pegar(linha, pos, "TP_REDE"), "Não informado"),
            "TP_ORG_ACADEMICA": ORGANIZACAO.get(pegar(linha, pos, "TP_ORGANIZACAO_ACADEMICA"), "Não informado"),
            "TP_CATEGORIA": CATEGORIA.get(pegar(linha, pos, "TP_CATEGORIA_ADMINISTRATIVA"), "Não informado"),
            "NO_REGIAO_IES": limpar(pegar(linha, pos, "NO_REGIAO_IES")),
            "NO_UF_IES": limpar(pegar(linha, pos, "NO_UF_IES")),
            "SG_UF_IES": uf,
            "NO_MUNICIPIO_IES": municipio,
            "DS_ENDERECO_IES": logradouro,
            "NU_ENDERECO_IES": numero,
            "DS_COMPLEMENTO_IES": bonito(pegar(linha, pos, "DS_COMPLEMENTO_ENDERECO_IES")),
            "NO_BAIRRO_IES": bairro,
            "NU_CEP_IES": cep,
            "ENDERECO_COMPLETO": montar_endereco(logradouro, numero, bairro, municipio, uf, cep),
            "LATITUDE": None,
            "LONGITUDE": None,
            "NOME_BUSCA": normalizar(nome + " " + sigla),
        }

    arquivo.close()
    return faculdades


def ler_cursos(caminho, faculdades):
    arquivo, leitor, pos = abrir_csv(caminho, COLUNAS_CURSOS)
    cursos = {}
    total_linhas = 0
    total_matriculas = 0

    for linha in leitor:
        total_linhas = total_linhas + 1
        if total_linhas % 100000 == 0:
            print("    " + str(total_linhas) + " linhas lidas...")

        codigo = int(pegar(linha, pos, "CO_CURSO"))

        # o mesmo curso aparece em várias linhas (uma por polo de EAD).
        # O registro é criado só na primeira vez que o curso aparece.
        if codigo not in cursos:
            codigo_grau = pegar(linha, pos, "TP_GRAU_ACADEMICO").strip()
            if codigo_grau == "":
                grau = GRAU_VAZIO
            else:
                grau = GRAU.get(codigo_grau, "Não informado")

            area = limpar(pegar(linha, pos, "NO_CINE_AREA_GERAL"))
            if area == "":
                area = "Não informado"

            cursos[codigo] = {
                "ID_CURSO": codigo,
                "ID_IES": int(pegar(linha, pos, "CO_IES")),
                "NOME_CURSO": ajustar_curso(pegar(linha, pos, "NO_CURSO")),
                "AREA_CURSO": area,
                "AREA_ESPECIFICA": limpar(pegar(linha, pos, "NO_CINE_AREA_ESPECIFICA")),
                "GRAU_ACADEMICO": grau,
                "presencial": False,
                "uf": "",
                "municipio": "",
                "QT_POLOS_EAD": 0,
                "QT_VAGAS": 0,
                "QT_INSCRITOS": 0,
                "QT_MATRICULADOS": 0,
                "QT_INGRESSANTES": 0,
                "QT_CONCLUINTES": 0,
            }

        curso = cursos[codigo]
        dimensao = pegar(linha, pos, "TP_DIMENSAO")

        if dimensao == "1":
            # presencial: esta linha diz onde o curso é oferecido
            curso["presencial"] = True
            curso["uf"] = limpar(pegar(linha, pos, "SG_UF"))
            curso["municipio"] = bonito(pegar(linha, pos, "NO_MUNICIPIO"))
        elif dimensao == "2":
            # EAD: cada linha é um polo
            curso["QT_POLOS_EAD"] += 1

        # as vagas ficam na linha da sede e as matrículas nas linhas dos polos,
        # por isso somar tudo não conta nada duas vezes
        matriculas = inteiro(pegar(linha, pos, "QT_MAT"))
        curso["QT_MATRICULADOS"] += matriculas
        total_matriculas += matriculas
        curso["QT_VAGAS"] += inteiro(pegar(linha, pos, "QT_VG_TOTAL"))
        curso["QT_INSCRITOS"] += inteiro(pegar(linha, pos, "QT_INSCRITO_TOTAL"))
        curso["QT_INGRESSANTES"] += inteiro(pegar(linha, pos, "QT_ING"))
        curso["QT_CONCLUINTES"] += inteiro(pegar(linha, pos, "QT_CONC"))

    arquivo.close()

    for curso in cursos.values():
        sede = faculdades.get(curso["ID_IES"])

        if curso["presencial"]:
            curso["MODALIDADE"] = "Presencial"
        else:
            curso["MODALIDADE"] = "EAD"

        # curso EAD não tem um local só: usa a cidade da sede da faculdade
        curso["SG_UF_CURSO"] = curso["uf"]
        curso["NO_MUNICIPIO_CURSO"] = curso["municipio"]
        if sede is not None:
            if curso["SG_UF_CURSO"] == "":
                curso["SG_UF_CURSO"] = sede["SG_UF_IES"]
            if curso["NO_MUNICIPIO_CURSO"] == "":
                curso["NO_MUNICIPIO_CURSO"] = sede["NO_MUNICIPIO_IES"]

    return cursos, total_linhas, total_matriculas


def ordem_curso(curso):
    return -curso["QT_MATRICULADOS"]


def ordem_faculdade(faculdade):
    return -faculdade["MATRICULAS_TOTAL"]


def escolher_amostra(cursos, faculdades):
    # soma as matrículas de cada faculdade e anota quais têm curso presencial
    for faculdade in faculdades.values():
        faculdade["MATRICULAS_TOTAL"] = 0

    com_presencial = set()
    for curso in cursos.values():
        faculdades[curso["ID_IES"]]["MATRICULAS_TOTAL"] += curso["QT_MATRICULADOS"]
        if curso["MODALIDADE"] == "Presencial":
            com_presencial.add(curso["ID_IES"])

    # em cada estado, as faculdades públicas e privadas com mais matrículas
    estados = set()
    for faculdade in faculdades.values():
        estados.add(faculdade["SG_UF_IES"])

    escolhidas = set()
    for estado in sorted(estados):
        for rede, quantas in [("Pública", PUBLICAS_POR_UF), ("Privada", PRIVADAS_POR_UF)]:
            candidatas = []
            for faculdade in faculdades.values():
                if (faculdade["SG_UF_IES"] == estado
                        and faculdade["TP_REDE"] == rede
                        and faculdade["ID_IES"] in com_presencial):
                    candidatas.append(faculdade)

            candidatas.sort(key=ordem_faculdade)
            for faculdade in candidatas[:quantas]:
                escolhidas.add(faculdade["ID_IES"])

    # de cada faculdade escolhida, os cursos presenciais com mais matrículas
    por_faculdade = {}
    for curso in cursos.values():
        if curso["ID_IES"] in escolhidas and curso["MODALIDADE"] == "Presencial":
            if curso["ID_IES"] not in por_faculdade:
                por_faculdade[curso["ID_IES"]] = []
            por_faculdade[curso["ID_IES"]].append(curso)

    selecionados = {}
    for lista in por_faculdade.values():
        lista.sort(key=ordem_curso)
        for curso in lista[:CURSOS_POR_FACULDADE]:
            selecionados[curso["ID_CURSO"]] = curso

    # alguns cursos EAD, os com mais matrículas
    cursos_ead = []
    for curso in cursos.values():
        if curso["MODALIDADE"] == "EAD":
            cursos_ead.append(curso)

    cursos_ead.sort(key=ordem_curso)
    for curso in cursos_ead[:CURSOS_EAD]:
        selecionados[curso["ID_CURSO"]] = curso

    # garante um mínimo de cursos em cada área, para o filtro de área nunca ficar vazio
    areas = set()
    for curso in cursos.values():
        areas.add(curso["AREA_CURSO"])

    for area in sorted(areas):
        ja_tem = 0
        for curso in selecionados.values():
            if curso["AREA_CURSO"] == area:
                ja_tem += 1

        if ja_tem < MINIMO_POR_AREA:
            candidatos = []
            for curso in cursos.values():
                if (curso["AREA_CURSO"] == area
                        and curso["ID_CURSO"] not in selecionados
                        and curso["MODALIDADE"] == "Presencial"):
                    candidatos.append(curso)

            candidatos.sort(key=ordem_curso)
            for curso in candidatos[:MINIMO_POR_AREA - ja_tem]:
                selecionados[curso["ID_CURSO"]] = curso

    return selecionados


def inserir(conexao, tabela, colunas, registros):
    marcas = ", ".join(["?"] * len(colunas))
    sql = "INSERT INTO " + tabela + " (" + ", ".join(colunas) + ") VALUES (" + marcas + ")"

    for registro in registros:
        valores = []
        for coluna in colunas:
            valores.append(registro[coluna])
        conexao.execute(sql, valores)


def gravar(destino, faculdades, cursos, info):
    # grava num arquivo temporário; só vira o definitivo se a conferência passar
    temporario = destino.with_suffix(".db.tmp")
    if temporario.exists():
        temporario.unlink()

    conexao = sqlite3.connect(temporario)
    conexao.executescript(DDL)
    conexao.execute("PRAGMA foreign_keys = ON")

    colunas_ies = [
        "ID_IES", "NOME_IES", "SG_IES", "TP_REDE", "TP_ORG_ACADEMICA", "TP_CATEGORIA",
        "NO_REGIAO_IES", "NO_UF_IES", "SG_UF_IES", "NO_MUNICIPIO_IES", "DS_ENDERECO_IES",
        "NU_ENDERECO_IES", "DS_COMPLEMENTO_IES", "NO_BAIRRO_IES", "NU_CEP_IES",
        "ENDERECO_COMPLETO", "LATITUDE", "LONGITUDE", "NOME_BUSCA",
    ]
    colunas_cursos = [
        "ID_CURSO", "ID_IES", "NOME_CURSO", "AREA_CURSO", "AREA_ESPECIFICA", "GRAU_ACADEMICO",
        "MODALIDADE", "SG_UF_CURSO", "NO_MUNICIPIO_CURSO", "QT_POLOS_EAD", "QT_VAGAS",
        "QT_INSCRITOS", "QT_MATRICULADOS", "QT_INGRESSANTES", "QT_CONCLUINTES", "NOME_BUSCA",
    ]

    # a busca do site procura no nome do curso, da faculdade e na sigla
    for curso in cursos.values():
        sede = faculdades[curso["ID_IES"]]
        curso["NOME_BUSCA"] = normalizar(curso["NOME_CURSO"] + " " + sede["NOME_IES"] + " " + sede["SG_IES"])

    inserir(conexao, "ies", colunas_ies, faculdades.values())
    inserir(conexao, "cursos", colunas_cursos, cursos.values())

    for chave, valor in info.items():
        conexao.execute("INSERT INTO info_dados VALUES (?, ?)", (chave, valor))

    conexao.commit()
    conexao.close()
    return temporario


def conferir(arquivo, completo, cursos_esperados, matriculas_esperadas):
    conexao = sqlite3.connect(arquivo)
    erros = []

    if conexao.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
        erros.append("o arquivo do banco está com defeito")

    if len(conexao.execute("PRAGMA foreign_key_check").fetchall()) > 0:
        erros.append("há cursos ligados a uma faculdade que não existe")

    # no banco completo, os totais têm que bater com os do CSV
    if completo:
        total_cursos = conexao.execute("SELECT COUNT(*) FROM cursos").fetchone()[0]
        if total_cursos != cursos_esperados:
            erros.append("cursos no banco (" + str(total_cursos) + ") diferente do CSV (" + str(cursos_esperados) + ")")

        total_matriculas = conexao.execute("SELECT SUM(QT_MATRICULADOS) FROM cursos").fetchone()[0]
        if total_matriculas != matriculas_esperadas:
            erros.append("matrículas no banco (" + str(total_matriculas) + ") diferente do CSV (" + str(matriculas_esperadas) + ")")

    conexao.close()
    return erros


def mostrar_resumo(arquivo):
    conexao = sqlite3.connect(arquivo)

    def contar(sql):
        return conexao.execute(sql).fetchone()[0]

    print("  faculdades: " + str(contar("SELECT COUNT(*) FROM ies")) +
          " | cursos: " + str(contar("SELECT COUNT(*) FROM cursos")) +
          " | UFs com cursos: " + str(contar("SELECT COUNT(DISTINCT SG_UF_CURSO) FROM cursos")))
    print("  faculdades sem CEP: " + str(contar("SELECT COUNT(*) FROM ies WHERE NU_CEP_IES = ''")) +
          " | sem sigla: " + str(contar("SELECT COUNT(*) FROM ies WHERE SG_IES = ''")))

    print("  por modalidade:")
    for modalidade, quantidade in conexao.execute("SELECT MODALIDADE, COUNT(*) FROM cursos GROUP BY 1"):
        print("    " + str(quantidade) + "  " + modalidade)

    print("  por área:")
    for area, quantidade in conexao.execute("SELECT AREA_CURSO, COUNT(*) FROM cursos GROUP BY 1 ORDER BY 2 DESC"):
        print("    " + str(quantidade) + "  " + area)

    conexao.close()


def principal():
    # python importar_dados.py              -> banco de demonstração
    # python importar_dados.py --completo   -> todos os cursos
    completo = "--completo" in sys.argv
    inicio = time.time()

    print("1/5 Lendo faculdades (com endereço)...")
    faculdades = ler_ies(PASTA_FONTE / ARQ_IES)
    print("    " + str(len(faculdades)) + " faculdades")

    print("2/5 Lendo cursos (leva cerca de 1 minuto)...")
    cursos, total_linhas, total_matriculas = ler_cursos(PASTA_FONTE / ARQ_CURSOS, faculdades)
    print("    " + str(total_linhas) + " linhas viraram " + str(len(cursos)) + " cursos")

    sem_faculdade = 0
    for curso in cursos.values():
        if curso["ID_IES"] not in faculdades:
            sem_faculdade += 1
    if sem_faculdade > 0:
        sys.exit("ERRO: " + str(sem_faculdade) + " cursos de faculdades que não estão no cadastro de IES")

    print("3/5 Escolhendo o que entra no banco...")
    if completo:
        escolhidos = cursos
    else:
        escolhidos = escolher_amostra(cursos, faculdades)

    codigos_ies = set()
    for curso in escolhidos.values():
        codigos_ies.add(curso["ID_IES"])

    faculdades_escolhidas = {}
    for codigo in sorted(codigos_ies):
        faculdades_escolhidas[codigo] = faculdades[codigo]

    cursos_escolhidos = {}
    for codigo in sorted(escolhidos):
        cursos_escolhidos[codigo] = escolhidos[codigo]

    print("    " + str(len(cursos_escolhidos)) + " cursos de " + str(len(faculdades_escolhidas)) + " faculdades")

    print("4/5 Gravando o banco...")
    if completo:
        modo = "completo"
    else:
        modo = "demonstracao"
    info = {
        "fonte": "INEP - Censo da Educação Superior",
        "ano_censo": "2024",
        "modo": modo,
        "gerado_em": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "linhas_csv_cursos": str(total_linhas),
    }
    ARQ_SAIDA.parent.mkdir(parents=True, exist_ok=True)
    temporario = gravar(ARQ_SAIDA, faculdades_escolhidas, cursos_escolhidos, info)

    print("5/5 Conferindo...")
    erros = conferir(temporario, completo, len(cursos), total_matriculas)
    if len(erros) > 0:
        temporario.unlink()
        sys.exit("FALHOU, o banco antigo foi mantido:\n - " + "\n - ".join(erros))

    try:
        os.replace(temporario, ARQ_SAIDA)
    except PermissionError:
        sys.exit("Não consegui trocar " + str(ARQ_SAIDA) + ". Feche o site (Flask) e rode de novo.\n" +
                 "O banco novo ficou em " + str(temporario))

    print("OK em " + str(round(time.time() - inicio)) + "s -> " + str(ARQ_SAIDA))
    mostrar_resumo(ARQ_SAIDA)


if __name__ == "__main__":
    principal()