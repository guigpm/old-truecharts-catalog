# Mattioli Anime Organizer

Instale em datasets separados. Use a simulação com mídia sintética antes
de conectar a biblioteca real. [Guia de instalação e operação](https://github.com/guigpm/old-truecharts-catalog/blob/main/docs/ANIME_ORGANIZER.md)

- Informe pelo menos uma origem. Todas são montadas somente para leitura.
- Selecione o dataset de cópias e conceda leitura das origens e gravação nos
  destinos ao UID/GID selecionado. O padrão é 568.
- Informe a senha do administrador ou o Secret `ADMIN_PASSWORD`.
- Use Ingress HTTPS com um Secret TLS para acesso pela rede.
- Use um dataset separado em RAG export dataset para alimentar o Indexer
  no escopo `animes`.

Os extras usam `S0` por padrão. Filmes associados podem usar o ano como
episódio e conflitos de numeração aguardam aprovação.

Na versão 0.2.0, use **Central de Resolução** para rever conteúdo misturado
e escolher exemplos do inventário da biblioteca. Configure extração de
ZIP/TAR e acesso de leitura ao qBittorrent apenas se necessário.


**TESTE** vem marcado. Confira **Resultado esperado** no painel antes de
desativar o modo em **Configuração → Varredura**.
A escolha é salva no SQLite. O app bloqueia gravações na biblioteca e
na exportação durante TESTE. As origens continuam somente leitura.

**Image registry** usa GHCR público por padrão.
Selecione Harbor e informe um Registry pull Secret se preferir o espelho
privado. No site, abra **Configuração → Fontes de metadados** para ativar e ordenar
AniDB, AniList e TMDB separadamente para séries e filmes.

O painel **Análise** mostra a etapa, o caminho atual, a
porcentagem e a estimativa de tempo restante da etapa quando disponível.

No chart 0.2.9, pesquise o histórico e os SHA-256 em **Análise**.
O TESTE grava a análise dos vídeos no SQLite sem efetuar cópias.
Preserve o PVC ou dataset de **Data** para reaproveitar a análise
durante operações posteriores e após reiniciar o pod.

**Arquivos analisados** também mostra cópias idênticas na biblioteca,
inclusive as copiadas manualmente com outro nome. O TESTE poupa o probe
quando encontra o mesmo SHA-256 e o vídeo não tem legendas externas.

Em **Configuração → Varredura**, ajuste **Threads de
análise** entre 1 e 16. O padrão é 2. A configuração fica no SQLite de
**Data** e se aplica a partir da próxima varredura, inclusive em TESTE.

O SQLite usa WAL para permitir leituras do painel durante gravações.
Preserve o PVC ou dataset local de **Data** durante o upgrade.

Resultados de análise que aguardam o SQLite ficam em fila no volume de Data.

Uma thread gravadora executa as operações SQLite em paralelo à análise.

O TESTE usa checkpoints persistentes. Mantenha o mesmo volume de Data no upgrade.

A varredura usa hashes de amostra. O SHA-256 integral é calculado na cópia ou na confirmação de candidatos da biblioteca.

O TESTE apresenta candidatos por amostra. Ative a confirmação integral em **Configuração → Varredura** se desejar validar o SHA-256 durante o TESTE.

Em **Configuração → Varredura**, liste um nome por linha em **Pastas a ignorar nas origens**.

Em **Análise → Fila**, use **Remover da fila** para cancelar tarefas pendentes.

Abra **Pastas correspondentes** nos resultados do TESTE ou na revisão para consultar nomes locais e aliases de metadados.

O cache de metadados fica em Data. Na busca de pastas, vale a primeira fonte habilitada que encontrar correspondência.

Arquivos novos passam primeiro. A conferência integral de candidatos por amostra fica para a etapa final.

A aba **Logs** mostra adições, duplicatas, conflitos e previsões por número de varredura.

A coluna **Status** permite filtrar adições, pendências, revisões e arquivos pulados.

O **Início** mostra as últimas cópias confirmadas. Use **Análise** para acompanhar as varreduras.

Amostras iguais ficam como **Já na biblioteca por amostra**. O app usa padrões observados para sugerir nomes de episódios novos.

Use **Classificação** para ignorar um arquivo ou sua pasta na origem. Remova a regra em **Inclusões e exclusões** e execute nova varredura para desfazer.

A aba **Triagem** agrupa possíveis animes, possíveis filmes e itens indefinidos, inclusive em TESTE.

A Triagem abre em **Animes**. Filmes, Outros e Inclusões e exclusões ficam em abas próprias.

Em **Configuração → Regras e sugestões**, revise, edite e aplique regras a arquivos pendentes.

Habilite **Automatically organize confirmed rules** para aprender padrões inequívocos da biblioteca em uma varredura operacional.

No celular, os campos de cada evento dos **Logs** são exibidos verticalmente.

Em **Tarefa atual**, o percentual aparece ao lado da barra. No celular, as métricas ficam em linhas próprias.

A **Triagem** oferece busca e filtros para episódios, temporadas e possíveis animes novos.

Com a automação habilitada, episódios manuais podem ensinar a temporada a partir da pasta de destino.

A aba **Substituições** permite aprovar manualmente versões HEVC menores.

Configure **Ai** para validar aliases com um agente compatível com OpenAI.

Use **Configuração → Agente de IA → Testar agente** para validar a integração.

O pod inicia mesmo se o Secret opcional de IA estiver ausente. Use **Testar agente** para verificar a configuração.

Em **Ai → Gateway API key**, cole o token do RAG Gateway. O chart cria o Secret automaticamente.
