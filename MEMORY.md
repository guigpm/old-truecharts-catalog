# Memória do projeto

## Resumo atual

- O Anime Organizer chart 0.2.47 (app 0.2.44) está preparado para homologação em datasets isolados.
  O painel tem histórico pesquisável, tempos em horas e consulta por
  SHA-256. O estado persistente de `/data` guarda evidência de vídeos
  analisados, inclusive em TESTE. O chart usa GHCR por padrão e Harbor
  opcional. As origens são somente leitura. O escopo opcional `animes`
  usa Indexer 0.1.10 e Gateway 0.1.6.

- AnythingLLM 1.21.0 e RAGFlow 1.1.0 estão disponíveis no train stable
  em charts 1.0.0 com armazenamento isolado e portas 30901 e 30902.
  A homologação funcional no NAS segue pendente.

- O Indexer e o Gateway usam a aplicação 0.1.5 com charts 0.1.10 e 0.1.6 no
  train stable. Código e publicação ficam no submódulo `.extras`.
  Imagens GHCR fixadas por digest. A homologação no TrueNAS está pendente.

- O piloto RAG está no train stable com Ollama independente 0.40.25 e
  Open WebUI 0.14.3. O chart do Ollama está em 1.0.1 e o da
  WebUI em 1.0.1. ChromaDB vem integrado à WebUI.
  Qdrant continua opcional. A aceitação no NAS segue pendente.

- Qdrant 1.21.0 tem chart 1.0.4 com PVC ou Host Path por volume, ClusterIP
  para novas instalações, publicação opcional, TLS e Secrets existentes. O atualizador
  acompanha releases estáveis 1.x e fixa o digest da imagem oficial.

- GitLab CE 19.7.0 no chart 1.0.2, com runners DinD opcionais. O atualizador
  acompanha patches de GitLab e Runner 19.7.x e Docker DinD 29.10.x.

- Rundeck Community 6.4.0 no chart 1.0.3, com URL padrão por IP e porta. O atualizador acompanha
  imagens estáveis 6.x no Docker Hub e fixa o digest.

- Cloudflare DDNS está no fluxo diário. O índice atual aponta para o chart 10.1.5
  com appVersion 3.0.0.4856 no registro OCI da TrueForge.

- `stable/harbor/1.0.0` oferece Harbor 2.15.4, com PVC ou Host Path dedicado
  para imagens. O atualizador diário acompanha o pacote Helm upstream.

- `stable/immich-v3/1.0.1` oferece Immich 3.4.2 como instalação separada
  com PostgreSQL 16 + VectorChord, armazenamento próprio e porta 10324.
  O fluxo diário acompanha a série 3.x com imagens CPU e CUDA.

- Immich chart 15.22.4 mantém appVersion 2.7.5 e corrige as imagens de espera
  do PostgreSQL e Redis para o registro `oci.trueforge.org`.

- AdGuard Home, Cloudflared, Jellyfin e Navidrome foram adicionados ao fluxo
  diário. Plex e qBittorrent já tinham automação no catálogo e agora exigem
  confirmação do registro de imagens, assim como os quatro novos.

- O atualizador `update_apps.py` inclui Immich no workflow diário existente
  (`.github/workflows/weekly-update.yaml`, 06:00 UTC).
- Immich acompanha releases estáveis **2.x**, com servidor e ML CPU/CUDA/OpenVINO
  sincronizados. O chart atual usa pgvecto.rs, incompatível com Immich 3.
- A automação foi preparada para publicação. A instalação no TrueNAS segue pendente.

## Onde registrar informações

- Use `TODO.md` para acompanhar pendências acionáveis e seus critérios de validação.

- Consulte este arquivo primeiro para localizar pontos de entrada e verificações anteriores.
- Mantenha neste arquivo os detalhes por aplicativo, atalhos de busca, decisões e
  aprendizados que reduzam trabalho repetido. Atualize o resumo e preserve o histórico.
- Edite `AI_UPDATE_GUIDE.md` apenas quando mudarem as instruções gerais de automação.

## Histórico

### Painel com progresso no Anime Organizer

- Bootstrap local e abas Acompanhamento, Triagem, Biblioteca e
  Metadados. O painel consulta `/api/tasks/current` e mostra caminho,
  percentual e tempo restante aproximado da etapa.
- O progresso fica em memória no worker, compartilhado com a análise
  em TESTE. Contagem e operações sem total mostram estado indeterminado.
- Validados 24 testes na imagem amd64, o mesmo digest no GHCR e Harbor
  e o painel em Chrome desktop e móvel com progresso sintético.

### Resumo de upgrade do Anime Organizer

- O middleware do SCALE acessa `changelog` diretamente no índice da
  versão. Adicionado o campo em todas as entradas do Anime Organizer.
  O gerador garante o campo para novos índices e conserva texto existente.
  O chart 0.2.7 e a imagem 0.2.4 mantêm suas versões.

### Upgrade do RAG Indexer com exportação opcional

- O chart 0.1.10 mantém um dataset de animes válido no modo Automatic
  e omite seletores sem um dataset escolhido. Disabled omite a
  montagem e Host Path dataset valida a seleção explicitamente.
- O chart preserva a imagem 0.1.5 e o escopo das outras origens.
  Upgrade simulado com raiz do pool e dataset válido. Falta testar no NAS.

### Metadados e diagnóstico de Deploying no Anime Organizer

- O chart 0.2.7 usa o GHCR público por padrão e mantém Harbor opcional,
  com o mesmo digest. A imagem que o chart 0.2.5 usava no Harbor
  retornou HTTP 401 no teste de pull anônimo. O SSH do NAS recusou a
  credencial disponível e os eventos do pod ainda não foram verificáveis.
- O painel salva prioridades separadas para séries e filmes. AniDB
  busca aliases no catálogo público, AniList consulta formatos de
  anime e TMDB usa Secret opcional. A consulta só fornece evidência.
- AniDB e AniList responderam ao teste real com um título público.
  O contêiner preservou prioridades por grupo após reinício. A imagem
  passou 22 testes e o manifesto do GHCR respondeu HTTP 200 anônimo.

### Classificação administrável do Anime Organizer

- Removidos os exemplos da lista de exclusão do formulário. Decisões
  de inclusão ou exclusão por vídeo ficam em SQLite e são editáveis no
  painel, inclusive durante TESTE. A escolha de tipo permite encaminhar
  filmes de anime para aprovação em S0.
- Testados 19 casos na imagem amd64, incluindo reversão da classificação
  e cópia aprovada para S0. A imagem foi validada no GHCR e Harbor.

### Caminhos opcionais tolerantes do Anime Organizer

- A instalação ainda falhou em `data` no 0.2.3/0.2.4. O chart 0.2.5
  normaliza todos os caminhos com `clean` (remove barras finais) e só
  monta data, temporário e exportação RAG quando o valor resultante é um
  dataset em `/mnt/<pool>/<dataset>`; os demais valores viram PVC,
  emptyDir ou omissão, sem bloquear a instalação.
- Origens, biblioteca e cache em modo Existing dataset mantêm a
  validação obrigatória, agora com caminhos normalizados. A imagem segue
  0.2.1. O teste de renderização Helm passou para esses casos.

### Raiz de pool nos campos opcionais do Anime Organizer

- A instalação 0.2.3 ainda falhou em `data` com o erro de caminho canônico.
  O chart 0.2.4 ignora raízes do seletor (`/mnt`, `/mnt/`, `/mnt//`,
  `/mnt/<pool>` e `/mnt/<pool>/`) em data, temporário e exportação RAG.
  Esses campos voltam a usar PVC, emptyDir ou omissão. Caminhos de dataset
  inválidos e campos obrigatórios continuam sendo rejeitados.
- A imagem permanece 0.2.1. Testes de renderização do chart exigem Helm
  local, ausente nesta verificação; a validação de instalação no NAS segue pendente.

### Seletor explícito de cache

- A falha do seletor de cache voltou no NAS. O chart 0.2.3 usa
  cache temporário por padrão e lê o caminho apenas no modo Existing
  dataset. A imagem permanece 0.2.1.

### Seletor de volumes do Anime Organizer

- O chart 0.2.2 trata a raiz `/mnt` ou `/mnt/` como campo vazio nos
  volumes opcionais. Cache e temporário usam emptyDir, o estado usa
  PVC e a exportação fica desabilitada quando omitida.
- A validação de origens, biblioteca e caminhos opcionais preenchidos
  foi preservada. A imagem da aplicação continua na versão 0.2.1.

### Validação do índice do Anime Organizer

- O TrueNAS rejeitou o índice por ausência de `app_metadata`, exigido
  mesmo quando nulo. Corrigidas todas as versões do Anime Organizer.
- `build_app_versions.py` inclui o campo ao gerar novas entradas e
  conserva metadados existentes. O chart 0.2.1 e sua imagem são os mesmos.

### TESTE de primeira instalação do Anime Organizer

- A opção `policy.dryRun` mantém o padrão ativo. O app inicia uma
  simulação em SQLite temporário e guarda o relatório no painel.
  Previsões não viram aprovações nem tarefas de cópia.
- TESTE monta biblioteca e exportação como somente leitura e bloqueia
  cópias, extração de compactados, exportação e edição de regras.
  A desativação pelo TrueNAS restaura o fluxo operacional.
- A imagem 0.2.1 foi verificada para amd64 no GHCR e no Harbor. O
  contêiner isolado gerou a prévia automaticamente sem alterações nos
  volumes de biblioteca e exportação. A suíte do catálogo passou.

### Triagem do Anime Organizer 0.2.0

- A triagem registra conteúdos mistos por arquivo. Downloads incompletos
  ficam bloqueados em origens mapeadas ao qBittorrent quando a conclusão
  é obrigatória. O inventário SQLite preserva padrões existentes e gera
  sugestões com nome, grupo, temporada e possível conflito.
- A Central de Resolução exige confirmação de anime quando não há regra
  ativa. A prévia e a cópia usam o mesmo cálculo. Regras e decisões são
  persistidas; sugestões sem aprovação não são exportadas ao RAG.
- ZIP e TAR/GZIP são opcionais, extraídos em processo limitado. Pacotes
  de outros formatos, inseguros ou com senha permanecem em revisão.
  Origens seguem somente leitura e arquivos existentes permanecem intactos.
- A CI passou os 16 testes no contêiner. Os registries têm o mesmo
  digest amd64. Migração de SQLite da imagem 0.1.1 verificada em volume
  descartável. A homologação com o qBittorrent real segue pendente.

### Mattioli Anime Organizer 0.1.1

- Código e pipeline em Charts-Extras. A imagem amd64 foi publicada no
  Harbor e puxada por digest. A publicação da compilação da CI no GHCR
  também foi confirmada. Os dois builds têm digests diferentes.
- A fila SQLite registra inspeções e aprovações. As cópias são validadas
  e publicadas sem sobrescrita; origens sempre RO. Especiais usam S0 e
  filmes podem usar o ano como episódio com revisão de colisões.
- Dez testes da imagem passaram, incluindo subtítulo com tag incorreta,
  OCR distribuído com mídia sintética, conflito S0, recuperação da fila,
  autenticação e cópias. O Indexer monta a exportação no escopo `animes`;
  o Gateway só concede acesso por grant explícito. A homologação no NAS
  e as integrações restantes constam do TODO.

### Aliases e rotas do Gateway 0.1.5

- Os aliases padrão usam o Ollama do NAS. Qwen usa 16384 tokens em novas
  instalações, GPT-OSS usa 8192 e a saída inicial é 2048.
  `templates/_models.tpl` gera as rotas do formulário e mantém opções
  legadas e o alias `mattioli-infra`. O orçamento usa os tokenizadores
  e a redução dinâmica de trechos da aplicação.
- Grants gerenciados preservam escopos e aliases. Grants externos sem
  `models` ficam limitados aos aliases legados. O Gateway consulta uma
  vez cada backend autorizado e omite backends indisponíveis na listagem.
- Os quatro modelos estavam instalados no Ollama do NAS. Os três aliases
  responderam com inferência e embeddings reais e fonte sintética.
  Clientes reais OpenCode e Open WebUI passaram com backends simulados.
  CI passou com Qdrant descartável, e Helm e 61 testes passaram no
  catálogo, incluindo upgrade com Secret existente.
- Release OCI 0.1.5 verificado para amd64. Após falha do espelho na CI,
  copiamos as duas imagens ao Harbor e conferimos os digests. A aplicação
  do upgrade no TrueNAS e a estação Zorin seguem no TODO.

### Imagens empacotadas nos charts RAG

- Gateway 0.1.4 e Indexer 0.1.7 leem a referência por digest de
  `files/image.txt`. A versão da aplicação continua 0.1.4. O atualizador
  altera esse arquivo para cada release verificado. O modo customizado
  usa `image.customRef`. O valor legado `image.ref` não interfere no
  upgrade. Deployment e Job de diagnóstico usam a mesma resolução.
- A suíte do catálogo cobre o upgrade com referência salva, o modo
  customizado, a resolução no Job e a promoção com índice sincronizado.
  Falta confirmar o upgrade no TrueNAS.

### 2026-12-23 — Orçamento de contexto do Gateway

- O Gateway 0.1.3 comparava o tamanho em bytes do JSON com uma janela
  em tokens. O 0.1.4 usa vocabulários oficiais de Qwen3, Qwen2.5-Coder
  e GPT-OSS, estima o custo do template e registra contagens separadas.
  Preserva histórico e ferramentas e encaixa os trechos recuperados.
- Exercitadas janelas de 8192, 16384 e 32768 nos testes. OpenCode 1.18.25
  usou SSE com 10 ferramentas. Open WebUI 0.14.3 respondeu em JSON e SSE
  com 25 ferramentas. Ambos usaram o Gateway com dependências simuladas.
- CI passou com Qdrant descartável. As imagens v0.1.4 foram puxadas
  e verificadas para linux/amd64. A verificação inicial do release falhou
  e foi recuperada pela tag de verificação, sem reconstruir as imagens.
  O atualizador promoveu os charts 0.1.6 e 0.1.3 e o gitlink do release.
  O Harbor recebeu ambas as imagens por cópia local com digests conferidos.
  Homologação com serviços reais no TrueNAS segue no TODO.

### 2026-12-23 — Espelho de imagens OCI no Harbor

- Indexer e Gateway v0.1.3 copiados para `harbor.mattioli.dev.br/rag`.
  Os dois digests foram conferidos no destino e coincidem com o GHCR.
- Charts-Extras espelha novos releases verificados por meio de um workflow
  reutilizável, com disparo manual para releases já publicados. O GHCR
  é a origem dos charts. Configuração da conta robô e teste no runner
  estão no TODO.

### 2026-12-22 — Pilotos AnythingLLM e RAGFlow

- Adicionados charts estáveis para AnythingLLM com LanceDB padrão e Qdrant
  dedicado opcional, e RAGFlow com Infinity, MySQL, Silo, Kvrocks e NATS
  próprios. Imagens oficiais fixadas por digest. No RAGFlow, o NATS tem
  PVC de 16Gi e orçamento JetStream de 12 GiB. Ollama é configurável
  por DNS e o armazenamento dos serviços atuais não é reutilizado.
- Atualização diária inclui os sete apps RAG. AnythingLLM e RAGFlow
  acompanham patches 1.21.x e 1.1.x. Indexer e Gateway só promovem
  patches com tag anotada, ambos os digests conferidos no GHCR e
  commit de extras verificável, atualizando os defaults e os índices.
- README, mapa e guia de atualização foram sincronizados. Passaram
  58 testes, incluindo renderização, esquema e promoção simulada. A
  simulação real dos sete apps encontrou os releases atuais em dia.
  Em Docker descartável, AnythingLLM respondeu /api/ping após reinício
  e RAGFlow respondeu /api/v1/system/healthz com as cinco dependências.


### 2026-12-22 — Inteiros do formulário no Indexer

- O log do NAS mostrou `MAX_FILE_BYTES=1.048576e+06` após a abertura do
  SQLite. Reproduzido no Helm passando 1048576 como número JSON.
- Chart 0.1.5 serializa as sete configurações inteiras do Indexer em
  decimal antes de passá-las ao Python. Configurações, imagem e o
  commit do submódulo permanecem os mesmos. Mantido o UID/GID configurável.
- Testada a regressão com JSON numérico. Falta confirmar no TrueNAS
  que o pod avança para o preflight e indexa a origem.

### 2026-12-22 — UID e GID configuráveis no Indexer

- No NAS, o Indexer chegou ao início da aplicação e falhou ao abrir
  o estado em /data. A identidade padrão 10001:10001 pode diferir
  da entrada Apps 568 na ACL do dataset.
- Chart 0.1.4 expõe UID/GID, usa GID em fsGroup e mantém o padrão
  existente. A imagem 0.1.3 continua fixada, e a mensagem de erro da
  aplicação ainda cita o UID padrão. O chart não modifica ACLs.
- Validado render com 568, padrão 10001 e rejeição do UID root.
  Pendente validar acesso aos três datasets e abertura do SQLite no NAS.

### 2026-12-22 — Host Path opcional do Indexer

- O erro recebido em `deployment.yaml:127` veio da montagem opcional de
  repositórios no chart 0.1.2. O valor exato enviado pelo formulário não
  foi registrado. Um caminho de raiz de pool reproduz a falha.
- Chart 0.1.3 adiciona seleção explícita de fonte para repositórios.
  Disabled ignora os campos opcionais e Automatic preserva configurações
  válidas e trata a raiz do seletor /mnt como vazia no campo opcional.
  A mensagem aponta o campo inválido. Mantido o digest OCI.
- Testada a falha com `/mnt/SSD`, a instalação com Disabled e a seleção
  de PVC. Pendente repetir a instalação no NAS.

### 2026-12-22 — Revisão dos cinco apps RAG

- Revisados Ollama 1.0.1, Qdrant 1.0.4, Open WebUI 1.0.1 e charts
  Indexer/Gateway 0.1.2. O Ollama continua na versão publicada. Qdrant
  e WebUI mantêm os digests anteriores. Indexer e Gateway usam
  aplicação 0.1.3 publicada primeiro no Charts-Extras e verificada
  para amd64 pela CI.
- Indexer valida fontes e embeddings antes de indexar, usa backoff e
  prontidão com idade máxima. Job de diagnóstico foi integrado como
  opção manual. Gateway aceita vários grants, rotas por alias e
  configuração secundária. Qdrant expõe modo de Secret por chave e
  WebUI tem bootstrap opcional da conexão compatível com OpenAI.
- Passaram 49 testes do catálogo e 8 na CI dos serviços, com Qdrant
  descartável e Ollama simulado. Consultas no NAS confirmaram Ollama
  0.40.25, BGE-M3 com 1024 dimensões na GPU, health de WebUI e
  prontidão do Qdrant, que recusou leitura sem credencial.
- `docs/RAG_REVISAO.md` reúne instalação, evidências e rollback.
  Formulários em `docs/RAG_FORMULARIOS.md` e exemplo do OpenCode
  em `docs/opencode-rag.example.jsonc`. Upgrade, ACLs, comunicação
  interna, clientes e testes com RTX 4090 seguem pendentes no NAS.

### 2026-12-22 — Secrets gerenciados nos charts RAG

- Os charts `rag-indexer` e `rag-gateway` 0.1.1 mantêm os digests
  publicados da aplicação 0.1.2. O TrueNAS cria os namespaces; o
  chart cria o Secret no modo padrão gerenciado. O Gateway serializa
  um grant com os escopos e aliases do formulário.
- O modo externo reutiliza o nome legado, com verificação de
  propriedade antes de criar um Secret gerenciado. A mudança de
  credenciais gerenciadas aciona rollout. Campos vazios reutilizam
  valores armazenados durante upgrades.
- Testes incluem renderização nos dois modos, upgrade legado, rotação
  seletiva e colisão com Secret externo, com API Kubernetes simulada
  em loopback. Falta homologar os formulários e a rotação no TrueNAS.

### 2026-12-22 — Publicação do Indexer e do Gateway

- Código, Dockerfiles, testes e workflow publicados no Charts-Extras.
  A tag anotada `rag-services-v0.1.2` aponta para `dd94aa6`. O workflow
  confirmou o pull `linux/amd64` e publicou os digests. A consulta
  anônima ao GHCR também confirmou os dois digests.
- Registrado `.extras` como submódulo do catálogo. A regra é publicar
  primeiro em Extras, validar a imagem e só então vincular o digest e
  o commit no chart. As tags anotadas seguem `<projeto>-vX.Y.Z`.
- O teste de integração usou Qdrant 1.21.0 descartável e Ollama simulado.
  Confirmou indexação, edição, remoção e filtro de escopos. Outros
  testes exercitaram credenciais, falha de dependência, referências e
  preservação de tools com JSON/SSE. Helm lint e 38 testes do catálogo
  passaram. O piloto mantém ChromaDB e os consumidores atuais.
- O guia `docs/RAG_SERVICOS.md` cobre instalação, volumes e Secrets.
  A instalação e os testes com embeddings, clientes e GPU reais
  continuam pendentes no NAS.

### 2026-12-22 — Automação do RAG

- Integrado `439de744d` de origin/main. O chart remoto 1.0.2 atualizou
  a imagem para Qdrant 1.21.0, mantida no novo chart 1.0.3.
- Qdrant 1.0.3 amplia NetworkPolicy para múltiplos workloads e mantém
  os campos legados. Índices, formulário e guia atualizados.
- Job sob demanda em `diagnostics/rag-job.yaml` com imagem Python
  oficial fixada por digest. Verifica DNS, modelos, dimensões BGE-M3,
  autenticação, permissões e busca em coleção descartável.
- Guia `docs/RAG_OPERACAO.md` documenta provisionamento sem remoção,
  digest dos modelos, Secrets por namespace e execução do diagnóstico.
  Gateways e indexadores com OCI verificada seguem pendentes.
- Helm lint e 35 testes passaram. Diagnóstico testado com serviços
  simulados. Falta validar o Job e as regras no TrueNAS.

### 2026-12-21 — Qdrant para RAG centralizado

- O usuário relatou os três apps instalados, RX 6700 XT com Vulkan a 100%
  no Qwen3 8B, 58,15 tokens/s e embeddings BGE-M3 de 1024 dimensões.
- Chart `stable/qdrant/1.0.1` usa a mesma imagem 1.20.4 e mantém o Service
  legado no upgrade automático. Volumes de coleções e snapshots são
  independentes. O chart oferece TLS nativo, Secrets, NetworkPolicy,
  recursos e variáveis extras. O guia cobre backup e restauração.
- Helm 3.14 e 32 testes passaram. Os renders incluem PVC/Host Path mistos,
  upgrade, NodePort, LoadBalancer, TLS e referências a Secrets. Em Docker
  isolado, verificados TLS, probes sem chave, dashboard, escrita com chave
  administrativa, recusa de escrita com chave de leitura, snapshot e
  recuperação da coleção após reinício. A imagem usa UID/GID 0 e exigiu
  permissão de escrita no bind mount. Upgrade real e NetworkPolicy no
  NAS seguem no TODO.
- Definido o contrato de Gateway e indexador em `docs/RAG_GATEWAY.md`.
  Os pilotos requerem repositório próprio e imagem OCI antes dos charts.

### 2026-12-21 — Download e limpeza da lista de modelos

- O chart `stable/ollama-rag/1.0.1` aceita `models` e `pruneModels`.
  O Job aguarda a API, pula modelos instalados, baixa os restantes e só
  remove itens fora da lista após verificar que os solicitados existem.
  A limpeza vem desligada. Com limpeza ligada e lista vazia, o Job
  remove todos os modelos. A configuração é aplicada em instalação ou
  alteração relevante, sem depender de reinícios do servidor.
- Helm lint passou com a lista vazia e com limpeza habilitada. Os 26
  testes verificaram também a execução do script com um CLI simulado,
  inclusive a ausência de remoções após falha de download ou quando um
  modelo solicitado não aparece no inventário. Da estação, o usuário confirmou
  que o endpoint `/v1/models` do NAS responde com `bge-m3:latest`,
  `qwen2.5-coder:7b` e `qwen3:8b`. Falta validar o Job no NAS.

### 2026-12-21 — Opções avançadas do Ollama para RAG

- Criado `stable/ollama-rag/1.0.1` com oito opções de execução e lista
  `extraEnv`. Vulkan em modo automático acompanha o perfil. As variáveis
  opcionais ficam ausentes enquanto estiverem no modo padrão/automático.
  Valores extras são convertidos em texto. Nomes inválidos, duplicados
  e gerenciados pelo chart geram erro de renderização.
- Mantida a versão upstream 0.40.25. Atualizados o schema nos índices, o
  mapa e a documentação. Helm lint e 24 testes passaram, incluindo o
  render de upgrade de 1.0.0 e a comparação de Service e PVC.
- Pendente verificar o formulário e o upgrade para 1.0.1 no NAS.

### 2026-12-21 — Catálogo para RAG local

- Integrados três commits de `origin/main` até `075f067e1` antes do envio.
  Após o rebase, os 19 testes passaram e o índice continuou em dia.

- Criados `stable/ollama-rag` e `stable/open-webui`, com formulários,
  serviços, PVC ou dataset e documentação de operação. O chart existente
  `stable/ollama` combina Ollama e WebUI e continua disponível com seu
  contrato original. A nova instalação usa volumes próprios.
- Ollama usa CPU por padrão até confirmar a alocação da GPU no NAS.
  Open WebUI usa ChromaDB, Ollama para embeddings e pode conectar a um
  Qdrant já instalado. A chave de sessão da WebUI persiste no volume
  por meio do entrypoint oficial ou vem de um Secret fornecido.
- Fixados digests das imagens oficiais e confirmados manifests linux/amd64.
  Os dois apps entraram em `APPS`, com confirmação conjunta das duas
  imagens do Ollama e verificação de digest. Atualizados os índices.
- Helm 3.14 passou lint e render com Kubernetes 1.29. Os 19 testes
  passaram, incluindo render dos quatro perfis, ChromaDB e Qdrant,
  nomes e vínculos de PVC em upgrade simulado e schema dos índices. O
  dry-run com rede confirmou as três imagens e os digests, e o índice
  geral está em dia. A execução e os testes de GPU, recuperação e upgrade real precisam
  ser feitos no TrueNAS conforme o TODO.

### 2026-12-18 — Qdrant instalável e rastreado

- Criado `stable/qdrant/1.0.0` para TrueNAS SCALE 24.04 com Qdrant 1.20.4.
  O formulário configura portas REST/dashboard (6333) e gRPC (6334), API key
  e chave somente leitura opcionais, telemetria desativada por padrão e PVCs
  separados para coleções e snapshots. O portal abre `/dashboard`.
- Incluído em `APPS` de `update_apps.py` acompanhando releases estáveis 1.x do
  GitHub, com confirmação da imagem `docker.io/qdrant/qdrant`, tag `v{version}`
  e atualização de digest. Índices, README e mapa atualizados.
- Validação: 15 testes Python passaram; Helm 3.14.4 aprovou lint e render com
  padrões, portas e tamanhos personalizados, API keys no Secret e rejeição de
  chaves iguais ou portas duplicadas. Em Docker isolado, `/livez` e `/readyz`
  responderam, `/dashboard` retornou 200, a API recusou acesso sem chave e
  aceitou criação com a chave de escrita, bloqueando escrita com a somente
  leitura; os dados foram gravados no volume montado. O dry-run real mostrou o
  chart em dia. Pendente publicar e validar a instalação no NAS.

### 2026-12-17 — Seletor de pastas do GitLab

- Os três campos Host Path do chart 1.0.2 usam o tipo nativo do TrueNAS
  em `questions.yaml` e no índice por app. Campos vazios mantêm os PVCs.
- Comparados o schema e o índice. Helm validou PVCs com campos vazios e
  montagem dos três diretórios com token fictício no formato atualizado.
  Falta confirmar o seletor na interface do NAS.

### 2026-12-17 — Formato do token do GitLab Runner

- Chart 1.0.2 aceita segmentos separados por pontos nos tokens `glrt-`.
  Índices e link do mapa atualizados. Helm lint e render com tokens
  fictícios confirmaram ambos os formatos e rejeitaram segmentos vazios.
  Falta publicar e registrar um runner no NAS.

### 2026-12-17 — Portal web do GitLab

- Chart 1.0.1 usa `questions.yaml` e `templates/portal.yaml` para criar o
  botão Web Portal apontando para a External URL. Sincronizado o schema
  de `app_versions.json`.
- Helm lint e render passaram para IP do NAS com porta 33080, proxy HTTPS
  e IPv6. Pendente publicar e confirmar o botão no TrueNAS.

### 2026-12-17 — Rede do GitLab

- A versão local 1.0.1 inclui entradas para múltiplas interfaces SCALE com
  DHCP ou IP estático e rotas opcionais. Helm usa a saída do normalizador
  TrueNAS para criar as definições Multus do servidor. Runners seguem na
  rede padrão do cluster.
- Formulário e índice permitem configurar as portas publicadas HTTP e SSH
  e, separadamente, a porta anunciada para clone SSH. Acesso direto pelo
  IP adicional usa as portas 80 e 22 do contêiner.
- Helm lint e render validaram duas interfaces, portas 33080 e 33022,
  três Host Paths e dois runners; o render padrão não cria interfaces.
  Pendente publicar e validar a conectividade no TrueNAS.

### 2026-12-17 — Host Paths do GitLab

- Chart 1.0.1 expõe caminhos opcionais para configuração, dados e logs
  no formulário. Cada campo vazio usa PVC. Caminhos preenchidos montam
  diretórios existentes e devem ser distintos, sob `/mnt/<pool>/`.
- Deployment e índice do app atualizados. O template de armazenamento mantém
  os PVCs existentes ao trocar o destino. A escolha de Host Path monta o
  diretório em uso e não copia dados. Documentados backup, desativação da
  instância antiga e revisão da versão antes de reutilizar o banco.
- Helm lint e renders passaram com PVCs, modo misto, todos os Host Paths e
  dois runners. Pendente publicar e testar a reutilização no NAS.

### 2026-12-17 — GitLab CE com runners DinD

- Sincronizada a main por fast-forward até `7d349896c`.
- Criado `stable/gitlab/1.0.0` com GitLab CE, três PVCs e serviço HTTP/SSH.
  O formulário expõe URL externa, portas e `runners.replicas` (padrão zero).
  Com token `glrt-` e uma ou mais réplicas, o StatefulSet sobe um Runner e um
  daemon DinD por réplica. O socket é local ao pod e o estado do runner
  fica em PVC. O cache Docker é temporário.
- `update_apps.py` confirma imagens e digests. GitLab e Runner usam a mesma
  versão 19.7.x para respeitar os saltos de upgrade. A imagem DinD consulta
  sua própria série de patch 29.10.x. Atualizados índices, README e mapa.
- Helm lint e renders para 0, 1 e 3 runners passaram. Confirmada a rejeição
  de token ausente com runners ligados. Dez testes Python passaram. O dry-run
  real confirmou as imagens já atualizadas. Em Docker local isolado, GitLab
  retornou prontidão e gerou a credencial inicial, o binário do Runner exibiu
  19.7.0 e o DinD respondeu pelo socket. Falta testar o chart e uma pipeline
  de ponta a ponta no TrueNAS.

### 2026-12-16 — Portal web do Rundeck

- Chart 1.0.3 declara o portal aberto no formulário e no índice do app.
  O ConfigMap fornece protocolo, host e porta ao middleware do TrueNAS.
- Helm lint e renders validaram IP padrão, porta personalizada, HTTPS com
  e sem porta explícita e URL IPv6. Falta publicar e verificar o botão no NAS.

### 2026-12-16 — Diagnóstico da senha do Rundeck

- Chart 1.0.2 adiciona a validação ao campo Admin password e distingue
  senha ausente de senha inválida no Helm. O erro do 1.0.1 não diferenciava
  essas causas. Formulário e índices sincronizados.
- Helm lint e renders confirmaram senha válida, ausente e fora do formato.
  Pendente publicar e validar o envio do formulário no TrueNAS.

### 2026-12-16 — URL padrão do Rundeck

- Chart 1.0.1 torna External URL opcional. O Deployment usa o IP primário
  do nó (`status.hostIP`) e a porta do serviço para a URL IPv4 por HTTP.
  URLs explícitas continuam disponíveis para proxy, IPv6 ou outra interface.
- Sincronizados formulário e índices. Helm lint e render testaram a porta
  padrão, uma porta personalizada, URL explícita e rejeição de URL inválida.
- Pendente publicar e validar no TrueNAS. A expansão do IP ocorre no cluster.

### 2026-12-16 — Rundeck Community

- Criado `stable/rundeck/1.0.0` para SCALE 24.04, com URL externa e senha
  de administrador definidas no formulário. Instância única com H2 e PVCs
  separados para dados, projetos e logs. Processo roda com UID/GID 1000.
- Incluído em `APPS` de `update_apps.py` com tags numéricas 6.x da imagem oficial,
  confirmação de publicação e acompanhamento de digest. Atualizados os índices,
  README e mapa.
- Helm lint e render confirmaram serviço, credencial e três volumes.
  O contêiner local isolado permitiu login, respondeu à API e criou o banco
  no volume. Nove testes Python passaram e o dry-run confirmou a tag e o
  digest atuais. Pendente validar instalação e reinício no TrueNAS.

### 2026-12-16 — Controles IPv4 e IPv6 do Cloudflare DDNS

- Chart 10.1.5 adiciona os controles IPv4 (ligado) e IPv6 (desligado) ao
  formulário e ao índice por app. Configurações manuais no contêiner principal
  prevalecem por variável. O template evita duplicidade no Secret.
- Mantidos a imagem e o appVersion 3.0.0.4856. Atualizado o índice geral.
- Helm lint e renders no contexto SCALE passaram com padrões, opções
  invertidas, dois valores manuais, um valor manual e o mapa Helm de env.
  Pendente publicação e validação no NAS.

### 2026-12-16 — Sincronização dos remotos

- Avançada a `main` por fast-forward até `origin/main` em `57759419f`.
  O índice passou a listar Cloudflare DDNS 10.1.4.
- Comparado `Flangvik/main` em `287447e46`. Nove charts atuais são idênticos
  aos nossos e o Jackett de origin está mais novo. `v3DJG6GL/main` em
  `48a64cc30` já é ancestral da main. Não houve mudanças úteis para importar.
- Os nove testes Python passaram e `build_catalog.py --dry-run` confirmou
  o índice em dia. Preservadas as alterações locais em AGENTS, TODO e memória.

### 2026-12-10 — Inicialização do Cloudflare DDNS

- Reproduzido no Docker o erro de `/start.sh` com o digest `d8500f22…` do
  chart 10.1.0. O script aponta para `/command/with-contenv`, indisponível na
  imagem. O digest `f3a11c7e…` do chart 10.1.1 usa `/usr/bin/env bash` e
  inicia pelo entrypoint original com UID/GID 0. Validação local sem rede nem
  credenciais. Falta confirmar a imagem efetivamente implantada no NAS.

### 2026-12-10 — Lista de pendências

- Incorporadas no `AGENTS.md` as regras de consulta e manutenção do `TODO.md`.
  Criada a lista com validações pendentes de Harbor, Immich v3 e Kasm.
  Conferidos os links locais e o diff.

### 2026-12-10 — Integração dos remotos

- `main` avançou por fast-forward até `origin/main` em `feeef9ae2`.
  O índice foi regenerado e, comparado ao remoto, a única diferença na
  seção stable é a atualização local do Cloudflare DDNS.
- `Flangvik/main` em `7a9d437b9` tem atualizações para oito apps, mas seus
  charts mais recentes são idênticos aos nossos. `v3DJG6GL/main` em
  `48a64cc30` já é ancestral de `main`. Nenhuma integração adicional necessária.

### 2026-12-10 — Cloudflare DDNS

- `stable/cloudflareddns/10.1.1` mantém a versão 3.0.0.4856 e atualiza o
  digest a partir do mesmo registro. Índices atualizados com `update_apps.py`.
- A lista `APPS` acompanha tags numéricas de quatro partes na série 3.x
  e também detecta republicações da mesma tag por digest.
- 9 testes Python passaram. Helm lint e render em contexto SCALE confirmaram
  o digest do índice OCI, que inclui amd64 e arm64. O dry-run com rede
  confirmou que o chart já está em dia e não propôs nova versão.
- Pendentes a publicação e a atualização no TrueNAS. Instalações de outros
  catálogos não recebem o chart desta lista.

### 2026-12-04 — Instruções e mapa do catálogo

- Adaptado o modelo WEB em `AGENTS.md` e criado `MAP.md` na raiz.
  As instruções diferenciam a memória do trabalho, o mapa operacional e o guia
  de automação. O mapa localiza charts, formulários, índices e workflows.
- Conferidos os links locais, os pontos de entrada dos scripts e os gatilhos
  dos workflows. Alterações de documentação pendentes de commit.

### 2026-12-04 — Sincronização de main

- Avançada a branch local até `a854b5755` por fast-forward. O índice local
  anterior ficou guardado em um stash e foi regenerado sobre o índice remoto.
  A comparação JSON confirmou que a única diferença é a entrada do Harbor.
  As alterações locais seguem pendentes de commit.

### 2026-12-04 — Harbor instalável e rastreado

- Criado `stable/harbor/1.0.0` com o chart oficial 1.19.4 empacotado. Formulário
  expõe URL, credenciais, NodePort HTTP 30080 e caminho de imagens. Host Path
  usa PV estático retido, diretório existente e acesso de escrita para UID/GID
  10000. Sem caminho, o PVC usa OpenEBS. O modo Host Path destina-se a um nó.
- `update_apps.py --dry-run --apps harbor` verifica releases de
  `goharbor/harbor-helm`. Para atualização, o workflow baixa o pacote com Helm
  3.14.4, renderiza para Kubernetes 1.29 e confirma todas as imagens antes de
  gravar a versão. Alinhados os índices e o README.
- Helm lint e renders com PVC e Host Path passaram. Verificados o vínculo
  PV/PVC e o volume do registry. Os 9 testes Python passaram. A consulta real
  confirmou 1.19.4 e a simulação de upgrade a partir de 1.19.3 em cópia
  temporária confirmou substituição do pacote e preservação do armazenamento.
- Pendente publicar e testar no TrueNAS, incluindo login e push/pull de imagem
  no volume escolhido. O Harbor de outro catálogo permanece uma instalação separada.

### 2026-12-04 — Harbor na lista de automação

- Entrada adicionada em Pending automation no README. Conferidos o inventário
  de charts, a lista de `update_apps.py` e o diff. Falta definir se será criado
  um chart para SCALE 24.04 ou se a instalação TrueNAS existente será gerenciada
  no ambiente de origem.

### 2026-11-26 — Falha podSpec na instalação do Immich v3

- Reproduzido no Helm o erro do SCALE 24.04.2.5 com `workload.enable_ml` e
  `workload.mlImageType` vindos do formulário 1.0.0. O helper de espera
  trata cada entrada de `workload` como um objeto de pod.
- Chart 1.0.1 move as opções para `immich` em `questions.yaml` e no schema
  de `app_versions.json`. O template também aceita os campos antigos,
  movendo-os antes do loader. Índices atualizados, appVersion segue 3.4.2.
- Helm lint e renders SCALE passaram com valores padrão, formulário antigo,
  ML desativado e CUDA. Verificados os dois waits e a seleção de ML.
  Os 9 testes Python passaram. Pendente publicar e repetir no NAS.

### 2026-11-26 — Immich v3 ausente da busca

- Confirmado no índice público da branch main que `stable/immich-v3` aponta
  para chart 1.0.0 e que seus metadados públicos marcam a versão como suportada
  e saudável. Corrigida a URL de setup no README, que apontava para o fork
  Flangvik. No NAS, verificar URL, branch main e train stable e atualizar o
  catálogo. Se persistir, verificar o resultado do job de sincronização.

### 2026-11-26 — Status do workflow no README

- Badge Daily App Updates adicionado abaixo do título. Conferidos o caminho
  de `.github/workflows/weekly-update.yaml` e o diff.

### 2026-11-26 — Chart separado para Immich 3

- Criado `stable/immich-v3/1.0.0` a partir do chart 15.22.4. Preservados
  os init containers corrigidos e trocado também o domínio da imagem Alpine
  usada para aguardar a API. Os volumes de mídia agora montam sob `/data`.
- CloudNativePG mantém PostgreSQL 16 e cria `vchord` (com `vector`), `cube`
  e `earthdistance` no banco novo. Usa a imagem CNPG da TensorChord com
  VectorChord 0.4.3, digest verificado e `vchord.so` em preload.
- CPU e CUDA usam imagens 3.4.2 confirmadas. OpenVINO foi omitido porque a
  imagem de 3.4.2 não foi publicada: https://github.com/immich-app/immich/issues/33470.
- Pontos de entrada: `catalog.json`, `stable/immich-v3/app_versions.json`,
  formulário `questions.yaml` e `python3 update_apps.py --dry-run --apps immich-v3`.
- Validação: 9 testes passaram. Helm 3.14.4 executou lint e renderizou o
  chart com namespace `ix-immich-v3` e contexto SCALE simulado. Confirmados
  os manifests do Cluster CNPG, imagens, porta e caminhos de mídia.
  Em Docker descartável, a API retornou `{"res":"pong"}` com PostgreSQL
  VectorChord e Redis. A consulta real do atualizador confirmou 3.4.2.
- README principal documenta pré-requisitos, instalação separada e simulação de atualização.
- Pendente publicar o catálogo e testar no TrueNAS, incluindo o operador CNPG,
  os PVCs, os workers, ML e um upload de teste. A migração de dados da v2 deve
  ser tratada separadamente.

### 2026-11-26 — Correção do deploy do Immich

- No SCALE 24.04.2.5, PostgreSQL e Redis rodavam, mas o init do servidor
  falhava com `ImagePullBackOff` ao buscar o digest antigo de `db-wait-postgres`.
  A troca manual dos dois init containers funcionou segundo o usuário.
- Criado chart 15.22.4 a partir do 15.22.3. Os blocos `postgresClientImage`
  e `redisClientImage` em `ix_values.yaml` apontam para os digests v1.1.0
  verificados no registro novo para linux/amd64. Dependências empacotadas
  foram mantidas. O atualizador copia esses overrides nas versões seguintes.
- Regenerados `stable/immich/app_versions.json` e `catalog.json`.
  Helm 3.14.4 renderizou com Kubernetes 1.29 e os valores do chart.
  Confirmadas as duas imagens novas e a presença do recurso CNPG Cluster.
  O render local usou namespace sem prefixo ix, reservado pelo chart ao SCALE.
- Pendente publicação e validação do upgrade pelo catálogo no TrueNAS.

### 2026-11-26 — README dos apps acompanhados

- A tabela em `README.md` lista AdGuard Home, Cloudflared, Jellyfin e Navidrome
  com os registries usados em `update_apps.py`. Também documenta a confirmação das
  imagens e os limites de versão de AdGuard Home e Jellyfin.
- Conferidos os repositórios e filtros com o atualizador e verificado o diff.

### 2026-11-26 — Serviços Running da captura do TrueNAS

- `update_apps.py` segue as releases estáveis e mantém os repositórios de imagem
  dos charts de AdGuard Home, Cloudflared, Jellyfin e Navidrome. A instância
  `cloudflared-tun` aparece como TrueCharts e o chart correspondente é
  `stable/cloudflared`. A captura não confirma a origem exata da instância.
- AdGuard Home acompanha 0.x. Jellyfin acompanha 10.x devido às mudanças no banco
  ao migrar para 12.0: https://github.com/jellyfin/jellyfin/releases/tag/v12.0.
- Plex e qBittorrent consultam tags numéricas do GHCR, mantendo as imagens
  `home-operations`. Commits 947192b96 e 1bc1f8980 mostram atualizações reais
  dos respectivos charts. Falhas de consulta do manifesto agora bloqueiam
  esses dois charts e os quatro novos. O bloco principal `image` é editado
  pelo nome, mantendo imagens auxiliares.
- Kasm ficou pendente. O chart roda `kasmweb/workspaces` com `/opt` persistente
  e a troca de tag não foi validada como migração de uma instalação existente.
  Referência: https://docs.kasm.com/docs/latest/how-to/upgrade/single-server-upgrade.
- `cloudflareddns-github`, MinIO, NTP e a instância do qBittorrent aparecem
  como TrueNAS na captura. O fluxo desse catálogo não atualiza essas instalações.
  Para avaliar automação nelas, faltam os charts ou imagens efetivamente em uso
  e acesso ao ambiente. A revisão de qBittorrent cobre `stable/qbittorrent`.
- Validação: 9 testes e `git -c core.whitespace=cr-at-eol diff --check` passaram.
  Em dry-run com rede, foram confirmadas as imagens candidatas a AdGuard Home
  0.107.80, Cloudflared 2026.11.2, Jellyfin 10.11.11 e Navidrome 0.64.2.
  Plex 1.43.5.11079 e qBittorrent 5.3.1 já estavam em dia no catálogo e seus
  manifestos atuais foram confirmados diretamente no GHCR.
- Alteração local no fluxo existente. Pendente publicação e validação no NAS.

### 2026-11-26 — Nome do arquivo de memória

- Padronizada a extensão para `.md` e atualizado o link em `AGENTS.md`.
- Verificados o nome do arquivo e o destino do link.

### 2026-11-26 — Organização da documentação

- Retirada do guia a seção específica do Immich. Na lista `APPS` de
  `update_apps.py`, cada item de `additional_images` recebe `key` (bloco de
  primeiro nível em `ix_values.yaml`), `image_repo` e `tag_format`. Para o
  Immich, procure por `image`, `mlImage`, `mlCudaImage` e `mlOpenvinoImage`.
- Alteração documental verificada com `git -c core.whitespace=cr-at-eol diff --check`.

### 2026-11-26 — Automação do Immich

- `MEMORY.MD` não existia na árvore de trabalho; criado conforme `AGENTS.md`.
- Consultados `AI_UPDATE_GUIDE.md`, atualizador, workflow e chart
  `stable/immich/15.22.2` (appVersion 2.4.1).
- Adicionado Immich a `APPS`, com releases de `immich-app/immich` e imagens oficiais
  `ghcr.io/immich-app/immich-server` e `immich-machine-learning`.
- Adicionados `additional_images` e edição explícita dos blocos YAML. As quatro
  imagens precisam estar disponíveis; consulta inconclusiva também impede a
  atualização multi-imagem. Digests são resolvidos individualmente, mantendo o
  fallback existente para tag quando indisponíveis. Validação dos blocos ocorre
  antes de copiar o chart, evitando versão parcial por configuração inválida.
- Adicionado filtro opcional `version_major`, com paginação de releases e exclusão
  de drafts/prereleases. Immich fica em 2.x devido à remoção do pgvecto.rs em v3:
  https://immich.app/blog/v3-migration.
- Pontos de entrada: `python3 update_apps.py` (workflow diário) e
  `python3 update_apps.py --dry-run --apps immich` (simulação específica).
- Documentados comportamento e limite no `README.md` e `AI_UPDATE_GUIDE.md`.
- Verificações: 8 testes passaram com `python3 -m unittest discover -s tests -v`:
  sincronização das imagens, preservação do chart original e dependências,
  imagens ausentes/consulta inconclusiva, dry-run, bloco inválido, comportamento
  de imagem única, paginação e filtro estável por major.
- Simulação real: sandbox inicialmente bloqueou DNS; repetição com permissão de
  rede passou, identificando **2.4.1 -> 2.7.5** e confirmando as quatro imagens.
- `git -c core.whitespace=cr-at-eol diff --check` passou; CRLF preexistente
  preservado nos arquivos editados. Helm não está instalado; não houve teste de
  execução no TrueNAS. Nenhum chart ou índice foi gerado no repositório.
- Pendências: publicar as alterações para ativar no workflow remoto; validar
  instalação no TrueNAS. Para Immich 3, migrar banco para extensão suportada e
  validar o chart antes de alterar `version_major`.
- `AGENTS.md` já estava não rastreado antes da tarefa e foi preservado.


## Anime Organizer — análise persistente e retomada

- `organizer.py` grava fingerprint, parâmetros do probe, SHA-256 e
  evidência na tabela `file_analysis` após cada vídeo avulso elegível.
  O cache é compartilhado com TESTE, que segue isolando aprovações e
  previsões no SQLite temporário. Hashes iguais formam grupos consultáveis.
- `app.py` publica `/api/tasks/history` e `/api/analysis`.
  A tarefa interrompida volta à fila com o mesmo ID e usa os resultados
  persistidos. O progresso volta a enumerar as origens e mostra caminhos
  relativos. A duração de execuções antigas sem término registrado
  permanece em branco.
- O teste de aplicação simulou interrupção com um vídeo já persistido,
  confirmou reaproveitamento em TESTE e em operação, consulta de duplicados,
  destino após aprovação e invalidação depois de alterar um vídeo.
  A suíte local executou 23 testes e deixou dois casos FFmpeg para o
  contêiner da CI. No Chrome, foram verificados caminhos relativos, horas
  e busca de execuções e hashes.
- A tag `anime-organizer-v0.2.7` no Charts-Extras (commit `07adbb8`)
  passou no job OCI com FFmpeg. Validado linux/amd64 no GHCR. A cópia
  feita com Docker local no Harbor confirmou o mesmo digest
  `sha256:1b31b89fa9adcfb16cf5b2b4464ec1d8b7e1a95ae74507167d5558b7abc3a225`.
  O chart 0.2.9 fixa esse digest. Helm lint e os 76 testes do catálogo passaram.
- Homologação no TrueNAS segue pendente. Preservar o PVC ou dataset de
  Data. A versão anterior ao cache não persistiu os hashes da varredura
  em andamento.

## Anime Organizer — cópias manuais na biblioteca

- O campo de destino antigo consultava apenas cópias registradas em
  `files`. O inventário persistente agora registra SHA-256 sob demanda
  para confirmar cópias manuais pelo conteúdo, inclusive renomeadas.
  Candidatos são filtrados por tamanho e amostras de início e fim.
- O TESTE identifica a cópia pelo caminho relativo e pode pular FFmpeg e
  OCR se o vídeo for idêntico e não houver legendas externas. Os hashes
  persistidos pela versão anterior são reaproveitados. A primeira leitura
  integral dos vídeos ainda necessários depende da vazão do armazenamento.
- Validados em teste uma cópia manual renomeada, um candidato diferente
  com o mesmo tamanho e a remoção posterior da cópia encontrada. A suíte
  local passou 24 casos e deixou dois FFmpeg para a CI. O Chrome exibiu
  o caminho de uma cópia manual no painel. Falta medir tempo no NAS.
- Chart 0.2.10 vincula Charts-Extras `1dee12a`, tag `anime-organizer-v0.2.8`.
  O digest OCI linux/amd64 foi validado pela CI, com FFmpeg. O Harbor recebeu
  cópia via Docker local e retornou o mesmo digest. Helm lint e os 76 testes
  do catálogo passaram.

## Anime Organizer — threads configuráveis no painel

- O site usa `/api/scan/settings` para salvar de 1 a 16 threads no
  SQLite de Data, com padrão 2. A tarefa captura o valor ao iniciar,
  inclusive em TESTE. O progresso mostra o limite da varredura atual.
- O pool limita a preparação concorrente de arquivos. O coordenador
  aplica decisões e cópias na ordem de varredura. O cache persistente
  continua disponível na retomada após a troca do pod.
- Em teste, dois probes se encontraram em uma barreira, comprovando a
  sobreposição. Também foram verificados o valor padrão, os limites,
  a autenticação e a configuração após reabrir o SQLite. A suíte local
  executou 25 casos e deixou dois casos FFmpeg para a CI. No Chrome,
  foi verificado o salvamento de 16 e a persistência ao recarregar.
- Uma varredura descartável com 16 threads concluiu 16 probes simultâneos
  e gravou os 16 hashes sem copiar mídia. A CI validou FFmpeg e linux/amd64
  para a tag `anime-organizer-v0.2.9` em `1004bf9`. A imagem fixada
  no chart 0.2.11 teve o mesmo digest confirmado no Harbor após espelho
  pelo Docker local. Helm lint e os 76 testes do catálogo passaram.
  A vazão com mídia real no TrueNAS segue pendente.

## Anime Organizer — mudança do modo TESTE pelo painel

- O endpoint autenticado `POST /api/scan/test-mode` grava o modo no
  SQLite de Data. A configuração do chart segue como valor inicial
  e preserva a política anterior até a primeira mudança no painel.
- O modo é verificado ao reivindicar tarefas e antes de publicar cópias
  e exportações. Ativar TESTE converte varreduras operacionais em fila
  e descarta exportações pendentes. A troca é rejeitada durante a
  operação real, e simulações iniciadas conservam seu modo.
- No chart 0.2.12, biblioteca e exportação são graváveis no pod para
  permitir a troca. O app aplica os bloqueios durante TESTE. As
  origens continuam somente leitura.
- A suíte local executou 26 testes e deixou dois FFmpeg para a CI.
  A API foi validada em troca de modo, persistência, autenticação
  e proteção de tarefas ativas. O Chrome confirmou cancelamento,
  confirmação, recarga e reativação do TESTE.
- Em dataset sintético, o modo operacional permitiu uma cópia e uma
  exportação, e sua reativação bloqueou ambas. A imagem amd64 foi
  publicada pela tag `anime-organizer-v0.2.10` em `81e9a32` e espelhada
  no Harbor com digest idêntico. Helm lint e os 77 testes do catálogo
  passaram. A homologação do upgrade no NAS segue pendente.

## Anime Organizer — aba Configuração

- A aba que continha metadados passa a se chamar Configuração.
  Em `anime_organizer/index.html`, a seção Varredura reúne TESTE e
  threads junto de fontes de metadados e regras aprendidas.
- A suíte local executou 26 testes com dois casos FFmpeg reservados ao
  contêiner. No Chrome em tela de 390 px, foram verificados a navegação,
  a presença de AniDB e do campo de threads, e a mudança do modo TESTE.
- Imagem amd64 validada pelo workflow com FFmpeg para a tag
  `anime-organizer-v0.2.11` em `ade5731`. O chart 0.2.13 fixa o
  digest confirmado no GHCR e no Harbor. Helm lint e os 77 testes
  do catálogo passaram.

## Anime Organizer — falhas parciais no painel

- Uma captura do NAS mostrava HTTP 500 em uma chamada do painel, com
  progresso e histórico disponíveis. A rota e a exceção do servidor
  não eram identificáveis na captura.
- O painel agora consulta status antes das listas, mantém os controles
  disponíveis quando uma lista falha e indica rota e status para
  respostas sem JSON. Validado no Chrome com HTTP 500 em texto
  injetado no inventário. A API de TESTE continuou funcional.
- O pool limita o número de análises simultâneas. SQLite usa conexões
  individuais e apura a concorrência de escrita por transação. A
  mudança no painel não altera a concorrência ou o acesso ao banco.
- O chart 0.2.14 fixa a imagem linux/amd64 do Charts-Extras `9537ea4`
  publicada pela tag `anime-organizer-v0.2.12`, com o mesmo digest
  confirmado no Harbor. Helm lint e os 77 testes do catálogo passaram.

## Anime Organizer — contenção no SQLite

- Logs do NAS confirmaram `database is locked` nas leituras de
  classificação, simulação e aprovações. Os logs identificam as
  consultas afetadas, sem identificar o processo que manteve o lock.
- A inicialização ativa WAL no SQLite persistente. A API responde 503
  em JSON quando expira a espera por SQLITE_BUSY ou SQLITE_LOCKED.
  O chart continua com réplica única e estratégia Recreate.
- Reproduzida contenção entre conexões. As três rotas retornaram 200
  com transação exclusiva aberta em WAL, e um erro real de disputa de
  escrita foi convertido em 503. A suíte local passou 28 testes e
  deixou dois testes FFmpeg para a CI. Falta validar no NAS.
- Chart 0.2.15 vincula `anime-organizer-v0.2.13` (`3c8a6ac`).
  A CI validou amd64 e FFmpeg. O espelho no Harbor tem o mesmo
  digest do GHCR. Helm lint e os 77 testes do catálogo passaram.

## Anime Organizer — retentativas e fila de análises

- SQL de análise e classificação de downloads usa até três tentativas
  com intervalo de três segundos em SQLITE_BUSY/LOCKED. Cada tentativa
  começa em conexão própria após o encerramento da anterior.
- Resultados de análise que esgotam suas tentativas são gravados
  atomicamente no Data como `pending-analysis/<identidade>/<sha256>.json`.
  O worker drena em baixa prioridade, valida fingerprint e evita
  sobrescrever uma análise mais recente. A análise também pode ser
  reaproveitada diretamente do arquivo pendente. Cópias, exportações
  e aprovações com efeitos externos não têm replay automático.
- A suíte simulou um bloqueio SQLite real, confirmou as duas esperas,
  verificou persistência e reaproveitamento após reabrir o organizador
  e confirmou propagação da falha se o armazenamento da fila falhar.
- Dois arquivos com o mesmo SHA foram preservados e importados através
  de diretórios distintos. A CI amd64 com FFmpeg validou a tag
  `anime-organizer-v0.2.15` (`59ba301`), e o Harbor confirmou o digest
  do GHCR. Helm lint e os 77 testes do catálogo passaram.

## Anime Organizer — gravadora única

- No servidor, `writer_service` serializa gravações SQLite em uma thread
  compartilhada. Threads de mídia consultam o banco e publicam análises
  em Data sem aguardar o commit. A gravadora importa o resultado, retém
  arquivos pendentes sob contenção e aplica finalizações em ordem.
- A fila em memória inclui alterações de inventário, classificação,
  tarefas e controles da API. Relatórios aguardam a barreira de commits.
  Aprovações e exportações conservam suas transações e seguem sem replay.
- Testada a gravação com a thread gravadora bloqueada. Quatro threads
  analisaram seis vídeos, persistiram a fila e retomaram os commits após
  liberar a gravadora. A suíte local executou 30 testes e deixou os dois
  testes de FFmpeg para o contêiner.
- Chart 0.2.17 vincula a tag `anime-organizer-v0.2.16` (`843e773`).
  CI amd64 com FFmpeg, Helm lint e 77 testes do catálogo passaram.
  GHCR e Harbor retornaram o mesmo digest. Falta medir vazão no NAS.

## Anime Organizer — checkpoint de varredura TESTE

- Antes, a retomada restaurava o ID e o cache de mídia, mas recriava o
  SQLite temporário e percorria todos os caminhos para reconstruir o
  relatório. O TESTE agora guarda inventário e resultados em
  `test-checkpoints/<id>` no Data. Na retomada, compara metadados dos
  itens concluídos e prepara apenas pendentes, novos ou modificados.
- A telemetria mostra retomados e estima o restante pela taxa dos
  processados nesta tentativa. Um TESTE antigo reutiliza o cache de
  SHA existente, mas só passa a ter checkpoints após rodar na versão nova.
- A suíte simulou interrupção, mudança de um vídeo e retomada. Confirmou
  que o inventário não foi refeito, o item intacto não passou pelo
  scanner e o relatório preservou os resultados. Passaram 31 casos
  locais, com dois casos FFmpeg reservados à imagem.
- Chart 0.2.18 vincula `anime-organizer-v0.2.17` (`71d33bb`).
  CI amd64 com FFmpeg, Helm lint e os 77 testes do catálogo passaram.
  GHCR e Harbor retornaram o mesmo digest. Falta medir a retomada no NAS.

## Anime Organizer — SHA-256 sob demanda

- A análise usa fingerprint e amostras de até 64 KiB no início, meio e
  fim. A leitura integral só ocorre quando há candidato compatível para
  confirmar a identidade na biblioteca ou durante a cópia.
- O SQLite guarda hash de amostra separado do SHA-256 completo, e
  preserva hashes legados quando o fingerprint coincide. O painel
  exibe a amostra separadamente e filtra duplicados pelo hash completo.
- A cópia calcula SHA-256 na única leitura da origem. O destino
  temporário continua sendo verificado quando a opção está ativa.
- Testado que a varredura sem candidatos não calcula o hash integral,
  que amostras iguais com diferente conteúdo não confirmam duplicata
  e que a verificação de cópia só relê o destino. A suíte local
  passou 32 casos e deixou dois testes FFmpeg para a imagem.
- Chart 0.2.19 vincula a tag `anime-organizer-v0.2.18` (`81ff5b4`).
  CI amd64 com FFmpeg e 77 testes do catálogo passaram. O GHCR e
  o Harbor retornaram o mesmo digest. A vazão no NAS segue pendente.

## Anime Organizer — confirmação integral opcional em TESTE

- As capturas mostram vídeos com SHA-256 igual na biblioteca. No
  caminho anterior, um candidato por amostra ainda podia gerar
  leitura integral de origem e biblioteca. A ausência de medição
  no NAS impede atribuir toda a demora a esse caminho.
- O padrão agora registra candidatos por amostra em revisão em
  TESTE. Hashes completos em cache confirmam sem releitura. O controle
  de confirmação integral fica em Configuração → Varredura. A
  checagem operacional segue exigindo identidade integral.
- Testado que uma cópia manual compatível aparece como candidata sem
  SHA ou probe, que a opção salva confirma a cópia e que a próxima
  execução reaproveita os hashes. A suíte local passou 33 casos e
  reservou dois testes FFmpeg para a imagem de CI.
- Chart 0.2.20 vincula `anime-organizer-v0.2.19` (`147a9d7`).
  Chrome validou a distinção do candidato e o controle persistente.
  CI amd64 com FFmpeg, Helm lint e 77 testes do catálogo passaram.
  O mesmo digest foi confirmado no GHCR e no Harbor.

## Anime Organizer — pastas ignoradas

- O painel permite cadastrar nomes em Configuração → Varredura, um
  por linha. O scanner poda a travessia das origens em TESTE e em
  operação, incluindo subpastas, na próxima varredura ou retomada.
  O inventário da biblioteca não usa a lista.
- Validado com arquivos sintéticos nos dois modos, incluindo caixa
  diferente, nomes parecidos, inventário da biblioteca e limpeza da
  lista. A API e o Chrome confirmaram que a lista persiste. A validação
  amd64 com FFmpeg passou para a tag `anime-organizer-v0.2.20`
  (`a007a58`). O chart 0.2.21 fixa o digest confirmado no GHCR e no
  Harbor. Helm lint e os 77 testes do catálogo passaram.

## Anime Organizer — cancelamento de tarefas pendentes

- A fila do site permite cancelar tarefas que ainda estão em estado
  queued. A API autenticada e a seleção da próxima tarefa usam a mesma
  gravadora. A alteração condicional conserva o histórico e o último
  relatório de TESTE. Solicitações repetidas são idempotentes.
- Os testes cobrem autorização, cancelamento, busca no histórico,
  reenvio e a recusa de cancelar uma tarefa em execução. A suíte
  local passou 35 casos e reservou dois testes FFmpeg para a imagem.
- Chrome confirmou que uma tarefa cancelada sai da fila e fica no
  histórico. A imagem da tag `anime-organizer-v0.2.21` (`68c3830`)
  passou nos testes amd64 com FFmpeg e foi confirmada no GHCR e no
  Harbor. Helm lint e os 77 testes do catálogo passaram.

## Anime Organizer — correspondências de pastas via metadados

- A varredura lista pastas locais por nome exato, complemento ou
  Levenshtein superior a 90%. Sem igualdade ou complemento local,
  consulta as fontes habilitadas e compara os aliases retornados.
  As consultas por título e grupo são reutilizadas dentro da varredura.
- A revisão e o TESTE exibem pasta, similaridade, critério e fonte.
  Um candidato destacado pode preencher o título da sugestão, com
  prioridade para regras aprendidas. Empates e metadados ambíguos
  conservam a revisão manual. A escolha da pasta não modifica a temporada.
- Testado o caso AniDB simulado Shingeki no Kyojin para Attack on Titan
  (2013), nome exato local sem chamada externa, complemento e diferença
  de ano. A suíte local passou 36 casos e reservou dois FFmpeg para a CI.
- Chart 0.2.23 vincula a tag `anime-organizer-v0.2.22` (`fcfcaba`).
  CI amd64 com FFmpeg, Helm lint e 77 testes do catálogo passaram.
  O GHCR e o Harbor retornaram o mesmo digest.

## Anime Organizer — cache persistente e ordem de fontes

- Busca automática e manual consultam `metadata_lookup_cache` no
  SQLite de Data. A chave inclui provedor, título normalizado e tipo.
  Respostas com correspondência duram sete dias e respostas válidas
  vazias, seis horas. Falhas HTTP ou do provedor não são armazenadas.
- A varredura consulta somente as fontes habilitadas para séries ou
  filmes. A primeira fonte com uma pasta correspondente decide a
  sugestão. Se não houver pasta, o próximo provedor é consultado.
- Testes simulados confirmaram persistência após reabrir, inversão
  AniDB/AniList, configuração só AniList, fallback, expiração e distinção
  entre busca vazia e falha. A suíte local passou 38 casos e reservou
  dois testes FFmpeg para a imagem.
- O chart 0.2.24 vincula `anime-organizer-v0.2.23` (`677d2ab`).
  A CI validou amd64 com FFmpeg. GHCR e Harbor retornaram o mesmo
  digest. Helm lint e os 77 testes do catálogo passaram.

## Anime Organizer — prioridade para arquivos novos

- Arquivos sem candidato são analisados primeiro. A comparação
  integral de candidatos por amostra roda na etapa posterior, depois
  da barreira da gravadora. SHA-256 completos já conhecidos continuam
  aproveitados e o TESTE rápido conserva o modo por amostra.
- A varredura registra cópia idêntica já presente e não emite nova
  cópia. Arquivos com conteúdo diferente retornam ao fluxo normal.
- O teste sintético confirmou que a cópia nova já estava publicada no
  primeiro cálculo de SHA-256 integral do candidato. A suíte local
  passou 39 casos, com dois casos FFmpeg reservados para a imagem.
- O chart 0.2.25 vincula a tag `anime-organizer-v0.2.24` (`1835cbf`).
  CI amd64 com FFmpeg, Helm lint e 77 testes do catálogo passaram.
  GHCR e Harbor retornaram o mesmo digest.

## Anime Organizer — logs da biblioteca por varredura

- A aba Logs lista data, evento, varredura, anime, caminhos relativos,
  regra e extensão. O filtro padrão mostra apenas cópias novas. Eventos
  manuais e históricos sem ID ficam distintos. A aba também consulta
  duplicatas, conflitos e previsões do TESTE.
- `Organizer.approve` grava a associação ao task no mesmo commit
  que registra uma cópia. Eventos legados permanecem disponíveis
  sem vínculo inferido. O histórico abre o filtro da varredura.
- Testes sintéticos confirmaram isolamento de adições, duplicatas,
  varreduras e aprovações manuais. Chrome validou a tabela colorida,
  o atalho e a busca. A suíte local passou 40 casos, com dois de
  FFmpeg reservados à imagem.
- Chart 0.2.26 vincula a tag `anime-organizer-v0.2.25` (`af62733`).
  CI amd64 com FFmpeg, Helm lint e os 77 testes passaram. GHCR e
  Harbor retornaram o mesmo digest.

## Anime Organizer — status dos logs

- A aba Logs tem coluna e filtro de status. Novas varreduras registram
  pendências de análise, revisão e arquivos pulados. Adições,
  duplicatas, conflitos e previsões mantêm cores e filtros próprios.
  Substituído exige histórico explícito de sobrescrita. A política
  de cópia continua preservando arquivos existentes.
- Testada a filtragem de resultados reais sintéticos e o reconhecimento
  de um evento explícito de substituição. Chrome confirmou Novo e o
  filtro Substituído vazio sem sobrescrita. A suíte local passou 41
  casos, com dois casos FFmpeg reservados à imagem.
- Chart 0.2.27 vincula a tag `anime-organizer-v0.2.26` (`6776403`).
  CI amd64 com FFmpeg, Helm lint e os 77 testes do catálogo passaram.
  GHCR e Harbor retornaram o mesmo digest.

## Anime Organizer — Início com últimas adições

- Início lista as dez últimas cópias confirmadas, com anime, episódio,
  destino e data. A consulta usa apenas eventos organized do histórico.
  A aba Análise reúne varredura, progresso, fila, prévia e histórico.
- A API foi testada com mais de dez adições e eventos de outros tipos.
  Chrome confirmou a abertura em Início e a navegação para Análise.
  A suíte local passou 42 casos e reservou dois FFmpeg para o contêiner.
- Chart 0.2.28 vincula a tag `anime-organizer-v0.2.27` (`be031fb`).
  CI amd64 com FFmpeg, Helm lint e 77 testes do catálogo passaram.
  GHCR e Harbor retornaram o mesmo digest.

## Anime Organizer — amostras iguais e padrões observados

- TESTE rápido apresenta amostras iguais como **Já na biblioteca por
  amostra**, sem formulário de revisão. Operação real continua
  confirmando conteúdo integral antes de registrar a duplicata.
- Padrões observados persistem em Data e sugerem caminho e nome
  quando o episódio do par usa o mesmo número. O padrão reconhece
  pastas como `S14 - Best Wishes`. Regras explícitas têm prioridade
  e padrões do mesmo nível ambíguos não selecionam automaticamente.
- Testado Pokémon Best Wishes 036 presente e 037 novo. O TESTE
  sugeriu a pasta S14 e preservou o CRC do episódio novo. A API de
  revisão reaproveitou o padrão depois de reabrir o SQLite.
  A suíte local passou 43 casos, com dois FFmpeg para a CI.
- Chart 0.2.29 vincula a tag `anime-organizer-v0.2.28` (`266dcd2`).
  O digest amd64 passou pela CI com FFmpeg e foi validado no GHCR e
  Harbor. Helm lint e 77 testes do catálogo passaram.


## Anime Organizer — persistência da classificação no painel

- As APIs de simulação e downloads retornam a decisão manual de
  `content_decisions`. O seletor mostra a decisão imediatamente após
  salvar e mantém a seleção em edição durante a atualização.
- A varredura recalcula a prévia. Salvar **Deixar para revisão** remove
  a decisão manual. Nenhuma migração do SQLite é necessária.
- Chart 0.2.30 vincula a tag `anime-organizer-v0.2.29` (`adbdf95`).
  A suíte local passou 43 casos, com dois FFmpeg executados na CI.
  Chrome confirmou seleção, salvamento, recarga e remoção com dados
  sintéticos. A homologação no NAS segue pendente.
  Helm lint e os 77 testes do catálogo passaram. A imagem amd64
  apresentou o mesmo digest no GHCR e na cópia enviada ao Harbor.

## Anime Organizer — exclusões a partir da revisão

- O painel registra exclusões de arquivo e da pasta pai por origem e
  caminho em `content_decisions`. A enumeração pula a pasta inteira.
  Pendências correspondentes saem da aprovação e a decisão pode ser
  removida em **Inclusões e exclusões**. Os arquivos permanecem em disco.
- Cópias por SHA-256 ficam fora da revisão. O TESTE rápido também
  separa as correspondências por amostra, com a indicação correspondente.
- A suíte local passou 44 casos, com dois testes FFmpeg reservados à CI.
  Chrome confirmou exclusão de pasta, persistência após recarga e remoção.
  Chart 0.2.31 vincula a tag `anime-organizer-v0.2.30` (`5bc7277`).
  Uma varredura operacional sintética removeu da revisão um item cujo
  SHA-256 já estava presente, sem criar outra cópia. Helm lint e os 77
  testes do catálogo passaram. GHCR e Harbor têm o mesmo digest amd64.

## Anime Organizer — grupos de triagem

- A Triagem separa episódios e especiais de filmes e mantém itens
  ambíguos em Outros e indefinidos. A decisão manual precede as pistas
  do nome. A organização visual não aprova cópias.
- A API entrega o grupo nas aprovações, nos downloads e na simulação.
  O Chrome confirmou as seções de anime e filme no TESTE e na
  Central de Resolução. Os testes locais passaram 45 casos e
  reservaram dois de FFmpeg para a CI.
- O chart 0.2.32 usa a tag `anime-organizer-v0.2.31` (`33f4d0b`).
  Falta homologar no NAS.
  Helm lint e os 77 testes do catálogo passaram. GHCR e Harbor
  apresentaram o mesmo digest amd64.

## Anime Organizer — abas da Triagem

- Animes abre primeiro. Filmes, Outros e Inclusões e exclusões
  têm painéis independentes. Atualizar os dados mantém a aba aberta.
- Chrome validou abertura em Animes, isolamento visual, alternância e
  atualização no TESTE e na Central de Resolução. 45 testes locais
  passaram e dois casos FFmpeg foram reservados para a CI.
- Chart 0.2.33 usa `anime-organizer-v0.2.32` (`b2508f1`).
  A homologação no NAS segue pendente.
  Helm lint e os 77 testes do catálogo passaram. A imagem amd64
  foi confirmada com o mesmo digest no GHCR e no Harbor.

## Anime Organizer — gestão e aplicação das regras

- Configuração lista regras ensinadas e padrões observados, com destino
  e evidência. Sugestões conflitantes não são ativadas. A edição permite
  mapear temporada e pasta. Exclusões persistem em `deleted_rules`.
- A fila `apply_rule` aplica a regra ativa às pendências compatíveis,
  respeitando TESTE, confirmação de legenda e conflitos de destino.
  Arquivos ainda não analisados entram pela varredura normal.
- A suíte local passou 46 casos, com dois de FFmpeg reservados para CI.
  Chrome confirmou a exibição, ativação em lote e exclusão. O teste de
  integração confirmou o mapeamento S01 → Season 01 e a supressão da
  regra após nova varredura e reabertura do SQLite.
- Chart 0.2.34 usa a tag `anime-organizer-v0.2.33` (`badebd9`).
  Falta homologar no NAS.
  Helm lint e os 77 testes do catálogo passaram. A CI amd64 com FFmpeg
  passou e GHCR e Harbor apresentaram o mesmo digest.

## Anime Organizer — aprendizado autônomo da biblioteca

- A varredura operacional com automação e preservação da biblioteca usa
  pares SHA-256 e temporadas consistentes de título e número explícitos.
  Aplica regras elegíveis na mesma tarefa, revalida a evidência e respeita
  regras excluídas, cópias já existentes e legendas inconclusivas.
- A suíte passou 48 casos locais e reservou dois de FFmpeg para a CI.
  Os testes confirmaram ambos os tipos de evidência, reuso em outra
  varredura, pendência por conflito e persistência da exclusão.
- Chart 0.2.35 usa a tag `anime-organizer-v0.2.34` (`50c0bde`).
  A homologação no NAS segue pendente.
  Uma varredura com 500 séries sintéticas aprendeu 500 regras e copiou
  500 episódios pendentes sem aprovações individuais. Helm lint e os 77
  testes do catálogo passaram. GHCR e Harbor têm o mesmo digest amd64.

## Anime Organizer — largura do painel no celular

- `dashboard.css` quebra caminhos e textos longos e restringe controles
  à largura disponível. Os Logs usam apresentação vertical no celular.
- Chrome passou em 320, 375, 393, 780 e 1280 px nas seis abas, com
  nomes de até 200 caracteres. A suíte local passou 48 casos e reservou
  dois de FFmpeg para a CI.
- Chart 0.2.36 usa a tag `anime-organizer-v0.2.35` (`1d0fe03`).
  Falta validar no celular após atualizar o NAS.
  Helm lint e os 77 testes do catálogo passaram. GHCR e Harbor
  apresentaram o mesmo digest amd64.

## Anime Organizer — legibilidade da tarefa atual

- Tarefa, etapa e threads/retomada ocupam linhas independentes.
  O percentual fica junto da barra e mantém todos os dígitos juntos.
  Arquivos, tempo decorrido e estimativa ocupam linhas no celular.
- Chrome validou com 11% em 320, 393, 780 e 1280 px, inclusive
  sem rolagem horizontal. A suíte local passou 48 casos, com dois
  testes FFmpeg reservados para a CI.
- Chart 0.2.37 usa a tag `anime-organizer-v0.2.36` (`62f3ac9`).
  Helm lint e os 77 testes do catálogo passaram. GHCR e Harbor
  apresentaram o mesmo digest amd64. Falta validar no NAS.

## Anime Organizer — busca e novidades na Triagem

- A busca da Triagem filtra o conjunto completo antes de paginar.
  O inventário diferencia episódios novos, temporadas novas e
  possíveis animes novos. Detalhes abrem pelo título de cada item.
- Testes de API cobriram TESTE, operação e resultados após a página
  inicial. Chrome verificou busca, filtros e expansão em 393 px.
  A suíte local passou 49 casos, com dois FFmpeg reservados à CI.
- Chart 0.2.38 usa `anime-organizer-v0.2.37` (`3d7ac95`).
  Falta validar com o inventário do NAS.
  Helm lint e os 77 testes do catálogo passaram. GHCR e Harbor
  apresentaram o mesmo digest amd64.

## Anime Organizer — aprendizado da pasta de destino

- Episódios sem temporada no nome podem gerar regras pelo inventário
  de cópias manuais. Exige pasta única e dois números distintos com
  o mesmo título, grupo e padrão. O nome da pasta fornece a temporada.
- A cópia automática exige uma única variante compatível com o padrão
  e mantém as proteções de legenda, exclusões e destino.
- No NAS, uma avaliação somente leitura dos nomes selecionou WEB-DL AVC
  para Tougen Anki E11 e E12 com destino em S02 - CR. A suíte local
  passou 50 casos e reservou dois de FFmpeg para a CI.
- O chart 0.2.39 usa a tag `anime-organizer-v0.2.38` (`424198f`).
  Helm lint e os 77 testes do catálogo passaram. GHCR e Harbor
  apresentaram o mesmo digest amd64.

## Anime Organizer — temporadas externas e substituições HEVC

- Continuação ancorada em título existente pode criar uma temporada
  via alias numerado do AniDB ou prequela do AniList. Mantém a política
  operacional e envia conflitos para revisão.
- Substituições exigem seleção explícita, versão menor da mesma
  extensão, codec confirmado e destino estável. O original é preservado
  em backup oculto. As tarefas e confirmações aparecem nos logs.
- 53 casos locais passaram, com dois testes FFmpeg reservados à CI.
  Testes sintéticos cobriram temporada externa, bloqueio em TESTE,
  backup e registro. Chrome validou seleção e enfileiramento.
- Chart 0.2.40 usa `anime-organizer-v0.2.40` (`598536b`).
  A prévia app 0.2.39 ficou sem chart, sucedida pela correção da
  precisão do identificador de revisão entre navegador e API.
  Helm lint e 77 testes do catálogo passaram. GHCR e Harbor
  apresentaram o mesmo digest amd64.

## Anime Organizer — identidade e escolha de variantes

- O AniList confirma a identidade e fornece o Romaji. O agente
  compatível com OpenAI verifica a relação com a biblioteca quando
  configurado. A consulta é cacheada e divergências ficam na Triagem.
- Em vagas livres, a automação exige legenda confirmada, compara
  resolução, HDR e bitrate, prioriza faixas de áudio e desempata de
  forma estável. Episódios ocupados e substituições exigem revisão.
- 55 casos locais passaram e dois testes FFmpeg foram reservados
  para a CI. Os testes cobriram o agente, apelidos, qualidade e colisões.
- Chart 0.2.41 usa `anime-organizer-v0.2.41` (`5b50af0`).
  Falta homologar com o Gateway e a biblioteca do NAS.
  Helm lint e os 77 testes do catálogo passaram. GHCR e Harbor
  apresentaram o mesmo digest amd64.

## Anime Organizer — diagnóstico do agente

- Configuração oferece **Testar agente** via `POST /api/ai/test`, com
  validação fictícia e mensagens de erro sem resposta bruta nem chave.
  Funciona em TESTE, sem tarefas de varredura ou cópia.
- A suíte local confirmou sucesso, configuração ausente, chave
  recusada, alias não autorizado e destino não encontrado.
- Chart 0.2.42 usa `anime-organizer-v0.2.42` (`c4f1cd2`).
  Validados Helm, 77 testes do catálogo e digest amd64 no GHCR e Harbor.

## Anime Organizer — inicialização com Secret de IA ausente

- O chart marca apenas `AI_API_KEY` como opcional em `secretKeyRef`.
  Uma dependência de IA ausente não impede o Kubernetes de criar o
  contêiner. A imagem validada 0.2.42 foi reutilizada.
- A imagem foi iniciada isoladamente sem acesso ao Gateway e
  respondeu HTTP 200 em /health. No NAS, a porta 31821 não respondeu.
  O aviso No Pools Found permanece sem diagnóstico confirmado.

## Anime Organizer — referência de IA mascarada

- O chart 0.2.44 usa private: true no campo de referência ao Secret de IA.
  O formulário continua recebendo o nome do Secret. Imagem 0.2.42.
  O esquema foi validado e os 77 testes do catálogo passaram.

## Anime Organizer — token configurado pela interface

- Chart 0.2.45 aceita Gateway API key em campo mascarado e cria o
  Secret que fornece AI_API_KEY. A referência externa é alternativa
  para instalações existentes. Imagem 0.2.42 reutilizada.
  Validados os três modos do manifesto e os 77 testes do catálogo.

## Anime Organizer — JSON do agente

- O cliente pede JSON estruturado, aceita um bloco JSON e distingue
  uma resposta truncada. A validação de aliases e o testador usam
  o mesmo parser, com validação de categoria e índice.
- Suite local passou 57 testes, com dois FFmpeg reservados à CI.
  Houve teste de resposta alternativa e de truncamento.
- Chart 0.2.46 usa app 0.2.43. Falta repetir Testar agente no NAS.
  Validados os 77 testes do catálogo e o mesmo digest no GHCR e Harbor.

## Anime Organizer — verificação semântica do agente

- O testador usa Gochiusa com o título canônico e um candidato distinto.
  Mensagens distinguem JSON válido com resultado incerto, anime novo
  e associação incorreta. A validação operacional considera aliases
  fornecidos como evidência explícita.
- Suite local passou 57 casos, com dois FFmpeg reservados à CI.
  Falta verificar o resultado com o modelo no NAS.
  Validados os 77 testes do catálogo e o mesmo digest no GHCR e Harbor.
