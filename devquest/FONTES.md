# Biblioteca do DevQuest

O arquivo **Guilda.html** contém a biblioteca, o perfil, a evolução e os testes da última geração. Na busca, use termos como `aria-expanded`, `display: flex`, `len()` e `math.sqrt()`. Use os filtros de assunto para conferir a proporção explorada em cada área. Favoritos ficam no armazenamento local do navegador quando disponível. Não são sincronizados com o GitHub.

## Como interpretar o histórico

A cobertura é o número de fichas distintas detectadas dividido pelo número de fichas daquela seleção. Cada combinação de recurso e linha adicionada conta uma vez por revisão elegível. O código consulta o arquivo na revisão do commit para reconhecer o contexto da linha. Remover um trecho não apaga a prática passada. Um link aponta para uma revisão pública específica e pode deixar de funcionar se o repositório mudar de visibilidade.

O perfil usa os commits públicos elegíveis da branch padrão, respeita as exclusões da pontuação e ignora arquivos binários e arquivos acima de 350 kB. O catálogo preserva identificadores e até três links para exemplos por recurso. Não guarda o corpo do código do aluno. Ao tornar um repositório privado, a próxima geração recalcula a lista pública. Cópias baixadas e revisões anteriores da saída permanecem no histórico.

HTML usa um analisador de marcação. Python usa a árvore sintática e uma inferência simples para nomes de módulos e tipos. As demais trilhas têm regras específicas e heurísticas de texto. Cópias, objetos dinâmicos, nomes reaproveitados, strings complexas e declarações em várias linhas podem gerar detecções incorretas ou ausentes. Os termos “Já usei” e “A explorar” descrevem os resultados dessa análise. A biblioteca não comprova autoria intelectual nem mede competência. O percentual não concede XP.

## O que já entra na geração

- O analisador identifica também os metadados em uma mesma página, incluindo idioma, título e descrição. Propriedades de layout, eventos, consultas, testes e outros recursos têm regras próprias em main.py.
- A jornada mostra XP, cobertura, verificações do navegador, dias ativos em 28 dias e pull requests abertos nos eventos públicos recentes, limitados aos 300 eventos consultados. O traço indica que a leitura não estava disponível.
- O Playwright testa até quatro páginas iniciais de projetos originais em HTML cadastrados no GitHub Pages do próprio perfil. O teste bloqueia outros sites e recursos externos, inclusive fontes. Confere a largura do documento em 360, 768 e 1280 px e verifica o título, idioma e descrição. Um menu dentro do cabeçalho ou da navegação com botão de tipo button, aria-expanded e aria-controls permite testar Tab, Enter, Tab, Shift+Tab, Tab, Escape e o retorno do foco. Uma passagem dá evidência para HTML VII. A meta de XP de cada etapa continua valendo.
- A presença de um contorno ou sombra durante o foco é um sinal parcial. Ainda é necessário avaliar contraste, legibilidade, textos e outros fluxos com pessoas. Se a interface for diferente, o teste pode não se aplicar. Uma execução indisponível não apaga evidências anteriores. Para excluir uma página dos testes, use `"testes_navegador": false` no projeto.
- A automação de navegador roda em tarefa separada, com permissão de leitura e sem compartilhar credenciais de publicação com a página testada. Não executamos scripts Python de projetos de terceiros. Metas como manutenção, revisão qualitativa e avaliação com leitor de tela continuam aceitando confirmação manual. Use o diário para consultar os requisitos.
- O perfil é gerado na agenda diária, por disparo manual ou quando o motor é alterado na branch principal. A sincronização de outros repositórios ocorre na próxima geração. Downloads antigos continuam com os dados da data em que foram gerados.

## Fontes e limites

Esta edição tem 2.521 fichas em 19 trilhas. As áreas mais extensas são Python, CSS, HTML e JavaScript. As demais têm um catálogo inicial de tópicos. A seleção inclui recursos novos e experimentais e exclui parte dos itens legados, APIs de terceiros e implementações de fornecedor. Os dados da versão são empacotados em reference.zip para permitir consulta sem conexão. Os links de referência abrem a documentação online. A pesquisa é local. A biblioteca abre em inglês. O seletor PT-BR traduz a interface e as notas locais disponíveis. Outras explicações oferecem um link opcional para o Google Tradutor contendo apenas o texto didático. As referências externas conservam o idioma original. Nos exemplos de consulta à API, help() inspeciona a documentação da versão do Python instalada. Os demais exemplos ilustram o recurso e podem exigir importações, variáveis ou elementos de contexto.

| Fonte | Versão e uso |
|---|---|
| [MDN Data](https://github.com/mdn/data/tree/89c6f2971e9c9218bae30f3e7e18b2b18e498e88) | Sintaxe, categorias e dados CSS. CC0. |
| [Browser Compat Data](https://github.com/mdn/browser-compat-data/tree/a8477a5e43a6698bdf91fae979d3b23c7a0631ab) | Catálogo web e referências. CC0. |
| [Web Custom Data da Microsoft](https://github.com/microsoft/vscode-custom-data/tree/f7e2fd8071f51ca72b76508639599dedb1549296/web-data) | MIT. Resumos encurtados e adaptados a partir da MDN e de seus colaboradores, conforme as licenças [CC BY-SA 2.5](https://creativecommons.org/licenses/by-sa/2.5/) e [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Os textos derivados conservam a licença aplicável. |
| [Python](https://docs.python.org/3.15/) | Assinaturas e resumos de docstrings da distribuição CPython 3.15.2 para Windows. Licença PSF incluída. Alguns nomes variam por versão ou plataforma. |
| [Bibliotecas TypeScript](https://github.com/microsoft/TypeScript/tree/89f33179f4362995cc4a9d523e49493f52127b31/tsc/internal/bundled/libs) | Microsoft, Apache 2.0. Resumos abreviados e uma assinatura por método JavaScript quando disponível. |

Para reproduzir esta edição, execute `python tools/edition.py` a partir da raiz do projeto. O arquivo `tools/base.zip` conserva as fontes da primeira edição. O gerador aplica as notas, exemplos e traduções desta versão. Confira o catálogo com `python devquest/test_reference.py`. Após gerar a demonstração, rode `python tools/test_library.py` com Playwright e Chromium instalados.
