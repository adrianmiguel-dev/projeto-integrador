#!/usr/bin/env python3
"""
preparar_banco.py  -  cria (ou atualiza) o banco de DADOS DO SITE: dados/app.db

Este banco guarda o que o SITE ESCREVE: contas de usuários, materiais de estudo,
favoritos e histórico. (O catálogo de cursos/faculdades fica em outro arquivo,
dados/catalogo.db, que só é LIDO pelo site e é gerado por importar_dados.py.)

COMO FUNCIONA
-------------
O "esquema" (as tabelas) é uma lista numerada de MIGRAÇÕES, abaixo. O banco guarda
em que número está (PRAGMA user_version). Ao rodar este script, ele aplica só as
migrações que faltam, sem apagar dados. Quando precisarmos de uma tabela nova,
adicionamos a migração 2 no fim da lista; cada pessoa do grupo roda o script de
novo e seu banco fica igual ao dos outros.

USO (na pasta do projeto, com o site fechado):
    python preparar_banco.py
    python preparar_banco.py --importar-usuarios caminho/do/usuarios.db   (copia as contas antigas)
    python preparar_banco.py --atualizar-materiais   (aplica mudanças de URL do materiais.csv)

Rodar de novo é seguro. Usa a biblioteca padrão do Python e, para as senhas, o Werkzeug (vem com o Flask).
"""

import argparse
import csv
import sqlite3
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
PASTA_DADOS = RAIZ / "dados"
ARQ_APP = PASTA_DADOS / "app.db"
ARQ_MATERIAIS = PASTA_DADOS / "materiais.csv"
ARQ_LIVROS = PASTA_DADOS / "livros_dados.csv"   # gerado pelo importar_livros.py

# ---------------------------------------------------------------------------
# MIGRAÇÕES  (nunca edite uma que já foi usada; crie a próxima no fim da lista)
# ---------------------------------------------------------------------------
MIGRACAO_1 = """
-- Contas. As 4 primeiras colunas são as que o site já usa hoje.
CREATE TABLE usuario (
    ID_USER     INTEGER PRIMARY KEY AUTOINCREMENT,
    NOME_USER   VARCHAR(50)  NOT NULL,
    EMAIL_USER  VARCHAR(100) NOT NULL UNIQUE,
    SEN_USER    VARCHAR(255) NOT NULL,          -- hoje texto puro; passo 2 troca por hash------------------------------------------------------------
    PAPEL       TEXT NOT NULL DEFAULT 'aluno' CHECK (PAPEL IN ('aluno', 'admin')),
    CRIADO_EM   TEXT NOT NULL DEFAULT (datetime('now'))
);

-- Materiais de estudo (links curados). ATIVO e STATUS_LINK servem ao painel admin.
CREATE TABLE materiais (
    ID_MATERIAL    INTEGER PRIMARY KEY AUTOINCREMENT,
    macromateria   TEXT NOT NULL,
    material       TEXT NOT NULL,
    modalidade     TEXT NOT NULL CHECK (modalidade IN ('Gratuito', 'Pago')),
    url            TEXT NOT NULL CHECK (url LIKE 'http://%' OR url LIKE 'https://%'),
    ATIVO          INTEGER NOT NULL DEFAULT 1 CHECK (ATIVO IN (0, 1)),
    STATUS_LINK    TEXT NOT NULL DEFAULT 'nao_verificado' CHECK (STATUS_LINK IN ('nao_verificado', 'ativo', 'quebrado')),VERIFICADO_EM  TEXT,
    UNIQUE (macromateria, material, modalidade)
);
CREATE INDEX ix_materiais_macro ON materiais (macromateria);

-- Favoritos: o usuário marca um curso (ID_CURSO do catalogo.db) ou um material.
-- ID_ITEM não tem FOREIGN KEY porque cursos moram em OUTRO arquivo.
CREATE TABLE favorito (
    ID_FAVORITO  INTEGER PRIMARY KEY AUTOINCREMENT,
    ID_USER      INTEGER NOT NULL REFERENCES usuario (ID_USER) ON DELETE CASCADE,
    TIPO         TEXT NOT NULL CHECK (TIPO IN ('curso', 'material')),
    ID_ITEM      INTEGER NOT NULL,
    CRIADO_EM    TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE (ID_USER, TIPO, ID_ITEM)
);
CREATE INDEX ix_favorito_user ON favorito (ID_USER, TIPO);

-- Histórico: uma linha cada vez que o usuário abre um curso ou material.
CREATE TABLE acesso (
    ID_ACESSO    INTEGER PRIMARY KEY AUTOINCREMENT,
    ID_USER      INTEGER NOT NULL REFERENCES usuario (ID_USER) ON DELETE CASCADE,
    TIPO         TEXT NOT NULL CHECK (TIPO IN ('curso', 'material')),
    ID_ITEM      INTEGER NOT NULL,
    ACESSADO_EM  TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX ix_acesso_user_data ON acesso (ID_USER, ACESSADO_EM DESC);
"""

MIGRACAO_2 = """
-- Foto de perfil: guarda só o nome do arquivo (a imagem fica em static/uploads/usuarios/).
ALTER TABLE usuario ADD COLUMN FOTO TEXT;
"""

MIGRACAO_3 = """
-- Resultados do teste vocacional que o usuário salvou no perfil.
-- AREAS guarda as 3 áreas do resultado em JSON: [{"id", "nome", "afinidade"}, ...]
CREATE TABLE teste_vocacional (
    ID_TESTE   INTEGER PRIMARY KEY AUTOINCREMENT,
    ID_USER    INTEGER NOT NULL REFERENCES usuario (ID_USER) ON DELETE CASCADE,
    AREAS      TEXT NOT NULL,
    FEITO_EM   TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX ix_teste_vocacional_user ON teste_vocacional (ID_USER);
"""

MIGRACAO_4 = """
-- Materiais: o cartão passa a dizer o que é cada material.
-- TIPO: Curso, Videoaulas e exercícios ou Leitura. FONTE: quem publica.
ALTER TABLE materiais ADD COLUMN TIPO TEXT;
ALTER TABLE materiais ADD COLUMN FONTE TEXT;
ALTER TABLE materiais ADD COLUMN DESCRICAO TEXT;
"""

MIGRACAO_5 = """
-- Livros indicados por matéria, trazidos do Google Books pelo importar_livros.py.
-- O site só lê desta tabela: não chama o Google durante a navegação.
CREATE TABLE livros (
    ID_LIVRO      INTEGER PRIMARY KEY AUTOINCREMENT,
    macromateria  TEXT NOT NULL,
    GOOGLE_ID     TEXT NOT NULL,
    TITULO        TEXT NOT NULL,
    AUTORES       TEXT,
    EDITORA       TEXT,
    ANO           TEXT,
    DESCRICAO     TEXT,
    CAPA_URL      TEXT,
    LINK          TEXT NOT NULL,
    ATIVO         INTEGER NOT NULL DEFAULT 1 CHECK (ATIVO IN (0, 1)),
    IMPORTADO_EM  TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE (macromateria, GOOGLE_ID)
);
"""

MIGRACAO_6 = """
-- Favoritos: agora também dá para salvar livros (TIPO = 'livro').
-- O SQLite não deixa trocar um CHECK: criamos a tabela nova, copiamos tudo e trocamos.
CREATE TABLE favorito_novo (
    ID_FAVORITO  INTEGER PRIMARY KEY AUTOINCREMENT,
    ID_USER      INTEGER NOT NULL REFERENCES usuario (ID_USER) ON DELETE CASCADE,
    TIPO         TEXT NOT NULL CHECK (TIPO IN ('curso', 'material', 'livro')),
    ID_ITEM      INTEGER NOT NULL,
    CRIADO_EM    TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE (ID_USER, TIPO, ID_ITEM)
);
INSERT INTO favorito_novo (ID_FAVORITO, ID_USER, TIPO, ID_ITEM, CRIADO_EM)
    SELECT ID_FAVORITO, ID_USER, TIPO, ID_ITEM, CRIADO_EM FROM favorito;
DROP TABLE favorito;
ALTER TABLE favorito_novo RENAME TO favorito;
CREATE INDEX ix_favorito_user ON favorito (ID_USER, TIPO);
"""

MIGRACOES = [
    ("v1: usuários, materiais, favoritos e histórico", MIGRACAO_1),
    ("v2: foto de perfil", MIGRACAO_2),
    ("v3: resultados do teste vocacional", MIGRACAO_3),
    ("v4: tipo, fonte e descrição dos materiais", MIGRACAO_4),
    ("v5: livros indicados (Google Books)", MIGRACAO_5),
    ("v6: salvar livros nos favoritos", MIGRACAO_6),
]
VERSAO_ESPERADA = len(MIGRACOES)


# ---------------------------------------------------------------------------
def versao_do_banco(con):
    return con.execute("PRAGMA user_version").fetchone()[0]


def verificar_banco(caminho):
    """Usada pelo site ao iniciar. Devolve None se está tudo certo, ou um texto
    explicando o que fazer."""
    caminho = Path(caminho)
    if not caminho.exists():
        return (f"Banco do site não encontrado: {caminho}\n""Crie-o com:  python preparar_banco.py")
    con = sqlite3.connect(caminho)
    try:
        versao_atual = versao_do_banco(con)
    finally:
        con.close()
        if versao_atual < VERSAO_ESPERADA:
            return (f"O banco {caminho.name} está desatualizado (versão {versao_atual}, o código espera {VERSAO_ESPERADA}).\n"
                "Rode:  python preparar_banco.py")
        if versao_atual > VERSAO_ESPERADA:
            return (f"O banco {caminho.name} é mais novo (versão {versao_atual}) que o código ({VERSAO_ESPERADA}).\n"
                "Atualize o código do projeto (git pull).")
    return None


def aplicar_migracoes(con):
    atual = versao_do_banco(con)
    if atual > VERSAO_ESPERADA:
        sys.exit(f"ERRO: o banco está na versão {atual}, mais nova que este script ({VERSAO_ESPERADA}). Atualize o projeto.")
    aplicadas = []
    for numero, (titulo, sql) in enumerate(MIGRACOES, start=1):
        if numero <= atual:
            continue
        try:
            con.executescript(f"BEGIN;\n{sql}\nPRAGMA user_version = {numero};\nCOMMIT;")
        except sqlite3.Error as e:
            if con.in_transaction:
                con.execute("ROLLBACK")
            sys.exit(f"ERRO na migração {numero} ({titulo}): {e}\nO banco foi mantido como estava.")
        aplicadas.append(titulo)
    return atual, aplicadas


def importar_usuarios(con, caminho):
    """Copia usuários do banco antigo para o atual.

    `con` é a conexão do banco que receberá as contas. `caminho` aponta para o
    banco antigo, que é aberto somente para leitura.
    """
    caminho = Path(caminho)

    if not caminho.exists(): sys.exit(f"ERRO: não achei {caminho}")

    antigo = sqlite3.connect(f"file:{caminho.as_posix()}?mode=ro", uri=True)
    try:
        # Descobrir quais colunas existem na tabela antiga.
        colunas = []
        resultado_colunas = antigo.execute("PRAGMA table_info(usuario)")
        for coluna in resultado_colunas:
            colunas.append(coluna[1])

        # Conferir se todas as colunas necessárias estão presentes.
        colunas_necessarias = ["ID_USER", "NOME_USER", "EMAIL_USER", "SEN_USER"]
        colunas_faltando = []
        for nome_coluna in colunas_necessarias:
            if nome_coluna not in colunas:
                colunas_faltando.append(nome_coluna)

        if colunas_faltando:
            sys.exit( f"ERRO: {caminho.name} não tem a tabela 'usuario' "f"com as colunas {sorted(colunas_necessarias)}")

        # Ler os dados que serão copiados para o banco atual.
        consulta_usuarios = """SELECT ID_USER, NOME_USER, EMAIL_USER, SEN_USER FROM usuario """
        linhas = antigo.execute(consulta_usuarios).fetchall()

    finally: antigo.close()

    quantidade_antes = con.execute("SELECT COUNT(*) FROM usuario").fetchone()[0]

    comando_insercao = """
        INSERT OR IGNORE INTO usuario
            (ID_USER, NOME_USER, EMAIL_USER, SEN_USER)
        VALUES (?, ?, ?, ?)
    """
    con.executemany(comando_insercao, linhas)
    con.commit()

    quantidade_depois = con.execute("SELECT COUNT(*) FROM usuario").fetchone()[0]
    quantidade_lida = len(linhas)
    quantidade_nova = quantidade_depois - quantidade_antes
    return quantidade_lida, quantidade_nova


def converter_senhas(con):
    """Troca as senhas que ainda estão em texto puro pelo hash delas (ver senhas.py).
    As contas continuam entrando com a mesma senha. Rodar de novo não muda nada."""
    try:
        from senhas import eh_hash, gerar_hash
    except ImportError:
        print("(aviso) Werkzeug não encontrado (ele vem com o Flask): senhas não convertidas")
        return 0
    contas = con.execute("SELECT ID_USER, SEN_USER FROM usuario").fetchall()
    convertidas = 0
    for id_user, senha in contas:
        if senha and not eh_hash(senha):
            con.execute("UPDATE usuario SET SEN_USER = ? WHERE ID_USER = ?", (gerar_hash(senha), id_user))
            convertidas += 1
    con.commit()
    return convertidas


TIPOS_DE_MATERIAL = ("Curso", "Videoaulas e exercícios", "Leitura")


def ler_materiais_csv(caminho):
    """Lê o materiais.csv. Cada linha vira:
    (macromateria, material, modalidade, url, tipo, fonte, descricao)."""
    if not caminho.exists():
        print(f"(aviso) {caminho.name} não existe: nenhum material foi carregado")
        return []
    linhas, vistos = [], set()
    with open(caminho, encoding="utf-8-sig", newline="") as f:
        for n, r in enumerate(csv.DictReader(f), start=2):
            chave = (r["macromateria"].strip(), r["material"].strip(), r["modalidade"].strip())
            url = r["url"].strip()
            # colunas novas (podem faltar num CSV antigo)
            tipo = (r.get("tipo") or "").strip()
            fonte = (r.get("fonte") or "").strip()
            descricao = (r.get("descricao") or "").strip()
            if chave in vistos:
                print(f"(aviso) linha {n} do materiais.csv repetida, ignorada: {chave}")
                continue
            if chave[2] not in ("Gratuito", "Pago"):
                sys.exit(f"ERRO materiais.csv linha {n}: modalidade deve ser Gratuito ou Pago")
            if not url.startswith(("http://", "https://")):
                sys.exit(f"ERRO materiais.csv linha {n}: url deve começar com http:// ou https://")
            if tipo and tipo not in TIPOS_DE_MATERIAL:
                sys.exit(f"ERRO materiais.csv linha {n}: tipo deve ser um destes: {', '.join(TIPOS_DE_MATERIAL)}")
            vistos.add(chave)
            linhas.append(chave + (url, tipo or None, fonte or None, descricao or None))
    return linhas


def carregar_materiais(con, atualizar):
    """Leva o materiais.csv para o banco.

    - material novo: é adicionado;
    - material que já existe: tipo, fonte e descrição são atualizados
      (a url só muda com --atualizar-materiais);
    - material que saiu do CSV: fica escondido (ATIVO = 0), não é apagado,
      para não quebrar favoritos e histórico de quem já tinha salvo.
    """
    linhas = ler_materiais_csv(ARQ_MATERIAIS)
    antes = con.execute("SELECT COUNT(*) FROM materiais").fetchone()[0]
    troca_url = """,
              url = excluded.url,
              STATUS_LINK   = CASE WHEN materiais.url != excluded.url THEN 'nao_verificado' ELSE materiais.STATUS_LINK END,
              VERIFICADO_EM = CASE WHEN materiais.url != excluded.url THEN NULL ELSE materiais.VERIFICADO_EM END"""
    con.executemany(
        f"""INSERT INTO materiais (macromateria, material, modalidade, url, TIPO, FONTE, DESCRICAO)
            VALUES (?,?,?,?,?,?,?)
            ON CONFLICT (macromateria, material, modalidade) DO UPDATE SET
              TIPO = excluded.TIPO,
              FONTE = excluded.FONTE,
              DESCRICAO = excluded.DESCRICAO,
              ATIVO = 1{troca_url if atualizar else ""}""",
        linhas)

    # Esconde o que saiu do CSV (só quando o CSV tem linhas)
    escondidos = 0
    if linhas:
        no_csv = {linha[:3] for linha in linhas}
        ativos = con.execute(
            "SELECT ID_MATERIAL, macromateria, material, modalidade FROM materiais WHERE ATIVO = 1").fetchall()
        for id_material, macro, nome, modalidade in ativos:
            if (macro, nome, modalidade) not in no_csv:
                con.execute("UPDATE materiais SET ATIVO = 0 WHERE ID_MATERIAL = ?", (id_material,))
                escondidos += 1
    con.commit()
    depois = con.execute("SELECT COUNT(*) FROM materiais").fetchone()[0]
    return len(linhas), depois - antes, escondidos


def carregar_livros(con):
    """Leva o livros_dados.csv para a tabela livros, para o clone já vir com os
    livros sem precisar da chave do Google. Igual ao importar_livros.py: o livro
    que continua mantém o mesmo número (não some dos salvos) e o que saiu do
    CSV fica escondido (ATIVO = 0)."""
    if not ARQ_LIVROS.exists():
        return 0
    with open(ARQ_LIVROS, newline="", encoding="utf-8") as arquivo:
        livros = [{coluna: (valor or None) for coluna, valor in linha.items()}
                  for linha in csv.DictReader(arquivo)]
    if not livros:
        return 0
    con.execute("UPDATE livros SET ATIVO = 0")
    for livro in livros:
        con.execute(
            """INSERT INTO livros (macromateria, GOOGLE_ID, TITULO, AUTORES, EDITORA, ANO,
                                   DESCRICAO, CAPA_URL, LINK)
               VALUES (:macromateria, :GOOGLE_ID, :TITULO, :AUTORES, :EDITORA, :ANO,
                       :DESCRICAO, :CAPA_URL, :LINK)
               ON CONFLICT (macromateria, GOOGLE_ID) DO UPDATE SET
                   TITULO = excluded.TITULO, AUTORES = excluded.AUTORES,
                   EDITORA = excluded.EDITORA, ANO = excluded.ANO,
                   DESCRICAO = excluded.DESCRICAO, CAPA_URL = excluded.CAPA_URL,
                   LINK = excluded.LINK, ATIVO = 1""",
            livro)
    con.commit()
    return len(livros)


def principal():
    p = argparse.ArgumentParser(description="Cria/atualiza dados/app.db (usuários, materiais, favoritos, histórico).")
    p.add_argument("--saida", type=Path, default=ARQ_APP)
    p.add_argument("--importar-usuarios", type=Path, metavar="USUARIOS.DB", help="copia as contas de um usuarios.db antigo")
    p.add_argument("--atualizar-materiais", action="store_true", help="aplica no banco as URLs alteradas no materiais.csv (por padrão, só adiciona os novos)")
    args = p.parse_args()

    args.saida.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(args.saida)
    con.execute("PRAGMA foreign_keys = ON")

    print(f"Banco: {args.saida}")
    atual, aplicadas = aplicar_migracoes(con)
    if aplicadas:
        for t in aplicadas:
            print(f"  migração aplicada -> {t}")
    else:
        print(f"  esquema já está na versão {atual} (nada a fazer)")

    if args.importar_usuarios:
        lidas, novas = importar_usuarios(con, args.importar_usuarios)
        print(f"  contas: {lidas} no arquivo antigo, {novas} copiadas, {lidas - novas} já existiam/ignoradas")

    convertidas = converter_senhas(con)
    if convertidas:
        print(f"  senhas: {convertidas} conta(s) passaram a guardar o hash da senha")

    lidas, novas, escondidos = carregar_materiais(con, args.atualizar_materiais)
    print(f"  materiais: {lidas} no materiais.csv, {novas} novos no banco")
    if escondidos:
        print(f"  materiais: {escondidos} saíram do materiais.csv e foram escondidos do site")

    livros = carregar_livros(con)
    print(f"  livros: {livros} carregados do {ARQ_LIVROS.name}" if livros
          else f"  livros: {ARQ_LIVROS.name} não encontrado (a seção de livros fica vazia)")

    problemas = []
    if con.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
        problemas.append("integrity_check falhou")
    if con.execute("PRAGMA foreign_key_check").fetchall():
        problemas.append("foreign_key_check encontrou ligações quebradas")
    resumo = {}
    tabelas = ("usuario", "materiais", "favorito", "acesso", "teste_vocacional", "livros")
    for tabela in tabelas:
        quantidade = con.execute(f"SELECT COUNT(*) FROM {tabela}" ).fetchone()[0]
        resumo[tabela] = quantidade
    con.close()
    if problemas:
        sys.exit("FALHOU: " + "; ".join(problemas))
    print(f"OK. Linhas por tabela: {resumo}")


if __name__ == "__main__":
    principal()
