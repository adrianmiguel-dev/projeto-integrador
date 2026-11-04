#!/usr/bin/env python3
"""
importar_dados.py  -  gera o banco do catálogo do S.E.A. (dados/catalogo.db)

O QUE ELE FAZ (em linguagem simples)
------------------------------------
1. Lê os dois arquivos do Censo da Educação Superior (INEP) que ficam em
   dados/fonte/:
       MICRODADOS_ED_SUP_IES_2024.CSV        -> uma linha por faculdade (com ENDEREÇO)
       MICRODADOS_CADASTRO_CURSOS_2024.CSV   -> 720 mil linhas, mas só ~46 mil cursos
2. Junta as linhas repetidas de cada curso (o arquivo repete o mesmo curso uma vez
   por polo de EAD) e soma vagas, matrículas etc.
3. Traduz os códigos do INEP para texto (1 -> "Pública", 3 -> "Tecnólogo"...).
4. Monta o endereço completo de cada faculdade (usado no link do Google Maps).
5. Grava faculdades e cursos em UM arquivo: dados/catalogo.db
   (usuários, materiais, favoritos etc. ficam em OUTRO arquivo, dados/app.db,
   criado por preparar_banco.py: este aqui o site só LÊ.)

Rodar de novo é seguro: o arquivo é refeito do zero, a partir dos CSVs.

COMO USAR (na pasta do projeto, com o site FECHADO):
    python importar_dados.py                 -> banco de DEMONSTRAÇÃO (~1,7 mil cursos)
    python importar_dados.py --completo      -> banco COMPLETO (~46 mil cursos)

Só usa a biblioteca padrão do Python (nada para instalar).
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

from palavras_chave import normalizar  # a MESMA normalização usada na busca do site

RAIZ = Path(__file__).resolve().parent
PASTA_DADOS = RAIZ / "dados"
PASTA_FONTE = PASTA_DADOS / "fonte"

ARQ_IES = "MICRODADOS_ED_SUP_IES_2024.CSV"
ARQ_CURSOS = "MICRODADOS_CADASTRO_CURSOS_2024.CSV"
CODIFICACAO = "cp1252"  # os CSVs do INEP NÃO são UTF-8

csv.field_size_limit(sys.maxsize)

# --- Tradução dos códigos do INEP (conferidos com os nomes reais nos arquivos) ---
REDE = {"1": "Pública", "2": "Privada"}
ORGANIZACAO = {
    "1": "Universidade",
    "2": "Centro Universitário",
    "3": "Faculdade",
    "4": "Instituto Federal",
    "5": "Cefet",
}
# Conferir com o "Dicionário de dados" que vem no zip do INEP.
CATEGORIA = {
    "1": "Pública Federal",
    "2": "Pública Estadual",
    "3": "Pública Municipal",
    "4": "Privada com fins lucrativos",
    "5": "Privada sem fins lucrativos",
    "7": "Especial",
}
GRAU = {"1": "Bacharelado", "2": "Licenciatura", "3": "Tecnólogo"}
GRAU_VAZIO = "Área básica de ingresso"  # cursos "ABI - ..." não têm grau no INEP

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
    ID_IES              INTEGER PRIMARY KEY,   -- = CO_IES do INEP
    NOME_IES            TEXT NOT NULL,
    SG_IES              TEXT NOT NULL DEFAULT '',
    TP_REDE             TEXT NOT NULL,         -- Pública / Privada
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
    ENDERECO_COMPLETO   TEXT NOT NULL DEFAULT '',  -- pronto para o Google Maps
    LATITUDE            REAL,                      -- reservado (geocodificação futura)
    LONGITUDE           REAL,
    NOME_BUSCA          TEXT NOT NULL              -- nome + sigla sem acento/maiúscula
);
CREATE TABLE cursos (
    ID_CURSO            INTEGER PRIMARY KEY,       -- = CO_CURSO do INEP
    ID_IES              INTEGER NOT NULL REFERENCES ies (ID_IES),
    NOME_CURSO          TEXT NOT NULL,
    AREA_CURSO          TEXT NOT NULL,             -- área geral (11 áreas)
    AREA_ESPECIFICA     TEXT NOT NULL DEFAULT '',
    GRAU_ACADEMICO      TEXT NOT NULL,
    MODALIDADE          TEXT NOT NULL,             -- Presencial / EAD
    SG_UF_CURSO         TEXT NOT NULL,             -- onde o curso é oferecido
    NO_MUNICIPIO_CURSO  TEXT NOT NULL,
    QT_POLOS_EAD        INTEGER NOT NULL DEFAULT 0,
    QT_VAGAS            INTEGER NOT NULL DEFAULT 0,
    QT_INSCRITOS        INTEGER NOT NULL DEFAULT 0,
    QT_MATRICULADOS     INTEGER NOT NULL DEFAULT 0,
    QT_INGRESSANTES     INTEGER NOT NULL DEFAULT 0,
    QT_CONCLUINTES      INTEGER NOT NULL DEFAULT 0,
    NOME_BUSCA          TEXT NOT NULL              -- curso + faculdade + sigla, normalizado
);
CREATE TABLE info_dados (chave TEXT PRIMARY KEY, valor TEXT NOT NULL);

CREATE INDEX ix_cursos_area      ON cursos (AREA_CURSO);
CREATE INDEX ix_cursos_ies       ON cursos (ID_IES);
CREATE INDEX ix_cursos_local     ON cursos (SG_UF_CURSO, NO_MUNICIPIO_CURSO);
CREATE INDEX ix_cursos_grau      ON cursos (GRAU_ACADEMICO);
CREATE INDEX ix_cursos_modal     ON cursos (MODALIDADE);
CREATE INDEX ix_ies_rede         ON ies (TP_REDE);
CREATE INDEX ix_ies_local        ON ies (SG_UF_IES, NO_MUNICIPIO_IES);
"""


# ------------------------------------------------------------------ utilidades
def inteiro(texto):
    try:
        return int(float(texto))
    except (TypeError, ValueError):
        return 0


def limpar(texto):
    """Tira espaços repetidos/pontas ('Avenida Doutor  Maximiliano' -> uma só)."""
    return re.sub(r"\s+", " ", texto or "").strip()


PEQUENAS = {"a", "o", "as", "os", "de", "da", "do", "das", "dos", "e", "em", "na",
            "no", "nas", "nos", "para", "com", "por", "ao", "aos", "à", "às"}
ROMANO = re.compile(r"^(?=[IVXLC]+$)(?:X{0,3})(?:IX|IV|V?I{0,3})$")


def _palavra_bonita(palavra, primeira, siglas):
    baixa = palavra.lower()
    if not primeira and baixa in PEQUENAS:
        return baixa
    if palavra in siglas or ROMANO.match(palavra) or not re.search(r"[AEIOUÁÀÂÃÉÊÍÓÔÕÚ]", palavra):
        return palavra  # sigla / numeral romano / sem vogal (FGV, PUC): mantém
    return baixa.capitalize()


def bonito(texto, siglas=()):
    """TEXTO TODO MAIÚSCULO -> Texto Em Caixa Normal. Se já está misturado, só limpa."""
    texto = limpar(texto)
    if not texto or texto != texto.upper() or not re.search(r"[A-ZÁÀÂÃÉÊÍÓÔÕÚÇ]", texto):
        return texto
    partes = list(re.finditer(r"[A-Za-zÀ-ÿ]+", texto))
    saida, ultimo = [], 0
    for i, m in enumerate(partes):
        saida.append(texto[ultimo:m.start()])
        saida.append(_palavra_bonita(m.group(), i == 0, siglas))
        ultimo = m.end()
    saida.append(texto[ultimo:])
    return "".join(saida)


def ajustar_curso(nome):
    """'Arquitetura E Urbanismo' -> 'Arquitetura e Urbanismo' (o INEP põe E/De/Da em maiúscula)."""
    palavras = limpar(nome).split(" ")
    return " ".join(p.lower() if i > 0 and p.lower() in PEQUENAS else p
                    for i, p in enumerate(palavras))


def formatar_cep(cep):
    cep = re.sub(r"\D", "", cep or "")
    return f"{cep[:5]}-{cep[5:]}" if len(cep) == 8 else ""


def montar_endereco(logradouro, numero, bairro, municipio, uf, cep):
    num = "" if numero.upper() in ("S/N", "SN", "S N", "") else numero
    partes = [logradouro, num, bairro, f"{municipio} - {uf}" if municipio else uf, cep, "Brasil"]
    return ", ".join(p for p in partes if p)


def abrir_csv(caminho, colunas_obrigatorias):
    if not caminho.exists():
        sys.exit(f"\nERRO: arquivo não encontrado: {caminho}\n"
                 f"Coloque os CSVs do INEP na pasta {PASTA_FONTE}")
    f = open(caminho, encoding=CODIFICACAO, newline="")
    leitor = csv.reader(f, delimiter=";")
    cabecalho = next(leitor)
    col = {nome: i for i, nome in enumerate(cabecalho)}
    faltando = [c for c in colunas_obrigatorias if c not in col]
    if faltando:
        sys.exit(f"\nERRO: {caminho.name} não tem as colunas {faltando}.\n"
                 "O INEP mudou o formato? Confira o dicionário de dados.")
    return f, leitor, col


# ------------------------------------------------------------------ leitura
def ler_ies(caminho):
    f, leitor, col = abrir_csv(caminho, COLUNAS_IES)
    ies = {}
    with f:
        for l in leitor:
            g = lambda nome: l[col[nome]]
            cod = int(g("CO_IES"))
            sigla = limpar(g("SG_IES"))
            siglas = {sigla.upper()} if sigla else set()
            municipio = bonito(g("NO_MUNICIPIO_IES"))
            uf = limpar(g("SG_UF_IES"))
            logradouro = bonito(g("DS_ENDERECO_IES"))
            numero = limpar(g("DS_NUMERO_ENDERECO_IES"))
            bairro = bonito(g("NO_BAIRRO_IES"))
            cep = formatar_cep(g("NU_CEP_IES"))
            nome = bonito(g("NO_IES"), siglas)
            ies[cod] = {
                "ID_IES": cod,
                "NOME_IES": nome,
                "SG_IES": sigla,
                "TP_REDE": REDE.get(g("TP_REDE"), "Não informado"),
                "TP_ORG_ACADEMICA": ORGANIZACAO.get(g("TP_ORGANIZACAO_ACADEMICA"), "Não informado"),
                "TP_CATEGORIA": CATEGORIA.get(g("TP_CATEGORIA_ADMINISTRATIVA"), "Não informado"),
                "NO_REGIAO_IES": limpar(g("NO_REGIAO_IES")),
                "NO_UF_IES": limpar(g("NO_UF_IES")),
                "SG_UF_IES": uf,
                "NO_MUNICIPIO_IES": municipio,
                "DS_ENDERECO_IES": logradouro,
                "NU_ENDERECO_IES": numero,
                "DS_COMPLEMENTO_IES": bonito(g("DS_COMPLEMENTO_ENDERECO_IES")),
                "NO_BAIRRO_IES": bairro,
                "NU_CEP_IES": cep,
                "ENDERECO_COMPLETO": montar_endereco(logradouro, numero, bairro, municipio, uf, cep),
                "LATITUDE": None,
                "LONGITUDE": None,
                "NOME_BUSCA": normalizar(f"{nome} {sigla}"),
            }
    return ies


def ler_cursos(caminho, ies):
    """Lê as ~720 mil linhas e devolve UM registro por curso (~46 mil)."""
    f, leitor, col = abrir_csv(caminho, COLUNAS_CURSOS)
    i = {nome: col[nome] for nome in COLUNAS_CURSOS}
    cursos, linhas, mat_fonte = {}, 0, 0
    inicio = time.time()
    with f:
        for l in leitor:
            linhas += 1
            if linhas % 100000 == 0:
                print(f"   ... {linhas:,} linhas lidas ({time.time() - inicio:.0f}s)".replace(",", "."))
            cod = int(l[i["CO_CURSO"]])
            c = cursos.get(cod)
            if c is None:
                c = cursos[cod] = {
                    "ID_CURSO": cod,
                    "ID_IES": int(l[i["CO_IES"]]),
                    "NOME_CURSO": ajustar_curso(l[i["NO_CURSO"]]),
                    "AREA_CURSO": limpar(l[i["NO_CINE_AREA_GERAL"]]) or "Não informado",
                    "AREA_ESPECIFICA": limpar(l[i["NO_CINE_AREA_ESPECIFICA"]]),
                    "GRAU_ACADEMICO": GRAU.get(l[i["TP_GRAU_ACADEMICO"]].strip(),
                                               GRAU_VAZIO if not l[i["TP_GRAU_ACADEMICO"]].strip() else "Não informado"),
                    "presencial": False, "uf": "", "mun": "",
                    "QT_POLOS_EAD": 0, "QT_VAGAS": 0, "QT_INSCRITOS": 0,
                    "QT_MATRICULADOS": 0, "QT_INGRESSANTES": 0, "QT_CONCLUINTES": 0,
                }
            dim = l[i["TP_DIMENSAO"]]
            if dim == "1":                     # presencial: a linha traz o local do curso
                c["presencial"] = True
                c["uf"] = limpar(l[i["SG_UF"]])
                c["mun"] = bonito(l[i["NO_MUNICIPIO"]])
            elif dim == "2":                   # EAD: uma linha por polo
                c["QT_POLOS_EAD"] += 1
            # vagas ficam na linha da sede e matrículas nas dos polos: somar não duplica
            c["QT_VAGAS"] += inteiro(l[i["QT_VG_TOTAL"]])
            c["QT_INSCRITOS"] += inteiro(l[i["QT_INSCRITO_TOTAL"]])
            mat = inteiro(l[i["QT_MAT"]])
            c["QT_MATRICULADOS"] += mat
            mat_fonte += mat
            c["QT_INGRESSANTES"] += inteiro(l[i["QT_ING"]])
            c["QT_CONCLUINTES"] += inteiro(l[i["QT_CONC"]])

    for c in cursos.values():
        sede = ies.get(c["ID_IES"])
        c["MODALIDADE"] = "Presencial" if c.pop("presencial") else "EAD"
        # EAD não tem um local único: usa a sede da faculdade
        c["SG_UF_CURSO"] = c.pop("uf") or (sede["SG_UF_IES"] if sede else "")
        c["NO_MUNICIPIO_CURSO"] = c.pop("mun") or (sede["NO_MUNICIPIO_IES"] if sede else "")
    return cursos, linhas, mat_fonte


# ------------------------------------------------------------------ amostra
def escolher_amostra(cursos, ies, args):
    """Demonstração 'bem escolhida': todas as UFs, públicas e privadas, todas as áreas."""
    mat_ies = {}
    for c in cursos.values():
        mat_ies[c["ID_IES"]] = mat_ies.get(c["ID_IES"], 0) + c["QT_MATRICULADOS"]
    com_presencial = {c["ID_IES"] for c in cursos.values() if c["MODALIDADE"] == "Presencial"}

    escolhidas = set()
    for uf in sorted({i["SG_UF_IES"] for i in ies.values()}):
        da_uf = [i for i in ies.values() if i["SG_UF_IES"] == uf and i["ID_IES"] in com_presencial]
        for rede, quantas in (("Pública", args.publicas_por_uf), ("Privada", args.privadas_por_uf)):
            top = sorted((i for i in da_uf if i["TP_REDE"] == rede),
                         key=lambda i: -mat_ies.get(i["ID_IES"], 0))[:quantas]
            escolhidas.update(i["ID_IES"] for i in top)

    por_ies = {}
    for c in cursos.values():
        if c["ID_IES"] in escolhidas and c["MODALIDADE"] == "Presencial":
            por_ies.setdefault(c["ID_IES"], []).append(c)
    selecionados = {}
    for lista in por_ies.values():
        for c in sorted(lista, key=lambda c: -c["QT_MATRICULADOS"])[:args.cursos_por_ies]:
            selecionados[c["ID_CURSO"]] = c

    ead = sorted((c for c in cursos.values() if c["MODALIDADE"] == "EAD"),
                 key=lambda c: -c["QT_MATRICULADOS"])[:args.ead]
    selecionados.update({c["ID_CURSO"]: c for c in ead})

    # garante um mínimo por área (filtro "área de interesse" nunca fica vazio)
    areas = {c["AREA_CURSO"] for c in cursos.values()}
    for area in sorted(areas):
        ja = sum(1 for c in selecionados.values() if c["AREA_CURSO"] == area)
        if ja < args.min_por_area:
            extra = sorted((c for c in cursos.values()
                            if c["AREA_CURSO"] == area and c["ID_CURSO"] not in selecionados
                            and c["MODALIDADE"] == "Presencial"),
                           key=lambda c: -c["QT_MATRICULADOS"])[:args.min_por_area - ja]
            selecionados.update({c["ID_CURSO"]: c for c in extra})
    return selecionados


# ------------------------------------------------------------------ gravação
def gravar(destino, ies_sel, cursos_sel, info):
    tmp = destino.with_suffix(".db.tmp")
    if tmp.exists():
        tmp.unlink()
    con = sqlite3.connect(tmp)
    con.executescript(DDL)
    con.execute("PRAGMA foreign_keys = ON")
    cols_ies = ["ID_IES", "NOME_IES", "SG_IES", "TP_REDE", "TP_ORG_ACADEMICA", "TP_CATEGORIA",
                "NO_REGIAO_IES", "NO_UF_IES", "SG_UF_IES", "NO_MUNICIPIO_IES", "DS_ENDERECO_IES",
                "NU_ENDERECO_IES", "DS_COMPLEMENTO_IES", "NO_BAIRRO_IES", "NU_CEP_IES",
                "ENDERECO_COMPLETO", "LATITUDE", "LONGITUDE", "NOME_BUSCA"]
    con.executemany(f"INSERT INTO ies ({','.join(cols_ies)}) VALUES ({','.join('?' * len(cols_ies))})",
                    [tuple(i[c] for c in cols_ies) for i in ies_sel.values()])
    cols_cur = ["ID_CURSO", "ID_IES", "NOME_CURSO", "AREA_CURSO", "AREA_ESPECIFICA", "GRAU_ACADEMICO",
                "MODALIDADE", "SG_UF_CURSO", "NO_MUNICIPIO_CURSO", "QT_POLOS_EAD", "QT_VAGAS",
                "QT_INSCRITOS", "QT_MATRICULADOS", "QT_INGRESSANTES", "QT_CONCLUINTES", "NOME_BUSCA"]
    for c in cursos_sel.values():
        sede = ies_sel[c["ID_IES"]]
        c["NOME_BUSCA"] = normalizar(f"{c['NOME_CURSO']} {sede['NOME_IES']} {sede['SG_IES']}")
    con.executemany(f"INSERT INTO cursos ({','.join(cols_cur)}) VALUES ({','.join('?' * len(cols_cur))})",
                    [tuple(c[k] for k in cols_cur) for c in cursos_sel.values()])
    con.executemany("INSERT INTO info_dados VALUES (?,?)", list(info.items()))
    con.commit()
    con.close()
    return tmp


def conferir(tmp, esperado_cursos, esperado_mat, completo):
    """Confere o banco recém-criado. Qualquer falha interrompe antes de trocar o arquivo."""
    con = sqlite3.connect(tmp)
    erros = []
    if con.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
        erros.append("integrity_check falhou")
    if con.execute("PRAGMA foreign_key_check").fetchall():
        erros.append("há cursos apontando para faculdade inexistente")
    n_ies, n_cur = (con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                    for t in ("ies", "cursos"))
    if completo:
        if n_cur != esperado_cursos:
            erros.append(f"cursos no banco ({n_cur}) != cursos distintos no CSV ({esperado_cursos})")
        soma = con.execute("SELECT SUM(QT_MATRICULADOS) FROM cursos").fetchone()[0]
        if soma != esperado_mat:
            erros.append(f"matrículas no banco ({soma}) != soma no CSV ({esperado_mat})")
    vazios = con.execute("SELECT COUNT(*) FROM ies WHERE ENDERECO_COMPLETO='' OR SG_UF_IES=''").fetchone()[0]
    sem_cep = con.execute("SELECT COUNT(*) FROM ies WHERE NU_CEP_IES=''").fetchone()[0]
    sem_sigla = con.execute("SELECT COUNT(*) FROM ies WHERE SG_IES=''").fetchone()[0]
    por_area = con.execute("SELECT AREA_CURSO, COUNT(*) FROM cursos GROUP BY 1 ORDER BY 2 DESC").fetchall()
    por_mod = con.execute("SELECT MODALIDADE, COUNT(*) FROM cursos GROUP BY 1").fetchall()
    ufs = con.execute("SELECT COUNT(DISTINCT SG_UF_CURSO) FROM cursos").fetchone()[0]
    con.close()
    return erros, dict(ies=n_ies, cursos=n_cur, ies_sem_endereco=vazios,
                       ies_sem_cep=sem_cep, ies_sem_sigla=sem_sigla, ufs=ufs,
                       por_area=por_area, por_mod=por_mod)


def principal():
    p = argparse.ArgumentParser(description="Gera dados/catalogo.db a partir dos CSVs do INEP.")
    p.add_argument("--completo", action="store_true", help="todos os cursos (~46 mil) em vez da demonstração")
    p.add_argument("--fonte", type=Path, default=PASTA_FONTE, help="pasta com os CSVs do INEP")
    p.add_argument("--saida", type=Path, default=PASTA_DADOS / "catalogo.db")
    p.add_argument("--publicas-por-uf", type=int, default=2)
    p.add_argument("--privadas-por-uf", type=int, default=1)
    p.add_argument("--cursos-por-ies", type=int, default=20)
    p.add_argument("--ead", type=int, default=100, help="quantos cursos EAD (os de mais matrículas)")
    p.add_argument("--min-por-area", type=int, default=30)
    args = p.parse_args()

    t0 = time.time()
    print("1/5 Lendo faculdades (com endereço)...")
    ies = ler_ies(args.fonte / ARQ_IES)
    print(f"    {len(ies)} faculdades")
    print("2/5 Lendo cursos (arquivo grande, leva ~1 minuto)...")
    cursos, linhas, mat_fonte = ler_cursos(args.fonte / ARQ_CURSOS, ies)
    print(f"    {linhas:,} linhas -> {len(cursos):,} cursos distintos".replace(",", "."))
    orfaos = [c for c in cursos.values() if c["ID_IES"] not in ies]
    if orfaos:
        sys.exit(f"ERRO: {len(orfaos)} cursos de faculdades que não estão no cadastro de IES")

    print("3/5 Escolhendo o que entra no banco...")
    if args.completo:
        sel = cursos
    else:
        sel = escolher_amostra(cursos, ies, args)
    ies_sel = {cod: ies[cod] for cod in sorted({c["ID_IES"] for c in sel.values()})}
    print(f"    {len(sel):,} cursos de {len(ies_sel)} faculdades".replace(",", "."))

    print("4/5 Gravando o banco...")
    info = {"fonte": "INEP - Censo da Educação Superior", "ano_censo": "2024",
            "modo": "completo" if args.completo else "demonstracao",
            "gerado_em": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "linhas_csv_cursos": str(linhas)}
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    tmp = gravar(args.saida, ies_sel, dict(sorted(sel.items())), info)

    print("5/5 Conferindo...")
    erros, r = conferir(tmp, len(cursos), mat_fonte, args.completo)
    if erros:
        tmp.unlink()
        sys.exit("\nFALHOU, o banco antigo foi mantido:\n - " + "\n - ".join(erros))
    try:
        os.replace(tmp, args.saida)
    except PermissionError:
        sys.exit(f"\nNão consegui substituir {args.saida}. Feche o site (Flask) e rode de novo.\n"
                 f"O banco novo ficou em {tmp}")

    mb = args.saida.stat().st_size / 1024 / 1024
    print(f"\nOK em {time.time() - t0:.0f}s -> {args.saida} ({mb:.1f} MB)")
    print(f"  faculdades: {r['ies']} | cursos: {r['cursos']} | UFs com cursos: {r['ufs']}")
    print(f"  faculdades sem CEP: {r['ies_sem_cep']} | sem sigla: {r['ies_sem_sigla']} | sem endereço/UF: {r['ies_sem_endereco']}")
    print("  por modalidade:", dict(r["por_mod"]))
    for area, n in r["por_area"]:
        print(f"    {n:>6}  {area}")


if __name__ == "__main__":
    principal()
