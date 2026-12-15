<div align="center">

<img src="static/uploads/site/icon/sea_icon.png" alt="Logo do S.E.A." width="110">

# S.E.A. – Sistema de Estudos Acadêmicos

[![Typing SVG](https://readme-typing-svg.demolab.com?font=Inter&weight=600&size=20&pause=1200&color=1F6FA8&center=true&vCenter=true&width=560&lines=Cursos+e+faculdades+de+todo+o+Brasil;Dados+oficiais+do+Censo+da+Educa%C3%A7%C3%A3o+Superior;Teste+vocacional+e+compara%C3%A7%C3%A3o+de+cursos;Materiais+de+estudo+por+mat%C3%A9ria)](https://git.io/typing-svg)

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3-000000?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-banco-003B57?logo=sqlite&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black)
![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-green)

</div>

---

## Sobre o projeto

O S.E.A. é uma aplicação web que reúne, em um só lugar, **cursos superiores, instituições de ensino e materiais de estudo**. A ideia é ajudar quem está terminando o ensino médio, ou pensando em uma graduação, a pesquisar opções, comparar cursos e descobrir áreas que combinam com seus interesses.

Os dados de cursos e instituições vêm dos **microdados do Censo da Educação Superior 2024 (INEP)**:

- **46.150** cursos
- **2.561** instituições

Além disso, o site traz **29 materiais de estudo** e **36 livros indicados**, escolhidos à mão e organizados por matéria.

<!--
  DEMONSTRAÇÃO (opcional)
  Grave GIFs curtos do site (ex.: com o ScreenToGif ou o Peek), salve na pasta docs/
  e tire o comentário das linhas abaixo:

<div align="center">
  <img src="docs/busca.gif" alt="Busca de cursos com filtros" width="720">
  <img src="docs/comparar.gif" alt="Comparação de cursos" width="720">
</div>
-->

## Funcionalidades

**Para todos os visitantes**
- 🔎 Busca de cursos com filtros por área, grau, modalidade, rede, estado e cidade
- 🎓 Página de cada curso, com vagas, inscritos, candidatos por vaga, matriculados, ingressantes e concluintes
- 🏛️ Lista de instituições e página de cada uma, com os cursos separados por área
- 🔁 "Outras instituições": quem mais oferece o mesmo curso
- 📚 Materiais de estudo por matéria, incluindo Redação, Inglês e Espanhol, com descrição, tipo e fonte de cada um (MEC, IBGE, OBMEP, Khan Academy e outros), e filtros por matéria, tipo e modalidade
- 📖 Livros indicados para cada matéria, com capa e descrição (dados do Google Books)
- 📍 Endereço e mapa da instituição na página de cada curso
- 🤝 Página de parcerias, com a Squad United (plataforma de estudos para o ensino médio)
- 📱 Páginas adaptadas para celular

**Com conta criada**
- ❤️ Salvar cursos, materiais e livros nos favoritos
- 🕘 Histórico dos cursos vistos por último
- ⚖️ Comparar até três cursos lado a lado
- 🧭 Teste vocacional, com o resultado salvo no perfil
- 👤 Perfil com foto, itens salvos e resultados do teste

## Tecnologias

- **Servidor:** Python + Flask
- **Banco de dados:** SQLite, acessado pelo Flask-SQLAlchemy
- **Páginas:** HTML (Jinja), CSS e JavaScript puro
- **Senhas:** hash com o Werkzeug (vem com o Flask)

## Como rodar

```bash
# 1. ambiente virtual (opcional, mas recomendado)
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Linux / macOS

# 2. bibliotecas
pip install -r requirements.txt

# 3. banco do site (contas, favoritos, histórico, materiais)
python preparar_banco.py

# 4. (opcional) livros indicados: precisa da chave do Google Books no .env
#    copie .env.example para .env e preencha GOOGLE_BOOKS_KEY
#    os livros escolhidos ficam em dados/livros.csv
python importar_livros.py --previa   # confere sem salvar
python importar_livros.py            # salva

# 5. iniciar
python app.py
# ou, enquanto desenvolve (recarrega sozinho ao salvar e mostra os erros na página):
flask run --debug
```

Depois, abra **http://127.0.0.1:5000** no navegador.

> Não use o `--debug` num servidor público: a página de erro dele permite rodar código.

> O catálogo (`dados/catalogo_completo.db`) já vem no repositório. Para gerá-lo de novo a partir dos CSVs do INEP, use `python importar_dados.py` (veja `dados/LEIA-ME.md`).

## Estrutura

```
projeto-integrador/
├── app.py               # rotas e regras de acesso
├── utils.py             # cria o app e liga os bancos
├── senhas.py            # hash e conferência das senhas
├── teste_vocacional.py  # perguntas e cálculo do teste
├── palavras_chave.py    # busca sem acento e por palavras parecidas
├── preparar_banco.py    # cria/atualiza dados/app.db (migrações)
├── importar_dados.py    # gera o catálogo a partir do INEP
├── importar_livros.py   # traz livros do Google Books para o banco
├── conexao/             # conexão com o banco
├── modelo/              # tabelas (usuário, cursos, instituições...)
├── dao/                 # consultas ao banco
├── dados/               # bancos SQLite e CSVs
├── templates/           # páginas HTML
└── static/              # CSS, JavaScript e imagens
```

## Segurança

- Senhas guardadas como **hash**, nunca em texto puro
- Chave da sessão gerada na primeira execução e guardada em `instance/` (fora do git), não escrita no código
- Favoritos, comparação e perfil protegidos no servidor: só funcionam com login
- Cada usuário só altera a própria foto, com formato e tamanho conferidos
- Redirecionamentos depois do login só aceitam páginas do próprio site

## Equipe

Projeto de Escrita Científica desenvolvido por **Adrian Miguel da Silva Evangelista**, **Guilherme Sylvestre** e **Guilherme de Sousa**.

## Licença

Distribuído sob a licença MIT. Veja o arquivo [LICENSE](LICENSE).
