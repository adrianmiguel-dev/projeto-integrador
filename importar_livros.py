"""Livros indicados por matéria, com dados do Google Books.

A ESCOLHA dos livros é feita por vocês, no arquivo dados/livros.csv
(uma linha por livro: matéria, ID do Google Books e o título só para conferir).
Este script busca no Google os dados de cada ID (título, autores, capa, descrição,
link) e salva na tabela `livros` de dados/app.db. O site só lê essa tabela:
ele nunca chama o Google durante a navegação.

Precisa da chave no arquivo .env (ao lado deste arquivo):
    GOOGLE_BOOKS_KEY=sua_chave

Uso:
    python importar_livros.py --previa              # mostra o que salvaria, sem salvar
    python importar_livros.py                       # salva os livros do livros.csv
    python importar_livros.py --buscar Física       # procura candidatos (não salva nada)
    python importar_livros.py --buscar Física --texto "física para vestibular"
    python importar_livros.py --listar              # mostra o que já está salvo

Para trocar um livro: ache o ID com --buscar, troque a linha no livros.csv
e rode o script de novo.

Depois de salvar, o script também grava dados/livros_dados.csv (título, autores,
capa, link...). Esse arquivo vai para o git: o preparar_banco.py carrega os livros
dele, então quem clonar o projeto vê os livros sem precisar da chave do Google.
    python importar_livros.py --exportar            # só regrava o livros_dados.csv

Só usa a biblioteca padrão do Python.
"""

import argparse
import csv
import json
import os
import sqlite3
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
BANCO = RAIZ / "dados" / "app.db"
ARQ_LISTA = RAIZ / "dados" / "livros.csv"
ARQ_DADOS = RAIZ / "dados" / "livros_dados.csv"
COLUNAS_DADOS = ["macromateria", "GOOGLE_ID", "TITULO", "AUTORES", "EDITORA", "ANO",
                 "DESCRICAO", "CAPA_URL", "LINK"]
ARQ_ENV = RAIZ / ".env"
API = "https://www.googleapis.com/books/v1/volumes"
VERSAO_MINIMA = 5  # a tabela livros vem da migração 5 do preparar_banco.py

# Busca usada pelo --buscar quando não se passa --texto.
# "ensino médio" na busca traz livros PARA PROFESSORES; "enem"/"vestibular" traz livros para o aluno.
BUSCAS = {
    "Redação": "redação enem",
    "Português": "gramática língua portuguesa",
    "Literatura": "literatura brasileira",
    "Inglês": "inglês enem vestibular",
    "Espanhol": "espanhol para brasileiros",
    "Artes": "história da arte",
    "Matemática": "matemática enem",
    "Física": "física enem vestibular",
    "Química": "química enem vestibular",
    "Biologia": "biologia enem vestibular",
    "História": "história do brasil",
    "Geografia": "geografia enem vestibular",
    "Filosofia": "filosofia enem",
    "Sociologia": "sociologia enem",
}

# Na busca de candidatos, livros com estas palavras no título ficam de fora:
# são para professores, de outro assunto ou de provas/questões.
FORA_DO_TEMA = (
    "ensino de", "ensino da", "ensino do", "metodologia", "didatica", "pratica docente",
    "docente", "professor", "formacao de", "educacao fisica", "educacao matematica",
    "curriculo", "politicas educacionais", "pesquisa", "narrativas",
    "questoes", "simulado", "provas", "concurso", "do esporte", "gabarito", "atividades",
)
ANO_MINIMO = 1995


# ---------------------------------------------------------------- chave e lista

def ler_chave():
    """Lê GOOGLE_BOOKS_KEY do .env (ou de uma variável de ambiente com esse nome)."""
    if os.environ.get("GOOGLE_BOOKS_KEY"):
        return os.environ["GOOGLE_BOOKS_KEY"].strip()
    if ARQ_ENV.exists():
        for linha in ARQ_ENV.read_text(encoding="utf-8").splitlines():
            linha = linha.strip()
            if linha.startswith("GOOGLE_BOOKS_KEY="):
                return linha.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit("ERRO: coloque GOOGLE_BOOKS_KEY=sua_chave no arquivo .env (ao lado do app.py)")


def ler_lista():
    """Lê dados/livros.csv e devolve {matéria: [IDs]} na ordem do arquivo."""
    if not ARQ_LISTA.exists():
        sys.exit(f"ERRO: {ARQ_LISTA} não existe")
    lista = {}
    with open(ARQ_LISTA, encoding="utf-8-sig", newline="") as f:
        for n, linha in enumerate(csv.DictReader(f), start=2):
            materia = (linha.get("macromateria") or "").strip()
            google_id = (linha.get("google_id") or "").strip()
            if not materia or not google_id:
                sys.exit(f"ERRO livros.csv linha {n}: falta a matéria ou o google_id")
            if google_id not in lista.setdefault(materia, []):
                lista[materia].append(google_id)
    return lista


# ---------------------------------------------------------------- Google Books

def pedir(url):
    try:
        with urllib.request.urlopen(url, timeout=20) as resposta:
            return json.loads(resposta.read().decode("utf-8"))
    except urllib.error.HTTPError as erro:
        if erro.code == 404:
            return None
        detalhe = erro.read().decode("utf-8", "ignore")[:300]
        sys.exit(f"ERRO do Google Books ({erro.code}): {detalhe}")
    except urllib.error.URLError as erro:
        sys.exit(f"ERRO: sem conexão com o Google Books ({erro.reason})")


def buscar_por_id(google_id, chave):
    """Dados de um livro pelo ID. Devolve None se o ID não existir."""
    parametros = urllib.parse.urlencode({"key": chave})
    return pedir(f"{API}/{urllib.parse.quote(google_id)}?{parametros}")


def buscar_por_texto(texto, chave):
    parametros = urllib.parse.urlencode({
        "q": texto,
        "langRestrict": "pt",
        "printType": "books",
        "orderBy": "relevance",
        "maxResults": 40,
        "key": chave,
    })
    dados = pedir(f"{API}?{parametros}") or {}
    return dados.get("items", [])


def sem_acento(texto):
    texto = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in texto if not unicodedata.combining(c))


def para_https(url):
    return url.replace("http://", "https://", 1) if url else None


def dados_do_livro(item):
    """Transforma a resposta do Google no que vai para o banco. None se faltar o essencial."""
    info = item.get("volumeInfo", {})
    titulo = (info.get("title") or "").strip()
    if info.get("subtitle"):
        titulo = f"{titulo}: {info['subtitle'].strip()}"
    if not titulo or not item.get("id"):
        return None
    # Link para a página do livro no Google Books (o "infoLink" do Google às vezes
    # leva para a loja do Google Play, que pode nem ter o livro à venda)
    link = "https://books.google.com.br/books?" + urllib.parse.urlencode({"id": item["id"], "hl": "pt-BR"})
    descricao = (info.get("description") or "").strip()
    if len(descricao) > 400:
        descricao = descricao[:400].rsplit(" ", 1)[0] + "…"
    return {
        "GOOGLE_ID": item["id"],
        "TITULO": titulo,
        "AUTORES": ", ".join(info.get("authors") or []) or None,
        "EDITORA": info.get("publisher"),
        "ANO": (info.get("publishedDate") or "")[:4] or None,
        "DESCRICAO": descricao or None,
        "CAPA_URL": para_https((info.get("imageLinks") or {}).get("thumbnail")),
        "LINK": link,
        "_idioma": (info.get("language") or "").lower(),
    }


def escolher_candidatos(itens, quantos, descartes):
    """Para o --buscar: filtra a busca e prefere livros com capa e descrição."""
    def descartar(motivo):
        descartes[motivo] = descartes.get(motivo, 0) + 1

    candidatos, titulos_vistos = [], set()
    for posicao, item in enumerate(itens):
        livro = dados_do_livro(item)
        if not livro or not livro["AUTORES"]:
            descartar("sem título/autor/link")
            continue
        if livro["_idioma"] and not livro["_idioma"].startswith("pt"):
            descartar(f"idioma {livro['_idioma']}")
            continue
        if any(termo in sem_acento(livro["TITULO"]) for termo in FORA_DO_TEMA):
            descartar("fora do tema")
            continue
        if livro["ANO"] and livro["ANO"].isdigit() and int(livro["ANO"]) < ANO_MINIMO:
            descartar(f"antes de {ANO_MINIMO}")
            continue
        if livro["TITULO"].lower() in titulos_vistos:
            descartar("título repetido")
            continue
        titulos_vistos.add(livro["TITULO"].lower())
        nota = (0 if livro["CAPA_URL"] else 1) + (0 if livro["DESCRICAO"] else 1)
        candidatos.append((nota, posicao, livro))
    candidatos.sort(key=lambda c: (c[0], c[1]))
    return [livro for _, _, livro in candidatos[:quantos]]


# ---------------------------------------------------------------- banco

def abrir_banco():
    if not BANCO.exists():
        sys.exit(f"ERRO: {BANCO} não existe. Rode antes: python preparar_banco.py")
    con = sqlite3.connect(BANCO)
    if con.execute("PRAGMA user_version").fetchone()[0] < VERSAO_MINIMA:
        sys.exit("ERRO: o banco ainda não tem a tabela de livros. Rode antes: python preparar_banco.py")
    return con


def salvar_tudo(con, por_materia):
    """O livros.csv manda: os livros da lista ficam visíveis e o que saiu da lista
    fica escondido (ATIVO = 0). Um livro que continua na lista mantém o mesmo
    número (ID_LIVRO), para não sumir de quem o salvou no perfil."""
    con.execute("UPDATE livros SET ATIVO = 0")
    total = 0
    for materia, livros in por_materia.items():
        for livro in livros:
            con.execute(
                """INSERT INTO livros (macromateria, GOOGLE_ID, TITULO, AUTORES, EDITORA, ANO,
                                       DESCRICAO, CAPA_URL, LINK)
                   VALUES (:materia, :GOOGLE_ID, :TITULO, :AUTORES, :EDITORA, :ANO,
                           :DESCRICAO, :CAPA_URL, :LINK)
                   ON CONFLICT (macromateria, GOOGLE_ID) DO UPDATE SET
                       TITULO = excluded.TITULO, AUTORES = excluded.AUTORES,
                       EDITORA = excluded.EDITORA, ANO = excluded.ANO,
                       DESCRICAO = excluded.DESCRICAO, CAPA_URL = excluded.CAPA_URL,
                       LINK = excluded.LINK, ATIVO = 1, IMPORTADO_EM = datetime('now')""",
                {"materia": materia, **livro})
            total += 1
    con.commit()
    return total


def exportar(con):
    """Copia os livros visíveis do banco para dados/livros_dados.csv (vai para o git)."""
    linhas = con.execute(
        f"SELECT {', '.join(COLUNAS_DADOS)} FROM livros WHERE ATIVO = 1 ORDER BY ID_LIVRO").fetchall()
    with open(ARQ_DADOS, "w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.writer(arquivo)
        escritor.writerow(COLUNAS_DADOS)
        escritor.writerows(linhas)
    return len(linhas)


def mostrar(titulo, livros):
    print(f"\n== {titulo} ({len(livros)})")
    for n, livro in enumerate(livros, start=1):
        ano = f" ({livro['ANO']})" if livro["ANO"] else ""
        faltando = [nome for nome, campo in (("capa", "CAPA_URL"), ("descrição", "DESCRICAO")) if not livro[campo]]
        aviso = f"  [sem {', sem '.join(faltando)}]" if faltando else ""
        print(f"  {n}. {livro['TITULO']} — {livro['AUTORES'] or 'autor não informado'}{ano}{aviso}")
        print(f"     ID: {livro['GOOGLE_ID']}")


# ---------------------------------------------------------------- comandos

def importar(previa):
    chave = ler_chave()
    lista = ler_lista()
    con = None if previa else abrir_banco()
    por_materia, problemas = {}, []
    for materia, ids in lista.items():
        livros = []
        for google_id in ids:
            item = buscar_por_id(google_id, chave)
            livro = dados_do_livro(item) if item else None
            if livro:
                livros.append(livro)
            else:
                problemas.append(f"{materia}: ID {google_id} não encontrado no Google Books")
            time.sleep(0.2)  # sem pressa: não gasta a cota do Google à toa
        por_materia[materia] = livros
        mostrar(materia, livros)

    for problema in problemas:
        print(f"(aviso) {problema}")
    if previa:
        print("\nPrévia: nada foi salvo. Para salvar, rode sem --previa.")
    else:
        total = salvar_tudo(con, por_materia)
        print(f"\nPronto: {total} livro(s) salvos em {BANCO.name}.")
        print(f"{exportar(con)} livro(s) copiados para dados/{ARQ_DADOS.name} (commite esse arquivo).")


def buscar_candidatos(materia, texto):
    chave = ler_chave()
    texto = texto or BUSCAS.get(materia) or materia
    itens = buscar_por_texto(texto, chave)
    descartes = {}
    candidatos = escolher_candidatos(itens, 12, descartes)
    mostrar(f'{materia} — busca "{texto}"', candidatos)
    resumo = ", ".join(f"{motivo}: {n}" for motivo, n in descartes.items()) or "nenhum"
    print(f"     ({len(itens)} resultados do Google; descartados: {resumo})")
    print("\nNada foi salvo. Para usar um livro, copie o ID para o dados/livros.csv.")


def listar():
    con = abrir_banco()
    materia_atual = None
    for materia, titulo, autores, ano, google_id in con.execute(
            "SELECT macromateria, TITULO, AUTORES, ANO, GOOGLE_ID FROM livros ORDER BY macromateria, ID_LIVRO"):
        if materia != materia_atual:
            print(f"\n== {materia}")
            materia_atual = materia
        print(f"  - {titulo} — {autores or '?'} ({ano or '?'})  ID: {google_id}")


def principal():
    parser = argparse.ArgumentParser(description="Livros indicados do S.E.A. (Google Books)")
    parser.add_argument("--previa", action="store_true", help="mostra o que salvaria, sem salvar")
    parser.add_argument("--buscar", metavar="MATÉRIA", help="procura candidatos para uma matéria (não salva)")
    parser.add_argument("--texto", help="com --buscar: o texto da busca no Google Books")
    parser.add_argument("--listar", action="store_true", help="mostra os livros já salvos")
    parser.add_argument("--exportar", action="store_true",
                        help="copia os livros do banco para dados/livros_dados.csv (não precisa de chave)")
    args = parser.parse_args()

    if args.listar:
        listar()
    elif args.exportar:
        print(f"{exportar(abrir_banco())} livro(s) copiados para dados/{ARQ_DADOS.name}.")
    elif args.buscar:
        buscar_candidatos(args.buscar, args.texto)
    else:
        importar(args.previa)


if __name__ == "__main__":
    principal()
