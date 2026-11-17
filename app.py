from functools import wraps
from urllib.parse import urlsplit

from flask import request, render_template, redirect, session, url_for, abort, flash
from utils import estrutura
from palavras_chave import areas_para_busca, corresponde, materias_para_busca
from teste_vocacional import QUESTIONARIO, calcular_resultado
from dao.favoritoDAO import FavoritoDAO
from dao.acessoDAO import AcessoDAO
import os
import time


app, usuarioDAO, cursosDAO, materiaisDAO, iesDAO = estrutura()
favoritoDAO = FavoritoDAO()
acessoDAO = AcessoDAO()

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


@app.context_processor
def dados_do_layout():
    """Disponível em todos os templates (a navbar usa para mostrar a conta)."""
    return {"usuario_atual": usuario_logado(), "squad_united_url": SQUAD_UNITED_URL}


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

    cursos = []
    for curso in cursosDAO.buscar():
        if corresponde(termo, curso.NOME_CURSO, curso.ies.NOME_IES, curso.ies.SG_IES):
            cursos.append(curso)
    cursos.sort(key=lambda curso: not corresponde(termo, curso.NOME_CURSO))

    areas_ligadas = areas_para_busca(termo, cursosDAO.listar_areas())

    return materiais, cursos, areas_ligadas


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
    """Ids dos cursos (ou materiais) salvos por quem está logado; vazio para visitante."""
    id_user = session.get("usuario_id")
    if not id_user:
        return set()
    return favoritoDAO.ids_do_usuario(id_user, tipo)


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
        "materiais": materiaisDAO.contar(),
    }
    return render_template("index.html", numeros=numeros, areas=cursosDAO.contar_por_area())


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email")
        senha = request.form.get("senha")

        usuario = usuarioDAO.buscar_por_email(email)

        proximo = destino_seguro(request.form.get("next"))

        if usuario and usuario.SEN_USER == senha:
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

    # Itens salvos por último (junta cursos e materiais numa lista só)
    cursos_por_id = {}
    for curso in cursos_salvos:
        cursos_por_id[curso.ID_CURSO] = curso
    materiais_por_id = {}
    for material in materiais_salvos:
        materiais_por_id[material.ID_MATERIAL] = material

    salvos_recentes = []
    for favorito in favoritoDAO.recentes(usuario.ID_USER, 4):
        if favorito.TIPO == "curso" and favorito.ID_ITEM in cursos_por_id:
            salvos_recentes.append({"tipo": "curso", "item": cursos_por_id[favorito.ID_ITEM]})
        elif favorito.TIPO == "material" and favorito.ID_ITEM in materiais_por_id:
            salvos_recentes.append({"tipo": "material", "item": materiais_por_id[favorito.ID_ITEM]})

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

    return render_template(
        "perfil_user.html",
        usuario=usuario,
        cursos_salvos=cursos_salvos,
        materiais_salvos=materiais_salvos,
        salvos_recentes=salvos_recentes,
        cursos_vistos=cursos_vistos,
        areas_de_interesse=areas_de_interesse,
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
    if request.form.get("senha") != usuario.SEN_USER:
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

    if tipo not in ("curso", "material") or not isinstance(id_item, int) or isinstance(id_item, bool):
        return {"erro": "Pedido inválido."}, 400

    # só dá para salvar um item que existe
    if tipo == "curso":
        item = cursosDAO.buscar_por_id(id_item)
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
    areas_ligadas = []
    if termo:
        materiais, cursos, areas_ligadas = pesquisar(termo)

    return render_template(
        "conteudo.html",
        termo=termo,
        materiais=materiais,
        cursos=cursos[:LIMITE_CURSOS_PESQUISA],
        total_cursos=len(cursos),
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


@app.route("/materiais", methods=["GET"])
def materiais():

    busca = (request.args.get("busca") or "").strip()
    macromaterias = [m for m in request.args.getlist("macromateria") if m]

    modalidade = request.args.get("modalidade")

    if request.args.get("todas_materias"):
        macromaterias = []

    if busca:

        todos = materiaisDAO.buscar(
            busca=None,
            macromateria=[],
            modalidade=modalidade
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

        macros_sel = []

    else:
        resultados = materiaisDAO.buscar(
            busca=None,
            macromateria=macromaterias,
            modalidade=modalidade
        )
        macros_sel = macromaterias

    return render_template(
        "materiais.html",
        materiais=resultados,
        busca=busca,
        macros_sel=macros_sel,
        favoritos=ids_favoritos("material"),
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

    if busca:
        # MODO BUSCA: o texto digitado manda. As áreas da lateral NÃO entram
        # (elas só valem quando não há texto), para os dois não se misturarem.
        # Localização/grau/rede continuam valendo como refinamento.
        todos = cursosDAO.buscar(
            busca=None,
            area=[],
            grau=grau,
            estado=estado,
            cidade=cidade,
            rede=rede,
            modalidade=modalidade,
        )

        # 1) Resultados da busca: o texto aparece no nome do curso ou da
        #    universidade (palavra inteira; "ti" não casa com Matemática).
        resultados = [
            c for c in todos
            if corresponde(busca, c.NOME_CURSO, c.ies.NOME_IES, c.ies.SG_IES)
        ]
        # Quem tem o termo no nome do curso vem primeiro (ordem estável).
        resultados.sort(key=lambda c: not corresponde(busca, c.NOME_CURSO))

        # 2) Áreas relacionadas: cursos das áreas ligadas ao termo
        #    (veja palavras_chave.py) que ainda não estão nos resultados.
        areas_relacionadas = areas_para_busca(busca, lista_areas)
        ja_listados = {c.ID_CURSO for c in resultados}
        relacionados = [
            c for c in todos
            if c.AREA_CURSO in areas_relacionadas and c.ID_CURSO not in ja_listados
        ]

        areas_sel = []

        # A busca por palavra é feita no Python, então a lista é fatiada aqui.
        total = len(resultados)
        total_ies = len({c.ID_IES for c in resultados})
        ultima_pagina = max(1, -(-total // CURSOS_POR_PAGINA))
        pagina = min(pagina, ultima_pagina)
        inicio = (pagina - 1) * CURSOS_POR_PAGINA
        resultados = resultados[inicio:inicio + CURSOS_POR_PAGINA]

        # Os relacionados são um complemento: só na última página e poucos de cada vez.
        total_relacionados = len(relacionados)
        if pagina == ultima_pagina:
            relacionados = relacionados[:LIMITE_RELACIONADOS]
        else:
            relacionados = []

    else:
        # MODO ÁREAS: filtro pelos checkboxes da lateral. O banco devolve só a página pedida.
        resultados, total, total_ies = cursosDAO.buscar(
            busca=None,
            area=areas,
            grau=grau,
            estado=estado,
            cidade=cidade,
            rede=rede,
            modalidade=modalidade,
            pagina=pagina,
            por_pagina=CURSOS_POR_PAGINA,
        )
        ultima_pagina = max(1, -(-total // CURSOS_POR_PAGINA))

        # pediu uma página depois da última: mostra a última
        if pagina > ultima_pagina:
            pagina = ultima_pagina
            resultados, total, total_ies = cursosDAO.buscar(
                busca=None,
                area=areas,
                grau=grau,
                estado=estado,
                cidade=cidade,
                rede=rede,
                modalidade=modalidade,
                pagina=pagina,
                por_pagina=CURSOS_POR_PAGINA,
            )

        relacionados = []
        total_relacionados = 0
        areas_relacionadas = []
        areas_sel = areas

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

@app.route("/curso/<int:id_curso>")
def curso_detalhe(id_curso):
    curso = cursosDAO.buscar_por_id(id_curso)

    if curso is None:
        abort(404)

    # histórico: alimenta "Vistos recentemente" no perfil
    if usuario_logado() is not None:
        acessoDAO.registrar(session["usuario_id"], "curso", id_curso)

    return render_template("curso_detalhe.html", curso=curso, favoritos=ids_favoritos("curso"))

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

    return resultado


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

