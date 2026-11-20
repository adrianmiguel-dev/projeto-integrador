"""Banco de perguntas e cálculo do teste vocacional do S.E.A.

O teste é orientativo: organiza preferências declaradas pelo estudante e as
relaciona às 11 áreas presentes no catálogo de cursos do projeto.
"""

# Todas as contas são feitas em números inteiros, na escala abaixo (mínimo
# múltiplo comum de 1 a 12), para que servidor e JavaScript ordenem as áreas
# exatamente igual, sem erros de arredondamento. Cada pergunta vale 1 ponto de
# "peso" por área, mesmo quando o estudante marca várias alternativas (cada uma
# vale 1/k). Por isso marcar mais opções não dá vantagem a nenhuma área.
ESCALA = 27720
QTD_APROFUNDAR = 3   # áreas que ganham pergunta de aprofundamento (etapa 2)
QTD_REFINAR = 2      # áreas que ganham pergunta de refinamento (etapa 3)
QTD_RESULTADO = 3    # áreas mostradas no resultado
QTD_CURSOS = 3       # exemplos de cursos por área

AREAS = [
    {
        "id": "agro",
        "nome": "Agricultura, silvicultura, pesca e veterinária",
        "descricao": "Atividades ligadas à produção de alimentos, plantas, animais, recursos naturais e sustentabilidade.",
    },
    {
        "id": "artes",
        "nome": "Artes e humanidades",
        "descricao": "Expressão artística, cultura, história, filosofia, línguas e interpretação de ideias.",
    },
    {
        "id": "ciencias",
        "nome": "Ciências naturais, matemática e estatística",
        "descricao": "Investigação científica, observação de fenômenos, experimentação, matemática e análise de dados.",
    },
    {
        "id": "sociais",
        "nome": "Ciências sociais, comunicação e informação",
        "descricao": "Comportamento humano, sociedade, comunicação, informação, relações e questões coletivas.",
    },
    {
        "id": "computacao",
        "nome": "Computação e Tecnologias da Informação e Comunicação (TIC)",
        "descricao": "Desenvolvimento de programas, sistemas, redes, dados e soluções digitais.",
    },
    {
        "id": "educacao",
        "nome": "Educação",
        "descricao": "Ensino, aprendizagem, desenvolvimento de pessoas e criação de experiências educativas.",
    },
    {
        "id": "engenharia",
        "nome": "Engenharia, produção e construção",
        "descricao": "Projeto, construção, tecnologia aplicada, infraestrutura e melhoria de processos produtivos.",
    },
    {
        "id": "negocios",
        "nome": "Negócios, administração e direito",
        "descricao": "Gestão, empreendedorismo, finanças, organização, economia e questões jurídicas.",
    },
    {
        "id": "programas",
        "nome": "Programas básicos",
        "descricao": "Formações de caráter mais amplo, que oferecem bases gerais ou permitem explorar conhecimentos antes de uma especialização.",
    },
    {
        "id": "saude",
        "nome": "Saúde e bem-estar",
        "descricao": "Cuidado, prevenção, promoção da saúde, qualidade de vida e atenção às pessoas.",
    },
    {
        "id": "servicos",
        "nome": "Serviços",
        "descricao": "Atividades práticas voltadas ao atendimento, à organização de operações, à hospitalidade e a serviços especializados.",
    },
]

# Cada opção distribui pontos entre áreas próximas. Os pesos não representam
# probabilidades nem uma avaliação psicológica validada; servem para ordenar
# as afinidades demonstradas nas respostas.
PERGUNTAS_INICIAIS = [
    {
        "id": "inicial_1",
        "etapa": "inicial",
        "multipla": True,
        "max": 3,
        "pergunta": "Qual conjunto de assuntos você teria mais vontade de explorar?",
        "apoio": "Escolha o que mais chama sua atenção hoje. Você poderá mudar de ideia ao longo do tempo.",
        "opcoes": [
            {"id": "a", "texto": "Matemática, fenômenos naturais, estatística e investigação científica.", "pontos": {"ciencias": 3, "engenharia": 1}},
            {"id": "b", "texto": "Tecnologia, programação, internet e ferramentas digitais.", "pontos": {"computacao": 3, "ciencias": 1}},
            {"id": "c", "texto": "Sociedade, comportamento humano, comunicação e informação.", "pontos": {"sociais": 3, "artes": 1}},
            {"id": "d", "texto": "Corpo humano, saúde, prevenção e qualidade de vida.", "pontos": {"saude": 3, "ciencias": 1}},
            {"id": "e", "texto": "Ensino, aprendizagem e desenvolvimento das pessoas.", "pontos": {"educacao": 3, "sociais": 1}},
            {"id": "f", "texto": "Economia, empresas, gestão, empreendedorismo e direito.", "pontos": {"negocios": 3, "sociais": 1}},
            {"id": "g", "texto": "Artes, design, história, filosofia e línguas.", "pontos": {"artes": 3, "sociais": 1}},
            {"id": "h", "texto": "Agricultura, animais, florestas e sustentabilidade.", "pontos": {"agro": 3, "ciencias": 1}},
            {"id": "i", "texto": "Construção, máquinas, energia e melhoria de processos.", "pontos": {"engenharia": 3, "computacao": 1}},
            {"id": "j", "texto": "Turismo, hospitalidade, alimentação, segurança e serviços especializados.", "pontos": {"servicos": 3, "negocios": 1}},
            {"id": "k", "texto": "Conhecimentos gerais de várias áreas, antes de me especializar.", "pontos": {"programas": 3, "educacao": 1}},
        ],
    },
    {
        "id": "inicial_2",
        "etapa": "inicial",
        "multipla": True,
        "max": 3,
        "pergunta": "Qual atividade você conseguiria manter por bastante tempo sem perder o interesse?",
        "apoio": "Não pense apenas no que você já sabe fazer; considere o que gostaria de aprender.",
        "opcoes": [
            {"id": "a", "texto": "Analisar números, dados, experimentos ou padrões.", "pontos": {"ciencias": 3, "negocios": 1}},
            {"id": "b", "texto": "Programar, configurar sistemas ou desenvolver soluções digitais.", "pontos": {"computacao": 3, "engenharia": 1}},
            {"id": "c", "texto": "Escrever, comunicar, pesquisar pessoas ou produzir conteúdo.", "pontos": {"sociais": 3, "artes": 1}},
            {"id": "d", "texto": "Explicar assuntos, ensinar e acompanhar a aprendizagem.", "pontos": {"educacao": 3, "sociais": 1}},
            {"id": "e", "texto": "Organizar tarefas, coordenar pessoas e acompanhar resultados.", "pontos": {"negocios": 3, "servicos": 1}},
            {"id": "f", "texto": "Atender pessoas e resolver necessidades práticas do dia a dia.", "pontos": {"servicos": 3, "saude": 1}},
            {"id": "g", "texto": "Trabalhar com plantas, animais, produção ou recursos naturais.", "pontos": {"agro": 3, "ciencias": 1}},
            {"id": "h", "texto": "Planejar, desenhar, construir ou aperfeiçoar algo concreto.", "pontos": {"engenharia": 3, "artes": 1}},
            {"id": "i", "texto": "Criar, interpretar ou estudar manifestações artísticas e culturais.", "pontos": {"artes": 3, "sociais": 1}},
            {"id": "j", "texto": "Alternar entre assuntos diferentes e construir uma base variada.", "pontos": {"programas": 3, "ciencias": 1}},
            {"id": "k", "texto": "Cuidar de pessoas, acompanhar tratamentos ou orientar hábitos de saúde.", "pontos": {"saude": 3, "servicos": 1}},
        ],
    },
    {
        "id": "inicial_3",
        "etapa": "inicial",
        "pergunta": "Quando aparece um desafio novo, que tipo de problema desperta mais sua curiosidade?",
        "apoio": "Pense no assunto que você teria vontade de investigar por iniciativa própria.",
        "opcoes": [
            {"id": "a", "texto": "Entender como um programa, dispositivo ou sistema pode funcionar melhor.", "pontos": {"computacao": 3, "engenharia": 1}},
            {"id": "b", "texto": "Investigar um fenômeno, testar uma hipótese e interpretar evidências.", "pontos": {"ciencias": 3, "agro": 1}},
            {"id": "c", "texto": "Compreender comportamentos, relações sociais e formas de comunicação.", "pontos": {"sociais": 3, "artes": 1}},
            {"id": "d", "texto": "Descobrir maneiras de ensinar, orientar ou apoiar o desenvolvimento de alguém.", "pontos": {"educacao": 3, "sociais": 1}},
            {"id": "e", "texto": "Resolver necessidades relacionadas à saúde, ao cuidado e à qualidade de vida.", "pontos": {"saude": 3, "educacao": 1}},
            {"id": "f", "texto": "Planejar uma operação, organizar recursos ou tomar decisões estratégicas.", "pontos": {"negocios": 3, "servicos": 1}},
            {"id": "g", "texto": "Criar, produzir ou cuidar de algo ligado ao ambiente, aos animais ou aos alimentos.", "pontos": {"agro": 3, "ciencias": 1}},
            {"id": "h", "texto": "Criar algo expressivo, cultural, artístico ou visual.", "pontos": {"artes": 3, "sociais": 1}},
            {"id": "i", "texto": "Projetar ou aperfeiçoar estruturas, máquinas e processos.", "pontos": {"engenharia": 3, "computacao": 1}},
            {"id": "j", "texto": "Explorar diferentes conhecimentos antes de escolher uma especialização.", "pontos": {"programas": 3, "educacao": 1}},
            {"id": "k", "texto": "Fazer um atendimento, evento ou serviço funcionar bem para quem usa.", "pontos": {"servicos": 3, "negocios": 1}},
        ],
    },
    {
        "id": "inicial_4",
        "etapa": "inicial",
        "pergunta": "Em um projeto, qual resultado faria você sentir que realizou algo importante?",
        "apoio": "Escolha o tipo de contribuição que mais teria significado para você.",
        "opcoes": [
            {"id": "a", "texto": "Entregar uma ferramenta digital que realmente funcione e ajude pessoas.", "pontos": {"computacao": 3, "engenharia": 1}},
            {"id": "b", "texto": "Construir ou melhorar um produto, espaço ou estrutura.", "pontos": {"engenharia": 3, "agro": 1}},
            {"id": "c", "texto": "Criar uma atividade que facilite o aprendizado de outras pessoas.", "pontos": {"educacao": 3, "sociais": 1}},
            {"id": "d", "texto": "Produzir conhecimento a partir de pesquisa, observação ou experimentos.", "pontos": {"ciencias": 3, "saude": 1}},
            {"id": "e", "texto": "Criar uma obra, conteúdo ou iniciativa cultural que comunique uma ideia.", "pontos": {"artes": 3, "sociais": 1}},
            {"id": "f", "texto": "Melhorar o atendimento, o cuidado ou as condições de vida de alguém.", "pontos": {"saude": 3, "servicos": 1}},
            {"id": "g", "texto": "Organizar uma equipe ou iniciativa para alcançar uma meta.", "pontos": {"negocios": 3, "servicos": 1}},
            {"id": "h", "texto": "Desenvolver uma solução ligada à produção rural ou ao meio ambiente.", "pontos": {"agro": 3, "ciencias": 1}},
            {"id": "i", "texto": "Fazer uma operação ou serviço acontecer de maneira eficiente.", "pontos": {"servicos": 3, "negocios": 1}},
            {"id": "j", "texto": "Contribuir em uma atividade ampla, que reúna conhecimentos de várias áreas.", "pontos": {"programas": 3, "sociais": 1}},
            {"id": "k", "texto": "Entender melhor um problema da sociedade e ajudar a informar as pessoas sobre ele.", "pontos": {"sociais": 3, "educacao": 1}},
        ],
    },
    {
        "id": "inicial_5",
        "etapa": "inicial",
        "multipla": True,
        "max": 2,
        "pergunta": "Em qual ambiente você imagina que teria mais vontade de aprender e trabalhar?",
        "apoio": "Considere o tipo de rotina, e não o prestígio de uma profissão.",
        "opcoes": [
            {"id": "a", "texto": "Laboratório, centro de pesquisa ou ambiente de análise.", "pontos": {"ciencias": 3, "saude": 1}},
            {"id": "b", "texto": "Equipe de tecnologia, desenvolvimento ou sistemas digitais.", "pontos": {"computacao": 3, "engenharia": 1}},
            {"id": "c", "texto": "Escola, instituição de ensino ou espaço de aprendizagem.", "pontos": {"educacao": 3, "sociais": 1}},
            {"id": "d", "texto": "Clínica, hospital ou espaço voltado ao bem-estar.", "pontos": {"saude": 3, "servicos": 1}},
            {"id": "e", "texto": "Empresa, escritório ou organização que planeja projetos e decisões.", "pontos": {"negocios": 3, "sociais": 1}},
            {"id": "f", "texto": "Campo, propriedade rural ou ambiente ligado à natureza.", "pontos": {"agro": 3, "ciencias": 1}},
            {"id": "g", "texto": "Estúdio, ateliê, museu ou espaço cultural.", "pontos": {"artes": 3, "sociais": 1}},
            {"id": "h", "texto": "Indústria, obra, oficina ou ambiente de desenvolvimento de produtos.", "pontos": {"engenharia": 3, "servicos": 1}},
            {"id": "i", "texto": "Hotel, espaço de atendimento, turismo ou operação de serviços.", "pontos": {"servicos": 3, "negocios": 1}},
            {"id": "j", "texto": "Um ambiente multidisciplinar, com contato com diferentes áreas.", "pontos": {"programas": 3, "sociais": 1}},
            {"id": "k", "texto": "Redação, agência de comunicação, biblioteca ou centro de pesquisa social.", "pontos": {"sociais": 3, "artes": 1}},
        ],
    },
]

# Duas perguntas específicas para cada área. O sistema escolhe três na primeira
# adaptação e, depois, duas perguntas de refinamento conforme a nova pontuação.
PERGUNTAS_ADAPTATIVAS = {
    "agro": {
        "aprofundar": {
            "id": "aprofundar_agro", "etapa": "aprofundamento",
            "multipla": True,
            "max": 2,
            "pergunta": "Dentro de atividades ligadas à natureza e à produção, o que mais combina com sua curiosidade?",
            "apoio": "Sua resposta ajuda a diferenciar os caminhos possíveis dentro dessa área.",
            "opcoes": [
                {"id": "a", "texto": "Cuidar da saúde e do desenvolvimento de animais.", "pontos": {"agro": 3, "saude": 1}, "sub": ["Veterinária"]},
                {"id": "b", "texto": "Entender cultivos, solos, alimentos e tecnologias agrícolas.", "pontos": {"agro": 3, "ciencias": 1}, "sub": ["Agricultura"]},
                {"id": "c", "texto": "Estudar florestas, água, pesca e conservação ambiental.", "pontos": {"agro": 3, "ciencias": 2}, "sub": ["Silvicultura"]},
                {"id": "d", "texto": "Planejar a produção e a gestão de atividades rurais.", "pontos": {"agro": 2, "negocios": 2}, "sub": ["Agricultura"]},
                {"id": "e", "texto": "Pesquisar fenômenos biológicos e naturais em laboratório.", "pontos": {"ciencias": 3, "agro": 1}},
                {"id": "f", "texto": "Trabalhar com rios, mares, pesca e aquicultura.", "pontos": {"agro": 3, "ciencias": 1}, "sub": ["Pesca"]},
            ],
        },
        "refinar": {
            "id": "refinar_agro", "etapa": "refinamento",
            "pergunta": "Qual resultado você gostaria de ajudar a produzir nessa área?",
            "apoio": "Pense no impacto que seria mais interessante acompanhar.",
            "opcoes": [
                {"id": "a", "texto": "Melhorar a produção de alimentos e o uso dos recursos.", "pontos": {"agro": 3, "engenharia": 1}, "sub": ["Agricultura"]},
                {"id": "b", "texto": "Promover a saúde e o bem-estar animal.", "pontos": {"agro": 3, "saude": 2}, "sub": ["Veterinária"]},
                {"id": "c", "texto": "Conservar ecossistemas e recuperar áreas naturais.", "pontos": {"agro": 3, "ciencias": 2}, "sub": ["Silvicultura"]},
                {"id": "d", "texto": "Desenvolver tecnologias e processos para o setor.", "pontos": {"engenharia": 2, "agro": 2}, "sub": ["Agricultura"]},
                {"id": "e", "texto": "Desenvolver a pesca e a produção aquática de forma sustentável.", "pontos": {"agro": 3, "ciencias": 1}, "sub": ["Pesca"]},
            ],
        },
    },
    "artes": {
        "aprofundar": {
            "id": "aprofundar_artes", "etapa": "aprofundamento",
            "multipla": True,
            "max": 2,
            "pergunta": "Qual forma de expressão ou investigação cultural mais desperta seu interesse?",
            "apoio": "Não é necessário ter experiência prévia na atividade.",
            "opcoes": [
                {"id": "a", "texto": "Criar imagens, projetos visuais, objetos ou experiências estéticas.", "pontos": {"artes": 3, "engenharia": 1}, "sub": ["Artes"]},
                {"id": "b", "texto": "Estudar literatura, línguas, história e pensamento humano.", "pontos": {"artes": 3, "sociais": 1}, "sub": ["Línguas"]},
                {"id": "c", "texto": "Produzir conteúdo e comunicar ideias ao público.", "pontos": {"sociais": 2, "artes": 2}, "sub": ["Artes"]},
                {"id": "d", "texto": "Investigar manifestações culturais e seus contextos sociais.", "pontos": {"artes": 2, "sociais": 2}, "sub": ["Humanidades (exceto línguas)"]},
                {"id": "e", "texto": "Compartilhar conhecimentos artísticos e culturais por meio do ensino.", "pontos": {"educacao": 2, "artes": 2}, "sub": ["Artes"]},
                {"id": "f", "texto": "Estudar história, filosofia e pensamento humano.", "pontos": {"artes": 3, "sociais": 1}, "sub": ["Humanidades (exceto línguas)"]},
            ],
        },
        "refinar": {
            "id": "refinar_artes", "etapa": "refinamento",
            "pergunta": "Em qual atividade você gostaria de aprofundar suas habilidades?",
            "apoio": "Escolha a atividade que gostaria de praticar e estudar com frequência.",
            "opcoes": [
                {"id": "a", "texto": "Artes visuais, design e criação.", "pontos": {"artes": 3}, "sub": ["Artes"]},
                {"id": "b", "texto": "Escrita, literatura, idiomas e tradução.", "pontos": {"artes": 3, "sociais": 1}, "sub": ["Línguas"]},
                {"id": "c", "texto": "Audiovisual, música, teatro ou outras linguagens artísticas.", "pontos": {"artes": 3, "sociais": 1}, "sub": ["Artes"]},
                {"id": "d", "texto": "Pesquisa, preservação e gestão cultural.", "pontos": {"artes": 2, "sociais": 2}, "sub": ["Humanidades (exceto línguas)"]},
                {"id": "e", "texto": "Combinar arte e humanidades em uma formação interdisciplinar.", "pontos": {"artes": 3, "sociais": 1}, "sub": ["Programas interdisciplinares abrangendo artes e humanidades"]},
            ],
        },
    },
    "ciencias": {
        "aprofundar": {
            "id": "aprofundar_ciencias", "etapa": "aprofundamento",
            "multipla": True,
            "max": 2,
            "pergunta": "Qual tipo de investigação parece mais interessante para você?",
            "apoio": "A área reúne desde matemática até pesquisas sobre a natureza.",
            "opcoes": [
                {"id": "a", "texto": "Investigar seres vivos, células e processos biológicos.", "pontos": {"ciencias": 3, "saude": 1}, "sub": ["Ciências biológicas e correlatas"]},
                {"id": "b", "texto": "Resolver problemas matemáticos e interpretar dados estatísticos.", "pontos": {"ciencias": 3, "computacao": 1}, "sub": ["Matemática e estatística"]},
                {"id": "c", "texto": "Compreender fenômenos físicos e transformações químicas.", "pontos": {"ciencias": 3, "engenharia": 1}, "sub": ["Ciências físicas"]},
                {"id": "d", "texto": "Pesquisar clima, ecossistemas e mudanças no ambiente.", "pontos": {"ciencias": 2, "agro": 2}, "sub": ["Meio ambiente"]},
                {"id": "e", "texto": "Aplicar pesquisa científica à prevenção e à saúde.", "pontos": {"ciencias": 2, "saude": 2}, "sub": ["Ciências biológicas e correlatas"]},
            ],
        },
        "refinar": {
            "id": "refinar_ciencias", "etapa": "refinamento",
            "pergunta": "Que tipo de atividade científica você gostaria de realizar?",
            "apoio": "Pense no método de trabalho que mais combina com você.",
            "opcoes": [
                {"id": "a", "texto": "Modelar situações com matemática, estatística ou computação.", "pontos": {"ciencias": 2, "computacao": 2}, "sub": ["Matemática e estatística"]},
                {"id": "b", "texto": "Realizar experimentos e observar processos naturais.", "pontos": {"ciencias": 3}, "sub": ["Ciências físicas", "Ciências biológicas e correlatas"]},
                {"id": "c", "texto": "Estudar questões ambientais e buscar soluções sustentáveis.", "pontos": {"ciencias": 2, "agro": 2}, "sub": ["Meio ambiente"]},
                {"id": "d", "texto": "Produzir pesquisa acadêmica e ampliar o conhecimento.", "pontos": {"ciencias": 3, "programas": 1}},
                {"id": "e", "texto": "Explorar ciência e tecnologia de forma integrada, sem uma única especialidade.", "pontos": {"ciencias": 3, "programas": 1}, "sub": ["Programas interdisciplinares abrangendo ciências naturais, matemática e estatística"]},
            ],
        },
    },
    "sociais": {
        "aprofundar": {
            "id": "aprofundar_sociais", "etapa": "aprofundamento",
            "multipla": True,
            "max": 2,
            "pergunta": "Que tema relacionado às pessoas e à sociedade você gostaria de compreender melhor?",
            "apoio": "Considere os assuntos sobre os quais você costuma refletir ou pesquisar.",
            "opcoes": [
                {"id": "a", "texto": "Comportamento, relações humanas e vida em sociedade.", "pontos": {"sociais": 3, "saude": 1}, "sub": ["Ciências sociais e comportamentais"]},
                {"id": "b", "texto": "Jornalismo, mídia, comunicação e circulação de informações.", "pontos": {"sociais": 3, "artes": 1}, "sub": ["Comunicação e informação"]},
                {"id": "c", "texto": "Direitos, políticas públicas e organização social.", "pontos": {"sociais": 2, "negocios": 2}, "sub": ["Ciências sociais e comportamentais"]},
                {"id": "d", "texto": "Culturas, identidades, história e diferentes modos de vida.", "pontos": {"sociais": 2, "artes": 2}, "sub": ["Ciências sociais e comportamentais"]},
                {"id": "e", "texto": "Apoio a comunidades e enfrentamento de problemas sociais.", "pontos": {"sociais": 2, "saude": 2}, "sub": ["Ciências sociais e comportamentais"]},
                {"id": "f", "texto": "Organizar e preservar informação, acervos e conhecimento.", "pontos": {"sociais": 3, "artes": 1}, "sub": ["Comunicação e informação"]},
            ],
        },
        "refinar": {
            "id": "refinar_sociais", "etapa": "refinamento",
            "pergunta": "Qual contribuição você gostaria de oferecer por meio dessa área?",
            "apoio": "Escolha o tipo de atuação que mais faz sentido para você.",
            "opcoes": [
                {"id": "a", "texto": "Investigar comportamentos e relações humanas.", "pontos": {"sociais": 3, "saude": 1}, "sub": ["Ciências sociais e comportamentais"]},
                {"id": "b", "texto": "Produzir informação, reportagens e conteúdos.", "pontos": {"sociais": 3, "artes": 1}, "sub": ["Comunicação e informação"]},
                {"id": "c", "texto": "Atuar em projetos sociais e políticas públicas.", "pontos": {"sociais": 2, "saude": 2}, "sub": ["Ciências sociais e comportamentais"]},
                {"id": "d", "texto": "Estudar relações econômicas, políticas e internacionais.", "pontos": {"sociais": 2, "negocios": 2}, "sub": ["Ciências sociais e comportamentais"]},
                {"id": "e", "texto": "Combinar sociedade, humanidades e comunicação em uma formação ampla.", "pontos": {"sociais": 3, "programas": 1}, "sub": ["Programas interdisciplinares abrangendo ciências sociais, comunicação e informação"]},
            ],
        },
    },
    "computacao": {
        "aprofundar": {
            "id": "aprofundar_computacao", "etapa": "aprofundamento",
            "multipla": True,
            "max": 2,
            "pergunta": "Dentro da tecnologia, qual desafio você gostaria de enfrentar?",
            "apoio": "Não é necessário já dominar programação ou outras ferramentas.",
            "opcoes": [
                {"id": "a", "texto": "Criar sites, aplicativos e sistemas.", "pontos": {"computacao": 3}},
                {"id": "b", "texto": "Trabalhar com redes, infraestrutura e segurança digital.", "pontos": {"computacao": 3, "engenharia": 1}},
                {"id": "c", "texto": "Organizar dados e desenvolver análises inteligentes.", "pontos": {"computacao": 2, "ciencias": 2}},
                {"id": "d", "texto": "Unir tecnologia, design e facilidade de uso.", "pontos": {"computacao": 2, "artes": 1, "sociais": 1}},
                {"id": "e", "texto": "Automatizar máquinas e processos físicos.", "pontos": {"engenharia": 3, "computacao": 1}},
            ],
        },
        "refinar": {
            "id": "refinar_computacao", "etapa": "refinamento",
            "pergunta": "Qual resultado tecnológico você teria mais satisfação em desenvolver?",
            "apoio": "Pense no tipo de solução que gostaria de ver funcionando.",
            "opcoes": [
                {"id": "a", "texto": "Um software ou aplicativo usado por muitas pessoas.", "pontos": {"computacao": 3}},
                {"id": "b", "texto": "Uma solução baseada em dados e modelos computacionais.", "pontos": {"computacao": 2, "ciencias": 2}},
                {"id": "c", "texto": "Uma rede ou infraestrutura digital confiável.", "pontos": {"computacao": 3, "engenharia": 1}},
                {"id": "d", "texto": "Um sistema simples e agradável de usar.", "pontos": {"computacao": 2, "artes": 1, "sociais": 1}},
                {"id": "e", "texto": "Uma formação em tecnologia da informação que também explore outras áreas.", "pontos": {"computacao": 3, "programas": 1}, "sub": ["Programas interdisciplinares abrangendo computação e Tecnologias da Informação e Comunicação (TIC)"]},
            ],
        },
    },
    "educacao": {
        "aprofundar": {
            "id": "aprofundar_educacao", "etapa": "aprofundamento",
            "multipla": True,
            "max": 2,
            "pergunta": "Qual aspecto do processo de aprendizagem mais interessa a você?",
            "apoio": "A educação envolve diferentes formas de ensinar e desenvolver pessoas.",
            "opcoes": [
                {"id": "a", "texto": "Explicar conteúdos e acompanhar a evolução dos estudantes.", "pontos": {"educacao": 3}},
                {"id": "b", "texto": "Criar materiais, atividades e métodos de ensino.", "pontos": {"educacao": 3, "artes": 1}},
                {"id": "c", "texto": "Promover inclusão e apoiar diferentes necessidades de aprendizagem.", "pontos": {"educacao": 2, "sociais": 1, "saude": 1}},
                {"id": "d", "texto": "Usar tecnologia para ampliar as possibilidades de aprender.", "pontos": {"educacao": 2, "computacao": 2}},
                {"id": "e", "texto": "Pesquisar como as pessoas aprendem e se desenvolvem.", "pontos": {"educacao": 2, "ciencias": 1, "sociais": 1}},
            ],
        },
        "refinar": {
            "id": "refinar_educacao", "etapa": "refinamento",
            "pergunta": "Em qual frente da educação você gostaria de se aprofundar?",
            "apoio": "Escolha a frente que mais combina com sua curiosidade.",
            "opcoes": [
                {"id": "a", "texto": "Ensinar uma disciplina ou área de conhecimento.", "pontos": {"educacao": 3}},
                {"id": "b", "texto": "Planejar currículos e experiências de aprendizagem.", "pontos": {"educacao": 3, "negocios": 1}},
                {"id": "c", "texto": "Trabalhar com inclusão e desenvolvimento educacional.", "pontos": {"educacao": 2, "sociais": 1, "saude": 1}},
                {"id": "d", "texto": "Desenvolver recursos digitais para o ensino.", "pontos": {"educacao": 2, "computacao": 2}},
            ],
        },
    },
    "engenharia": {
        "aprofundar": {
            "id": "aprofundar_engenharia", "etapa": "aprofundamento",
            "multipla": True,
            "max": 2,
            "pergunta": "Que tipo de projeto técnico seria mais interessante para você?",
            "apoio": "A engenharia reúne diferentes formas de transformar ideias em soluções concretas.",
            "opcoes": [
                {"id": "a", "texto": "Projetar construções, espaços e infraestrutura.", "pontos": {"engenharia": 3}, "sub": ["Arquitetura e construção"]},
                {"id": "b", "texto": "Melhorar máquinas, produtos e processos industriais.", "pontos": {"engenharia": 3, "negocios": 1}, "sub": ["Produção e processamento", "Engenharia e profissões correlatas"]},
                {"id": "c", "texto": "Desenvolver sistemas elétricos, eletrônicos ou de energia.", "pontos": {"engenharia": 3, "ciencias": 1}, "sub": ["Engenharia e profissões correlatas"]},
                {"id": "d", "texto": "Planejar soluções para cidades e ambientes sustentáveis.", "pontos": {"engenharia": 2, "agro": 2}, "sub": ["Arquitetura e construção", "Engenharia e profissões correlatas"]},
                {"id": "e", "texto": "Integrar equipamentos físicos e sistemas computacionais.", "pontos": {"engenharia": 2, "computacao": 2}, "sub": ["Engenharia e profissões correlatas"]},
                {"id": "f", "texto": "Transformar alimentos e matérias-primas em produtos, com qualidade e eficiência.", "pontos": {"engenharia": 3, "agro": 1}, "sub": ["Produção e processamento"]},
            ],
        },
        "refinar": {
            "id": "refinar_engenharia", "etapa": "refinamento",
            "pergunta": "Qual tipo de resultado você gostaria de ver construído ou aperfeiçoado?",
            "apoio": "Pense no problema prático que gostaria de ajudar a resolver.",
            "opcoes": [
                {"id": "a", "texto": "Edificações, estruturas e espaços urbanos.", "pontos": {"engenharia": 3}, "sub": ["Arquitetura e construção"]},
                {"id": "b", "texto": "Máquinas, equipamentos e processos de produção.", "pontos": {"engenharia": 3}, "sub": ["Produção e processamento"]},
                {"id": "c", "texto": "Sistemas de energia, eletrônica e automação.", "pontos": {"engenharia": 2, "computacao": 1, "ciencias": 1}, "sub": ["Engenharia e profissões correlatas"]},
                {"id": "d", "texto": "Soluções de infraestrutura e impacto ambiental.", "pontos": {"engenharia": 2, "agro": 2}, "sub": ["Engenharia e profissões correlatas", "Arquitetura e construção"]},
            ],
        },
    },
    "negocios": {
        "aprofundar": {
            "id": "aprofundar_negocios", "etapa": "aprofundamento",
            "multipla": True,
            "max": 2,
            "pergunta": "Qual situação dentro de uma organização mais desperta seu interesse?",
            "apoio": "Considere diferentes formas de organizar, decidir e gerar resultados.",
            "opcoes": [
                {"id": "a", "texto": "Planejar estratégias e coordenar equipes.", "pontos": {"negocios": 3}, "sub": ["Negócios e administração"]},
                {"id": "b", "texto": "Analisar finanças, custos e investimentos.", "pontos": {"negocios": 3, "ciencias": 1}, "sub": ["Negócios e administração"]},
                {"id": "c", "texto": "Compreender leis, contratos e direitos.", "pontos": {"negocios": 3, "sociais": 1}, "sub": ["Direito"]},
                {"id": "d", "texto": "Criar um negócio ou desenvolver novos projetos.", "pontos": {"negocios": 3, "servicos": 1}, "sub": ["Negócios e administração"]},
                {"id": "e", "texto": "Entender mercados, consumidores e relações econômicas.", "pontos": {"negocios": 2, "sociais": 2}, "sub": ["Negócios e administração"]},
            ],
        },
        "refinar": {
            "id": "refinar_negocios", "etapa": "refinamento",
            "pergunta": "Qual assunto você teria mais vontade de estudar em profundidade?",
            "apoio": "Sua escolha ajuda a distinguir os caminhos dentro dessa área.",
            "opcoes": [
                {"id": "a", "texto": "Administração, gestão e empreendedorismo.", "pontos": {"negocios": 3}, "sub": ["Negócios e administração"]},
                {"id": "b", "texto": "Contabilidade, finanças e análise econômica.", "pontos": {"negocios": 3, "ciencias": 1}, "sub": ["Negócios e administração"]},
                {"id": "c", "texto": "Direito, legislação e resolução de questões jurídicas.", "pontos": {"negocios": 3, "sociais": 1}, "sub": ["Direito"]},
                {"id": "d", "texto": "Gestão de pessoas, equipes e projetos.", "pontos": {"negocios": 2, "sociais": 1, "educacao": 1}, "sub": ["Negócios e administração"]},
            ],
        },
    },
    "programas": {
        "aprofundar": {
            "id": "aprofundar_programas", "etapa": "aprofundamento",
            "pergunta": "Quando você pensa em uma formação superior, qual alternativa representa melhor seu momento?",
            "apoio": "Não ter uma escolha definida também é uma resposta válida.",
            "opcoes": [
                {"id": "a", "texto": "Quero conhecer várias áreas antes de decidir por uma especialização.", "pontos": {"programas": 3}},
                {"id": "b", "texto": "Prefiro uma formação ampla que conecte diferentes conhecimentos.", "pontos": {"programas": 3}},
                {"id": "c", "texto": "Quero fortalecer conhecimentos básicos para decidir com mais segurança.", "pontos": {"programas": 3, "educacao": 1}},
                {"id": "d", "texto": "Tenho algumas áreas de interesse e quero comparar possibilidades.", "pontos": {"programas": 2}},
                {"id": "e", "texto": "Prefiro escolher uma área específica e aprofundá-la desde o começo.", "pontos": {}},
            ],
        },
        "refinar": {
            "id": "refinar_programas", "etapa": "refinamento",
            "pergunta": "O que ajudaria mais você a avançar na escolha de uma graduação?",
            "apoio": "A resposta pode indicar se uma formação ampla ou uma área específica faz mais sentido agora.",
            "opcoes": [
                {"id": "a", "texto": "Experimentar disciplinas de diferentes áreas.", "pontos": {"programas": 3}},
                {"id": "b", "texto": "Construir uma base geral antes de definir uma especialidade.", "pontos": {"programas": 3, "educacao": 1}},
                {"id": "c", "texto": "Comparar cursos que misturam duas ou mais áreas.", "pontos": {"programas": 3}},
                {"id": "d", "texto": "Conhecer melhor uma área específica que já chama minha atenção.", "pontos": {}},
            ],
        },
    },
    "saude": {
        "aprofundar": {
            "id": "aprofundar_saude", "etapa": "aprofundamento",
            "multipla": True,
            "max": 2,
            "pergunta": "Que aspecto da saúde e do bem-estar mais interessa a você?",
            "apoio": "A área inclui cuidado direto, pesquisa, prevenção e atenção coletiva.",
            "opcoes": [
                {"id": "a", "texto": "Acompanhar pessoas e contribuir diretamente para o cuidado.", "pontos": {"saude": 3}, "sub": ["Saúde"]},
                {"id": "b", "texto": "Investigar doenças, exames e processos biológicos.", "pontos": {"saude": 2, "ciencias": 2}, "sub": ["Saúde"]},
                {"id": "c", "texto": "Trabalhar com prevenção e orientação sobre saúde.", "pontos": {"saude": 2, "educacao": 2}, "sub": ["Saúde"]},
                {"id": "d", "texto": "Apoiar pessoas em situações de vulnerabilidade.", "pontos": {"saude": 2, "sociais": 2}, "sub": ["Bem-estar"]},
                {"id": "e", "texto": "Relacionar saúde, tecnologia e desenvolvimento de soluções.", "pontos": {"saude": 2, "engenharia": 1, "computacao": 1}, "sub": ["Saúde"]},
            ],
        },
        "refinar": {
            "id": "refinar_saude", "etapa": "refinamento",
            "pergunta": "Qual tipo de contribuição na área da saúde parece mais significativo?",
            "apoio": "Pense no tipo de contato e atividade que gostaria de ter no cotidiano.",
            "opcoes": [
                {"id": "a", "texto": "Cuidado e acompanhamento direto de pacientes.", "pontos": {"saude": 3}, "sub": ["Saúde"]},
                {"id": "b", "texto": "Pesquisa, análises e investigação científica.", "pontos": {"saude": 2, "ciencias": 2}, "sub": ["Saúde"]},
                {"id": "c", "texto": "Promoção da saúde e prevenção na comunidade.", "pontos": {"saude": 2, "educacao": 1, "sociais": 1}, "sub": ["Bem-estar"]},
                {"id": "d", "texto": "Reabilitação, alimentação e qualidade de vida.", "pontos": {"saude": 3}, "sub": ["Saúde"]},
                {"id": "e", "texto": "Combinar diferentes saberes da saúde em uma formação interdisciplinar.", "pontos": {"saude": 3, "programas": 1}, "sub": ["Programas interdisciplinares abrangendo saúde e bem-estar"]},
            ],
        },
    },
    "servicos": {
        "aprofundar": {
            "id": "aprofundar_servicos", "etapa": "aprofundamento",
            "multipla": True,
            "max": 2,
            "pergunta": "Qual tipo de serviço você teria mais interesse em organizar ou oferecer?",
            "apoio": "Pense em atividades que exigem planejamento, atendimento e solução de necessidades práticas.",
            "opcoes": [
                {"id": "a", "texto": "Turismo, viagens, hospitalidade e experiências para visitantes.", "pontos": {"servicos": 3}, "sub": ["Serviços pessoais"]},
                {"id": "b", "texto": "Alimentação, gastronomia e serviços de atendimento.", "pontos": {"servicos": 3, "negocios": 1}, "sub": ["Serviços pessoais"]},
                {"id": "c", "texto": "Transporte, logística e organização de operações.", "pontos": {"servicos": 3, "engenharia": 1}, "sub": ["Serviços de transporte"]},
                {"id": "d", "texto": "Serviços pessoais e melhoria da experiência das pessoas.", "pontos": {"servicos": 2, "saude": 1, "sociais": 1}, "sub": ["Serviços pessoais"]},
                {"id": "e", "texto": "Planejamento e gestão de eventos ou atividades de lazer.", "pontos": {"servicos": 2, "negocios": 1, "artes": 1}, "sub": ["Serviços pessoais"]},
                {"id": "f", "texto": "Segurança pública ou privada e proteção de pessoas e patrimônio.", "pontos": {"servicos": 3, "sociais": 1}, "sub": ["Serviços de segurança"]},
            ],
        },
        "refinar": {
            "id": "refinar_servicos", "etapa": "refinamento",
            "pergunta": "Em qual rotina você se sentiria mais interessado em atuar?",
            "apoio": "Escolha a rotina que mais combina com suas preferências.",
            "opcoes": [
                {"id": "a", "texto": "Receber pessoas, orientar visitantes e organizar experiências.", "pontos": {"servicos": 3}, "sub": ["Serviços pessoais"]},
                {"id": "b", "texto": "Planejar fluxos, entregas e atividades logísticas.", "pontos": {"servicos": 2, "engenharia": 1, "negocios": 1}, "sub": ["Serviços de transporte"]},
                {"id": "c", "texto": "Trabalhar com alimentação, hospitalidade ou atendimento.", "pontos": {"servicos": 3}, "sub": ["Serviços pessoais"]},
                {"id": "d", "texto": "Organizar eventos, atividades culturais e lazer.", "pontos": {"servicos": 2, "artes": 1, "negocios": 1}, "sub": ["Serviços pessoais"]},
                {"id": "e", "texto": "Atuar em proteção, segurança e investigação.", "pontos": {"servicos": 3, "sociais": 1}, "sub": ["Serviços de segurança"]},
            ],
        },
    },
}

QUESTIONARIO = {
    "areas": AREAS,
    "iniciais": PERGUNTAS_INICIAIS,
    "adaptativas": PERGUNTAS_ADAPTATIVAS,
    "escala": ESCALA,
    "qtd_aprofundar": QTD_APROFUNDAR,
    "qtd_refinar": QTD_REFINAR,
}


def todas_as_perguntas():
    perguntas = list(PERGUNTAS_INICIAIS)
    for etapas in PERGUNTAS_ADAPTATIVAS.values():
        perguntas.extend(etapas.values())
    return perguntas


def _validar_banco():
    """Confere o banco de perguntas ao importar (erro cedo, não no meio do teste)."""
    ids_areas = {area["id"] for area in AREAS}
    vistos = set()
    for pergunta in todas_as_perguntas():
        assert pergunta["id"] not in vistos, f"Pergunta repetida: {pergunta['id']}"
        vistos.add(pergunta["id"])
        quantidade = len(pergunta["opcoes"])
        assert ESCALA % quantidade == 0, f"{pergunta['id']}: opções demais para a escala"
        maximo = pergunta.get("max", 1)
        assert 1 <= maximo <= quantidade and ESCALA % maximo == 0
        assert pergunta.get("multipla") or maximo == 1
        ids_opcoes = [opcao["id"] for opcao in pergunta["opcoes"]]
        assert len(set(ids_opcoes)) == quantidade, f"{pergunta['id']}: alternativa repetida"
        for opcao in pergunta["opcoes"]:
            assert set(opcao["pontos"]) <= ids_areas, f"{pergunta['id']}: área inválida"


_validar_banco()


def _pergunta_por_id(pergunta_id):
    return next((p for p in todas_as_perguntas() if p["id"] == pergunta_id), None)


def _ordenar_areas(pontuacao):
    ordem = {area["id"]: indice for indice, area in enumerate(AREAS)}
    return sorted(
        AREAS,
        key=lambda area: (-pontuacao.get(area["id"], 0), ordem[area["id"]]),
    )


def _ler_selecao(pergunta, valor):
    """Devolve a lista de alternativas marcadas (sem repetição) ou levanta ValueError.

    Aceita uma lista de ids (formato atual) ou um id único (formato antigo).
    """
    if isinstance(valor, str):
        valor = [valor]
    if not isinstance(valor, list) or not valor:
        raise ValueError("Responda todas as perguntas antes de continuar.")
    if any(not isinstance(item, str) for item in valor) or len(set(valor)) != len(valor):
        raise ValueError("Uma das respostas não é válida. Atualize a página e tente novamente.")
    validos = {opcao["id"] for opcao in pergunta["opcoes"]}
    if not set(valor) <= validos:
        raise ValueError("Uma das respostas não é válida. Atualize a página e tente novamente.")
    if len(valor) > pergunta.get("max", 1):
        raise ValueError("Você marcou mais alternativas do que o permitido em uma das perguntas.")
    return valor


def _somar_respostas(respostas, perguntas, pontuacao, pontuacao_sub=None):
    """Soma (em escala inteira) os pontos das alternativas marcadas."""
    for pergunta in perguntas:
        selecao = _ler_selecao(pergunta, respostas.get(pergunta["id"]))
        peso = ESCALA // len(selecao)
        for opcao in pergunta["opcoes"]:
            if opcao["id"] not in selecao:
                continue
            for area_id, pontos in opcao["pontos"].items():
                pontuacao[area_id] += pontos * peso
            if pontuacao_sub is not None:
                # O refinamento é a resposta mais específica: vale o dobro nas subáreas.
                peso_sub = peso * (2 if pergunta["etapa"] == "refinamento" else 1)
                for sub in opcao.get("sub", []):
                    pontuacao_sub[sub] = pontuacao_sub.get(sub, 0) + peso_sub


def _descontar_acaso(pontuacao, perguntas_vistas):
    """Pontuação de cada área menos o que ela somaria, em média, ao acaso.

    Algumas áreas aparecem como ponto secundário em mais opções que outras
    (ex.: "sociais" e "ciencias"), então somam mais mesmo com respostas
    aleatórias. Descontar esse valor esperado deixa as áreas comparáveis.
    Tudo em inteiros na ESCALA (o esperado de uma pergunta é a soma dos pontos
    da área dividida pelo número de opções, vezes ESCALA), igual ao JavaScript.
    """
    ajustada = {}
    for area_id, pontos in pontuacao.items():
        esperado = 0
        for pergunta in perguntas_vistas:
            soma = sum(opcao["pontos"].get(area_id, 0) for opcao in pergunta["opcoes"])
            esperado += soma * (ESCALA // len(pergunta["opcoes"]))
        ajustada[area_id] = pontos - esperado
    return ajustada


def _top_ids(pontuacao, quantidade, perguntas_vistas):
    pontuacao = _descontar_acaso(pontuacao, perguntas_vistas)
    ordenadas = _ordenar_areas(pontuacao)
    # Não cria afinidade artificial: só entram áreas acima do esperado ao acaso.
    return [area["id"] for area in ordenadas if pontuacao.get(area["id"], 0) > 0][:quantidade]


def perguntas_do_fluxo(respostas):
    """Perguntas que o estudante deve ver, em ordem, dadas as respostas já dadas.

    É a única definição das ramificações no servidor; o JavaScript refaz a mesma
    conta para montar a tela (veja reconstruirFluxo em teste_vocacional.js).
    Levanta ValueError se faltar alguma resposta das etapas anteriores.
    """
    pontuacao = {area["id"]: 0 for area in AREAS}
    _somar_respostas(respostas, PERGUNTAS_INICIAIS, pontuacao)
    fluxo = list(PERGUNTAS_INICIAIS)

    perguntas_2 = [PERGUNTAS_ADAPTATIVAS[a]["aprofundar"] for a in _top_ids(pontuacao, QTD_APROFUNDAR, fluxo)]
    _somar_respostas(respostas, perguntas_2, pontuacao)
    fluxo += perguntas_2

    perguntas_3 = [PERGUNTAS_ADAPTATIVAS[a]["refinar"] for a in _top_ids(pontuacao, QTD_REFINAR, fluxo)]
    _somar_respostas(respostas, perguntas_3, pontuacao)
    return fluxo + perguntas_3


def _cursos_recomendados(area, cursos_dao, pontuacao_sub):
    """Até QTD_CURSOS cursos diferentes, priorizando as subáreas escolhidas.

    Dentro de uma subárea, vêm primeiro os cursos mais ofertados no catálogo.
    Cada curso aparece uma vez (com uma instituição de exemplo).
    """
    # O banco já devolve os cursos agrupados; não é preciso carregar a área inteira.
    grupos = {}
    for sub, nome, quantidade in cursos_dao.resumo_por_area(area["nome"]):
        grupos[(sub, nome)] = quantidade

    def prioridade(chave):
        sub, nome = chave
        return (-pontuacao_sub.get(sub, 0), -grupos[chave], nome)

    recomendados = []
    instituicoes_usadas = set()
    for sub, nome in sorted(grupos, key=prioridade)[:QTD_CURSOS]:
        # Exemplo: a oferta mais procurada de uma instituição que ainda não apareceu,
        # para os três cards não mostrarem sempre a mesma faculdade.
        ofertas = cursos_dao.ofertas_do_curso(area["nome"], nome)
        curso = ofertas[0]
        for oferta in ofertas:
            if oferta.ID_IES not in instituicoes_usadas:
                curso = oferta
                break
        instituicoes_usadas.add(curso.ID_IES)

        recomendados.append({
            "nome": curso.nome_exibicao,
            "instituicao": curso.ies.NOME_IES,
            "cidade": curso.NO_MUNICIPIO_CURSO,
            "uf": curso.SG_UF_CURSO,
            "grau": curso.GRAU_ACADEMICO,
            "modalidade": curso.MODALIDADE,
        })
    return recomendados


def calcular_resultado(respostas, cursos_dao):
    """Valida o fluxo adaptativo e monta as áreas de maior afinidade com cursos do catálogo."""
    if not isinstance(respostas, dict):
        raise ValueError("Não foi possível ler suas respostas. Tente novamente.")

    fluxo = perguntas_do_fluxo(respostas)
    if set(respostas.keys()) != {pergunta["id"] for pergunta in fluxo}:
        raise ValueError("As perguntas apresentadas não correspondem às respostas recebidas. Reinicie o teste para continuar.")

    pontuacao = {area["id"]: 0 for area in AREAS}
    pontuacao_sub = {}
    _somar_respostas(respostas, fluxo, pontuacao, pontuacao_sub)

    ids_melhores = _top_ids(pontuacao, QTD_RESULTADO, fluxo)
    melhores = [next(area for area in AREAS if area["id"] == area_id) for area_id in ids_melhores]
    # A barra de afinidade usa a pontuação já descontada do acaso (nunca negativa).
    ajustada = _descontar_acaso(pontuacao, fluxo)
    soma_melhores = sum(ajustada[area["id"]] for area in melhores) or 1

    resultado = [{
        "id": area["id"],
        "nome": area["nome"],
        "descricao": area["descricao"],
        "pontuacao": round(pontuacao[area["id"]] / ESCALA, 2),
        "afinidade_relativa": round(ajustada[area["id"]] / soma_melhores * 100),
        "cursos": _cursos_recomendados(area, cursos_dao, pontuacao_sub),
    } for area in melhores]

    return {
        "areas": resultado,
        "mensagem": "Estas são as áreas que mais se aproximaram das preferências que você indicou. As barras mostram como a pontuação se distribuiu entre as áreas destacadas; não são probabilidades. Explore os cursos relacionados e compare as possibilidades.",
        "aviso": "Este teste é uma ferramenta de reflexão e orientação inicial. Ele não é uma avaliação psicológica nem determina qual profissão você deve seguir.",
    }
