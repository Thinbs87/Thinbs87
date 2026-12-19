# Como contribuir

Comece por uma mudança pequena. Exemplos úteis incluem melhorar uma tradução, documentar uma detecção imprecisa ou criar uma nova missão. Abra uma issue com o problema e o resultado esperado. Remova dados pessoais, tokens e URLs privadas dos exemplos.

1. Crie uma branch. Edite o arquivo de origem, nunca o SVG publicado.
2. Rode os três comandos de teste descritos no README da pasta devquest.
3. Adicione um teste que falharia antes da correção. Confira a visualização em largura reduzida, o texto alternativo e a legenda de cores.
4. Em um pull request, descreva a mudança, inclua um exemplo fictício e declare o que testou. Não envie histórico pessoal nem a pasta demo.

Ao incluir uma tecnologia, registre dez missões em trilhas.txt, o sprite em art.py e, quando aplicável, a extensão em main.py. Atualize manualmente o mapa, a associação às áreas do radar, os requisitos de missões e a documentação. Use um identificador estável para evitar perda de créditos. Confira se os novos elementos cabem no SVG. O teste atual fixa as 19 trilhas e 50 conquistas para detectar alterações acidentais.

Preserve compatibilidade com record.json ou descreva uma migração. Mudanças nos pontos afetam perfis existentes. Os testes não devem exigir acesso à conta nem usar dados reais de um contribuidor.
