from functools import wraps
from urllib.parse import urlsplit

from flask import request, render_template, redirect, session, url_for
from utils import estrutura
from palavras_chave import areas_para_busca, corresponde, materias_para_busca
from teste_vocacional import QUESTIONARIO, calcular_resultado
import os


app, usuarioDAO, cursosDAO, materiaisDAO, iesDAO = estrutura()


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
                return {"erro": "Faça login para continuar.",
                        "login": url_for("login", next=url_for("teste_vocacional"))}, 401
            return redirect(url_for("login", next=request.path))
        return rota(*args, **kwargs)
    return protegida


@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email")
        senha = request.form.get("senha")

        usuario = usuarioDAO.buscar_por_email(email)

        if usuario and usuario.SEN_USER == senha:
            session["usuario_id"] = usuario.ID_USER
            return redirect(destino_seguro(request.form.get("next")) or "/perfil")

        return "E-mail ou senha incorretos."

    return render_template("auth.html", aba="login",
                           proximo=destino_seguro(request.args.get("next")))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("inicio"))

@app.route("/perfil")
def perfil():

    id_user = session.get("usuario_id")

    if not id_user:
        return redirect(url_for("login"))

    usuario = usuarioDAO.buscar_por_id(id_user)

    return render_template("perfil_user.html",usuario=usuario)


@app.route("/perfil/editar", methods=["POST"])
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


@app.route("/sobre")
@app.route("/sobrenos")
def sobre():
    return render_template("sobre.html")


@app.route("/conteudo")
def cursos():
    return render_template("conteudo.html")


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
        macros_sel=macros_sel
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

    else:
        # MODO ÁREAS: filtro pelos checkboxes da lateral.
        resultados = cursosDAO.buscar(
            busca=None,
            area=areas,
            grau=grau,
            estado=estado,
            cidade=cidade,
            rede=rede,
            modalidade=modalidade,
        )
        relacionados = []
        areas_relacionadas = []
        areas_sel = areas

    return render_template(
        "cursos_facul.html",
        cursos=resultados,
        relacionados=relacionados,
        areas_relacionadas=areas_relacionadas,
        busca=busca,
        areas_sel=areas_sel,
        estados=lista_estados,
        cidades=lista_cidades,
        areas=lista_areas,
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

    return resultado


@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():

    if request.method == "POST":

        nome = request.form.get("nome")
        email = request.form.get("email")
        senha = request.form.get("senha")
        confirmar_senha = request.form.get("confirmar_senha")

        if senha != confirmar_senha:
            return "As senhas não são iguais."

        usuarioDAO.cadastrar(nome, email, senha)

        return redirect(url_for("login"))

    return render_template("auth.html", aba="cadastro")



if __name__ == "__main__":
    app.run()

