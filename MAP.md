# Mapa do catálogo

Este repositório distribui charts Helm para o TrueNAS SCALE com Kubernetes.
Para retomar um trabalho, consulte o [estado e histórico em MEMORY.md](MEMORY.md).
Para o procedimento geral de atualização, consulte o [AI_UPDATE_GUIDE.md](AI_UPDATE_GUIDE.md).

| Para localizar | Comece por |
| --- | --- |
| App exibido no Discover do TrueNAS | [catalog.json](catalog.json), depois o diretório do app no train indicado |
| Valores, imagens e dependências de uma versão | `<train>/<app>/<versão>/Chart.yaml`, `ix_values.yaml`, `values.yaml` e `charts/` |
| Campos da interface de instalação | `<train>/<app>/<versão>/questions.yaml` e o `schema` da versão em `app_versions.json` |
| Manifests de Kubernetes | `<train>/<app>/<versão>/templates/` e as dependências empacotadas em `charts/` |
| Fonte de versões e lógica de atualização | Lista `APPS` e função `update_app` em [update_apps.py](update_apps.py) |
| Auditoria de imagens | [audit_images.py](audit_images.py) |
| Remoção de versões antigas | [cleanup_versions.py](cleanup_versions.py) |

Os trains listados no índice geral são [stable](stable/), [incubator](incubator/),
[system](system/) e [premium](premium/). O `item.yaml` de cada app contém dados
como categoria e ícone. Seu `app_versions.json` indexa os charts versionados,
incluindo os metadados e o formulário consumido pelo TrueNAS.

## Fluxos de atualização

- O [workflow diário](.github/workflows/weekly-update.yaml) executa
  `update_apps.py`. O script consulta as fontes configuradas, prepara novas
  versões e chama os geradores de índices. O workflow publica as mudanças
  geradas no repositório.
- Para apps configurados com `refresh_digest`, como `cloudflareddns`, o script
  também prepara um chart quando o registro republica a mesma tag com outro
  digest. O `appVersion` fica igual e a versão do chart avança.
- O [workflow Build Catalog](.github/workflows/build-catalog.yaml) também roda
  os geradores após pushes em `main` que alteram `stable`, `incubator` ou
  `system`, e aceita execução manual.
- [build_app_versions.py](build_app_versions.py) adiciona versões novas aos
  índices por app e garante a presença de `app_metadata` e `changelog` nas novas entradas.
  [build_catalog.py](build_catalog.py) atualiza o índice
  geral com a versão mais recente de cada app.

Para simular uma atualização, use `python3 update_apps.py --dry-run --apps <app>`.
Para verificar os índices, use `--dry-run` nos geradores. Os testes do
atualizador ficam em [tests/](tests/) e rodam com
`python3 -m unittest discover -s tests`.

No Cloudflare DDNS, os controles IPv4 e IPv6 ficam em `questions.yaml` e
`ix_values.yaml`. O template `templates/_secret.tpl` fornece os valores
quando não há uma variável manual correspondente no contêiner principal.

O [chart Rundeck](stable/rundeck/1.0.3/app-readme.md) configura a URL e a
credencial do administrador em `questions.yaml`, gera o Secret de autenticação
e usa PVCs separados para o banco H2, os projetos e os logs de execução.
Quando a URL está vazia, `templates/deployment.yaml` combina o IP primário
do nó (`status.hostIP`) com a porta do serviço em `RUNDECK_GRAILS_URL`. A fonte de versões
é a lista de tags estáveis 6.x da imagem oficial no Docker Hub.

O botão Web Portal do Rundeck usa `questions.yaml` e o ConfigMap gerado por
`templates/portal.yaml` para resolver a URL explícita ou o IP do NAS e a porta.


O [chart GitLab](stable/gitlab/1.0.2/app-readme.md) instala o GitLab CE
e, quando `runners.replicas` é maior que zero, cria um StatefulSet de runners.
Cada réplica tem estado próprio e um daemon Docker DinD, ligado ao runner e
aos jobs por socket local. Os pontos de entrada ficam em `templates/deployment.yaml`,
`templates/runners.yaml` e no formulário `questions.yaml`. A lista `APPS` do
atualizador acompanha patches do GitLab e do Runner com a mesma versão
e consulta separadamente as tags de patch do DinD.

No GitLab, `storage.hostPaths` permite escolher diretórios existentes para
configuração, dados e logs. O Deployment monta cada Host Path informado e
usa um PVC quando o campo fica vazio. `templates/storage.yaml` preserva
os PVCs já gerenciados ao trocar o volume para um Host Path.

As interfaces do GitLab usam `scaleExternalInterface` no formulário e a
configuração CNI normalizada pelo SCALE em `templates/network-attachments.yaml`.
A anotação Multus é adicionada ao Deployment do GitLab. O Service publica as
portas configuradas do NAS e encaminha para 80 e 22 no contêiner.

O portal do GitLab lê protocolo, host e porta da URL externa no ConfigMap
gerado por `templates/portal.yaml`. O formulário declara o botão em `portals`.

O [chart Qdrant](stable/qdrant/1.0.4/app-readme.md) define PVC ou Host Path
independentemente para coleções e snapshots. `templates/storage.yaml` mantém
PVCs existentes ao trocar para dataset. `templates/service.yaml` usa ClusterIP
em instalações novas e preserva o LoadBalancer legado no modo Automatic.
A publicação opcional usa um Service separado. O portal segue a publicação
REST e o protocolo TLS. Segredos, referências de ambiente e probes ficam
em `templates/deployment.yaml`. A política opcional aceita múltiplos workloads e está em
`templates/network-policy.yaml`. A lista `APPS` acompanha as releases
estáveis 1.x e confirma o digest da imagem oficial.

## RAG local

- [Ollama para RAG](stable/ollama-rag/1.0.1/app-readme.md) oferece inferência
  e embeddings como app independente. `questions.yaml` seleciona CPU, AMD
  Vulkan, AMD ROCm ou NVIDIA CUDA. `templates/deployment.yaml` faz a seleção
  de imagem e recurso GPU. `templates/service.yaml` publica apenas no
  cluster por padrão. Modelos persistem em PVC ou dataset escolhido. O grupo
  Advanced no formulário define parâmetros de execução e aceita variáveis
  adicionais em `extraEnv`, validadas no template do Deployment. O grupo
  Application oferece a lista de modelos e a limpeza opcional.
  `templates/model-pull.yaml` renderiza o Job que usa a API do Service.
- [Open WebUI](stable/open-webui/1.0.1/app-readme.md) usa o endereço interno
  do Ollama e mantém ChromaDB, SQLite e arquivos no mesmo volume. O
  formulário também aceita Qdrant externo com referência a Secret. O
  portal usa `templates/portal.yaml` quando há NodePort.
- O atualizador acompanha as imagens oficiais dos dois apps em `APPS` e
  confirma as variantes padrão e ROCm juntas antes de atualizar o Ollama.
  Os testes em [tests/test_rag_charts.py](tests/test_rag_charts.py) usam
  Helm para conferir renderizações, persistência e os índices.
- A [especificação do RAG Gateway](docs/RAG_GATEWAY.md) define a API,
  autorização, recuperação automática e contratos com o indexador.
  O Gateway calcula a janela por alias em [context_budget.py](https://github.com/guigpm/Charts-Extras/blob/main/rag-services/rag_services/context_budget.py).
  O cálculo usa o vocabulário do modelo, reserva a resposta e reduz os trechos que excedem o espaço restante.
  Após verificar o release no GHCR, o [workflow de espelho](https://github.com/guigpm/Charts-Extras/blob/main/.github/workflows/rag-services-harbor.yaml) copia e confere as imagens no Harbor.
  Os serviços são mantidos no [Charts-Extras](.extras/README.md). O catálogo
  fixa as imagens publicadas e os commits de release nos charts
  [rag-indexer](stable/rag-indexer/0.1.10/app-readme.md) e
  [rag-gateway](stable/rag-gateway/0.1.6/app-readme.md). O
  [guia de instalação](docs/RAG_SERVICOS.md) descreve os formulários,
  Secrets, datasets e os testes no TrueNAS. `templates/secret.yaml` cria
  credenciais gerenciadas. `templates/_auth.tpl` seleciona modo e nome e
  preserva referências legadas. No Gateway, `templates/_models.tpl`
  gera os aliases e a lista de compatibilidade para grants externos
  sem `models`. Os Deployments usam `secretKeyRef` e
  fazem rollout quando o Secret gerenciado muda.
  `templates/_image.tpl` lê a imagem por digest de `files/image.txt` no modo
  padrão. O modo customizado usa um campo explícito e o Job de diagnóstico
  usa a mesma resolução da imagem do Indexer.
- [Operação do RAG](docs/RAG_OPERACAO.md) descreve DNS, Secrets, modelos
  e execução do [Job de diagnóstico](diagnostics/rag-job.yaml).
  [rag_check.py](diagnostics/rag_check.py) testa Ollama e uma coleção isolada.
- A [revisão integrada](docs/RAG_REVISAO.md) consolida ordem de instalação,
  rollback e evidências. O [inventário de campos](docs/RAG_FORMULARIOS.md)
  acompanha os cinco schemas. A prontidão do Indexer consulta a idade
  do estado e o Job de diagnóstico controlado fica em
  `stable/rag-indexer/0.1.10/templates/diagnostics.yaml`. A WebUI permite
  bootstrap opcional de conexão ao Gateway com Secret próprio.

## Alternativas RAG

- [AnythingLLM](stable/anythingllm/1.0.0/app-readme.md) usa o DNS do Ollama
  e guarda SQLite, configuração e LanceDB no mesmo volume. O formulário
  também aceita uma instância dedicada de Qdrant. `templates/deployment.yaml`
  prepara e monta a configuração persistente.
- [RAGFlow](stable/ragflow/1.0.0/app-readme.md) usa Infinity, MySQL, Silo,
  Kvrocks e NATS próprios. `templates/backend.yaml` cria Services internos e
  armazenamento separado. `templates/config.yaml` ajusta o perfil Infinity
  e o JetStream. O Secret gerenciado fornece as credenciais da pilha.
- [update_apps.py](update_apps.py) acompanha patches estáveis dos dois apps.
  [update_rag_extras.py](update_rag_extras.py) valida o release, os digests e
  o commit anotado antes de promover Indexer, Gateway e o gitlink juntos.

## Mattioli Anime Organizer

- O [guia de instalação](docs/ANIME_ORGANIZER.md) reúne datasets, Secrets,
  API, backup e a configuração de especiais no [chart](stable/anime-organizer/).
- O [Charts-Extras](.extras/anime-organizer/README.md) contém aplicação,
  testes, Dockerfile e workflow. `organizer.py` mantém a fila e o estado
  SQLite; `media.py` inspeciona mídia e publica cópias. `triage.py` gera
  categorias, sugere correspondências no inventário e preserva padrões
  aprovados. `archive.py` extrai membros autorizados em processo limitado
  e `torrents.py` lê o inventário do qBittorrent em origens mapeadas.
- A classificação manual é gravada em `content_decisions`. As APIs de
  simulação e downloads incluem essa decisão juntamente com o resultado
  da varredura. O painel mantém a seleção em edição durante a atualização.
- `triage.review_group` sugere a seção de revisão a partir da decisão
  manual, da categoria da varredura e do nome do arquivo. Aprovações,
  downloads e resultados de TESTE usam os mesmos grupos no painel.
  Os grupos têm abas próprias em `index.html`, com Animes ativa na abertura.
  `GET /api/triage` cruza os resultados da varredura com o inventário
  para filtrar novidades e busca antes de paginar. A interface abre
  os detalhes e as ações a partir do título de cada item.
- `GET /api/rules` mostra regras ensinadas e sugestões de `library_patterns`.
  `deleted_rules` registra exclusões persistentes. `POST /api/rules` salva,
  ativa e enfileira `apply_rule` para aprovar pendências compatíveis.
  `organizer.py` valida a temporada e a pasta de destino na publicação.
- A varredura operacional com automação chama `learn_existing_rules`
  depois da confirmação de duplicados. Ela usa pares confirmados e
  padrões no inventário, incluindo a temporada indicada pela pasta de
  cópias manuais. Registra regras e aplica as que conservam evidência única. Regras excluídas e manuais têm prioridade.
- `metadata.py` usa aliases de temporada do AniDB e relações PREQUEL do
  AniList para associar continuações a temporadas do inventário. A opção
  de automação permite criar a nova pasta se o vínculo for inequívoco.
- `identity.py` valida aliases do AniList contra as pastas locais e,
  quando configurado, consulta o agente pela API OpenAI compatível.
  A seleção automática usa as evidências de legenda, vídeo e áudio.
  `POST /api/ai/test` exercita a mesma validação com um título fictício.
  O cliente solicita resposta estruturada e valida o JSON e o índice.
  O chart cria um Secret de IA a partir do campo mascarado Gateway API
  key. A referência externa opcional continua disponível no workload.
- A aba Substituições consulta `GET /api/replacements`. A seleção explícita
  cria uma tarefa `replace_hevc`. `replacements.py` verifica arquivos,
  codecs, integridade e guarda um backup antes da publicação.
- `assets/dashboard.css` adapta o painel a telas estreitas. A aba Logs
  usa os cabeçalhos da tabela como rótulos na apresentação vertical.
  O cartão Tarefa atual em `index.html` mostra tarefa, etapa e execução
  em linhas próprias, com o percentual na linha da barra de progresso.
- O exportador grava `catalogo.md` em um dataset dedicado. O template
  do Indexer monta o dataset em modo somente leitura e o inclui em
  `SOURCES_JSON` sob `animes`. O seletor Anime export source em
  `templates/deployment.yaml` mantém caminhos válidos e permite omissão. O Gateway permite esse escopo quando
  concedido explicitamente no grant.
- Em TESTE, `organizer.py` simula em um SQLite temporário. O painel
  consulta `/api/simulation`. A análise de vídeos avulsos também grava
  SHA-256, evidência e origem da análise em `file_analysis` no SQLite
  persistente. Na retomada, a fila mantém o ID e o scanner reaproveita
  a análise por origem e caminho quando as entradas permanecem válidas.
  O inventário da biblioteca persiste antes do TESTE. `library_match`
  filtra candidatos por tamanho, descarta amostras diferentes e confirma
  identidade por SHA-256. `/api/analysis` mostra o caminho encontrado
  independentemente da coluna de cópias registradas. No chart 0.2.12,
  biblioteca e exportação são montadas com permissão de gravação e as
  origens seguem somente leitura. `/api/scan/test-mode` salva a escolha
  no SQLite de Data. `organizer.py` aplica o bloqueio de escrita durante
  TESTE e mantém explícito o modo de cada varredura.
- `templates/_storage.tpl` normaliza os caminhos com `clean` e trata
  raízes do seletor ou valores opcionais fora de `/mnt/<pool>/<dataset>`
  como vazios: data usa PVC, temporário usa emptyDir e exportação RAG fica
  omitida. Origens, biblioteca e cache em modo Existing dataset continuam
  obrigatórios. `templates/workload.yaml` usa os caminhos normalizados.
- A lista de inclusões e exclusões usa `/api/content-decisions`.
  As escolhas por origem e caminho têm prioridade sobre sugestões.
  A exclusão de arquivo é verificada antes da análise; a exclusão de
  pasta é aplicada na enumeração e verificada na aprovação de cópia.
  O painel permite remover essas regras diretamente na lista.
- `metadata.py` resolve as fontes selecionadas em `/api/metadata/settings`;
  o chart usa GHCR público por padrão e oferece Harbor com Secret.
- O painel usa Bootstrap local. `organizer.py` publica a telemetria
  da etapa atual, lida por `/api/tasks/current` em `app.py`. A busca de execuções usa
  `/api/tasks/history`; a busca de arquivos, destinos e duplicados usa
  `/api/analysis`. Ambos são autenticados e paginados.

- `/api/scan/settings` lê e grava o limite de 1 a 16 threads de análise
  no SQLite de Data. `organizer.py` lê a configuração ao iniciar a
  varredura, prepara arquivos com um pool limitado e aplica as decisões
  em ordem no coordenador da tarefa. O padrão é 2, inclusive em TESTE.

- No painel, a aba **Configuração** reúne os controles de varredura,
  as fontes de metadados e as regras aprendidas em `index.html`.

- O painel carrega `/api/status` antes das listas, mostra falhas
  HTTP por seção e inclui rota e código quando a resposta não é JSON.

- O SQLite persistente é iniciado em WAL por `organizer.py`. Escritas
  continuam serializadas por transação. A API converte SQLITE_BUSY e
  SQLITE_LOCKED em HTTP 503; o chart usa uma réplica e estratégia Recreate.

- `organizer.py` abre uma conexão nova para cada tentativa de gravar
  resultados e registros de downloads. Se o SQLite continuar ocupado,
  resultados de análise são publicados atomicamente em Data, sob
  `pending-analysis/<identidade>/<sha256>.json`. O worker em `app.py`
  importa um item quando não há tarefas normais.

- `app.py` inicia uma gravadora dedicada via `Organizer.writer_service`.
  A varredura enfileira finalizações em ordem com janela limitada
  e aguarda a barreira da gravadora antes do relatório. Resultados de
  análise usam Data como fila persistente; transações administrativas
  passam inteiras pela mesma gravadora.

- O TESTE usa `test-checkpoints/<id>/analysis.sqlite3` no Data para
  preservar inventário, downloads e decisões da execução. `scan`
  compara os fingerprints dos caminhos concluídos na retomada e
  `/api/tasks/current` expõe a contagem de itens reaproveitados.

- `media.sample_checksum` usa amostras do início, meio e fim.
  `organizer.analyze` só promove o hash para SHA-256 integral quando há
  candidato na biblioteca. `media.copy` retorna o SHA-256 calculado
  enquanto escreve a cópia temporária, e a aprovação o guarda no SQLite.

- `/api/scan/test-match-confirmation` configura a confirmação integral
  em TESTE. Por padrão, `library_match` retorna candidatos por amostra,
  marcados para revisão. SHA-256 válidos no cache continuam usados
  para confirmações exatas sem releitura.

- `/api/scan/ignored-directories` salva nomes de pasta em Data.
  A enumeração de origens em `organizer.py` poda a travessia por
  nome inteiro sem distinção de maiúsculas e minúsculas. O inventário
  da biblioteca não aplica essa lista.

- `POST /api/tasks/{id}/cancel` registra o cancelamento de tarefas
  pendentes. A gravadora serializa o cancelamento e a seleção da
  próxima tarefa. O relatório de TESTE ignora tarefas canceladas.

- `organizer.find_library_folders` compara nomes locais e consulta
  `MetadataSources.find` pela ordem configurada quando necessário.
  `triage.folder_score` distingue igualdade, complemento e Levenshtein.
  A revisão e o relatório de TESTE mostram `folder_matches`.

- `MetadataSources.find` compartilha o cache SQLite
  `metadata_lookup_cache` entre revisão manual e varredura. A chave
  inclui fonte, título e tipo. A varredura testa fontes habilitadas
  pela ordem salva até obter candidatos de pasta.

- `organizer.scan_batch` encaminha arquivos sem candidato na primeira
  etapa e devolve os candidatos por amostra para `verifying_library`.
  A gravadora conclui a primeira etapa antes das leituras integrais
  da segunda. A execução seletiva do hash mantém o modo TESTE rápido.

- A aba Logs consulta `GET /api/logs` por varredura, evento e texto.
  `Organizer.approve` registra o ID da varredura no histórico das
  cópias automáticas. O endpoint reúne histórico e previsões de TESTE
  em páginas e identifica separadamente aprovações manuais.

- `GET /api/logs` admite filtro por status. `log_scan_outcome`
  registra pendências e exclusões por tarefa para vídeos que não
  resultaram em adição ou duplicata confirmada. Resultados de TESTE
  preservam a distinção entre previsão, análise pendente e revisão.

- A aba **Início** consulta `GET /api/library/recent-additions`.
  A rota lê as dez últimas adições confirmadas no histórico e usa
  índice parcial. Progresso e histórico ficam na aba **Análise**.

- `library_patterns` guarda pasta e exemplo observados em pares da
  origem e biblioteca. O relatório de TESTE e a API de aprovação
  reaproveitam sugestões por título, grupo e temporada de origem.
  TESTE rápido classifica amostras iguais como sem alteração.
