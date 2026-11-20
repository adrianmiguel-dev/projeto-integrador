# Registro de mudanças (passo a passo)

## Passo 1: refazer o banco de dados
**Objetivo:** bancos em lugar fixo, com os dados completos do INEP e com tabelas prontas para as próximas funcionalidades.

**Mudou**
- NOVO `importar_dados.py`: gera `dados/catalogo.db` (faculdades com endereço + cursos) a partir dos CSVs do INEP.
- NOVO `preparar_banco.py`: cria/atualiza `dados/app.db` (usuários, materiais, favoritos, histórico) por migrações numeradas.
- `utils.py`: caminhos fixos em `dados/`; checa se os bancos existem e estão na versão certa; removido `db.create_all()`.
- `modelo/ies.py`, `modelo/cursos.py`, `modelo/materiais.py`: refletem as tabelas novas. `modelo/usuario.py`: só trocou a linha do `__bind_key__`.
- `dao/cursosDAO.py`, `app.py`, `templates/cursos_facul.html`: filtros por local do curso, filtro de modalidade, link do Google Maps.
- `.gitignore`: não versiona `dados/app.db` nem os CSVs do INEP.
- Apagar `seed_dados.py` (substituído).

**Não mudou:** telas de login/cadastro/perfil, regras de login, `palavras_chave.py`, `materiaisDAO.py`, `usuarioDAO.py`.

**Desfazer:** `git restore` nos arquivos acima (ou voltar a cópia do projeto antes do passo).

## Pendências (notadas, não mexidas)
- Senhas em texto puro (passo 2) e `SECRET_KEY` fixa (passo 3).
- `/perfil/editar` sem checagem de login (passo 4); cadastro sem validação de servidor (passo 5).
- Páginas sem rota: `/contato`, `/faleconosco`, `explorar_conteudos.html`; buscas da navbar e da home sem função.
- Estatísticas do perfil ainda são números fixos; `/conteudo` ainda é página estática.
- `/cursos_facul` sem paginação (impede usar o catálogo completo).
- Sem `@media`, ARIA e `alt` descritivos; sem `requirements.txt`.
