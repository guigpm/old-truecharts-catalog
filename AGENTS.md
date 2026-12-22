# Instruções do projeto

## Antes de começar

1. Leia o [MEMORY.md](MEMORY.md), a memória de trabalho do projeto. Ele registra o estado confirmado, as decisões, as verificações já executadas e as pendências.
2. Leia o [MAP.md](MAP.md), o mapa geral do catálogo. Use-o para localizar o ponto de entrada de um chart, script, índice ou workflow.
3. Siga os links até o `MAP.md` mais próximo do código afetado, quando existir. Confira no código ou na configuração atual os pontos dos quais a mudança depende.
4. Para adicionar ou alterar uma atualização automática, consulte o [AI_UPDATE_GUIDE.md](AI_UPDATE_GUIDE.md). Reserve esse guia para instruções gerais de automação.

5. Consulte o [TODO.md](TODO.md), quando existir, para identificar pendências relacionadas à tarefa. Se o arquivo ainda não existir, prossiga com a análise do código e da configuração.

## Antes de concluir

- Atualize o `MEMORY.md` da raiz com as decisões relevantes, os pontos de entrada afetados, as verificações feitas e as pendências. Mantenha o resumo atual e preserve o histórico.
- Atualize o `MAP.md` mais próximo do código quando mudar um fluxo, contrato, dependência ou ponto de entrada. Descreva como a operação funciona e onde o código ou a configuração a implementa. Se um módulo precisar de um mapa próprio, crie-o no diretório correspondente e adicione um link no mapa mais abrangente.
- Se a mudança afetar o estado do trabalho e o funcionamento do catálogo, atualize os dois arquivos. Por exemplo, registre a validação de um novo workflow na memória e documente seu ponto de entrada e suas saídas no mapa.
- Registre no [TODO.md](TODO.md) o trabalho adiado e as mudanças maiores que ficaram fora da tarefa. Crie o arquivo quando houver pendências a registrar. Indique o que falta, os arquivos ou fluxos envolvidos e como validar. Atualize a lista conforme o trabalho avançar e marque um item como concluído após validar a mudança.

## Dependências próprias e publicação

- Mantenha código, testes, Dockerfiles e pipelines das dependências próprias no
  submódulo [Charts-Extras](.extras/README.md), com uma pasta por projeto.
- Quando um chart precisar de nova versão de uma dependência própria,
  implemente e publique primeiro no `.extras`. Use uma tag de controle
  anotada `<projeto>-vX.Y.Z` e acompanhe o workflow até concluir.
- Verifique o digest OCI e a arquitetura publicados. Depois, vincule ao
  catálogo o commit do submódulo e o digest na nova versão do chart.
  Atualize o formulário, os índices e os testes aplicáveis.
