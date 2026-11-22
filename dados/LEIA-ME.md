# Bancos de dados do S.E.A. — guia rápido

## A regra que organiza tudo
Os dados foram separados em **dois arquivos, conforme quem escreve neles**:

| Arquivo | Conteúdo | Quem escreve | Git? | Como nasce |
|---|---|---|---|---|
| `dados/catalogo.db` | faculdades (com endereço) e cursos do INEP | ninguém; o site só **lê** | **Sim** | `python importar_dados.py` |
| `dados/app.db` | usuários, materiais, favoritos, histórico | o **site** | **Não** | `python preparar_banco.py` |
| `dados/materiais.csv` | lista de materiais, editável | você, num editor | Sim | já existe |
| `dados/livros.csv` | livros escolhidos por matéria (ID do Google Books) | você, num editor | Sim | já existe |
| `dados/fonte/*.CSV` | os 2 arquivos do INEP (450 MB) | — | Não (Drive) | baixar do INEP |

Por que separar: o catálogo é refeito do zero pelo importador a cada atualização dos dados do INEP. Se os materiais morassem nele, qualquer edição feita pelo site seria apagada. E o `app.db` tem contas de usuários, que nunca devem ir para o git.

## Tabelas

**catalogo.db** (somente leitura)
- `ies`: faculdade, sigla, rede, categoria, UF, município, endereço completo (pronto para o Google Maps), latitude/longitude (reservadas).
- `cursos`: um registro por curso do INEP (`ID_CURSO` = `CO_CURSO`), com área, grau, modalidade, **local do curso**, vagas, matrículas etc.
- `info_dados`: de onde e quando o banco foi gerado.

**app.db** (leitura e escrita)
- `usuario`: contas. `PAPEL` é `aluno` ou `admin`.
- `materiais`: links de estudo, com `TIPO`, `FONTE` e `DESCRICAO` (migração 4). `ATIVO = 0` esconde do site o material que saiu do CSV, sem apagar (favoritos continuam funcionando). `STATUS_LINK` (`ativo`/`quebrado`/`nao_verificado`) ainda não é usado.
- `favorito`: o usuário marca um `curso` ou um `material`.
- `acesso`: histórico de itens abertos (e base das estatísticas do perfil).
- `livros`: livros indicados por matéria (migração 5). Quem escolhe os livros é o `dados/livros.csv` (matéria + ID do Google Books); o `importar_livros.py` busca os dados de cada ID e grava aqui.
- `teste_vocacional`: resultados do teste vocacional que o usuário salvou no perfil (migração 3).

Não criei tabelas para plano de estudos, professores nem chat, porque ficaram fora do prazo. Quando voltarmos a elas, entram como uma migração nova (veja abaixo) e ninguém perde dados.

## Instalação (uma vez por computador)

1. Copie os arquivos do pacote **por cima** do projeto, mantendo as pastas. **Apague** `seed_dados.py`.
2. Crie o banco do site e traga as contas antigas:
   ```
   python preparar_banco.py --importar-usuarios caminho/do/seu/usuarios.db
   ```
   (Se não tiver contas antigas, rode só `python preparar_banco.py`.)
3. Rode o site como sempre. Se faltar um banco ou estiver desatualizado, ele **avisa o que fazer** em vez de abrir vazio.
4. No git: `git add dados/catalogo.db dados/materiais.csv importar_dados.py preparar_banco.py`.

## Quando mudar o esquema (ex.: nova tabela)
Quem alterar adiciona uma `MIGRACAO_2` no fim de `preparar_banco.py`. Todos rodam `python preparar_banco.py` depois do `git pull` e os bancos ficam iguais, sem perder dados. O site verifica a versão ao abrir e avisa se estiver desatualizado.

## Regerar o catálogo
Coloque os 2 CSVs em `dados/fonte/`, feche o site e rode:
```
python importar_dados.py              # demonstração (~1,7 mil cursos)
python importar_dados.py --completo   # tudo (~46 mil cursos)
```
O script confere o resultado (e, no modo completo, o total de matrículas contra o CSV) e só troca o arquivo se tudo estiver certo.

**Qual catálogo o site usa:** o `catalogo_completo.db` (46 mil cursos), se ele estiver na pasta `dados/`; senão, o `catalogo.db` de demonstração. Ao iniciar, o site mostra no terminal qual está em uso. A lista de cursos é paginada (24 por página) e a busca por palavra é feita pelo banco, por isso a base completa não pesa.

## Materiais
`materiais.csv` manda na lista de materiais. Colunas: `macromateria, material, modalidade, url, tipo, fonte, descricao` (`tipo`: Curso, Videoaulas e exercícios ou Leitura). A cada `python preparar_banco.py`: material novo entra; tipo, fonte e descrição são atualizados; o que saiu do CSV é escondido do site. A URL de um material que já existe só muda com `python preparar_banco.py --atualizar-materiais` (o status do link volta a "não verificado").

## Google Maps
O link do card abre o Maps pelo endereço da sede (ou "faculdade, cidade" quando o curso é em outra cidade). Não precisa de chave de API. O INEP só informa o endereço da **sede**.

## Limitações conhecidas
- Chaves estrangeiras do SQLite só valem se ativadas por conexão. O script as ativa; o **site ainda não** (ativamos no passo dos favoritos). Os dados já nascem consistentes.
- `favorito.ID_ITEM` aponta para cursos de outro arquivo e por isso não tem `FOREIGN KEY`. Ao trocar demonstração por completo, nenhum favorito se perde; no sentido contrário, o site deve ignorar favoritos de cursos que não existem mais.
- Alguns acrônimos de faculdades sem sigla viram palavra comum (ex.: "Faipe").
- Os nomes das categorias administrativas seguem o dicionário do INEP; conferir com o arquivo original.
- `app.db` guarda senhas em texto puro até o passo 2 do plano.

## Checklist de testes (rodar no PC de vocês)
Eu não consegui executar o Flask. Testei os dois scripts com os dados reais, os modelos contra os bancos e o template com SQL equivalente.
- [ ] `python preparar_banco.py --importar-usuarios ...` termina com `OK`.
- [ ] O site abre; `/cursos_facul` lista cursos; os filtros e o link do mapa funcionam.
- [ ] `/materiais` lista os 29 materiais do CSV.
- [ ] Login com uma conta antiga funciona; cadastro de conta nova funciona.
- [ ] Apagar `dados/app.db` e abrir o site mostra a mensagem pedindo `preparar_banco.py`.
- [ ] Abrir o projeto de outra pasta/computador usa os mesmos arquivos em `dados/`.
