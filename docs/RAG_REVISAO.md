# Revisão integrada do RAG no Mattioli-NAS

Data da revisão 22/12/2026. Ambiente alvo TrueNAS SCALE 24.04.2.5
com k3s e Linux amd64. A revisão cobre os cinco formulários e as
interações entre os apps. Nenhuma instalação, migração, regra de rede ou
alteração de dataset foi aplicada no NAS.

## Versões e imagens

| App | Chart | Aplicação | Imagem |
| --- | --- | --- | --- |
| Ollama | `ollama-rag 1.0.1` | 0.40.25 | `docker.io/ollama/ollama:0.40.25` ou `:0.40.25-rocm` conforme perfil |
| Qdrant | `qdrant 1.0.4` | 1.21.0 | `docker.io/qdrant/qdrant:v1.21.0` |
| Open WebUI | `open-webui 1.0.1` | 0.14.3 | `ghcr.io/open-webui/open-webui:v0.14.3` |
| Indexer | `rag-indexer 0.1.5` | 0.1.3 | `ghcr.io/guigpm/charts-extras/rag-indexer:v0.1.3` |
| Gateway | `rag-gateway 0.1.2` | 0.1.3 | `ghcr.io/guigpm/charts-extras/rag-gateway:v0.1.3` |

Todos os charts usam digest fixado na referência. As variantes Ollama
estão no [ix_values.yaml](../stable/ollama-rag/1.0.1/ix_values.yaml), e
as imagens do [Qdrant](../stable/qdrant/1.0.4/ix_values.yaml) e da
[WebUI](../stable/open-webui/1.0.1/ix_values.yaml) mantêm seus digests.
O Indexer e o Gateway foram publicados primeiro no Charts-Extras,
pela tag anotada `rag-services-v0.1.3`. A CI verificou ambas as imagens
`linux/amd64` antes do vínculo no catálogo. [Release OCI](https://github.com/guigpm/Charts-Extras/releases/tag/rag-services-v0.1.3)

## O que mudou

- **Ollama:** revisados os controles Vulkan, persistência, Advanced e o
  Job de download. A versão publicada permanece em 1.0.1. O formulário
  mantém Flash Attention e KV cache opcionais e a remoção desligada.
- **Qdrant:** cada chave ganhou seleção de gerenciamento pelo chart ou
  Secret externo. O Helm reutiliza chaves gerenciadas quando o campo
  fica vazio, e recusa sobrescrever um Secret que pertence a outro
  aplicativo. Mantidos o contrato de Storage, o Service interno, TLS,
  as opções de publicação e as regras de ingress para vários workloads.
- **Indexer:** preflight de fontes e embeddings, mensagens de montagem
  e UID, tentativas com backoff e prontidão com idade máxima. O estado
  SQLite continua persistente. O Job opcional via formulário usa uma
  coleção exclusiva `rag_diagnostic_*`, sem montar fontes de produção.
- **Gateway:** formulário com múltiplas chaves e seus próprios grants,
  restrições de escopo e modelo, recuperação configurável e backend
  secundário com modelo, alias, limite, timeout e chave opcional.
  Roteamento explícito por alias. A ausência de trechos e a falha de
  dependência têm respostas distintas. Os campos extras em JSON/SSE
  dizem se a recuperação usou evidências. Chamadas de ferramentas
  continuam no protocolo OpenAI. O conteúdo recuperado continua
  sendo tratado como dado não confiável.
- **Open WebUI:** o formulário inicial pode habilitar uma conexão
  OpenAI-compatible com o Gateway e uma chave gerenciada ou Secret
  externo. ChromaDB, conexão Ollama, volume e banco administrativo
  continuam nas mesmas localizações. Uma configuração de conexão
  previamente persistida pode prevalecer. [Conexões na Open WebUI](https://docs.openwebui.com/getting-started/quick-start/connect-a-provider/starting-with-openai-compatible/)
- **OpenCode:** exemplo para adicionar `rag-nas` sem alterar
  `ollama-nas` nem os demais providers. As credenciais vêm do ambiente. [Exemplo opencode.jsonc](opencode-rag.example.jsonc) · [Provedores do OpenCode](https://opencode.ai/docs/providers)

## Pré-requisitos e ações manuais

1. Atualize o catálogo após conferir esta revisão e os resultados
   abaixo. Antes de atualizar apps instalados, registre portas,
   volumes, perfil do Ollama, configuração das credenciais e faça
   backup dos dados relevantes. Confirme espaço para modelos e volumes.
2. Confirme os datasets existentes na interface **Datasets**.
   Para o Indexer, valide leitura nas fontes e escrita no estado para
   UID/GID 10001. Em **Permissions → Edit ACL**, ajuste apenas o dataset
   necessário, concedendo leitura e travessia nas fontes e escrita no
   estado. Preserve as ACLs existentes. Se a instalação usar PVC para
   estado, confira a classe de armazenamento e o provisionamento.
3. Separe a chave administrativa do Qdrant, a chave somente leitura e
   chaves Bearer diferentes por consumidor ou escopo quando necessário.
   Informe as chaves nos formulários dos apps. No modo gerenciado, o
   TrueNAS cria os namespaces e o chart grava o Secret. A configuração
   externa, TLS com CA privada e credenciais de registry privado
   dependem dos Secrets correspondentes no namespace de cada app.
4. Para acesso pela LAN, configure a conexão HTTPS no proxy interno
   existente e limite a divulgação dos endpoints. A revisão não cria
   certificados, DNS, firewall nem túneis. Para SSE, valide que o proxy
   encaminha eventos sem acumular o corpo e que seus timeouts cobrem
   a inferência e os períodos entre chunks.
5. Faça a configuração única do provider do OpenCode. Na WebUI existente,
   se o valor persistido prevalecer sobre o formulário, adicione a
   conexão em **Settings → Admin → Connections → Add → OpenAI-Compatible
   (Chat Completions)**. Selecione autenticação por Bearer, informe a URL
   terminada em `/v1` e a chave do Gateway. Preserve as conexões
   existentes. Para testar a recuperação automática do Gateway, inicie
   uma conversa sem anexar uma base local do ChromaDB.

O formulário mascara senhas. A criptografia em repouso de valores Helm
e Secrets depende do cluster. As chaves do Qdrant são informadas nos
respectivos formulários de consumidor. Os pods não precisam ler Secrets
de outro namespace.

## Ordem e valores para o Mattioli-NAS

| Ordem | App | Valores recomendados para esta instalação |
| --- | --- | --- |
| 1 | Ollama | Preservar AMD Vulkan, contexto 8192, paralelismo 1, keep-alive 5m, NodePort 31434 e Host Path `/mnt/SSD/NAS-AI/ollama-rag`. Base com `qwen3:8b`, `qwen2.5-coder:7b` e `bge-m3`. Manter remoção desligada. |
| 2 | Qdrant | Manter `/mnt/SSD/NAS-AI/Qdrant/storage` e `/mnt/SSD/NAS-AI/Qdrant/snapshots`, chaves e modo de serviço atuais. REST interno 6333 e gRPC 6334. Manter NodePort 31633 se for o acesso administrativo escolhido. |
| 3 | Indexer | Selecionar `/mnt/SSD/NAS-AI/knowledge` e opcionalmente `/mnt/SSD/NAS-AI/repositories`, ambos somente leitura. Estado em `/mnt/SSD/NAS-AI/indexer` ou PVC gravável. Chave de escrita do Qdrant. Começar com coleção versionada e manter as dimensões e métrica existentes. |
| 4 | Gateway | ClusterIP na porta 8000, chave Qdrant de leitura, um grant com `knowledge` e aliases `mattioli-infra,mattioli-dev`. Em ambientes com usuários distintos, separar chaves por escopo. Habilitar RTX 4090 e `mattioli-reasoning` depois de homologar o modelo opcional. |
| 5 | Open WebUI e OpenCode | Preservar conexões e bases atuais. Apontar a WebUI para o DNS Kubernetes do Gateway com `/v1`. No OpenCode, adicionar `rag-nas` no endpoint HTTPS da LAN. Use `RAG_GATEWAY_URL` e `RAG_GATEWAY_API_KEY` no ambiente do cliente. |

Os endpoints internos padrão são `http://ollama-rag.ix-ollama-rag.svc.cluster.local:11434`,
`http://qdrant.ix-qdrant.svc.cluster.local:6333` e
`http://rag-gateway.ix-rag-gateway.svc.cluster.local:8000`.
Altere somente se o nome do release, o namespace, a porta ou o protocolo
forem diferentes. Em HTTPS com CA privada, informe o Secret de CA no
Indexer ou no Gateway quando aplicável e mantenha a verificação TLS.

Quando usar NetworkPolicy no Qdrant, autorize `ix-rag-indexer` com
`app.kubernetes.io/name=rag-indexer` e `ix-rag-gateway` com
`app.kubernetes.io/name=rag-gateway`. Os testes conferem as labels
renderizadas. Confirme na homologação se o CNI aplica a política e se o
proxy e o acesso administrativo esperado continuam alcançando o serviço.

[Todos os campos, valores padrão e opções](RAG_FORMULARIOS.md) · [Instalação e contratos dos Secrets](RAG_SERVICOS.md)

## Evidência e homologação

| Status | Evidência |
| --- | --- |
| Testado localmente | Helm lint nos cinco charts, catálogo regenerado e 49 testes, incluindo nomes e portas, mounts, credenciais, coexistência ChromaDB/Gateway, grant múltiplo e Job opcional. |
| Testado na CI dos serviços | Oito testes, incluindo integração com Qdrant 1.21.0 descartável e publicação e pull de OCI amd64. |
| Simulado | Ollama nos testes dos serviços, respostas JSON/SSE com tool calls e backend secundário indisponível. API Kubernetes simulada nos testes de lookup e upgrade de credenciais. |
| Observado no NAS | Ollama 0.40.25 respondeu, listou os quatro modelos e gerou embedding BGE-M3 real de 1024 dimensões. O modelo ficou residente na VRAM conforme `/api/ps`. `/readyz` do Qdrant e `/health` da WebUI retornaram 200. Qdrant retornou 401 em `/collections` sem chave. |
| Pendente no NAS | Instalação dos charts novos e upgrade real, resolução DNS entre pods, namespaces e Secrets reais, ACLs, CNI, rotação, restart e persistência. Homologar Gateway com WebUI e OpenCode, incluindo SSE por HTTPS e ferramentas, e RTX 4090 ligada e desligada. |

Para a homologação, use uma coleção versionada de teste e um diretório
com Markdown sintético. Configure ambos os apps para a mesma coleção.
O Indexer deve criá-la e indexar a fonte. Consulte o Gateway sem anexos
em um chat novo, usando uma chave autorizada, e confira a referência.
Edite e exclua o documento e observe os resultados após uma varredura.
Repita após reinício e upgrade e confirme ausência de duplicação.
Use uma chave de outro escopo e confirme que a fonte fica inacessível.
Em uma instalação de teste, verifique os comportamentos quando
dependências estiverem indisponíveis e depois recupere-as. Execute os
testes de ferramentas do cliente com um projeto descartável.

O Job opcional do Indexer valida modelos primários, DNS, autenticação,
BGE-M3, consulta e permissões em coleção descartável. Informe uma chave
de leitura no grupo **Diagnostics** quando usar Secrets gerenciados,
e um **Diagnostic run ID** novo. Examine o log do Job. Limpe o ID após
a execução para manter o diagnóstico desativado em upgrades. Gateway
JSON/SSE, proxy, ferramentas e GPU secundária têm homologação própria.

## Rollback

Registre a versão de cada app e preserve backups antes de aplicar
upgrade. Se a falha estiver em um formulário ou integração, use a
revisão anterior do app pela interface do TrueNAS, mantendo os mesmos
volumes, nomes e portas. Verifique as credenciais antigas antes do
rollback, especialmente se houve rotação e a chave anterior foi revogada.
Preserve a versão da coleção ativa e o estado SQLite. Ao homologar um
novo modelo de embeddings, use uma coleção nova, mantenha a anterior
e reverta também o nome da coleção no consumidor se precisar voltar.
Restauração de dados a partir de snapshot é uma operação explícita,
validada primeiro numa instância descartável.
