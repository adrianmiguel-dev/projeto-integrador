from flask import request, render_template, redirect, session, url_for
from utils import estrutura
import os


app, usuarioDAO, cursosDAO, materiaisDAO, iesDAO = estrutura()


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
            return redirect("/perfil")

        return "E-mail ou senha incorretos."

    return render_template("login.html")


@app.route("/perfil")
def perfil():

    id_user = session.get("usuario_id")

    if not id_user:
        return redirect(url_for("login"))

    usuario = usuarioDAO.buscar_por_id(id_user)

    return render_template(
        "perfil_user.html",
        usuario=usuario
    )


@app.route("/conteudo")
def cursos():
    return render_template("conteudo.html")


@app.route("/materiais", methods=["GET"])
def materiais():

    busca = request.args.get("busca")

    macromaterias = request.args.getlist("macromateria")

    modalidade = request.args.get("modalidade")

    if request.args.get("todas_materias"):
        macromaterias = []

    materiais = materiaisDAO.buscar(
        busca=busca,
        macromateria=macromaterias,
        modalidade=modalidade
    )

    return render_template(
        "materiais.html",
        materiais=materiais
    )


@app.route("/cursos_facul", methods=["GET"])
def c_f():

    busca = request.args.get("busca")

    areas = request.args.getlist("area")
    if "" in areas or not areas:
        areas = []

    estado = request.args.get("estado")
    cidade = request.args.get("cidade")
    grau = request.args.get("grau")
    rede = request.args.get("rede")

    cursos = cursosDAO.buscar(
        busca=busca,
        area=areas,
        grau=grau,
        estado=estado,
        cidade=cidade,
        rede=rede,
    )

    lista_estados = iesDAO.listar_estados()
    lista_cidades = iesDAO.listar_cidades_por_estado(estado) if estado else []
    lista_areas = cursosDAO.listar_areas()

    return render_template(
        "cursos_facul.html",
        cursos=cursos,
        estados=lista_estados,
        cidades=lista_cidades,
        areas=lista_areas,
    )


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

    return render_template("cadastro.html")


if __name__ == "__main__":
    app.run()