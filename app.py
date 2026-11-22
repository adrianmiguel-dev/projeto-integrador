from functools import wraps
from urllib.parse import urlsplit

from flask import request, render_template, redirect, session, url_for, abort, flash
from utils import estrutura
from palavras_chave import areas_para_busca, corresponde, materias_para_busca
from teste_vocacional import QUESTIONARIO, calcular_resultado
from dao.favoritoDAO import FavoritoDAO
from dao.acessoDAO import AcessoDAO
from dao.testeVocacionalDAO import TesteVocacionalDAO
from dao.livroDAO import LivroDAO
import os
import time


app, usuarioDAO, cursosDAO, materiaisDAO, iesDAO = estrutura()
favoritoDAO = FavoritoDAO()
acessoDAO = AcessoDAO()
testeVocacionalDAO = TesteVocacionalDAO()
livroDAO = LivroDAO()

# Endereço da plataforma do parceiro. Enquanto estiver vazio, o site não mostra
# nenhum botão que leve para fora (assim não existe link errado).
SQUAD_UNITED_URL = ""

# Parceiros mostrados em /parcerias. Para incluir outro: crie a página dele (template + rota)
# e acrescente um item aqui com o nome da função da rota em "pagina".
PARCEIROS = [
    {
        "nome": "Squad United",
        "resumo": "Plataforma de estudos para alunos do Ensino Médio, com videoaulas, materiais e quizzes organizados por matéria.",
        "logo": "uploads/site/parcerias/squadunited.jpeg",
        "pagina": "squad_united",
    },
]

# Fotos de perfil: ficam em static/uploads/usuarios/ e o banco guarda só o nome do arquivo.
PASTA_FOTOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "uploads", "usuarios")
TAMANHO_MAXIMO_FOTO = 2 * 1024 * 1024
app.config["MAX_CONTENT_LENGTH"] = 4 * 1024 * 1024

# Quantos cursos a página de pesquisa mostra (o restante fica em "Cursos e faculdades").
LIMITE_CURSOS_PESQUISA = 12
CURSOS_POR_PAGINA = 24
LIMITE_RELACIONADOS = 12


def usuario_logado():
    """Usuário da sessão, ou None. Confere no banco (sessão de conta apagada não vale)."""
    id_user = session.get("usuario_id")
    return usuarioDAO.buscar_por_id(id_user) if id_user else None


def destino_seguro(destino):
    """Aceita só caminhos internos do site (evita redirecionar para outro domínio)."""
    partes = urlsplit(destino or "")
    if destino and destino.startswith("/") and not destino.startswith("//") and not partes.netloc:
        return destino
    return None


def login_obrigatorio(rota):
    """Protege uma rota no servidor: visitante vai para o login (ou recebe 401 em JSON)."""
    @wraps(rota)
    def protegida(*args, **kwargs):
        if usuario_logado() is None:
            session.pop("usuario_id", None)
            if request.is_json or request.method != "GET":
                # depois do login, a pessoa volta para a página em que estava
                origem = destino_seguro(urlsplit(request.referrer or "").path)
                return {"erro": "Faça login para continuar.",
                        "login": url_for("login", next=origem)}, 401
            flash("Entre na sua conta para acessar essa página.", "info")
            return redirect(url_for("login", next=request.path))
        return rota(*args, **kwargs)
    return protegida


@app.template_filter("milhar")
def milhar(numero):
    """46150 -> "46.150". Nos templates: {{ total|milhar }}"""
    return f"{numero:,}".replace(",", ".")


@app.template_filter("decimal")
def decimal(numero):
    """44.0 -> "44,0"."""
    return f"{numero:.1f}".replace(".", ",")


@app.context_processor
def dados_do_layout():
    """Disponível em todos os templates (a navbar usa para mostrar a conta)."""
    return {
        "usuario_atual": usuario_logado(),
        "squad_united_url": SQUAD_UNITED_URL,
        # site e logo da instituição (dados/sites_ies.csv)
        "extras_ies": iesDAO.extras_de,
        # cursos escolhidos para comparar (marca os botões e o item do menu da conta)
        "comparando": ids_comparando(),
    }


def extensao_da_imagem(dados):
    """Reconhece a imagem pelos primeiros bytes do arquivo (não confia no nome)."""
    if dados.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if dados.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if dados[:4] == b"RIFF" and dados[8:12] == b"WEBP":
        return "webp"
    return None


def apagar_foto(nome_arquivo):
    # basename impede que um nome como "../app.py" apague algo fora da pasta de fotos
    if not nome_arquivo or os.path.basename(nome_arquivo) != nome_arquivo:
        return
    caminho = os.path.join(PASTA_FOTOS, nome_arquivo)
    if os.path.isfile(caminho):
        os.remove(caminho)


def pesquisar(termo):
    """Pesquisa única do site: usa a mesma regra das páginas de materiais e de cursos."""
    todos_materiais = materiaisDAO.buscar()

    materiais = []
    for material in todos_materiais:
        if corresponde(termo, material.material, material.macromateria):
            materiais.append(material)
    # quem tem o termo no título vem antes de quem só tem na matéria
    materiais.sort(key=lambda material: not corresponde(termo, material.material))

    # "álgebra" também traz os materiais de Matemática (veja palavras_chave.py)
    materias_do_site = set()
    for material in todos_materiais:
        materias_do_site.add(material.macromateria)
    materias_ligadas = materias_para_busca(termo, materias_do_site)
    for material in todos_materiais:
        if material.macromateria in materias_ligadas and material not in materiais:
            materiais.append(material)

    # os cursos são filtrados pelo banco, que devolve só os primeiros e o total
    cursos, total_cursos, _ = cursosDAO.buscar(busca=termo, pagina=1, por_pagina=LIMITE_CURSOS_PESQUISA)

    areas_ligadas = areas_para_busca(termo, cursosDAO.listar_areas())

    return materiais, cursos, total_cursos, areas_ligadas


def numeros_de_pagina(atual, ultima):
    """Números mostrados na paginação: 1, vizinhas da atual e a última. None vira "…"."""
    numeros = []
    for numero in range(1, ultima + 1):
        perto_da_atual = abs(numero - atual) <= 1
        if numero == 1 or numero == ultima or perto_da_atual:
            numeros.append(numero)
        elif numeros[-1] is not None:
            numeros.append(None)
    return numeros


def ids_favoritos(tipo):
    """Ids dos cursos, materiais ou livros salvos por quem está logado; vazio para visitante."""
    id_user = session.get("usuario_id")
    if not id_user:
        return set()
    return favoritoDAO.ids_do_usuario(id_user, tipo)


def ids_comparando():
    """Cursos escolhidos para comparar. Ficam na sessão de quem está logado
    e somem ao sair da conta (o logout limpa a sessão)."""
    if not session.get("usuario_id"):
        return []
    return session.get("comparar", [])


def data_brasileira(texto):
    """'2026-10-21 12:00:00' vira '21/10/2026'."""
    if not texto or len(texto) < 10:
        return ""
    ano, mes, dia = texto[:10].split("-")
    return dia + "/" + mes + "/" + ano


@app.route("/")
def inicio():
    numeros = {
        "cursos": cursosDAO.contar(),
        "instituicoes": iesDAO.contar(),
        "estados": len(cursosDAO.listar_estados()),
        # livros também são material de estudo: entram na mesma soma
        "materiais": materiaisDAO.contar() + livroDAO.contar(),
    }
    return render_template("index.html", numeros=numeros, areas=cursosDAO.contar_por_area())


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email")
        senha = request.form.get("senha")

        usuario = usuarioDAO.buscar_por_email(email)

        proximo = destino_seguro(request.form.get("next"))

        # a senha é conferida pelo hash (ver senhas.py)
        if usuario and usuarioDAO.conferir_senha(usuario, senha):
            session["usuario_id"] = usuario.ID_USER
            primeiro_nome = usuario.NOME_USER.split()[0]
            flash("Boas-vindas, " + primeiro_nome + "!", "ok")
            return redirect(proximo or "/perfil")

        flash("E-mail ou senha incorretos.", "erro")
        return redirect(url_for("login", next=proximo))

    return render_template("auth.html", aba="login",
                           proximo=destino_seguro(request.args.get("next")))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("inicio"))

@app.route("/perfil")
@login_obrigatorio
def perfil():
    usuario = usuario_logado()

    cursos_salvos = cursosDAO.buscar_por_ids(ids_favoritos("curso"))
    materiais_salvos = materiaisDAO.buscar_por_ids(ids_favoritos("material"))
    livros_salvos = livroDAO.buscar_por_ids(ids_favoritos("livro"))

    # Itens salvos por último (junta cursos, materiais e livros numa lista só)
    cursos_por_id = {}
    for curso in cursos_salvos:
        cursos_por_id[curso.ID_CURSO] = curso
    materiais_por_id = {}
    for material in materiais_salvos:
        materiais_por_id[material.ID_MATERIAL] = material
    livros_por_id = {}
    for livro in livros_salvos:
        livros_por_id[livro.ID_LIVRO] = livro

    salvos_recentes = []
    for favorito in favoritoDAO.recentes(usuario.ID_USER, 4):
        if favorito.TIPO == "curso" and favorito.ID_ITEM in cursos_por_id:
            salvos_recentes.append({"tipo": "curso", "item": cursos_por_id[favorito.ID_ITEM]})
        elif favorito.TIPO == "material" and favorito.ID_ITEM in materiais_por_id:
            salvos_recentes.append({"tipo": "material", "item": materiais_por_id[favorito.ID_ITEM]})
        elif favorito.TIPO == "livro" and favorito.ID_ITEM in livros_por_id:
            salvos_recentes.append({"tipo": "livro", "item": livros_por_id[favorito.ID_ITEM]})

    # Cursos abertos por último, na ordem em que foram vistos
    ids_vistos = acessoDAO.ids_recentes(usuario.ID_USER, "curso", 4)
    vistos_por_id = {}
    for curso in cursosDAO.buscar_por_ids(ids_vistos):
        vistos_por_id[curso.ID_CURSO] = curso
    cursos_vistos = []
    for id_curso in ids_vistos:
        if id_curso in vistos_por_id:
            cursos_vistos.append(vistos_por_id[id_curso])

    # Áreas dos cursos que o usuário salvou, da mais frequente para a menos
    contagem = {}
    for curso in cursos_salvos:
        contagem[curso.AREA_CURSO] = contagem.get(curso.AREA_CURSO, 0) + 1
    areas_de_interesse = sorted(contagem.items(), key=lambda par: (-par[1], par[0]))

    # Resultados do teste vocacional salvos no perfil (o mais novo primeiro)
    testes = testeVocacionalDAO.listar(usuario.ID_USER, 6)
    for teste in testes:
        teste["data"] = data_brasileira(teste["feito_em"])

    return render_template(
        "perfil_user.html",
        usuario=usuario,
        cursos_salvos=cursos_salvos,
        materiais_salvos=materiais_salvos,
        livros_salvos=livros_salvos,
        salvos_recentes=salvos_recentes,
        cursos_vistos=cursos_vistos,
        areas_de_interesse=areas_de_interesse,
        testes=testes,
        total_testes=testeVocacionalDAO.contar(usuario.ID_USER),
        membro_desde=data_brasileira(usuario.CRIADO_EM),
        aba=request.args.get("aba") or "visao",
        erro_excluir=request.args.get("erro") == "senha",
        aviso_foto=request.args.get("foto"),
    )


@app.route("/perfil/foto", methods=["POST"])
@login_obrigatorio
def enviar_foto():
    # a foto vai sempre para a conta de quem está logado: não existe id no formulário
    usuario = usuario_logado()

    arquivo = request.files.get("foto")
    if arquivo is None or arquivo.filename == "":
        return redirect(url_for("perfil", aba="configuracoes", foto="vazia"))

    dados = arquivo.read(TAMANHO_MAXIMO_FOTO + 1)
    if len(dados) > TAMANHO_MAXIMO_FOTO:
        return redirect(url_for("perfil", aba="configuracoes", foto="grande"))

    extensao = extensao_da_imagem(dados)
    if extensao is None:
        return redirect(url_for("perfil", aba="configuracoes", foto="formato"))

    # o horário no nome faz o navegador buscar a imagem nova em vez da antiga guardada
    nome = "usuario_" + str(usuario.ID_USER) + "_" + str(int(time.time())) + "." + extensao
    os.makedirs(PASTA_FOTOS, exist_ok=True)
    with open(os.path.join(PASTA_FOTOS, nome), "wb") as destino:
        destino.write(dados)

    foto_antiga = usuario.FOTO
    usuarioDAO.salvar_foto(usuario.ID_USER, nome)
    if foto_antiga != nome:
        apagar_foto(foto_antiga)

    return redirect(url_for("perfil", aba="configuracoes", foto="ok"))


@app.route("/perfil/foto/remover", methods=["POST"])
@login_obrigatorio
def remover_foto():
    usuario = usuario_logado()
    apagar_foto(usuario.FOTO)
    usuarioDAO.salvar_foto(usuario.ID_USER, None)
    return redirect(url_for("perfil", aba="configuracoes", foto="removida"))


@app.errorhandler(413)
def arquivo_grande_demais(erro):
    # o Flask barra envios acima de MAX_CONTENT_LENGTH antes de chegar na rota
    return redirect(url_for("perfil", aba="configuracoes", foto="grande"))


@app.route("/perfil/editar", methods=["POST"])
@login_obrigatorio
def editar_perfil():
    id_user = session.get("usuario_id")

    dados = request.get_json(silent=True) or {}
    nome = (dados.get("nome") or "").strip()
    email = (dados.get("email") or "").strip()

    if not nome or "@" not in email:
        return {"erro": "Informe um nome e um e-mail válidos."}, 400

    existente = usuarioDAO.buscar_por_email(email)
    if existente and existente.ID_USER != id_user:
        return {"erro": "Este e-mail já está em uso."}, 409

    usuarioDAO.atualizar(id_user, nome, email)
    return {"nome": nome, "email": email}


@app.route("/perfil/excluir", methods=["POST"])
@login_obrigatorio
def excluir_conta():
    usuario = usuario_logado()

    # a senha confirma que é mesmo o dono da conta pedindo a exclusão
    if not usuarioDAO.conferir_senha(usuario, request.form.get("senha")):
        return redirect(url_for("perfil", aba="configuracoes", erro="senha"))

    apagar_foto(usuario.FOTO)
    usuarioDAO.excluir(usuario.ID_USER)
    session.clear()
    return redirect(url_for("inicio"))


@app.route("/favoritos/alternar", methods=["POST"])
@login_obrigatorio
def alternar_favorito():
    dados = request.get_json(silent=True) or {}
    tipo = dados.get("tipo")
    id_item = dados.get("id")

    if tipo not in ("curso", "material", "livro") or not isinstance(id_item, int) or isinstance(id_item, bool):
        return {"erro": "Pedido inválido."}, 400

    # só dá para salvar um item que existe
    if tipo == "curso":
        item = cursosDAO.buscar_por_id(id_item)
    elif tipo == "livro":
        item = livroDAO.buscar_por_id(id_item)
    else:
        item = materiaisDAO.buscar_por_id(id_item)
    if item is None:
        return {"erro": "Este item não existe mais."}, 404

    salvo = favoritoDAO.alternar(session["usuario_id"], tipo, id_item)
    return {"salvo": salvo}


@app.route("/sobre")
@app.route("/sobrenos")
def sobre():
    return render_template("sobre.html")


@app.route("/conteudo")
def conteudo():
    termo = (request.args.get("q") or "").strip()

    materiais = []
    cursos = []
    total_cursos = 0
    areas_ligadas = []
    if termo:
        materiais, cursos, total_cursos, areas_ligadas = pesquisar(termo)

    return render_template(
        "conteudo.html",
        termo=termo,
        materiais=materiais,
        cursos=cursos,
        total_cursos=total_cursos,
        areas_ligadas=areas_ligadas,
        materias=materiaisDAO.listar_materias(),
        favoritos_curso=ids_favoritos("curso"),
        favoritos_material=ids_favoritos("material"),
    )


@app.route("/parceria/squad-united")
def squad_united():
    return render_template("squad_united.html")


@app.route("/parcerias")
def parcerias():
    return render_template("parcerias.html", parceiros=PARCEIROS)


# Ordem das matérias no site: redação, linguagens, exatas, natureza, humanas (como no Enem)
ORDEM_MATERIAS = [
    "Redação", "Português", "Literatura", "Inglês", "Espanhol", "Artes",
    "Matemática", "Física", "Química", "Biologia",
    "História", "Geografia", "Filosofia", "Sociologia",
]


@app.route("/materiais", methods=["GET"])
def materiais():

    busca = (request.args.get("busca") or "").strip()
    macromaterias = [m for m in request.args.getlist("macromateria") if m]

    modalidade = request.args.get("modalidade")
    # Tipo funciona como Matéria: dá para marcar vários; "Todos" = nenhum filtro
    tipos_sel = [t for t in request.args.getlist("tipo") if t]

    if request.args.get("todas_materias"):
        macromaterias = []
    if request.args.get("todos_tipos"):
        tipos_sel = []

    # Todos os filtros valem juntos: o texto procura só dentro das matérias e da
    # modalidade escolhidas.
    if busca:

        todos = materiaisDAO.buscar(
            busca=None,
            macromateria=macromaterias,
            modalidade=modalidade,
            tipo=tipos_sel
        )

        resultados = [
            m for m in todos
            if corresponde(busca, m.material, m.macromateria)
        ]
        resultados.sort(key=lambda m: not corresponde(busca, m.material))

        materias_da_busca = materias_para_busca(
            busca, {m.macromateria for m in todos}
        )
        ja_listados = {id(m) for m in resultados}
        resultados += [
            m for m in todos
            if m.macromateria in materias_da_busca and id(m) not in ja_listados
        ]

        macros_sel = macromaterias

    else:
        resultados = materiaisDAO.buscar(
            busca=None,
            macromateria=macromaterias,
            modalidade=modalidade,
            tipo=tipos_sel
        )
        macros_sel = macromaterias

    # Livros indicados (Google Books, ver importar_livros.py):
    # com matérias escolhidas, até 4 de cada; com "Todas", 1 de cada matéria
    if macros_sel:
        livros = livroDAO.listar_por_materias(macros_sel, 4)
    else:
        livros = livroDAO.listar_por_materias(ORDEM_MATERIAS, 1)

    return render_template(
        "materiais.html",
        materiais=resultados,
        busca=busca,
        macros_sel=macros_sel,
        lista_materias=ORDEM_MATERIAS,
        tipos=materiaisDAO.listar_tipos(),
        tipos_sel=tipos_sel,
        livros=livros,
        total_livros=sum(len(lista) for _, lista in livros),
        favoritos=ids_favoritos("material"),
        favoritos_livro=ids_favoritos("livro"),
    )


@app.route("/cursos_facul", methods=["GET"])
def c_f():

    busca = (request.args.get("busca") or "").strip()

    # "Todas as áreas" envia area="" -> descartamos os valores vazios
    areas = [a for a in request.args.getlist("area") if a]

    estado = request.args.get("estado") or None
    cidade = (request.args.get("cidade") or None) if estado else None
    grau = request.args.get("grau")
    rede = request.args.get("rede")
    modalidade = request.args.get("modalidade") or None
    lista_estados = cursosDAO.listar_estados()
    lista_cidades = cursosDAO.listar_cidades_por_estado(estado) if estado else []
    lista_areas = cursosDAO.listar_areas()

    # página pedida no endereço (?pagina=3); qualquer coisa estranha vira 1
    pagina = request.args.get("pagina", "1")
    pagina = int(pagina) if pagina.isdigit() and int(pagina) >= 1 else 1

    # Todos os filtros valem juntos: texto, áreas, localização, grau, rede e modalidade.
    areas_do_filtro = areas

    refinos = {
        "grau": grau,
        "estado": estado,
        "cidade": cidade,
        "rede": rede,
        "modalidade": modalidade,
    }

    # O banco filtra (inclusive pelo texto) e devolve só os cursos da página pedida.
    resultados, total, total_ies = cursosDAO.buscar(
        busca=busca, area=areas_do_filtro, pagina=pagina, por_pagina=CURSOS_POR_PAGINA, **refinos
    )
    ultima_pagina = max(1, -(-total // CURSOS_POR_PAGINA))

    # pediu uma página depois da última: mostra a última
    if pagina > ultima_pagina:
        pagina = ultima_pagina
        resultados, total, total_ies = cursosDAO.buscar(
            busca=busca, area=areas_do_filtro, pagina=pagina, por_pagina=CURSOS_POR_PAGINA, **refinos
        )

    # Cursos relacionados: das áreas ligadas ao termo (veja palavras_chave.py) e que não
    # estão no resultado. São um complemento: só na última página e poucos de cada vez.
    relacionados = []
    total_relacionados = 0
    areas_relacionadas = []
    # Só quando a pessoa não escolheu áreas: se escolheu, ela já disse onde quer procurar.
    if busca and not areas:
        areas_relacionadas = areas_para_busca(busca, lista_areas)
    if areas_relacionadas and pagina == ultima_pagina:
        relacionados, total_relacionados, _ = cursosDAO.buscar(
            area=areas_relacionadas, fora_da_busca=busca, pagina=1, por_pagina=LIMITE_RELACIONADOS, **refinos
        )

    areas_sel = areas_do_filtro

    # filtros atuais, para os links das páginas não perderem o que foi escolhido
    filtros = request.args.to_dict(flat=False)
    filtros.pop("pagina", None)

    return render_template(
        "cursos_facul.html",
        cursos=resultados,
        total=total,
        total_ies=total_ies,
        pagina=pagina,
        ultima_pagina=ultima_pagina,
        paginas=numeros_de_pagina(pagina, ultima_pagina),
        filtros=filtros,
        relacionados=relacionados,
        total_relacionados=total_relacionados,
        areas_relacionadas=areas_relacionadas,
        busca=busca,
        areas_sel=areas_sel,
        estados=lista_estados,
        cidades=lista_cidades,
        areas=lista_areas,
        favoritos=ids_favoritos("curso"),
    )

def numero_da_pagina():
    """Página pedida no endereço (?pagina=3); qualquer coisa estranha vira 1."""
    pagina = request.args.get("pagina", "1")
    if pagina.isdigit() and int(pagina) >= 1:
        return int(pagina)
    return 1


@app.route("/instituicoes")
def instituicoes():
    busca = (request.args.get("busca") or "").strip()
    estado = request.args.get("estado") or None
    rede = request.args.get("rede") or None
    tipo = request.args.get("tipo") or None
    pagina = numero_da_pagina()

    # A cidade depende do estado: trocou de estado, a cidade antiga deixa de valer.
    cidades = []
    if estado:
        cidades = iesDAO.listar_cidades_por_estado(estado)
    cidade = request.args.get("cidade") or None
    if cidade not in cidades:
        cidade = None

    filtros_ies = {"busca": busca, "estado": estado, "cidade": cidade, "rede": rede, "tipo": tipo}
    lista, total = iesDAO.buscar(pagina=pagina, por_pagina=CURSOS_POR_PAGINA, **filtros_ies)
    ultima_pagina = max(1, -(-total // CURSOS_POR_PAGINA))
    if pagina > ultima_pagina:
        pagina = ultima_pagina
        lista, total = iesDAO.buscar(pagina=pagina, por_pagina=CURSOS_POR_PAGINA, **filtros_ies)

    filtros = request.args.to_dict(flat=False)
    filtros.pop("pagina", None)

    return render_template(
        "instituicoes.html",
        instituicoes=lista,
        total=total,
        busca=busca,
        estados=iesDAO.listar_estados(),
        cidades=cidades,
        cidade=cidade,
        tipos=iesDAO.listar_tipos(),
        pagina=pagina,
        ultima_pagina=ultima_pagina,
        paginas=numeros_de_pagina(pagina, ultima_pagina),
        filtros=filtros,
    )


@app.route("/instituicao/<int:id_ies>")
def instituicao_detalhe(id_ies):
    ies = iesDAO.buscar_por_id(id_ies)
    if ies is None:
        abort(404)

    busca = (request.args.get("busca") or "").strip()
    area = request.args.get("area") or None
    grau = request.args.get("grau") or None
    modalidade = request.args.get("modalidade") or None
    pagina = numero_da_pagina()

    # Cidade onde o curso é oferecido. Vem como "UF/Cidade" (ex.: "SP/Campinas"),
    # porque há cidades com o mesmo nome em estados diferentes.
    locais = cursosDAO.listar_locais_da_ies(id_ies)
    local = request.args.get("local") or None
    estado = None
    cidade = None
    if local and "/" in local:
        estado, cidade = local.split("/", 1)
        if (estado, cidade) not in locais:
            local = None
            estado = None
            cidade = None

    # Os cursos desta instituição, com os mesmos filtros da página de cursos.
    filtros_curso = {
        "busca": busca,
        "area": area,
        "grau": grau,
        "modalidade": modalidade,
        "estado": estado,
        "cidade": cidade,
        "id_ies": id_ies,
    }
    cursos, total, _ = cursosDAO.buscar(pagina=pagina, por_pagina=CURSOS_POR_PAGINA, **filtros_curso)
    ultima_pagina = max(1, -(-total // CURSOS_POR_PAGINA))
    if pagina > ultima_pagina:
        pagina = ultima_pagina
        cursos, total, _ = cursosDAO.buscar(pagina=pagina, por_pagina=CURSOS_POR_PAGINA, **filtros_curso)

    # números de cada área com os mesmos filtros da lista (cidade, texto, grau, modalidade)
    areas = cursosDAO.contar_por_area(
        id_ies=id_ies, busca=busca, grau=grau, modalidade=modalidade, estado=estado, cidade=cidade
    )
    total_geral = 0
    nomes_das_areas = []
    for nome_area, quantidade in areas:
        total_geral = total_geral + quantidade
        nomes_das_areas.append(nome_area)
    # a área escolhida continua aparecendo (com 0) mesmo sem cursos nos outros filtros
    if area and area not in nomes_das_areas:
        areas.append((area, 0))
        areas.sort()

    tem_filtro = bool(busca or area or grau or modalidade or local)

    filtros = request.args.to_dict(flat=False)
    filtros.pop("pagina", None)
    filtros["id_ies"] = id_ies

    return render_template(
        "instituicao.html",
        ies=ies,
        extra=iesDAO.extras_de(id_ies),
        cursos=cursos,
        total=total,
        total_geral=total_geral,
        areas=areas,
        area_atual=area,
        locais=locais,
        local=local,
        busca=busca,
        tem_filtro=tem_filtro,
        pagina=pagina,
        ultima_pagina=ultima_pagina,
        paginas=numeros_de_pagina(pagina, ultima_pagina),
        filtros=filtros,
        favoritos=ids_favoritos("curso"),
    )


MAXIMO_COMPARAR = 3


def ids_para_comparar(texto):
    """"2860,148,7497" -> [2860, 148, 7497]. Ignora o que não é número e repetidos; no máximo 3."""
    ids = []
    for parte in (texto or "").split(","):
        parte = parte.strip()
        if parte.isdigit() and int(parte) not in ids:
            ids.append(int(parte))
    return ids[:MAXIMO_COMPARAR]


def maior_de_cada_linha(colunas, campos):
    """Para cada campo numérico, o maior valor entre os cursos (para destacar na tabela)."""
    maiores = {}
    for campo in campos:
        valores = [coluna[campo] for coluna in colunas if coluna[campo] is not None]
        if len(colunas) > 1 and valores:
            maiores[campo] = max(valores)
    return maiores


@app.route("/comparar")
@login_obrigatorio
def comparar():
    # Um link com ?cursos=1,2,3 (ex.: enviado por um colega) vira a comparação atual.
    if request.args.get("cursos"):
        pedidos = ids_para_comparar(request.args.get("cursos"))
        existentes = []
        for curso in cursosDAO.buscar_por_ids(pedidos):
            existentes.append(curso.ID_CURSO)
        escolhidos = []
        for id_curso in pedidos:  # mantém a ordem do link
            if id_curso in existentes:
                escolhidos.append(id_curso)
        session["comparar"] = escolhidos
        return redirect(url_for("comparar"))

    ids = ids_comparando()

    # o banco devolve em ordem alfabética; aqui volta para a ordem em que a pessoa escolheu
    por_id = {}
    for curso in cursosDAO.buscar_por_ids(ids):
        por_id[curso.ID_CURSO] = curso

    colunas = []
    for id_curso in ids:
        if id_curso not in por_id:
            continue
        curso = por_id[id_curso]
        candidatos_por_vaga = None
        if curso.QT_VAGAS:
            candidatos_por_vaga = round(curso.QT_INSCRITOS / curso.QT_VAGAS, 1)
        colunas.append({
            "curso": curso,
            "vagas": curso.QT_VAGAS,
            "inscritos": curso.QT_INSCRITOS,
            "candidatos_por_vaga": candidatos_por_vaga,
            "matriculados": curso.QT_MATRICULADOS,
            "ingressantes": curso.QT_INGRESSANTES,
            "concluintes": curso.QT_CONCLUINTES,
        })

    numeros = ["vagas", "inscritos", "candidatos_por_vaga", "matriculados", "ingressantes", "concluintes"]

    tem_ead = False
    for coluna in colunas:
        if coluna["curso"].MODALIDADE == "EAD":
            tem_ead = True

    return render_template(
        "comparar.html",
        colunas=colunas,
        maiores=maior_de_cada_linha(colunas, numeros),
        tem_ead=tem_ead,
        maximo=MAXIMO_COMPARAR,
    )


@app.route("/comparar/alternar", methods=["POST"])
@login_obrigatorio
def alternar_comparar():
    """Põe ou tira um curso da comparação (chamado pelo static/js/comparar.js)."""
    dados = request.get_json(silent=True) or {}
    id_curso = dados.get("id")
    if not isinstance(id_curso, int) or isinstance(id_curso, bool):
        return {"erro": "Pedido inválido."}, 400
    if cursosDAO.buscar_por_id(id_curso) is None:
        return {"erro": "Este curso não existe mais."}, 404

    ids = list(ids_comparando())
    if id_curso in ids:
        ids.remove(id_curso)
        comparando = False
    elif len(ids) >= MAXIMO_COMPARAR:
        # não troca sozinho: a pessoa escolhe qual tirar
        return {"cheio": True, "comparando": False, "total": len(ids)}
    else:
        ids.append(id_curso)
        comparando = True

    session["comparar"] = ids
    return {"comparando": comparando, "total": len(ids)}


@app.route("/comparar/limpar", methods=["POST"])
@login_obrigatorio
def limpar_comparar():
    session["comparar"] = []
    return redirect(url_for("comparar"))


@app.route("/curso/<int:id_curso>")
def curso_detalhe(id_curso):
    curso = cursosDAO.buscar_por_id(id_curso)

    if curso is None:
        abort(404)

    # histórico: alimenta "Vistos recentemente" no perfil
    if usuario_logado() is not None:
        acessoDAO.registrar(session["usuario_id"], "curso", id_curso)

    # Números dos dois atalhos da página: em quantas outras instituições existe um curso
    # com o mesmo nome e quantos cursos esta instituição tem.
    _lista, outras_ies = cursosDAO.instituicoes_do_curso(curso.NOME_CURSO, curso.ID_IES, por_pagina=1)
    cursos_da_ies = 0
    for _area, quantidade in cursosDAO.contar_por_area(id_ies=curso.ID_IES):
        cursos_da_ies = cursos_da_ies + quantidade

    return render_template(
        "curso_detalhe.html",
        curso=curso,
        outras_ies=outras_ies,
        cursos_da_ies=cursos_da_ies,
        favoritos=ids_favoritos("curso"),
    )


@app.route("/curso/<int:id_curso>/outras-instituicoes")
def outras_instituicoes(id_curso):
    """O mesmo curso (nome exato) em outras instituições: uma linha por instituição."""
    curso = cursosDAO.buscar_por_id(id_curso)
    if curso is None:
        abort(404)

    pagina = numero_da_pagina()
    lista, total = cursosDAO.instituicoes_do_curso(curso.NOME_CURSO, curso.ID_IES, pagina, CURSOS_POR_PAGINA)
    ultima_pagina = max(1, -(-total // CURSOS_POR_PAGINA))
    if pagina > ultima_pagina:
        pagina = ultima_pagina
        lista, total = cursosDAO.instituicoes_do_curso(curso.NOME_CURSO, curso.ID_IES, pagina, CURSOS_POR_PAGINA)

    instituicoes = []
    for ies, ofertas, cidades, estados, cidade, uf in lista:
        # onde fica: "São Paulo/SP", "16 cidades (RJ)" ou "18 cidades em 4 estados"
        if cidades == 1:
            onde = cidade + "/" + uf
        elif estados == 1:
            onde = str(cidades) + " cidades (" + uf + ")"
        else:
            onde = str(cidades) + " cidades em " + str(estados) + " estados"
        instituicoes.append({"ies": ies, "ofertas": ofertas, "onde": onde})

    return render_template(
        "outras_instituicoes.html",
        curso=curso,
        instituicoes=instituicoes,
        total=total,
        pagina=pagina,
        ultima_pagina=ultima_pagina,
        paginas=numeros_de_pagina(pagina, ultima_pagina),
        filtros={"id_curso": id_curso},
    )

@app.route("/teste-vocacional", methods=["GET"])
@login_obrigatorio
def teste_vocacional():
    return render_template("teste_vocacional.html", questionario=QUESTIONARIO)


@app.route("/teste-vocacional/resultado", methods=["POST"])
@login_obrigatorio
def resultado_teste_vocacional():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return {"erro": "Não foi possível ler suas respostas. Tente novamente."}, 400

    try:
        resultado = calcular_resultado(dados.get("respostas"), cursosDAO)
    except ValueError as erro:
        return {"erro": str(erro)}, 400

    for area in resultado["areas"]:
        area["url_cursos"] = url_for("c_f", area=area["nome"])

    # guarda o último resultado na sessão: o botão "Salvar no perfil" salva este,
    # calculado aqui no servidor (assim ninguém salva um resultado inventado)
    session["ultimo_teste"] = [
        {"id": area["id"], "nome": area["nome"], "afinidade": area["afinidade_relativa"]}
        for area in resultado["areas"]
    ]
    return resultado


@app.route("/teste-vocacional/salvar", methods=["POST"])
@login_obrigatorio
def salvar_teste_vocacional():
    areas = session.pop("ultimo_teste", None)
    if not areas:
        return {"erro": "Faça o teste antes de salvar o resultado."}, 400

    testeVocacionalDAO.salvar(session["usuario_id"], areas)
    return {"salvo": True, "perfil": url_for("perfil", aba="teste")}


@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():

    if request.method == "POST":

        nome = request.form.get("nome")
        email = request.form.get("email")
        senha = request.form.get("senha")
        confirmar_senha = request.form.get("confirmar_senha")

        if not nome or not email or not senha:
            flash("Preencha nome, e-mail e senha.", "erro")
            return redirect(url_for("cadastro"))

        if senha != confirmar_senha:
            flash("As senhas não são iguais.", "erro")
            return redirect(url_for("cadastro"))

        if usuarioDAO.buscar_por_email(email):
            flash("Já existe uma conta com esse e-mail. Entre com ela.", "erro")
            return redirect(url_for("login"))

        usuarioDAO.cadastrar(nome, email, senha)

        flash("Conta criada! Entre com seu e-mail e senha.", "ok")
        return redirect(url_for("login"))

    return render_template("auth.html", aba="cadastro")



if __name__ == "__main__":
    app.run()

