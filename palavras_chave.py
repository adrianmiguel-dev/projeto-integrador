"""Palavras-chave de busca por área de curso (cursos_facul).

Quando o usuário pesquisa "TI", "tecnologia", "medicina", "direito" etc., a busca
também retorna os cursos da(s) área(s) relacionada(s), mesmo que o termo não
apareça no nome do curso ou da faculdade.

Para ajustar: edite as listas abaixo. Não precisa usar acento nem maiúsculas.
Os nomes das áreas (chaves) devem ser iguais aos valores de AREA_CURSO no banco
(a comparação ignora acentos, maiúsculas e pontuação).
"""

import re
import unicodedata


PALAVRAS_POR_AREA = {
    "Agricultura, silvicultura, pesca e veterinária": [
        "agricultura", "agronomia", "agronomo", "agronegocio", "agropecuaria",
        "agropecuario", "agroecologia", "agrario", "ciencias agrarias", "rural",
        "fazenda", "campo", "pecuaria", "zootecnia", "veterinaria", "veterinario",
        "medicina veterinaria", "animais", "plantas", "horticultura", "fruticultura",
        "florestal", "engenharia florestal", "silvicultura", "florestas", "pesca",
        "engenharia de pesca", "aquicultura", "solos", "cafe", "cana", "irrigacao",
    ],
    "Artes e humanidades": [
        "artes", "arte", "humanidades", "letras", "linguas", "idiomas", "ingles",
        "espanhol", "frances", "portugues", "linguistica", "literatura", "historia",
        "filosofia", "teologia", "religiao", "ciencias da religiao", "musica",
        "teatro", "danca", "artes visuais", "artes cenicas", "cinema", "audiovisual",
        "fotografia", "design", "design grafico", "design de moda", "moda",
        "design de interiores", "desenho", "artes plasticas", "arqueologia",
        "museologia", "cultura", "libras", "interprete", "traducao",
    ],
    "Ciências naturais, matemática e estatística": [
        "ciencias naturais", "ciencias exatas", "exatas", "matematica",
        "matematica aplicada", "estatistica", "fisica", "quimica", "biologia",
        "ciencias biologicas", "biotecnologia", "geologia", "geofisica",
        "meteorologia", "oceanografia", "astronomia", "ecologia",
        "ciencias ambientais", "ciencias da terra", "geografia", "ciencia de dados",
        "ciencias atuariais", "atuaria", "numeros", "pesquisa cientifica",
    ],
    "Ciências sociais, comunicação e informação": [
        "ciencias sociais", "sociologia", "antropologia", "psicologia",
        "ciencia politica", "politica", "economia", "relacoes internacionais",
        "geografia humana", "comunicacao", "comunicacao social", "jornalismo",
        "publicidade", "propaganda", "publicidade e propaganda", "relacoes publicas",
        "radialismo", "radio e tv", "midia", "midias digitais", "editoracao",
        "biblioteconomia", "arquivologia", "gestao da informacao", "informacao",
        "social", "sociais",
    ],
    "Computação e Tecnologias da Informação e Comunicação (TIC)": [
        "ti", "tic", "tecnologia", "tecnologias", "tecnologia da informacao",
        "computacao", "computador", "computadores", "informatica", "programacao",
        "programador", "software", "desenvolvimento de software", "sistemas",
        "sistemas de informacao", "analise e desenvolvimento de sistemas", "ads",
        "ciencia da computacao", "engenharia de software", "engenharia da computacao",
        "redes", "redes de computadores", "seguranca da informacao", "ciberseguranca",
        "banco de dados", "dados", "ciencia de dados", "inteligencia artificial",
        "ia", "jogos digitais", "games", "desenvolvimento web", "web", "mobile",
        "aplicativos", "nuvem", "cloud", "internet", "tech", "dev", "hardware",
    ],
    "Educação": [
        "educacao", "pedagogia", "pedagogo", "licenciatura", "professor",
        "professora", "docencia", "magisterio", "ensino", "formacao de professores",
        "educacao infantil", "educacao especial", "educacao fisica",
        "psicopedagogia", "alfabetizacao", "didatica", "escola", "letras",
        "matematica", "historia", "geografia", "quimica", "fisica", "biologia",
    ],
    "Engenharia, produção e construção": [
        "engenharia", "engenheiro", "engenheira", "civil", "engenharia civil",
        "mecanica", "engenharia mecanica", "eletrica", "engenharia eletrica",
        "eletronica", "engenharia eletronica", "producao", "engenharia de producao",
        "engenharia quimica", "engenharia ambiental", "engenharia de alimentos",
        "arquitetura", "arquiteto", "urbanismo", "arquitetura e urbanismo",
        "construcao", "construcao civil", "edificacoes", "obras", "mecatronica",
        "automacao", "robotica", "aeronautica", "aeroespacial", "naval", "minas",
        "petroleo", "materiais", "metalurgia", "telecomunicacoes", "industrial",
        "industria", "textil", "agrimensura", "topografia", "geoprocessamento",
        "saneamento", "energia", "manufatura", "mecanico", "eletricista",
    ],
    "Negócios, administração e direito": [
        "negocios", "administracao", "administrador", "adm", "gestao",
        "gestao empresarial", "gestao publica", "administracao publica",
        "gestao financeira", "gestao comercial", "recursos humanos", "rh",
        "gestao de pessoas", "direito", "advogado", "advocacia", "juridico",
        "leis", "contabilidade", "contabeis", "ciencias contabeis", "contador",
        "financas", "financeiro", "economia", "marketing", "vendas", "comercio",
        "comercio exterior", "empreendedorismo", "empresa", "empresarial",
        "secretariado", "seguros", "atuaria", "ciencias atuariais", "auditoria",
        "logistica", "processos gerenciais", "negocios imobiliarios", "imobiliario",
        "tributario", "bancario",
    ],
    "Programas básicos": [
        "programas basicos", "basico", "ensino basico", "educacao basica",
        "formacao basica", "formacao geral", "alfabetizacao", "letramento",
        "habilidades basicas", "ciclo basico", "bacharelado interdisciplinar",
        "interdisciplinar", "nivelamento", "desenvolvimento pessoal",
    ],
    "Saúde e bem-estar": [
        "saude", "bem estar", "medicina", "medico", "medica", "enfermagem",
        "enfermeiro", "odontologia", "dentista", "fisioterapia", "nutricao",
        "nutricionista", "farmacia", "farmaceutico", "psicologia", "psicologo",
        "fonoaudiologia", "terapia ocupacional", "biomedicina", "educacao fisica",
        "estetica", "estetica e cosmetica", "radiologia", "radiologia medica",
        "optometria", "servico social", "assistencia social", "gerontologia",
        "saude coletiva", "saude publica", "gestao hospitalar", "hospital",
        "clinica", "podologia", "naturologia", "imagenologia", "cuidador",
    ],
    "Serviços": [
        "servicos", "turismo", "hotelaria", "hotel", "gastronomia", "culinaria",
        "cozinha", "chef", "eventos", "lazer", "esporte", "desporto",
        "gestao do esporte", "seguranca", "seguranca publica", "seguranca do trabalho",
        "defesa", "militar", "bombeiro", "policia", "transporte", "logistica",
        "aviacao", "ciencias aeronauticas", "piloto", "beleza", "estetica",
        "cabeleireiro", "gestao ambiental", "meio ambiente", "protecao ambiental",
        "marinha", "servicos pessoais",
    ],
}


def normalizar(texto):
    """minúsculas, sem acentos e sem pontuação."""
    texto = unicodedata.normalize("NFKD", texto or "")
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = re.sub(r"[^a-z0-9]+", " ", texto.lower())
    return texto.strip()


_INDICE = {
    normalizar(area): {normalizar(p) for p in palavras}
    for area, palavras in PALAVRAS_POR_AREA.items()
}


def areas_para_busca(busca, areas_disponiveis):
    """Retorna as áreas (nomes como estão no banco) relacionadas ao texto buscado.

    - Aceita vários termos separados por / , ; | (ex.: "TI/Computação/Tecnologia").
    - Cada termo precisa corresponder a uma palavra-chave inteira. Também aceita
      começo de palavra com 4+ letras (ex.: "comput", "admin"). Frases como
      "medicina ufscar" não disparam a expansão, para não trazer a área toda.
    """
    por_nome = {normalizar(a): a for a in areas_disponiveis}
    encontradas = set()

    for parte in re.split(r"[/,;|]+", busca or ""):
        parte = normalizar(parte)
        if len(parte) < 2:
            continue

        exatas = {a for a, palavras in _INDICE.items() if parte in palavras}
        if exatas:
            encontradas |= exatas
            continue

        if len(parte) >= 4:
            encontradas |= {
                a for a, palavras in _INDICE.items()
                if any(" " not in p and p.startswith(parte) for p in palavras)
            }

    return [por_nome[a] for a in encontradas if a in por_nome]


# ---------------------------------------------------------------------------
# Busca pelo texto (nome do curso / universidade)
# ---------------------------------------------------------------------------

def termos_da_busca(busca):
    """Divide a busca em termos alternativos (OU).

    "TI/Computação, dev" -> [["ti"], ["computacao"], ["dev"]]
    "ciência da computação" -> [["ciencia", "da", "computacao"]]  (todas as palavras, E)
    """
    termos = []
    for parte in re.split(r"[/,;|]+", busca or ""):
        palavras = normalizar(parte).split()
        if palavras:
            termos.append(palavras)
    return termos


def _palavra_casa(palavra_busca, palavras_alvo):
    # Palavras curtas (TI, RH, IA...) só valem como palavra INTEIRA.
    # Assim "ti" não aparece em Ma-ti-ca, Marke-ti-ng ou Execu-ti-vo.
    if len(palavra_busca) < 3:
        return palavra_busca in palavras_alvo
    # Palavras longas aceitam começo de palavra: "comput" -> computação. 
    return any(p.startswith(palavra_busca) for p in palavras_alvo)


def corresponde(busca, *textos):
    """True se a busca casa com alguma palavra dos textos (nome do curso, IES...).

    Ignora acento e maiúsculas. Não procura pedaço no meio da palavra.
    """
    alvo = set()
    for texto in textos:
        alvo.update(normalizar(texto).split())

    for termo in termos_da_busca(busca):
        if all(_palavra_casa(p, alvo) for p in termo):
            return True
    return False


# ---------------------------------------------------------------------------
# Palavras-chave por matéria (página de materiais)
# ---------------------------------------------------------------------------
# Quando o usuário pesquisa "álgebra", "gramática", "genética"..., a busca também
# traz os materiais da matéria ligada ao termo, mesmo sem a palavra no título.
# As chaves devem ser iguais aos valores de "macromateria" no banco.

PALAVRAS_POR_MATERIA = {
    "Português": [
        "portugues", "lingua portuguesa", "gramatica", "ortografia", "acentuacao",
        "crase", "pontuacao", "concordancia", "regencia", "verbo", "verbos",
        "sintaxe", "morfologia", "semantica", "fonetica", "coesao", "coerencia",
        "interpretacao", "interpretacao de texto", "leitura", "escrita",
        "texto", "textos", "generos textuais", "tipos textuais",
        "figuras de linguagem", "linguagem", "variacao linguistica",
        "funcoes da linguagem", "vocabulario", "sinonimos",
    ],
    "Redação": [
        "redacao", "redacao enem", "enem redacao", "dissertacao",
        "texto dissertativo", "dissertativo argumentativo", "producao textual",
        "proposta de intervencao", "repertorio", "competencias", "argumentacao",
        "tema da redacao", "nota mil", "nota 1000",
    ],
    "Inglês": [
        "ingles", "lingua inglesa", "english", "verb to be", "phrasal verbs",
        "idioma", "idiomas", "lingua estrangeira",
    ],
    "Espanhol": [
        "espanhol", "lingua espanhola", "espanol", "castelhano", "idioma",
        "idiomas", "lingua estrangeira",
    ],

    "Matemática": [
        "matematica", "calculo", "algebra", "geometria", "aritmetica",
        "trigonometria", "estatistica", "probabilidade", "funcao", "funcoes",
        "equacao", "equacoes", "inequacao", "logaritmo", "logaritmos", "fracao",
        "fracoes", "porcentagem", "potenciacao", "radiciacao", "numeros",
        "conjuntos", "matrizes", "determinantes", "analise combinatoria",
        "combinatoria", "progressao", "pa", "pg", "geometria analitica",
        "geometria plana", "geometria espacial", "razao e proporcao",
        "regra de tres", "juros", "matematica financeira", "tabuada",
        "operacoes", "mmc", "mdc",
    ],
    "Biologia": [
        "biologia", "celula", "celulas", "citologia", "genetica", "evolucao",
        "ecologia", "botanica", "zoologia", "anatomia", "fisiologia",
        "microbiologia", "virus", "bacterias", "fungos", "dna", "rna",
        "fotossintese", "seres vivos", "corpo humano", "histologia",
        "embriologia", "bioquimica", "reino animal", "cadeia alimentar",
        "ecossistema", "biodiversidade", "imunologia", "vacinas",
        "hereditariedade", "mendel", "darwin", "taxonomia", "reproducao",
    ],
    "História": [
        "historia", "historia do brasil", "historia geral", "brasil colonia",
        "colonizacao", "imperio", "republica", "republica velha", "era vargas",
        "ditadura", "ditadura militar", "escravidao", "abolicao", "independencia",
        "idade media", "idade moderna", "idade antiga", "antiguidade",
        "feudalismo", "renascimento", "iluminismo", "revolucao francesa",
        "revolucao industrial", "guerra fria", "guerra mundial", "primeira guerra",
        "segunda guerra", "nazismo", "fascismo", "grecia", "roma", "egito",
        "civilizacoes", "mesopotamia", "descobrimento", "navegacoes", "cruzadas",
        "absolutismo", "revolucao russa", "imperialismo",
    ],
    "Artes": [
        "artes", "arte", "artes visuais", "historia da arte", "pintura",
        "escultura", "desenho", "gravura", "fotografia", "cinema", "teatro",
        "danca", "musica", "teoria musical", "modernismo", "barroco",
        "renascimento", "impressionismo", "cubismo", "surrealismo",
        "expressionismo", "arte brasileira", "arte contemporanea", "arquitetura",
        "artistas", "folclore", "expressao artistica",
    ],
    "Literatura": [
        "literatura", "literario", "literaria", "romance", "poesia", "poema",
        "poemas", "conto", "contos", "cronica", "escolas literarias",
        "trovadorismo", "quinhentismo", "barroco", "arcadismo", "romantismo",
        "realismo", "naturalismo", "parnasianismo", "simbolismo", "pre modernismo",
        "modernismo", "machado de assis", "drummond", "clarice lispector",
        "guimaraes rosa", "livros", "obras literarias", "leitura obrigatoria",
        "autores", "prosa", "lirico", "epico", "dom casmurro", "lusiadas",
    ],
    "Física": [
        "fisica", "mecanica", "cinematica", "dinamica", "estatica", "termologia",
        "termodinamica", "calorimetria", "optica", "ondulatoria", "ondas",
        "acustica", "som", "eletricidade", "eletrostatica", "eletrodinamica",
        "eletromagnetismo", "magnetismo", "gravitacao", "energia", "forca",
        "movimento", "velocidade", "aceleracao", "newton", "leis de newton",
        "calor", "temperatura", "hidrostatica", "fisica moderna", "relatividade",
        "fisica quantica", "circuitos", "lancamento", "trabalho e energia",
        "impulso", "pressao",
    ],
    "Química": [
        "quimica", "quimica geral", "quimica organica", "organica", "inorganica",
        "fisico quimica", "tabela periodica", "elementos", "atomo", "atomos",
        "modelos atomicos", "ligacoes quimicas", "reacao quimica",
        "reacoes quimicas", "estequiometria", "solucoes", "acidos", "bases",
        "sais", "oxidos", "eletroquimica", "termoquimica", "cinetica quimica",
        "equilibrio quimico", "molecula", "moleculas", "mol", "ph",
        "funcoes organicas", "hidrocarbonetos", "radioatividade", "isomeria",
        "polimeros", "laboratorio",
    ],
    "Filosofia": [
        "filosofia", "filosofo", "filosofos", "etica", "moral", "logica",
        "metafisica", "epistemologia", "estetica", "platao", "aristoteles",
        "socrates", "kant", "nietzsche", "descartes", "hegel", "existencialismo",
        "filosofia politica", "filosofia antiga", "filosofia moderna",
        "filosofia contemporanea", "pre socraticos", "mito", "mitologia",
        "pensamento", "conhecimento", "razao", "iluminismo", "ceticismo",
    ],
    "Sociologia": [
        "sociologia", "sociedade", "social", "sociais", "ciencias sociais",
        "cidadania", "desigualdade", "desigualdade social", "durkheim", "weber",
        "marx", "karl marx", "comte", "classes sociais", "estratificacao social",
        "movimentos sociais", "globalizacao", "direitos humanos", "preconceito",
        "racismo", "identidade", "antropologia", "violencia", "democracia",
        "cultura", "trabalho", "capitalismo", "socialismo", "industria cultural",
    ],
    "Geografia": [
        "geografia", "mapa", "mapas", "cartografia", "clima", "climatologia",
        "relevo", "geomorfologia", "hidrografia", "vegetacao", "biomas",
        "populacao", "demografia", "urbanizacao", "geopolitica", "globalizacao",
        "industrializacao", "agropecuaria", "recursos naturais", "meio ambiente",
        "continentes", "paises", "regioes do brasil", "territorio",
        "espaco geografico", "orientacao", "fusos horarios", "latitude",
        "longitude", "coordenadas", "solo", "solos", "geologia", "migracao",
        "migracoes", "geografia fisica", "geografia humana", "escala",
        "placas tectonicas", "bacias hidrograficas",
    ],
}

_INDICE_MATERIAS = {
    normalizar(materia): {normalizar(p) for p in palavras}
    for materia, palavras in PALAVRAS_POR_MATERIA.items()
}


def materias_para_busca(busca, materias_disponiveis):
    """Retorna as matérias (nomes como estão no banco) ligadas ao texto buscado.

    Mesmas regras de areas_para_busca: termos separados por / , ; | e palavra-chave
    inteira (ou começo de palavra com 4+ letras).
    """
    por_nome = {normalizar(m): m for m in materias_disponiveis if m}
    encontradas = set()

    for parte in re.split(r"[/,;|]+", busca or ""):
        parte = normalizar(parte)
        if len(parte) < 2:
            continue

        exatas = {m for m, palavras in _INDICE_MATERIAS.items() if parte in palavras}
        if exatas:
            encontradas |= exatas
            continue

        if len(parte) >= 4:
            encontradas |= {
                m for m, palavras in _INDICE_MATERIAS.items()
                if any(" " not in p and p.startswith(parte) for p in palavras)
            }

    return [por_nome[m] for m in encontradas if m in por_nome]