# Pendências do catálogo

A lista acompanha o trabalho em aberto. Consulte [MEMORY.md](MEMORY.md) para decisões e verificações anteriores.

- [ ] Validar Harbor no TrueNAS SCALE 24.04. Instalar o [chart Harbor](stable/harbor/), confirmar que o registry consegue gravar no Host Path escolhido e testar login, push e pull.
- [ ] Validar o deploy completo do Immich v3 no TrueNAS. No [chart Immich v3](stable/immich-v3/), confirmar CloudNativePG, volumes, workers e ML, e fazer um upload de teste.
- [ ] Avaliar a atualização do Kasm com dados existentes. No [chart Kasm](stable/kasm/), verificar em uma cópia se a troca de imagem preserva a instalação e os dados do volume persistente.

- [ ] Validar o [Rundeck](stable/rundeck/) no TrueNAS SCALE 24.04. Instalar, fazer login e confirmar que um projeto e seu histórico sobrevivem ao reinício.
- [ ] Validar o [GitLab e seus runners](stable/gitlab/) no TrueNAS. Instalar com zero réplicas, cadastrar o runner, ativar duas réplicas e rodar pipelines de teste com Docker.
- [ ] Validar o [Qdrant](stable/qdrant/) no TrueNAS SCALE 24.04. Em volume de teste, instalar pelo formulário e confirmar PVC/Host Path mistos, tipos de Service e o portal. No upgrade de 1.0.0, comparar o Service e os PVCs antes/depois, testar TLS e Secret de leitura/escrita, restaurar um snapshot e confirmar persistência após reinício.
- [ ] Testar os dois charts do [RAG local](MAP.md#rag-local) no SCALE 24.04.2.5. Atualizar o train `stable`, confirmar o formulário, o portal e o acesso DNS entre os apps. Rodar inferência e embeddings no Ollama, conferir o backend da RX 6700 XT em `ollama ps` e validar recuperação com citação, isolamento entre bases e persistência após reinício e upgrade. No Ollama, confirmar que o grupo Advanced e a lista de variáveis extras preservam os valores após salvar e atualizar da versão 1.0.0.
- [ ] Validar integrações opcionais do RAG após o piloto. Testar o [Qdrant existente](stable/qdrant/) com chave e reindexação e configurar o Ollama da estação separadamente, verificando que os modelos do NAS funcionam com o desktop desligado. Indexador GitLab, servidor MCP e roteamento automático ficam para outra fase.
- [ ] Validar a lista de modelos do [Ollama para RAG](stable/ollama-rag/1.0.1/app-readme.md) em volume de teste. Usar dois modelos pequenos, confirmar que o Job pula um já instalado e ativar a limpeza para remover somente o modelo omitido. Conferir os logs e `ollama list`.
- [x] Implementar e publicar Gateway e Indexer 0.1.2, verificar as imagens OCI para amd64 e vincular os charts no catálogo. Ver [guia de instalação](docs/RAG_SERVICOS.md).
- [ ] Homologar a instalação dos charts no SCALE 24.04.2.5 com uma coleção de teste. Verificar permissões de dataset, Secrets, DNS, probes, isolamento por escopo e ausência de duplicação após reinício.
- [ ] Integrar Gateway homologado à Open WebUI e ao OpenCode, preservando ChromaDB e o provider `ollama-nas`. Confirmar consultas sem anexos, citações, autorização por projeto e fallback. GitLab, MCP, RTX 4090, busca híbrida e reranking dependem da homologação do piloto.
- [ ] Executar o [diagnóstico RAG](docs/RAG_OPERACAO.md) no k3s real, confirmar a limpeza da coleção descartável e testar múltiplos workloads na NetworkPolicy. Validar manualmente `gpt-oss:20b` primeiro na RTX 4090 e medir offload experimental no NAS.
- [ ] Estender o Job de diagnóstico ao Gateway instalado. Exercitar aliases, referências, SSE e ferramentas e verificar conectividade a partir dos namespaces do Gateway e do Indexer.
- [ ] Homologar os Secrets gerenciados dos charts RAG 0.1.1 na UI do TrueNAS. Instalar em namespace novo, testar upgrade com campos vazios e rotação explícita, e verificar uma instalação 0.1.0 com Secret externo personalizado.
- [ ] Homologar a [revisão integrada RAG](docs/RAG_REVISAO.md) no NAS. Testar os novos formulários e a comunicação por DNS, provar persistência de volumes e Secrets após restart e upgrade, confirmar as regras no CNI e exercitar JSON/SSE e ferramentas no cliente real sem anexar uma base.
- [ ] Repetir a instalação do Indexer 0.1.3 no TrueNAS com Repositories source em Disabled ou Host Path completo. Verificar o mount somente leitura quando a fonte estiver ativa.
- [ ] Validar o Indexer 0.1.4 com UID/GID 568 se autorizado pelas ACLs do Mattioli-NAS. Confirmar leitura das fontes, escrita em /data e acesso ao SQLite existente.
- [ ] Confirmar no Indexer 0.1.5 que o valor padrão de MAX_FILE_BYTES chega como decimal e que o preflight avança para a indexação no NAS.

- [ ] Homologar [AnythingLLM](stable/anythingllm/1.0.0/app-readme.md) e [RAGFlow](stable/ragflow/1.0.0/app-readme.md) separadamente no TrueNAS. Usar volumes e documentos de teste, validar a interface, ingestão, citações, alteração e exclusão de origem, reinício e integração OpenCode com SSE e ferramentas.
- [ ] Rever dependências do RAGFlow ao avançar de 1.1.x. Comparar o Compose oficial, testar upgrades de MySQL, Infinity, Silo, Kvrocks e NATS com cópias dos volumes e verificar migrações e ingestão.

- [ ] Configurar `HARBOR_USERNAME` e `HARBOR_TOKEN` nos Secrets do GitHub Actions do Charts-Extras com conta robô do projeto `rag`. Executar **Mirror RAG images to Harbor** com `rag-services-v0.1.3` para validar a autenticação e o acesso pelo runner. Conferir o job automático na próxima tag de release.

- [ ] Homologar o orçamento do Gateway v0.1.4 no TrueNAS com o Ollama e Qdrant reais. Conferir a imagem do pod, igualar a janela do Ollama e do alias e testar primeira mensagem com ferramentas no Open WebUI e no OpenCode. Verificar as contagens no log e os limites de 8192, 16384 e 32768 conforme a capacidade do modelo.

- [ ] Homologar o upgrade do Gateway 0.1.4 e Indexer 0.1.7 partindo de uma instalação com a referência antiga salva. Confirmar a imagem empacotada no pod e no Job de diagnóstico e testar a seleção explícita de uma referência Harbor.

- [ ] Aplicar o upgrade do Gateway 0.1.5 no TrueNAS e verificar a lista de aliases com as chaves existentes antes e depois de autorizar explicitamente `mattioli-assistant` e `mattioli-reasoning`. Validar a recuperação na coleção real e, quando a estação Zorin estiver disponível, testar o roteamento opcional e indisponibilidade.

## Mattioli Anime Organizer

- [ ] Homologar no TrueNAS com datasets isolados. Usar ACL 568, confirmar mounts somente leitura, executar dry-run, aprovar cópias e validar backup/restauração do SQLite. Confirmar no Plex o reconhecimento de S0 e uma dica .plexmatch para numeração por ano.
- [ ] Validar exportação real na coleção do NAS com escopo animes e provar isolamento com dois grants. Testar filtros e consultas sobre ordem e cânone. Conferir Open WebUI/OpenCode apenas após liberar esse escopo.
- [ ] Completar metadados e mapeamentos externos (TMDB, TVDB, AniDB, AniList, TheXEM e Plex), aliases multilíngues, ordenação de partes e cours, episódios absolutos/agrupados e cálculo de faltantes. Usar fixtures com mapeamentos divergentes.
- [ ] Completar validação de PGS e preferências de variantes, dublagem e faixas forçadas. Testar OCR de créditos e títulos em biblioteca sintética, incluindo amostras sem legendas.
- [ ] Homologar a consulta somente leitura ao qBittorrent e adicionar webhook opcional, refresh do Plex, notificações, políticas de substituição com backup e controles operacionais de pausa, cancelamento, edição de regras e aprovação em lote. Testar em serviços isolados.
- [ ] Validar a publicação automática do Anime Organizer diretamente no Harbor com as credenciais do runner. O GHCR já foi confirmado pela CI na versão 0.1.1.
- [ ] Completar triagem de arquivos RAR, 7Z, volumes multipartes e pacotes protegidos. Validar limites e política de extração de mídia em contêiner descartável.
- [ ] Ampliar as evidências de similaridade com aliases multilíngues, metadados externos, temporadas divididas e busca semântica. Validar com pacotes mistos e correspondências conflitantes.
- [ ] Adicionar aprovação/ignore em lote, autorização protegida de sobrescrita com backup e interface de criação de regras com escopos configuráveis. Cobrir auditoria de regras aplicadas e conflitos resolvidos no RAG.

- [ ] Homologar o modo TESTE 0.2.1 no TrueNAS com datasets isolados. Conferir a simulação inicial, os destinos previstos, a ausência de alterações na biblioteca e exportação e a primeira varredura após desativar a opção.

- [ ] Auditar os índices já publicados de outros apps, como AnythingLLM e RAGFlow, quanto ao campo obrigatório `app_metadata` no SCALE 24.04.

- [ ] Repetir a instalação do Anime Organizer 0.2.5 no NAS com Cache storage em Temporary volume, campos opcionais vazios ou preenchidos com valores inesperados, e confirmar PVC de data, cache/temp emptyDir, exportação opcional e ausência de erro de caminho canônico.

- [ ] Homologar no NAS a inclusão de um filme de anime em S0 e a exclusão reversível de um filme comum.

- [ ] Conferir os eventos do pod e do PVC do Anime Organizer no NAS se continuar em Deploying com o registry GHCR. Validar o painel de fontes e as credenciais opcionais do TMDB.

- [ ] Repetir o upgrade do RAG Indexer 0.1.10 no NAS com exportação de animes omitida e conferir as demais fontes. Validar o dataset separado ao ativar o escopo animes.

- [ ] Sincronizar o catálogo do NAS e repetir o resumo de upgrade do Anime Organizer para 0.2.7 com o índice corrigido.

- [ ] No TrueNAS, manter o PVC de Data e reiniciar o Anime Organizer durante um TESTE. Conferir mesmo ID, reaproveitamento de hashes, duplicados e destinos relativos no painel. Desativar TESTE, executar Varrer origens e aprovar uma cópia em dataset de homologação.

- [ ] Homologar a telemetria de progresso do Anime Organizer no TrueNAS com uma biblioteca real, incluindo trabalho heterogêneo e OCR.

- [ ] No NAS, conferir uma cópia manual renomeada e medir o tempo de uma segunda varredura com hashes persistidos. Confirmar que um vídeo reencodado continua sujeito à análise normal.

- [ ] Medir vazão de uma mesma amostra de mídia no TrueNAS com 1, 2 e 4 threads, usando caches equivalentes. Comparar arquivos por minuto, uso de CPU e latência do armazenamento.

- [ ] No TrueNAS, atualizar com o mesmo PVC, desativar TESTE pelo painel e confirmar uma cópia em dataset de homologação. Reativar TESTE e confirmar que o bloqueio persiste após reiniciar o pod.

- [x] Identificar o HTTP 500 do painel. O traceback do NAS confirmou SQLITE_BUSY/LOCKED com `database is locked` durante consultas de classificação, simulação e aprovações.
- [ ] Validar o upgrade com WAL no TrueNAS mantendo Data e consultar essas três rotas durante a retomada da varredura. Investigar separadamente a origem do erro do observador fsnotify se voltar a ocorrer.

- [ ] Validar no NAS a recuperação de um SHA pendente com o mesmo Data após reiniciar. Verificar se há outros salvamentos independentes que precisam de fila própria, com validação de identidade e ordem antes do replay.

- [ ] Medir vazão e atrasos da gravadora no NAS com quatro threads.
  Se o custo de commits e fsync for dominante, testar lotes curtos de
  análises. Se cópias atrasarem a fila, avaliar publicação por estágios
  com registro explícito de recuperação antes de separar a transação.

- [ ] Medir o tempo de retomada de um TESTE no NAS após criar um checkpoint, confirmar a contagem de retomados e verificar o relatório após mudar um vídeo entre reinícios.

- [ ] Medir a leitura e a velocidade no NAS durante o primeiro TESTE do chart 0.2.19. Confirmar hashes de amostra no painel e a promoção para SHA-256 após uma cópia de homologação.

- [ ] Comparar no NAS a vazão do chart 0.2.20 com confirmação integral desligada e ligada em arquivos que já existem na biblioteca. Medir separadamente o tempo de probe quando não houver candidato.

- [ ] Homologar no NAS a lista de pastas ignoradas em uma origem real de downloads incompletos.

- [ ] Homologar no NAS a correspondência de títulos com fontes reais, incluindo aliases AniDB, pastas sem mídia e ambiguidades de temporadas.

- [ ] Validar no NAS o aprendizado do padrão Pokémon Best Wishes comparando episódio já copiado e episódio novo. Testar outros formatos de temporada e casos de numeração divergente antes de ampliar a inferência.

- [ ] Homologar a classificação manual no TrueNAS com o chart 0.2.30. Salvar
  uma categoria em um resultado TESTE, recarregar o painel e conferir a
  seleção antes e depois de uma nova varredura.

- [ ] Homologar no TrueNAS as opções de ignorar um arquivo e uma pasta
  no chart 0.2.31. Confirmar que a varredura pula as subpastas e volta
  a considerar o conteúdo após remover a regra.

- [ ] Homologar as abas da Triagem no TrueNAS com origens mistas, em
  TESTE e na Central de Resolução, usando o chart 0.2.33.

- [ ] Homologar no NAS a edição, exclusão persistente e aplicação em lote
  das regras do Anime Organizer 0.2.34 com uma série e dados de teste.

- [ ] Homologar no NAS o aprendizado automático do chart 0.2.35 em uma
  biblioteca existente, medindo regras criadas e pendências copiadas.

- [ ] Após atualizar o NAS para 0.2.36, conferir a navegação e os Logs
  no celular com os caminhos reais da biblioteca.

- [ ] Homologar no NAS a busca e os filtros do chart 0.2.38 com a
  biblioteca real, incluindo aliases e numerações ambíguas.

- [ ] Homologar no NAS o aprendizado dos episódios sem temporada no
  nome no chart 0.2.39, incluindo Tougen Anki S02E11 e S02E12.

- [ ] Homologar no NAS a consulta a temporadas novas no AniDB/AniList e
  a substituição HEVC manual do chart 0.2.40 com uma temporada de teste.

- [ ] Homologar no NAS o agente RAG Gateway no chart 0.2.41, conferindo
  aliases, seleção automática, colisões e a atualização do catálogo RAG.

- [ ] Verificar os eventos do Anime Organizer e o pool de Apps no
  TrueNAS. Homologar o chart 0.2.43 com o Secret de IA ausente e válido.
