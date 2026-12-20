# Por dentro do DevQuest

## 1. Comece pelo que o visitante vê

O perfil é um arquivo Markdown com links e imagens. A apresentação identifica a pessoa, os projetos mostram aplicações práticas e o ranking resume a atividade. Abaixo aparecem os elementos de RPG. Textos públicos são editáveis nos três READMEs. O programa em Python calcula as imagens na nuvem e o navegador as exibe quando alguém abre o perfil. Não há necessidade de instalar um servidor ou deixar o computador ligado.

O arquivo main.py é executado de cima para baixo. Para estudar, procure as expressões em destaque nos próximos passos. Experimente sempre no modo demo.

## 2. De um commit até o ranking

1. **pages**, em snake.py, consulta a API pública em páginas de até 100 registros. A variável GH_TOKEN recebe uma credencial temporária do workflow.
2. **collect** lista os repositórios públicos pessoais, pula forks e usa o filtro author. O escopo é a branch padrão de cada repositório. Merges com mais de um pai ficam de fora. O carimbo do autor é convertido para UTC−3.
3. Um clone temporário sem checkout permite consultar o histórico sem rodar o projeto. O comando Git diff-tree com numstat entrega adições, remoções e caminhos. Arquivos binários e pastas comuns de dependências e compilação são ignorados. No repositório do perfil, também se ignoram os scripts devquest, workflows e READMEs na contagem de arquivos. O commit ainda pode aparecer no calendário.
4. **days** guarda as alterações por data. Em main.py, **exts** transforma .html e .htm em HTML, .jsx em JavaScript e .tsx em TypeScript. A identidade do arquivo acompanha as renomeações reconhecidas pelo Git no mesmo commit. Um contador soma as linhas. A mesma página com 70 linhas no primeiro commit e mais 12 no segundo rende 1 arquivo e 82 linhas adicionadas. Remover 5 não diminui as adições. Uma simples mudança de nome, de pasta ou entre finais de linha CRLF e LF não rende linhas nem arquivos novos. Uma mudança com edição conta as adições do diff. O Git pode perder o vínculo quando há reescrita extensa, exclusão e recriação em commits separados ou intervenções de outros autores.
5. **ranking** ordena as tecnologias elegíveis por adições nos últimos 365 dias. O desempate usa arquivos e depois nome. A barra do ranking é participação percentual nas adições rastreadas. A barra de atributos mede XP dentro da etapa. São escalas diferentes.

A análise de texto atual usa a versão mais recente de arquivos reconhecidos de até 350 mil bytes que receberam alguma edição do usuário. Para Python, a árvore de sintaxe distingue comandos de comentários e textos. A etapa 6 requer função e coleção no mesmo arquivo. Os demais detectores usam expressões regulares para procurar indícios, por exemplo, a presença de form e input. Comentários, exemplos copiados, alterações de colegas e elementos em arquivos diferentes podem gerar falso positivo. O sistema não valida acessibilidade, qualidade ou autoria. Use ignorar_repos para retirar repositórios de exercícios copiados antes do primeiro processamento.

## 3. Como ganhar XP e subir de nível

Existem 19 trilhas com dez marcos cada. Toda trilha começa no nível zero. Procure a lista **steps** e o laço **while lv**. Para chegar ao nível 4, por exemplo, é preciso ter pelo menos 220 XP e evidência das missões 1, 2, 3 e 4. As metas cumulativas são 10, 40, 110, 220, 400, 700, 1.100, 1.700, 2.500 e 3.600 XP. Com 784 XP e quatro missões de HTML, o personagem continua no nível 4 até comprovar a quinta. O excedente é mantido.

**Prática diária.** Só dias com uma extensão do ranking geram pontos de prática. Por tecnologia, a cada dez linhas se ganha 1 XP até 50 por dia, com mais 3 por arquivo novo até 30. Git recebe 10 e mais 5 por commit, limitados a cinco commits. GitHub recebe 15. Em 3, 7, 15, 30, 60 e 100 dias consecutivos de atividade, o multiplicador chega a 1,05, 1,10, 1,15, 1,25, 1,35 e 1,50. Cada parcela é arredondada para baixo. Exemplo com um commit e um HTML novo de 40 linhas no primeiro dia: HTML recebe 7, Git recebe 15 e GitHub recebe 15. O gráfico mensal mostra 37 XP a mais.

**Bônus.** Cursos, projetos e eventos dividem pontos entre as tecnologias citadas. O resto inteiro vai para as primeiras da lista. Uma confirmação manual na missão de número n acrescenta 15 × n uma única vez enquanto o registro estiver presente. Alguns sinais iniciais de React, Node.js, testes e acessibilidade podem conceder 10 XP de entrada. O curso Lógica de Programação libera os três primeiros fundamentos e Python Mundo 1 libera o primeiro contato. Estes atalhos usam os nomes exatos no cadastro. A maioria das trilhas avançadas exige confirmação manual.

**Nível geral.** Soma dos pontos por tecnologia, da parcela exclusiva do personagem e dos bônus das medalhas. Em output/quests.md, XP breakdown mostra os totais separados. Para o nível n, a meta é 25 × (n − 1) × (n + 2) ÷ 2. Também existe uma missão obrigatória. A cada dez níveis há um grande marco. Nos outros, alternam-se dias ativos, medalhas e níveis das tecnologias. Em quests.md, abra Levels 2–100 para ler todas as metas. A meta da dezena vale para atingir aquele nível e o título seguinte normalmente entra no nível posterior. O nível 100 tem título exclusivo.

**Conquistas.** O estágio sobe conforme o contador alcança cada meta. A raridade é a do estágio atual. As cores são acompanhadas de texto. Comum, incomum, rara, épica, lendária, mítica e secreta valem respectivamente 25, 50, 100, 250, 500, 1.000 e 125 XP. Conta o bônus atual da medalha, sem somar todos os anteriores. Abra achievements.md para consultar cada critério. Os segredos estão escondidos visualmente, mas a documentação e o código públicos permitem descobri-los.

## 4. Atualizar sem preencher cada aula

Edite apenas progresso.json para atualizar os dados pessoais. Campos de identificação, projetos de destaque e contato também precisam ser refletidos nos READMEs ao mudar. As listas de exemplo abaixo ilustram entradas individuais. Separe as entradas por vírgula. Evite repetir o mesmo curso ou evento.

- **cursos_concluidos** usa [nome, XP, tecnologias, horas, URL pública]. Uma entrada válida é `["HTML/CSS Módulo 4",250,["HTML","CSS"],0,""]`. Use zero se desconhecer a carga horária. Sugestão de 250 por módulo, 500 por curso independente e 750 para um curso longo. Não duplique módulos já contabilizados com outro bônus para o mesmo curso.
- **estudando**, **depois** e **cronologia** são listas editoriais. Ao concluir o módulo, mova o próximo para estudando. A plataforma do curso e o LinkedIn não são consultados.
- **missoes_comprovadas** aceita por exemplo `{"CSS":[6,7],"Git":[2,3]}`. Os números indicam as etapas específicas que você realizou. Não pule as anteriores. Confira os resultados em quests.md.
- **projetos** usa nome, url, tecnologias e marcos. Opcionalmente inclua codigo, descricao em três idiomas e planejado. Nos marcos use apenas entregas reais. Um projeto com `["published","original"]` e URL libera o grande marco 20 e a etapa 5 nas tecnologias HTML, CSS, Python e JavaScript que estiverem declaradas. Adicione responsive e interactive no mesmo projeto para a missão 30. O nível 90 verifica users e maintained juntos. O 100 exige published, original, docs, tests, maintained e users no mesmo projeto.
- **GitHub Pages.** Cadastre o projeto uma vez, com a URL completa no formato https://usuario.github.io/repositorio/. O DevQuest reconhece a publicação se a API indicar Pages ativo no repositório público elegível e o endereço responder 200. Para domínio próprio, redirecionamento ou publicação já verificada, use o marco published. A autoria continua sendo uma declaração sua. Marque original apenas em trabalho autoral. Para um site autoral publicado com navegação funcional entre páginas HTML, use também `"navegacao_verificada": true` no projeto. Isso libera a evidência de HTML 6 sem um segundo bônus. Um projeto planejado fica fora da conta e projetos repetidos causam erro de validação.
- **Participação.** Por padrão, todas as tecnologias de um projeto recebem crédito. Se alguém ou uma IA implementou parte dele, liste em `tecnologias_praticadas` somente as que você praticou. Com `"tecnologias": ["Python","GitHub"]` e `"tecnologias_praticadas": ["GitHub"]`, metade do bônus vai para GitHub e metade apenas para o personagem. Essa segunda parcela não comprova missões de Python. Uma lista vazia destina o crédito inteiro ao personagem. Para excluir também as linhas geradas, use ignorar_repos no cadastro. O gerador não infere autoria a partir de código.
- **eventos** aceita listas como `[["challenge",["Python"],2],["external",["GitHub"],1]]`. Registre quantidades totais, com nome do evento, tecnologias e quantidade. Não dê crédito ao mesmo marco também na lista de projetos.
- **ignorar_repos** recebe nomes sem o dono, por exemplo `["repositorio-de-terceiros"]`.

Os marcos mini, published, docs, responsive, api, database, fullstack, client, team, users, tests, maintained, original, interactive e multilingual valem 150, 500, 150, 200, 300, 400, 1.000, 1.500, 750, 2.000, 150, 250, 100, 100 e 100. Eventos exercise, challenge, certificate, semester, degree, pr e external valem 10, 30, 1.500, 2.000, 10.000, 100 e 500. Os eventos job, international, remote, mentor, started, bug, refactor, automation e independent registram conquistas. Confira **bonus** no código.

## 5. Arte e estatísticas

Em art.py, sprites descreve cada objeto como linhas de letras. O ponto é transparente. Cada letra corresponde a uma cor. A função tile acrescenta detalhes por nível e transforma pixels da mesma cor em caminhos SVG. O arsenal é o catálogo completo. O personagem usa peças principais e mostra equipamentos secundários em miniatura. As conexões no mapa são afinidades visuais, não pré-requisitos.

O radar usa o maior nível em cada grupo, de 0 a 10. As oito áreas são uma escolha deste perfil, não uma classificação universal. Front-end inclui HTML, CSS, JavaScript, React e TypeScript. Back-end reúne Python, Node.js, Java e REST. Dados junta SQL e PostgreSQL. DevOps trata de ambiente, automação e publicação com Linux, Docker e nuvem. Qualidade registra testes. Colaboração usa Git e GitHub. Acessibilidade aborda o uso por pessoas com diferentes necessidades. Lógica acompanha raciocínio e algoritmos.

O gráfico mensal cobre o mês atual ainda incompleto e os onze anteriores. Inclui apenas XP de prática, sem cursos, projetos e medalhas. O gráfico por horários soma commits por dia da semana e faixa horária local. O pico é o horário com mais commits. Essas contagens não medem horas de trabalho. A cobrinha percorre as colunas do calendário em zigue-zague e cresce um segmento por data ativa. Como a ordem varia por coluna, os totais intermediários seguem a rota. O total ao final representa toda a janela.

## 6. Publicação e memória

A branch main armazena código e configuração. A branch output armazena resultados. O workflow cria uma segunda pasta de trabalho Git, reaproveita o histórico e publica apenas os arquivos previstos depois dos testes. A cada execução, record.json preserva máximos por tecnologia, evidências e níveis. O XP é recalculado, não somado novamente. Se um repositório desaparecer, o máximo vira um piso até o novo total superá-lo. Não há um livro contábil imutável por commit.

Se o histórico já acumulou pontos incorretos, corrija a origem e aumente uma vez o inteiro revisao_pontuacao na raiz de progresso.json (de zero ou ausente para 1, por exemplo). A próxima execução recalcula as evidências, os recordes e as medalhas a partir dos dados disponíveis. Isso pode reduzir níveis e remover créditos de repositórios ausentes. A versão anterior continua no histórico Git de output. Mantenha o número nas próximas edições. Atualizações normais de cursos e projetos não exigem alterar a revisão.

## 7. Exercícios para estudar o projeto

1. Execute a demonstração e localize a barra de HTML. Preveja o resultado se marcar apenas a missão 5 e teste em uma cópia de progresso.json.
2. Em art.py, troque um pixel do escudo. Compare armory.svg antes e depois. Verifique se os dez estágios continuam distintos com check.py.
3. No teste local, altere o segundo commit para incluir um segundo arquivo. Antes de rodar, escreva quantos arquivos e linhas espera encontrar.
4. Leia **gate**. Descubra por que um personagem com milhares de XP ainda pode estar no nível 19. Proponha uma missão alternativa e explique qual evidência seria necessária.
