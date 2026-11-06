"""Banco de perguntas e cálculo do teste vocacional do S.E.A.

O teste é orientativo: organiza preferências declaradas pelo estudante e as
relaciona às 11 áreas presentes no catálogo de cursos do projeto.
"""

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
        "pergunta": "Quando aparece um desafio novo, que tipo de problema desperta mais sua curiosidade?",
        "apoio": "Pense no assunto que você teria vontade de investigar por iniciativa própria.",
        "opcoes": [
            {"id": "a", "texto": "Entender como um programa, dispositivo ou sistema pode funcionar melhor.", "pontos": {"computacao": 3, "engenharia": 1}},
            {"id": "b", "texto": "Investigar um fenômeno, testar uma hipótese e interpretar evidências.", "pontos": {"ciencias": 3, "agro": 1}},
            {"id": "c", "texto": "Compreender comportamentos, relações sociais e formas de comunicação.", "pontos": {"sociais": 3, "artes": 1}},
            {"id": "d", "texto": "Descobrir maneiras de ensinar, orientar ou apoiar o desenvolvimento de alguém.", "pontos": {"educacao": 2, "saude": 1, "sociais": 1}},
            {"id": "e", "texto": "Resolver necessidades relacionadas à saúde, ao cuidado e à qualidade de vida.", "pontos": {"saude": 3, "educacao": 1}},
            {"id": "f", "texto": "Planejar uma operação, organizar recursos ou tomar decisões estratégicas.", "pontos": {"negocios": 2, "servicos": 2}},
            {"id": "g", "texto": "Criar, produzir ou cuidar de algo ligado ao ambiente, aos animais ou aos alimentos.", "pontos": {"agro": 3, "ciencias": 1}},
            {"id": "h", "texto": "Criar algo expressivo, cultural, artístico ou visual.", "pontos": {"artes": 3, "sociais": 1}},
            {"id": "i", "texto": "Projetar ou aperfeiçoar estruturas, máquinas e processos.", "pontos": {"engenharia": 3, "computacao": 1}},
            {"id": "j", "texto": "Explorar diferentes conhecimentos antes de escolher uma especialização.", "pontos": {"programas": 3, "educacao": 1}},
        ],
    },
    {
        "id": "inicial_2",
        "etapa": "inicial",
        "pergunta": "Em um projeto, qual resultado faria você sentir que realizou algo importante?",
        "apoio": "Escolha o tipo de contribuição que mais teria significado para você.",
        "opcoes": [
            {"id": "a", "texto": "Entregar uma ferramenta digital que realmente funcione e ajude pessoas.", "pontos": {"computacao": 3, "engenharia": 1}},
            {"id": "b", "texto": "Construir ou melhorar um produto, espaço ou estrutura.", "pontos": {"engenharia": 3, "agro": 1}},
            {"id": "c", "texto": "Criar uma atividade que facilite o aprendizado de outras pessoas.", "pontos": {"educacao": 3, "sociais": 1}},
            {"id": "d", "texto": "Produzir conhecimento a partir de pesquisa, observação ou experimentos.", "pontos": {"ciencias": 3, "saude": 1}},
            {"id": "e", "texto": "Criar uma obra, conteúdo ou iniciativa cultural que comunique uma ideia.", "pontos": {"artes": 2, "sociais": 2}},
            {"id": "f", "texto": "Melhorar o atendimento, o cuidado ou as condições de vida de alguém.", "pontos": {"saude": 2, "sociais": 1, "servicos": 1}},
            {"id": "g", "texto": "Organizar uma equipe ou iniciativa para alcançar uma meta.", "pontos": {"negocios": 3, "servicos": 1}},
            {"id": "h", "texto": "Desenvolver uma solução ligada à produção rural ou ao meio ambiente.", "pontos": {"agro": 3, "ciencias": 1}},
            {"id": "i", "texto": "Fazer uma operação ou serviço acontecer de maneira eficiente.", "pontos": {"servicos": 3, "negocios": 1}},
            {"id": "j", "texto": "Contribuir em uma atividade ampla, que reúna conhecimentos de várias áreas.", "pontos": {"programas": 3, "sociais": 1}},
        ],
    },
    {
        "id": "inicial_3",
        "etapa": "inicial",
        "pergunta": "Qual atividade você conseguiria manter por bastante tempo sem perder o interesse?",
        "apoio": "Não pense apenas no que você já sabe fazer; considere o que gostaria de aprender.",
        "opcoes": [
            {"id": "a", "texto": "Analisar números, dados, experimentos ou padrões.", "pontos": {"ciencias": 3, "negocios": 1}},
            {"id": "b", "texto": "Programar, configurar sistemas ou desenvolver soluções digitais.", "pontos": {"computacao": 3, "engenharia": 1}},
            {"id": "c", "texto": "Escrever, comunicar, pesquisar pessoas ou produzir conteúdo.", "pontos": {"sociais": 2, "artes": 2}},
            {"id": "d", "texto": "Explicar assuntos, ensinar e acompanhar a aprendizagem.", "pontos": {"educacao": 3, "sociais": 1}},
            {"id": "e", "texto": "Organizar tarefas, coordenar pessoas e acompanhar resultados.", "pontos": {"negocios": 3, "servicos": 1}},
            {"id": "f", "texto": "Atender pessoas e resolver necessidades práticas do dia a dia.", "pontos": {"servicos": 3, "saude": 1}},
            {"id": "g", "texto": "Trabalhar com plantas, animais, produção ou recursos naturais.", "pontos": {"agro": 3, "ciencias": 1}},
            {"id": "h", "texto": "Planejar, desenhar, construir ou aperfeiçoar algo concreto.", "pontos": {"engenharia": 3, "artes": 1}},
            {"id": "i", "texto": "Criar, interpretar ou estudar manifestações artísticas e culturais.", "pontos": {"artes": 3, "sociais": 1}},
            {"id": "j", "texto": "Alternar entre assuntos diferentes e construir uma base variada.", "pontos": {"programas": 3, "ciencias": 1}},
        ],
    },
    {
        "id": "inicial_4",
        "etapa": "inicial",
        "pergunta": "Em qual ambiente você imagina que teria mais vontade de aprender e trabalhar?",
        "apoio": "Considere o tipo de rotina, e não o prestígio de uma profissão.",
        "opcoes": [
            {"id": "a", "texto": "Laboratório, centro de pesquisa ou ambiente de análise.", "pontos": {"ciencias": 3, "saude": 1}},
            {"id": "b", "texto": "Equipe de tecnologia, desenvolvimento ou sistemas digitais.", "pontos": {"computacao": 3, "engenharia": 1}},
            {"id": "c", "texto": "Escola, instituição de ensino ou espaço de aprendizagem.", "pontos": {"educacao": 3, "sociais": 1}},
            {"id": "d", "texto": "Clínica, hospital ou espaço voltado ao bem-estar.", "pontos": {"saude": 3, "servicos": 1}},
            {"id": "e", "texto": "Empresa, escritório ou organização que planeja projetos e decisões.", "pontos": {"negocios": 3, "sociais": 1}},
            {"id": "f", "texto": "Campo, propriedade rural ou ambiente ligado à natureza.", "pontos": {"agro": 3, "ciencias": 1}},
            {"id": "g", "texto": "Estúdio, biblioteca, espaço cultural ou meio de comunicação.", "pontos": {"artes": 2, "sociais": 2}},
            {"id": "h", "texto": "Indústria, obra, oficina ou ambiente de desenvolvimento de produtos.", "pontos": {"engenharia": 3, "servicos": 1}},
            {"id": "i", "texto": "Hotel, espaço de atendimento, turismo ou operação de serviços.", "pontos": {"servicos": 3, "negocios": 1}},
            {"id": "j", "texto": "Um ambiente multidisciplinar, com contato com diferentes áreas.", "pontos": {"programas": 3, "sociais": 1}},
        ],
    },
    {
        "id": "inicial_5",
        "etapa": "inicial",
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
            {"id": "j", "texto": "Turismo, hospitalidade, alimentação e serviços especializados.", "pontos": {"servicos": 3, "negocios": 1}},
            {"id": "k", "texto": "Conhecimentos gerais de várias áreas, antes de me especializar.", "pontos": {"programas": 3, "educacao": 1}},
        ],
    },
]

# Duas perguntas específicas para cada área. O sistema escolhe três na primeira
# adaptação e, depois, duas perguntas de refinamento conforme a nova pontuação.
PERGUNTAS_ADAPTATIVAS = {
    "agro": {
        "aprofundar": {
            "id": "aprofundar_agro", "etapa": "aprofundamento",
            "pergunta": "Dentro de atividades ligadas à natureza e à produção, o que mais combina com sua curiosidade?",
            "apoio": "Sua resposta ajuda a diferenciar os caminhos possíveis dentro dessa área.",
            "opcoes": [
                {"id": "a", "texto": "Cuidar da saúde e do desenvolvimento de animais.", "pontos": {"agro": 3, "saude": 1}},
                {"id": "b", "texto": "Entender cultivos, solos, alimentos e tecnologias agrícolas.", "pontos": {"agro": 3, "ciencias": 1}},
                {"id": "c", "texto": "Estudar florestas, água, pesca e conservação ambiental.", "pontos": {"agro": 3, "ciencias": 2}},
                {"id": "d", "texto": "Planejar a produção e a gestão de atividades rurais.", "pontos": {"agro": 2, "negocios": 2}},
                {"id": "e", "texto": "Pesquisar fenômenos biológicos e naturais em laboratório.", "pontos": {"ciencias": 3, "agro": 1}},
            ],
        },
        "refinar": {
            "id": "refinar_agro", "etapa": "refinamento",
            "pergunta": "Qual resultado você gostaria de ajudar a produzir nessa área?",
            "apoio": "Pense no impacto que seria mais interessante acompanhar.",
            "opcoes": [
                {"id": "a", "texto": "Melhorar a produção de alimentos e o uso dos recursos.", "pontos": {"agro": 3, "engenharia": 1}},
                {"id": "b", "texto": "Promover a saúde e o bem-estar animal.", "pontos": {"agro": 3, "saude": 2}},
                {"id": "c", "texto": "Conservar ecossistemas e recuperar áreas naturais.", "pontos": {"agro": 3, "ciencias": 2}},
                {"id": "d", "texto": "Desenvolver tecnologias e processos para o setor.", "pontos": {"engenharia": 2, "agro": 2}},
            ],
        },
    },
    "artes": {
        "aprofundar": {
            "id": "aprofundar_artes", "etapa": "aprofundamento",
            "pergunta": "Qual forma de expressão ou investigação cultural mais desperta seu interesse?",
            "apoio": "Não é necessário ter experiência prévia na atividade.",
            "opcoes": [
                {"id": "a", "texto": "Criar imagens, projetos visuais, objetos ou experiências estéticas.", "pontos": {"artes": 3, "engenharia": 1}},
                {"id": "b", "texto": "Estudar literatura, línguas, história e pensamento humano.", "pontos": {"artes": 3, "sociais": 1}},
                {"id": "c", "texto": "Produzir conteúdo e comunicar ideias ao público.", "pontos": {"sociais": 2, "artes": 2}},
                {"id": "d", "texto": "Investigar manifestações culturais e seus contextos sociais.", "pontos": {"artes": 2, "sociais": 2}},
                {"id": "e", "texto": "Compartilhar conhecimentos artísticos e culturais por meio do ensino.", "pontos": {"educacao": 2, "artes": 2}},
            ],
        },
        "refinar": {
            "id": "refinar_artes", "etapa": "refinamento",
            "pergunta": "Em qual atividade você gostaria de aprofundar suas habilidades?",
            "apoio": "Escolha a atividade que gostaria de praticar e estudar com frequência.",
            "opcoes": [
                {"id": "a", "texto": "Artes visuais, design e criação.", "pontos": {"artes": 3}},
                {"id": "b", "texto": "Escrita, literatura, idiomas e tradução.", "pontos": {"artes": 3, "sociais": 1}},
                {"id": "c", "texto": "Audiovisual, música, teatro ou outras linguagens artísticas.", "pontos": {"artes": 3, "sociais": 1}},
                {"id": "d", "texto": "Pesquisa, preservação e gestão cultural.", "pontos": {"artes": 2, "sociais": 2}},
            ],
        },
    },
    "ciencias": {
        "aprofundar": {
            "id": "aprofundar_ciencias", "etapa": "aprofundamento",
            "pergunta": "Qual tipo de investigação parece mais interessante para você?",
            "apoio": "A área reúne desde matemática até pesquisas sobre a natureza.",
            "opcoes": [
                {"id": "a", "texto": "Investigar seres vivos, células e processos biológicos.", "pontos": {"ciencias": 3, "saude": 1}},
                {"id": "b", "texto": "Resolver problemas matemáticos e interpretar dados estatísticos.", "pontos": {"ciencias": 3, "computacao": 1}},
                {"id": "c", "texto": "Compreender fenômenos físicos e transformações químicas.", "pontos": {"ciencias": 3, "engenharia": 1}},
                {"id": "d", "texto": "Pesquisar clima, ecossistemas e mudanças no ambiente.", "pontos": {"ciencias": 2, "agro": 2}},
                {"id": "e", "texto": "Aplicar pesquisa científica à prevenção e à saúde.", "pontos": {"ciencias": 2, "saude": 2}},
            ],
        },
        "refinar": {
            "id": "refinar_ciencias", "etapa": "refinamento",
            "pergunta": "Que tipo de atividade científica você gostaria de realizar?",
            "apoio": "Pense no método de trabalho que mais combina com você.",
            "opcoes": [
                {"id": "a", "texto": "Modelar situações com matemática, estatística ou computação.", "pontos": {"ciencias": 2, "computacao": 2}},
                {"id": "b", "texto": "Realizar experimentos e observar processos naturais.", "pontos": {"ciencias": 3}},
                {"id": "c", "texto": "Estudar questões ambientais e buscar soluções sustentáveis.", "pontos": {"ciencias": 2, "agro": 2}},
                {"id": "d", "texto": "Produzir pesquisa acadêmica e ampliar o conhecimento.", "pontos": {"ciencias": 3, "programas": 1}},
            ],
        },
    },
    "sociais": {
        "aprofundar": {
            "id": "aprofundar_sociais", "etapa": "aprofundamento",
            "pergunta": "Que tema relacionado às pessoas e à sociedade você gostaria de compreender melhor?",
            "apoio": "Considere os assuntos sobre os quais você costuma refletir ou pesquisar.",
            "opcoes": [
                {"id": "a", "texto": "Comportamento, relações humanas e vida em sociedade.", "pontos": {"sociais": 3, "saude": 1}},
                {"id": "b", "texto": "Jornalismo, mídia, comunicação e circulação de informações.", "pontos": {"sociais": 3, "artes": 1}},
                {"id": "c", "texto": "Direitos, políticas públicas e organização social.", "pontos": {"sociais": 2, "negocios": 2}},
                {"id": "d", "texto": "Culturas, identidades, história e diferentes modos de vida.", "pontos": {"sociais": 2, "artes": 2}},
                {"id": "e", "texto": "Apoio a comunidades e enfrentamento de problemas sociais.", "pontos": {"sociais": 2, "saude": 2}},
            ],
        },
        "refinar": {
            "id": "refinar_sociais", "etapa": "refinamento",
            "pergunta": "Qual contribuição você gostaria de oferecer por meio dessa área?",
            "apoio": "Escolha o tipo de atuação que mais faz sentido para você.",
            "opcoes": [
                {"id": "a", "texto": "Investigar comportamentos e relações humanas.", "pontos": {"sociais": 3, "saude": 1}},
                {"id": "b", "texto": "Produzir informação, reportagens e conteúdos.", "pontos": {"sociais": 3, "artes": 1}},
                {"id": "c", "texto": "Atuar em projetos sociais e políticas públicas.", "pontos": {"sociais": 2, "saude": 2}},
                {"id": "d", "texto": "Estudar relações econômicas, políticas e internacionais.", "pontos": {"sociais": 2, "negocios": 2}},
            ],
        },
    },
    "computacao": {
        "aprofundar": {
            "id": "aprofundar_computacao", "etapa": "aprofundamento",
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
            ],
        },
    },
    "educacao": {
        "aprofundar": {
            "id": "aprofundar_educacao", "etapa": "aprofundamento",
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
            "pergunta": "Que tipo de projeto técnico seria mais interessante para você?",
            "apoio": "A engenharia reúne diferentes formas de transformar ideias em soluções concretas.",
            "opcoes": [
                {"id": "a", "texto": "Projetar construções, espaços e infraestrutura.", "pontos": {"engenharia": 3}},
                {"id": "b", "texto": "Melhorar máquinas, produtos e processos industriais.", "pontos": {"engenharia": 3, "negocios": 1}},
                {"id": "c", "texto": "Desenvolver sistemas elétricos, eletrônicos ou de energia.", "pontos": {"engenharia": 3, "ciencias": 1}},
                {"id": "d", "texto": "Planejar soluções para cidades e ambientes sustentáveis.", "pontos": {"engenharia": 2, "agro": 2}},
                {"id": "e", "texto": "Integrar equipamentos físicos e sistemas computacionais.", "pontos": {"engenharia": 2, "computacao": 2}},
            ],
        },
        "refinar": {
            "id": "refinar_engenharia", "etapa": "refinamento",
            "pergunta": "Qual tipo de resultado você gostaria de ver construído ou aperfeiçoado?",
            "apoio": "Pense no problema prático que gostaria de ajudar a resolver.",
            "opcoes": [
                {"id": "a", "texto": "Edificações, estruturas e espaços urbanos.", "pontos": {"engenharia": 3}},
                {"id": "b", "texto": "Máquinas, equipamentos e processos de produção.", "pontos": {"engenharia": 3}},
                {"id": "c", "texto": "Sistemas de energia, eletrônica e automação.", "pontos": {"engenharia": 2, "computacao": 1, "ciencias": 1}},
                {"id": "d", "texto": "Soluções de infraestrutura e impacto ambiental.", "pontos": {"engenharia": 2, "agro": 2}},
            ],
        },
    },
    "negocios": {
        "aprofundar": {
            "id": "aprofundar_negocios", "etapa": "aprofundamento",
            "pergunta": "Qual situação dentro de uma organização mais desperta seu interesse?",
            "apoio": "Considere diferentes formas de organizar, decidir e gerar resultados.",
            "opcoes": [
                {"id": "a", "texto": "Planejar estratégias e coordenar equipes.", "pontos": {"negocios": 3}},
                {"id": "b", "texto": "Analisar finanças, custos e investimentos.", "pontos": {"negocios": 3, "ciencias": 1}},
                {"id": "c", "texto": "Compreender leis, contratos e direitos.", "pontos": {"negocios": 3, "sociais": 1}},
                {"id": "d", "texto": "Criar um negócio ou desenvolver novos projetos.", "pontos": {"negocios": 3, "servicos": 1}},
                {"id": "e", "texto": "Entender mercados, consumidores e relações econômicas.", "pontos": {"negocios": 2, "sociais": 2}},
            ],
        },
        "refinar": {
            "id": "refinar_negocios", "etapa": "refinamento",
            "pergunta": "Qual assunto você teria mais vontade de estudar em profundidade?",
            "apoio": "Sua escolha ajuda a distinguir os caminhos dentro dessa área.",
            "opcoes": [
                {"id": "a", "texto": "Administração, gestão e empreendedorismo.", "pontos": {"negocios": 3}},
                {"id": "b", "texto": "Contabilidade, finanças e análise econômica.", "pontos": {"negocios": 3, "ciencias": 1}},
                {"id": "c", "texto": "Direito, legislação e resolução de questões jurídicas.", "pontos": {"negocios": 3, "sociais": 1}},
                {"id": "d", "texto": "Gestão de pessoas, equipes e projetos.", "pontos": {"negocios": 2, "sociais": 1, "educacao": 1}},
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
                {"id": "b", "texto": "Prefiro uma formação ampla que conecte diferentes conhecimentos.", "pontos": {"programas": 3, "sociais": 1}},
                {"id": "c", "texto": "Quero fortalecer conhecimentos básicos para decidir com mais segurança.", "pontos": {"programas": 3, "educacao": 1}},
                {"id": "d", "texto": "Tenho algumas áreas de interesse e quero comparar possibilidades.", "pontos": {"programas": 2, "sociais": 1, "educacao": 1}},
                {"id": "e", "texto": "Prefiro escolher uma área específica e aprofundá-la desde o começo.", "pontos": {"programas": 1, "ciencias": 1, "computacao": 1}},
            ],
        },
        "refinar": {
            "id": "refinar_programas", "etapa": "refinamento",
            "pergunta": "O que ajudaria mais você a avançar na escolha de uma graduação?",
            "apoio": "A resposta pode indicar se uma formação ampla ou uma área específica faz mais sentido agora.",
            "opcoes": [
                {"id": "a", "texto": "Experimentar disciplinas de diferentes áreas.", "pontos": {"programas": 3}},
                {"id": "b", "texto": "Construir uma base geral antes de definir uma especialidade.", "pontos": {"programas": 3, "educacao": 1}},
                {"id": "c", "texto": "Comparar cursos que misturam duas ou mais áreas.", "pontos": {"programas": 2, "sociais": 1, "computacao": 1}},
                {"id": "d", "texto": "Conhecer melhor uma área específica que já chama minha atenção.", "pontos": {"programas": 1, "ciencias": 1, "negocios": 1}},
            ],
        },
    },
    "saude": {
        "aprofundar": {
            "id": "aprofundar_saude", "etapa": "aprofundamento",
            "pergunta": "Que aspecto da saúde e do bem-estar mais interessa a você?",
            "apoio": "A área inclui cuidado direto, pesquisa, prevenção e atenção coletiva.",
            "opcoes": [
                {"id": "a", "texto": "Acompanhar pessoas e contribuir diretamente para o cuidado.", "pontos": {"saude": 3}},
                {"id": "b", "texto": "Investigar doenças, exames e processos biológicos.", "pontos": {"saude": 2, "ciencias": 2}},
                {"id": "c", "texto": "Trabalhar com prevenção e orientação sobre saúde.", "pontos": {"saude": 2, "educacao": 2}},
                {"id": "d", "texto": "Apoiar pessoas em situações de vulnerabilidade.", "pontos": {"saude": 2, "sociais": 2}},
                {"id": "e", "texto": "Relacionar saúde, tecnologia e desenvolvimento de soluções.", "pontos": {"saude": 2, "engenharia": 1, "computacao": 1}},
            ],
        },
        "refinar": {
            "id": "refinar_saude", "etapa": "refinamento",
            "pergunta": "Qual tipo de contribuição na área da saúde parece mais significativo?",
            "apoio": "Pense no tipo de contato e atividade que gostaria de ter no cotidiano.",
            "opcoes": [
                {"id": "a", "texto": "Cuidado e acompanhamento direto de pacientes.", "pontos": {"saude": 3}},
                {"id": "b", "texto": "Pesquisa, análises e investigação científica.", "pontos": {"saude": 2, "ciencias": 2}},
                {"id": "c", "texto": "Promoção da saúde e prevenção na comunidade.", "pontos": {"saude": 2, "educacao": 1, "sociais": 1}},
                {"id": "d", "texto": "Reabilitação, alimentação e qualidade de vida.", "pontos": {"saude": 3}},
            ],
        },
    },
    "servicos": {
        "aprofundar": {
            "id": "aprofundar_servicos", "etapa": "aprofundamento",
            "pergunta": "Qual tipo de serviço você teria mais interesse em organizar ou oferecer?",
            "apoio": "Pense em atividades que exigem planejamento, atendimento e solução de necessidades práticas.",
            "opcoes": [
                {"id": "a", "texto": "Turismo, viagens, hospitalidade e experiências para visitantes.", "pontos": {"servicos": 3}},
                {"id": "b", "texto": "Alimentação, gastronomia e serviços de atendimento.", "pontos": {"servicos": 3, "negocios": 1}},
                {"id": "c", "texto": "Transporte, logística e organização de operações.", "pontos": {"servicos": 3, "engenharia": 1}},
                {"id": "d", "texto": "Serviços pessoais e melhoria da experiência das pessoas.", "pontos": {"servicos": 2, "saude": 1, "sociais": 1}},
                {"id": "e", "texto": "Planejamento e gestão de eventos ou atividades de lazer.", "pontos": {"servicos": 2, "negocios": 1, "artes": 1}},
            ],
        },
        "refinar": {
            "id": "refinar_servicos", "etapa": "refinamento",
            "pergunta": "Em qual rotina você se sentiria mais interessado em atuar?",
            "apoio": "Escolha a rotina que mais combina com suas preferências.",
            "opcoes": [
                {"id": "a", "texto": "Receber pessoas, orientar visitantes e organizar experiências.", "pontos": {"servicos": 3}},
                {"id": "b", "texto": "Planejar fluxos, entregas e atividades logísticas.", "pontos": {"servicos": 2, "engenharia": 1, "negocios": 1}},
                {"id": "c", "texto": "Trabalhar com alimentação, hospitalidade ou atendimento.", "pontos": {"servicos": 3}},
                {"id": "d", "texto": "Organizar eventos, atividades culturais e lazer.", "pontos": {"servicos": 2, "artes": 1, "negocios": 1}},
            ],
        },
    },
}

QUESTIONARIO = {
    "areas": AREAS,
    "iniciais": PERGUNTAS_INICIAIS,
    "adaptativas": PERGUNTAS_ADAPTATIVAS,
}


def _pergunta_por_id(pergunta_id):
    for pergunta in PERGUNTAS_INICIAIS:
        if pergunta["id"] == pergunta_id:
            return pergunta
    for etapas in PERGUNTAS_ADAPTATIVAS.values():
        for pergunta in etapas.values():
            if pergunta["id"] == pergunta_id:
                return pergunta
    return None


def _ordenar_areas(pontuacao):
    ordem = {area["id"]: indice for indice, area in enumerate(AREAS)}
    return sorted(
        AREAS,
        key=lambda area: (-pontuacao.get(area["id"], 0), ordem[area["id"]]),
    )


def _somar_respostas(respostas, perguntas, pontuacao):
    for pergunta in perguntas:
        opcao_id = respostas.get(pergunta["id"])
        opcao = next((item for item in pergunta["opcoes"] if item["id"] == opcao_id), None)
        if opcao is None:
            raise ValueError("Uma das respostas não é válida. Atualize a página e tente novamente.")
        for area_id, pontos in opcao["pontos"].items():
            if area_id not in pontuacao:
                raise ValueError("O questionário contém uma categoria inválida.")
            pontuacao[area_id] += pontos


def _descontar_acaso(pontuacao, perguntas_vistas):
    """Pontuação de cada área menos o que ela somaria, em média, ao acaso.

    Algumas áreas aparecem como ponto secundário em mais opções que outras
    (ex.: "sociais" e "ciencias"), então somam mais mesmo com respostas
    aleatórias. Descontar esse valor esperado deixa as áreas comparáveis.
    O resultado é guardado em milésimos (inteiros) para que o servidor e o
    JavaScript comparem exatamente os mesmos números, sem erro de decimais.
    """
    ajustada = {}
    for area_id, pontos in pontuacao.items():
        esperado = 0
        for pergunta in perguntas_vistas:
            soma = sum(opcao["pontos"].get(area_id, 0) for opcao in pergunta["opcoes"])
            esperado += soma / len(pergunta["opcoes"])
        ajustada[area_id] = round((pontos - esperado) * 1000)
    return ajustada


def _top_ids(pontuacao, quantidade, perguntas_vistas):
    pontuacao = _descontar_acaso(pontuacao, perguntas_vistas)
    ordenadas = _ordenar_areas(pontuacao)
    # Não cria afinidade artificial: se as respostas apontarem para apenas
    # duas áreas, a próxima etapa terá duas perguntas personalizadas.
    return [area["id"] for area in ordenadas if pontuacao.get(area["id"], 0) > 0][:quantidade]


def calcular_resultado(respostas, cursos_dao):
    """Valida o fluxo adaptativo e monta as três áreas com cursos do catálogo."""
    if not isinstance(respostas, dict):
        raise ValueError("Não foi possível ler suas respostas. Tente novamente.")

    pontuacao = {area["id"]: 0 for area in AREAS}
    ids_esperados = set()

    # Etapa 1: perguntas comuns a todos.
    ids_esperados.update(pergunta["id"] for pergunta in PERGUNTAS_INICIAIS)
    _somar_respostas(respostas, PERGUNTAS_INICIAIS, pontuacao)

    # Etapa 2: as três perguntas escolhidas conforme as respostas iniciais.
    selecionadas_2 = _top_ids(pontuacao, 3, PERGUNTAS_INICIAIS)
    perguntas_2 = [PERGUNTAS_ADAPTATIVAS[area_id]["aprofundar"] for area_id in selecionadas_2]
    ids_esperados.update(pergunta["id"] for pergunta in perguntas_2)
    _somar_respostas(respostas, perguntas_2, pontuacao)

    # Etapa 3: duas perguntas diferentes, selecionadas depois do aprofundamento.
    vistas_ate_2 = PERGUNTAS_INICIAIS + perguntas_2
    selecionadas_3 = _top_ids(pontuacao, 2, vistas_ate_2)
    perguntas_3 = [PERGUNTAS_ADAPTATIVAS[area_id]["refinar"] for area_id in selecionadas_3]
    ids_esperados.update(pergunta["id"] for pergunta in perguntas_3)
    _somar_respostas(respostas, perguntas_3, pontuacao)

    if set(respostas.keys()) != ids_esperados:
        raise ValueError("As perguntas apresentadas não correspondem às respostas recebidas. Reinicie o teste para continuar.")

    vistas_todas = vistas_ate_2 + perguntas_3
    ids_melhores = _top_ids(pontuacao, 3, vistas_todas)
    melhores = [area for area in AREAS if area["id"] in ids_melhores]
    melhores.sort(key=lambda area: ids_melhores.index(area["id"]))
    # A barra de afinidade usa a pontuação já descontada do acaso (nunca negativa).
    ajustada = _descontar_acaso(pontuacao, vistas_todas)
    soma_melhores = sum(max(ajustada[area["id"]], 0) for area in melhores) or 1

    resultado = []
    for area in melhores:
        cursos = cursos_dao.buscar(area=area["nome"])
        cursos_recomendados = []
        for curso in cursos:
            cursos_recomendados.append({
                "nome": curso.NOME_CURSO,
                "instituicao": curso.ies.NOME_IES,
                "cidade": curso.NO_MUNICIPIO_CURSO,
                "uf": curso.SG_UF_CURSO,
                "grau": curso.GRAU_ACADEMICO,
                "modalidade": curso.MODALIDADE,
            })
            if len(cursos_recomendados) == 3:
                break

        resultado.append({
            "id": area["id"],
            "nome": area["nome"],
            "descricao": area["descricao"],
            "pontuacao": pontuacao[area["id"]],
            "afinidade_relativa": round(max(ajustada[area["id"]], 0) / soma_melhores * 100),
            "cursos": cursos_recomendados,
        })

    return {
        "areas": resultado,
        "mensagem": "Estas são as áreas que mais se aproximaram das preferências que você indicou. As barras mostram como a pontuação se distribuiu entre as áreas destacadas; não são probabilidades. Explore os cursos relacionados e compare as possibilidades.",
        "aviso": "Este teste é uma ferramenta de reflexão e orientação inicial. Ele não é uma avaliação psicológica nem determina qual profissão você deve seguir.",
    }