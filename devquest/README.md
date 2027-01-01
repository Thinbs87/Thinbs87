# DevQuest · Guilda do desenvolvedor

Transforme a prática registrada no Git em uma jornada de aprendizado. Quem visita o perfil vê primeiro projetos e tecnologias. Quem quer explorar o jogo pode abrir o diário, conferir o radar, comparar equipamentos e conhecer as conquistas. Projeto educacional desenvolvido com assistência de IA.

**[Como funciona por dentro](GUIA.md)** · [Exemplo de configuração](exemplo.json) · [Como contribuir](CONTRIBUTING.md) · [Licença MIT](LICENSE)

## Biblioteca e jornada

Em `Guilda.html`, selecione **Library** e escolha um dos 19 grimórios. Use **PT-BR** para trocar o idioma. A busca, os assuntos e os favoritos pertencem à tecnologia aberta. **Journey** mostra as missões, o XP, os testes e os assuntos detectados. Leia [como o catálogo é criado e contado](FONTES.md). A página baixada é uma fotografia de uma geração. Baixe a versão atual para atualizar seu progresso.

A geração do perfil também cria `devquest-live.json` na branch pública `output`. Esse arquivo reúne a data, a evolução, os resultados dos testes e links de commits públicos. A edição online do criador lê esse arquivo ao abrir. Cada usuário recebe seu próprio `Guilda.html` na branch `output`.

## Personagem e desafios

Escolha a classe e o sexo em `personagem`, no arquivo [progresso.json](progresso.json). A ilustração, o companheiro e o conjunto de equipamentos acompanham a escolha. Veja [as 20 classes, os auxiliares e os critérios](GUILDA.md). Mantenha o arquivo miniatures.zip junto ao gerador. As imagens são lidas diretamente do pacote.

O diário em quests.md mostra desafios pendentes e quanto XP falta. Se aparecer “Evidence already recorded”, a evidência está salva. Continue praticando até a meta de XP. O Playwright verifica o teclado em menus compatíveis. Uma auditoria manual continua disponível para outros formatos.

## Experimente em cinco minutos

Use Git e Python 3.11 ou mais recente. A versão de demonstração roda sem internet e sem token. Execute na raiz do repositório, a pasta que contém devquest.

```sh
python devquest/main.py --demo
python devquest/check.py
python devquest/test_offline.py
```

Abra `demo/hero.svg`, `demo/tree.svg` e `demo/armory.svg` no navegador. Os commits do modo demo são fictícios. A pasta demo é descartável. O teste cria somente um repositório temporário e simula a API. Em alguns sistemas o executável se chama python3.

## Use no seu próprio perfil

1. Crie ou abra um repositório público com o mesmo nome da sua conta pessoal. O exemplo pressupõe a branch principal main. Faça backup dos arquivos que já usa. Copie a pasta devquest e o arquivo .github/workflows/snake.yml. A branch output é reservada para as imagens e o histórico. Se ela já existir, confira os nomes em snake.yml para evitar colisões com outro projeto.
2. Para começar sem os dados de outra pessoa, salve uma cópia de devquest/exemplo.json como devquest/progresso.json e edite o nome e as três apresentações. Use uma configuração limpa até decidir quais projetos, cursos e certificados divulgar. Nunca inclua chaves, documentos privados ou um token nesse arquivo.
3. Na raiz, rode `python devquest/profile.py SEU_USUARIO`. O programa cria os três READMEs em profile-preview. Confira as URLs e incorpore o conteúdo desejado aos seus arquivos na raiz. Se rodar de novo, mova a pasta de prévia antiga antes. O gerador protege arquivos existentes.
4. Envie devquest e o workflow para main. Em Actions, abra DevQuest. Uma mudança no código do gerador dispara o trabalho. Se necessário, escolha Run workflow na main. Quando aparecer o sinal verde, confira output/hero.svg usando o seletor de branches. Depois publique os READMEs. Não publique demo, public ou profile-preview. Se usar outro nome de branch, troque main nos gatilhos, condição e links.
5. A manutenção de cursos e missões fica em devquest/progresso.json. Edite esse arquivo e faça um commit. As imagens são geradas novamente. O texto editorial dos READMEs é independente e só muda quando você o edita ou incorpora uma nova prévia.

A publicação usa o GITHUB_TOKEN do próprio Actions e pede contents: write. Revise qualquer código recebido antes de executar. Não execute código de terceiros com credenciais de escrita. O fluxo não usa pull_request_target, não publica em pull requests e não faz push forçado. O agendamento diário está em UTC. O horário pode variar. Repositórios privados, de organizações e forks ficam de fora.

## O que é automático

A rotina diária percorre os commits públicos, acompanha renomeações reconhecidas pelo Git e gera novamente os SVGs. Consulte a seção XP breakdown de output/quests.md para conferir cada parcela. Em projetos cadastrados, o DevQuest pode confirmar a publicação em GitHub Pages. Registre autoria, cursos e participação em progresso.json. O [guia de pontuação](GUIA.md) explica tecnologias_praticadas, navegacao_verificada e a revisão opcional de créditos antigos.

## O que abrir

| Arquivo | Pergunta respondida |
|---|---|
| ranking.svg | Que tecnologias receberam mais linhas nos últimos 365 dias? |
| attributes.svg e support.svg | Qual foi o último marco, qual a próxima missão e quanto XP falta? |
| hero.svg e levels.svg | Qual é meu nível geral e quais são os grandes marcos? |
| quests.svg e quests.md | O que já fiz e quais são as 190 missões? |
| tree.svg, armory.svg e evolution.svg | Como os 19 equipamentos mudam ao longo dos dez níveis? |
| badges.svg e achievements.md | Qual é a categoria, raridade e condição de cada conquista? |
| journey.svg | Quais cursos concluí e o que estudo agora? |
| months.svg, pattern.svg e stats.svg | Como se distribuem minha atividade e minhas práticas? |
| cobrinha.svg | Em que dias houve commits e quantos arquivos e linhas entraram? |
| record.json | Quais máximos e evidências o sistema vai reutilizar? |

Os SVGs são imagens. A expansão acontece no Markdown com `<details>` e `<summary>`. O perfil aponta para dois guias da branch output. Abra a página do arquivo no GitHub para usar os controles. O link raw é apropriado para incorporar as imagens.

## Se algo falhar

- **Pasta ausente.** Confirme main → devquest → main.py. Não crie devquest/devquest.
- **Erro de JSON.** Rode `python -m json.tool devquest/progresso.json` e confira a linha indicada. JSON exige aspas duplas e não permite vírgula depois do último item.
- **Permissão de publicação.** Confira se Actions está habilitado e se a política do repositório permite gravar em output. Mantenha a proteção de main. Não cole um token no código.
- **Resultados vazios.** Veja os repositórios e a autoria no log de geração. Confirme a associação dos commits à conta e verifique a branch padrão. Um projeto só de Markdown pode ter atividade, mas nenhum item no ranking.
- **Imagem antiga.** Compare a data do arquivo em output com a prévia no README. Pode haver cache. Verifique nome de usuário duplicado na URL e maiúsculas em nomes de arquivos.
- **API indisponível ou tempo excedido.** A coleta percorre todo o histórico público elegível. Use ignorar_repos para projetos grandes ou tente novamente. A publicação só começa depois da geração e dos testes.

## English quick start

Use Python 3.11+ and Git. Copy devquest/exemplo.json to devquest/progresso.json before personalizing someone else's copy. From the repository root run `python devquest/main.py --demo`, then `python devquest/check.py`. Run `python devquest/profile.py YOUR_USERNAME` to create three profile drafts. Commit devquest and .github/workflows/snake.yml to the main branch of your public username/username repo. Verify the output branch before adding the READMEs. This is a self-reported learning tracker. Levels and badges are not credentials. Keep the license with redistributed copies.

## Referências para estudar

- [Seções recolhíveis em Markdown](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/organizing-information-with-collapsed-sections)
- [API de commits do GitHub](https://docs.github.com/en/rest/commits/commits)
- [Git diff-tree](https://git-scm.com/docs/git-diff-tree)
- [Módulo json do Python](https://docs.python.org/3/library/json.html)
- [SVG na MDN](https://developer.mozilla.org/en-US/docs/Web/SVG)

O código, a documentação e as ilustrações originais do DevQuest são distribuídos sob MIT. Nomes, projetos pessoais e materiais externos citados nos perfis não acompanham essa autorização.
