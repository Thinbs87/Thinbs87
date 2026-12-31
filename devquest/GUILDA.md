# Guilda do DevQuest

## Explore a guilda

Baixe `Guilda.html` da branch `output` do seu perfil e abra o arquivo em um navegador. No modo de demonstração, use `demo/Guilda.html`. A galeria funciona offline e mostra os dados da última geração. Baixe novamente para ver o progresso atualizado.

Use **Trocar personagem** para experimentar as 20 classes nas duas versões de corpo inteiro. Em **Arma por tecnologia**, escolha uma das 19 trilhas ou compare as 380 combinações. O Mago tem o Grimório das Estruturas em HTML, o das Cascatas em CSS e o da Serpente em Python. Cada arma tem dez estágios. O nome da etapa, as marcas e a moldura mostram a evolução. A arte da arma identifica a classe e a tecnologia.

A seleção na galeria é local. Para aplicá-la ao perfil, use **Como trocar no GitHub**. A galeria oferece a linha pronta ou uma cópia atualizada do seu arquivo de progresso. Revise a mudança antes de fazer o commit. O README mostra a trilha de maior nível e desempata pelo XP. A versão compacta entra em telas de até 620 px.

## Escolha seu personagem

Edite apenas os campos `classe` e `sexo` dentro de `personagem` em [progresso.json](progresso.json). Use o identificador em letras minúsculas da tabela e escolha `feminino` ou `masculino`. Esta é a configuração inicial da Maga com sua coruja.

```json
"personagem": {"classe": "mago", "sexo": "feminino"}
```

Na primeira instalação, copie [exemplo.json](exemplo.json) para `progresso.json` antes de personalizar. Quem já tem perfil pode trocar a classe sem apagar o arquivo. O vínculo do companheiro acompanha o jogador.

![Retratos das primeiras dez classes e seus companheiros](galeria-1.jpg)

![Retratos das outras dez classes e seus companheiros](galeria-2.jpg)

| Identificador | Personagem | Arma | Companheiro |
|---|---|---|---|
| `guerreiro` | Guerreiro / Guerreira | Espada longa | Leão |
| `anao` | Anão Ferreiro / Anã Ferreira | Machado | Texugo |
| `elfo` | Elfo Arqueiro / Elfa Arqueira | Arco e flecha | Falcão |
| `mago` | Mago / Maga | Grimório | Coruja |
| `halfling` | Halfling Ladino / Halfling Ladina | Adaga curva | Gato das sombras |
| `orc` | Orc Bárbaro / Orc Bárbara | Martelo de guerra | Lobo |
| `paladino` | Paladino / Paladina | Lança | Grifo |
| `clerigo` | Clérigo / Clériga | Maça cerimonial | Pomba |
| `bardo` | Bardo / Barda | Alaúde | Rouxinol |
| `druida` | Druida | Cajado vivo | Cervo |
| `monge` | Monge / Monja | Faixas de combate | Macaco |
| `gnomo` | Gnomo Inventor / Gnoma Inventora | Chave mecânica | Besouro mecânico |
| `necromante` | Necromante | Caveira | Corvo |
| `bruxo` | Bruxo / Bruxa | Caldeirão | Gato da lua |
| `feiticeiro` | Feiticeiro / Feiticeira | Orbe | Salamandra |
| `cavaleiro` | Cavaleiro / Cavaleira | Espada bastarda | Cavalo |
| `alquimista` | Alquimista | Frasco | Autômato |
| `samurai` | Samurai | Katana | Raposa |
| `ninja` | Ninja | Shuriken | Pantera |
| `cacador` | Caçador / Caçadora | Besta | Cão |

## Como avançar

Cada uma das 19 trilhas tem dez etapas. Um nível exige o XP mínimo e as evidências das missões até ele. O [guia de estudo](GUIA.md) explica a pontuação. A classe, o sexo, os companheiros e os auxiliares são escolhas ou recompensas visuais, sem bônus de XP.

- **Personagem.** O cartão mostra a meta de XP e o desafio para o próximo nível geral. Os 100 níveis e as 50 conquistas seguem as regras do projeto.
- **Equipamento.** Cada trilha desbloqueia dez estágios de arma, traje e acessório. O cartão exibe o conjunto da trilha de nível mais alto. Em caso de empate, vence a de maior XP e depois a primeira em `trilhas.txt`. O nome, a cor e os ornamentos das peças mudam. A ilustração de cada peça representa a família do item.
- **Missões.** Abra o diário `quests.md` na branch `output`. A seção *Next challenges* mostra o que ainda falta em cada trilha ativa. A análise reconhece padrões de código e projetos cadastrados. Atividades como verificar manualmente a navegação por teclado precisam de confirmação. Um atributo ARIA isolado não comprova uma auditoria.
- **Atualização.** No repositório de perfil, a rotina é agendada para 09h23 UTC, 06h23 em São Paulo. Mudanças em `devquest/` na branch `main` também disparam a geração. Commits em outros projetos entram na próxima coleta.

## Companheiro

O vínculo usa os commits públicos de autoria da conta na branch padrão dos próprios repositórios. Exclui forks, merges, bots, commits vazios e duplicatas do mesmo SHA. Por isso, esse total pode diferir das estatísticas gerais. A opção `repos_da_guilda` inclui repositórios de `ignorar_repos` somente na leitura de companhia e coautoria. Esses repositórios continuam fora do XP de prática.

| Estágio | I | II | III | IV | V | VI | VII | VIII | IX | X |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Commits do companheiro | 0 | 5 | 15 | 30 | 60 | 100 | 200 | 350 | 600 | 1000 |
| Coautorias por auxiliar | 1 | 3 | 5 | 10 | 15 | 25 | 40 | 60 | 80 | 100 |

O acabamento considera os dias distintos com atividade nos últimos 28 dias, incluindo hoje em UTC−3. O vínculo já conquistado fica salvo em `record.json`. Uma pausa só muda o acabamento. Cada companheiro possui dez títulos e ornamentos progressivos. A coruja da classe Mago também tem uma ilustração própria para cada estágio.

| Dias ativos | Acabamento |
|---|---|
| 0 | Repouso · lua prateada |
| 1 a 3 | Brisa · penas azuis |
| 4 a 8 | Bosque · ramos verdes |
| 9 a 15 | Constelação · estrelas douradas |
| 16 a 28 | Aurora · cristais lilás |

## Auxiliares de IA

![Prosa, Asa, Códice, Castor e Pólux, Soneto, Seta, Enigma e Sonda](auxiliares.svg)

Um auxiliar aparece quando o rodapé de um commit elegível contém o nome e o endereço reconhecidos em [guild.py](guild.py). Por exemplo, quando o Codex participou de uma mudança, o rodapé pode conter `Co-authored-by: Codex <noreply@openai.com>` após uma linha em branco. Os pares aceitos são convenções do projeto. A autoria declarada não permite deduzir a tarefa da ferramenta nem sua participação relativa.

Cada ferramenta recebe no máximo um crédito por commit. O companheiro conta esse commit apenas uma vez. Uma conversa, uma menção no README ou um comentário de revisão não geram crédito. Sem coautoria identificada, o cartão exibe apenas o personagem e o companheiro. O painel usa totais e dispensa a publicação de endereços e mensagens dos commits.

## Para desenvolver

Os arquivos `forms.zip`, `arms.zip` e `extras.zip` contêm as ilustrações de corpo inteiro, as armas e os detalhes do Mago e da Maga. O gerador lê `atlas.json` na ordem de `trilhas.txt`. O catálogo de nomes está em [guild.json](guild.json). As miniaturas são ilustrações criadas com IA e empacotadas em `miniatures.zip`. O gerador lê o arquivo diretamente e incorpora as imagens em cada SVG. Não é necessário gerar novas ilustrações a cada atualização. Execute `python devquest/test_guild.py` para testar as combinações de aparência e os critérios de contagem sem internet.
