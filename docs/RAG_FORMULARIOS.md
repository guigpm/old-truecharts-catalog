# Campos dos formulários RAG

Inventário dos `questions.yaml` das cinco versões revisadas. As condições de exibição e os requisitos aplicam-se ao modo selecionado. Veja os valores recomendados no [relatório de revisão](RAG_REVISAO.md).

## ollama-rag 1.0.1

| Campo Helm | Campo no formulário | Padrão | Opções e observações |
| --- | --- | --- | --- |
| `settings.profile` | Compute profile | `cpu` | `cpu`, `vulkan`, `rocm`, `cuda` |
| `settings.contextLength` | Context length | `8192` | mínimo 512 |
| `settings.rocmOverride` | ROCm GFX override | Vazio |  |
| `service.type` | Service type | `ClusterIP` | `ClusterIP`, `NodePort` |
| `service.nodePort` | Published port (NodePort only) | `31434` | mínimo 30000, máximo 32767 |
| `storage.storageClass` | PVC storage class | `openebs-zfspv-default` | Obrigatório |
| `storage.size` | PVC size | `80Gi` | Obrigatório |
| `storage.hostPath` | Existing dataset (optional) | Vazio |  |
| `limits.cpu` | CPU limit (cores) | `8` | mínimo 1 |
| `limits.memoryGi` | Memory limit (GiB) | `32` | mínimo 1 |
| `advanced.flashAttention` | Flash Attention | Não | Enable Flash Attention when supported by the backend. |
| `advanced.kvCacheType` | KV cache type | Vazio | Vazio, `f16`, `q8_0`, `q4_0`. Use the Ollama default or choose a cache quantization. Quantized cache requires Flash Attention. |
| `advanced.numParallel` | Parallel requests per model | `1` | mínimo 0. Use 0 for the Ollama backend default. |
| `advanced.maxLoadedModels` | Maximum loaded models | `0` | mínimo 0. Use 0 for automatic selection. |
| `advanced.keepAlive` | Model keep-alive | `5m` | Obrigatório. Use a duration such as 5m, or seconds. Use 0 to unload immediately and -1 to keep loaded. |
| `advanced.vulkan` | Vulkan backend | `auto` | `auto`, `enabled`, `disabled`. Automatic enables Vulkan only for AMD Vulkan. This setting does not change GPU allocation. |
| `advanced.vulkanVisibleDevices` | Visible Vulkan devices | Vazio | Optional comma-separated indices, for example 0,1. Applies when Vulkan is enabled. |
| `advanced.debug` | Debug logging | Não | Enable additional Ollama diagnostics. |
| `extraEnv` | Custom environment variables | `[]` | Additional name/value pairs. Use the dedicated fields for variables managed by this chart. |
| `extraEnv[].name` | Name | Vazio | Obrigatório. Environment variable name, for example OLLAMA_MAX_QUEUE. |
| `extraEnv[].value` | Value | Vazio | Plain text value passed to the Ollama container. |
| `models` | Models to download | `[]` | Optional list downloaded by a background job after the Ollama API comes up. |
| `models[].name` | Model name or tag | Vazio | Obrigatório. An Ollama model name, such as bge-m3 or qwen3:8b. |
| `pruneModels` | Remove models outside the list | Não | After the downloads succeed, delete every installed model absent from the list. Enabling this with an empty list removes all models. |

[Schema do formulário](../stable/ollama-rag/1.0.1/questions.yaml)

## qdrant 1.0.4

| Campo Helm | Campo no formulário | Padrão | Opções e observações |
| --- | --- | --- | --- |
| `qdrant.apiKey` | API key | Vazio | Mascarado |
| `qdrant.readOnlyApiKey` | Read-only API key | Vazio | Mascarado |
| `qdrant.telemetryDisabled` | Disable telemetry | Sim | Prevent Qdrant from sending usage statistics to its developers. |
| `qdrant.apiKeySecret` | Existing Secret for the admin API key | Vazio |  |
| `qdrant.readOnlyApiKeySecret` | Existing Secret for the read-only API key | Vazio |  |
| `qdrant.apiKeyMode` | Admin API key management | `managed` | `managed`, `existing` |
| `qdrant.readOnlyApiKeyMode` | Read-only API key management | `managed` | `managed`, `existing` |
| `service.restPort` | REST and dashboard port on the NAS | `6333` | mínimo 1, máximo 65535. Port for the legacy or explicit LoadBalancer service. Internal ports are 6333 and 6334 in explicit modes. |
| `service.grpcPort` | gRPC port on the NAS | `6334` | mínimo 1, máximo 65535. Port for the legacy or explicit LoadBalancer service. Internal ports are 6333 and 6334 in explicit modes. |
| `service.type` | Service type | `auto` | `auto`, `ClusterIP`, `NodePort`, `LoadBalancer` |
| `service.publishRest` | Publish REST on an external service | Sim |  |
| `service.publishGrpc` | Publish gRPC on an external service | Não |  |
| `service.restNodePort` | REST NodePort | `31633` | mínimo 30000, máximo 32767 |
| `service.grpcNodePort` | gRPC NodePort | `31634` | mínimo 30000, máximo 32767 |
| `service.portalHost` | Dashboard host override (optional) | Vazio |  |
| `storage.storageClass` | Storage class | `openebs-zfspv-default` | Obrigatório |
| `storage.dataSize` | Collections volume size | `20Gi` | Obrigatório |
| `storage.snapshotsSize` | Snapshots volume size | `10Gi` | Obrigatório |
| `storage.dataType` | Collections storage type | `pvc` | `pvc`, `hostPath` |
| `storage.dataHostPath` | Collections existing dataset | Vazio |  |
| `storage.dataStorageClass` | Collections PVC class override | Vazio |  |
| `storage.snapshotsType` | Snapshots storage type | `pvc` | `pvc`, `hostPath` |
| `storage.snapshotsHostPath` | Snapshots existing dataset | Vazio |  |
| `storage.snapshotsStorageClass` | Snapshots PVC class override | Vazio |  |
| `tls.enabled` | Enable native TLS | Não |  |
| `tls.secret` | Existing TLS Secret (tls.crt and tls.key) | Vazio |  |
| `resources.cpuRequest` | CPU request | `500m` | Obrigatório |
| `resources.cpuLimit` | CPU limit | `4` | Obrigatório |
| `resources.memoryRequest` | Memory request | `512Mi` | Obrigatório |
| `resources.memoryLimit` | Memory limit | `8Gi` | Obrigatório |
| `networkPolicy.enabled` | Enable ingress policy | Não |  |
| `networkPolicy.namespace` | Allowed namespace | Vazio |  |
| `networkPolicy.labelKey` | Allowed pod label key | Vazio |  |
| `networkPolicy.labelValue` | Allowed pod label value | Vazio |  |
| `networkPolicy.rules` | Additional allowed workloads | `[]` |  |
| `networkPolicy.rules[].namespace` | Namespace | Vazio | Obrigatório |
| `networkPolicy.rules[].labelKey` | Pod label key | Vazio | Obrigatório |
| `networkPolicy.rules[].labelValue` | Pod label value | Vazio | Obrigatório |
| `advanced.logLevel` | Log level (blank uses upstream default) | Vazio |  |
| `advanced.extraEnv` | Extra environment variables | `[]` |  |
| `advanced.extraEnv[].name` | Variable name | Vazio | Obrigatório |
| `advanced.extraEnv[].source` | Value source | `literal` | `literal`, `secret`, `configMap` |
| `advanced.extraEnv[].value` | Text value | Vazio |  |
| `advanced.extraEnv[].reference` | Secret or ConfigMap name | Vazio |  |
| `advanced.extraEnv[].key` | Key in the referenced resource | Vazio |  |

[Schema do formulário](../stable/qdrant/1.0.4/questions.yaml)

## open-webui 1.0.1

| Campo Helm | Campo no formulário | Padrão | Opções e observações |
| --- | --- | --- | --- |
| `settings.ollamaUrl` | Ollama service URL | `http://ollama-rag.ix-ollama-rag.svc.cluster.local:11434` | Obrigatório |
| `settings.embeddingUrl` | Embeddings URL override | Vazio |  |
| `settings.embeddingModel` | Ollama embedding model | `bge-m3` | Obrigatório |
| `settings.enableSignup` | Allow new registrations | Não |  |
| `settings.vectorDb` | Vector database | `chroma` | `chroma`, `qdrant` |
| `settings.qdrantUrl` | Qdrant URL | Vazio |  |
| `settings.qdrantSecret` | Existing Secret with QDRANT_API_KEY | Vazio |  |
| `settings.webuiSecret` | Existing Secret with WEBUI_SECRET_KEY | Vazio |  |
| `service.type` | Service type | `NodePort` | `ClusterIP`, `NodePort` |
| `service.nodePort` | Published port (NodePort only) | `30880` | mínimo 30000, máximo 32767 |
| `storage.storageClass` | PVC storage class | `openebs-zfspv-default` | Obrigatório |
| `storage.size` | PVC size | `20Gi` | Obrigatório |
| `storage.hostPath` | Existing dataset (optional) | Vazio |  |
| `limits.cpu` | CPU limit (cores) | `4` | mínimo 1 |
| `limits.memoryGi` | Memory limit (GiB) | `8` | mínimo 1 |
| `gateway.enabled` | Enable RAG Gateway connection | Não |  |
| `gateway.url` | RAG Gateway OpenAI-compatible URL | `http://rag-gateway.ix-rag-gateway.svc.cluster.local:8000/v1` |  |
| `gateway.apiKey` | Gateway API key | Vazio | Mascarado |
| `gateway.existingSecret` | Optional existing Secret with GATEWAY_API_KEY | Vazio |  |

[Schema do formulário](../stable/open-webui/1.0.1/questions.yaml)

## rag-indexer 0.1.5

| Campo Helm | Campo no formulário | Padrão | Opções e observações |
| --- | --- | --- | --- |
| `image.ref` | Verified image reference | `ghcr.io/guigpm/charts-extras/rag-indexer:v0.1.3@sha256:dfb999750f12f24033d55cee75f3ef2b6f35d6fe6e24f5bf6b31a87a18edcb51` | Obrigatório |
| `image.pullPolicy` | Image pull policy | `IfNotPresent` | `Never`, `IfNotPresent`, `Always` |
| `image.pullSecret` | Registry pull Secret (optional) | Vazio |  |
| `endpoints.ollama` | Internal Ollama URL | `http://ollama-rag.ix-ollama-rag.svc.cluster.local:11434` | Obrigatório |
| `endpoints.qdrant` | Internal Qdrant URL | `http://qdrant.ix-qdrant.svc.cluster.local:6333` | Obrigatório |
| `endpoints.caSecret` | Optional trusted CA Secret (ca.crt) | Vazio |  |
| `endpoints.authSecret` | Existing application Secret | `rag-indexer-auth` | Legado. Oculto no formulário. Obrigatório |
| `settings.collection` | Versioned Qdrant collection | `mattioli_knowledge_v1` | Obrigatório |
| `settings.embedding` | Ollama embedding model | `bge-m3` | Obrigatório |
| `settings.dimensions` | Embedding dimensions | `1024` | mínimo 1 |
| `settings.chunkSize` | Chunk size (characters) | `1024` | mínimo 1 |
| `settings.chunkOverlap` | Chunk overlap (characters) | `150` | mínimo 0 |
| `settings.scanInterval` | Rescan interval (seconds) | `60` | mínimo 1 |
| `settings.batch` | Embedding batch size | `16` | mínimo 1 |
| `settings.exclusions` | Additional exclusions (JSON list of globs) | `[]` |  |
| `settings.readinessMaxAge` | Maximum age of successful scan (seconds) | `600` | mínimo 1 |
| `settings.maxFileBytes` | Maximum file size (bytes) | `1048576` | mínimo 1 |
| `resources.cpu` | CPU limit (cores) | `4` | mínimo 1 |
| `resources.memory` | Memory limit (GiB) | `4` | mínimo 1 |
| `policy.enabled` | Enable ingress NetworkPolicy | Não |  |
| `storage.knowledgeClaim` | Existing knowledge PVC (if no Host Path) | Vazio |  |
| `storage.knowledgeHostPath` | Existing knowledge dataset (read-only) | Vazio |  |
| `storage.repositoriesMode` | Repositories source | `auto` | Automatic, Disabled, Host Path dataset ou Existing PVC. |
| `storage.repositoriesClaim` | Optional existing repositories PVC | Vazio |  |
| `storage.repositoriesHostPath` | Optional repositories dataset (read-only) | Vazio |  |
| `storage.stateHostPath` | Existing indexer dataset (optional, writable) | Vazio |  |
| `storage.storageClass` | Indexer state PVC class | `openebs-zfspv-default` |  |
| `storage.size` | Indexer state PVC size | `2Gi` |  |
| `credentials.mode` | Credential management | `managed` | `managed`, `existing` |
| `credentials.existingSecret` | Existing Secret name | Vazio | Leave blank to retain the name configured in a previous chart version. |
| `credentials.qdrantKey` | Qdrant API key | Vazio | Mascarado |
| `diagnostics.runID` | Diagnostic run ID | Vazio | Leave blank to disable. Set a new short ID to run the Job once. Clear it before changing images or Job settings. |
| `diagnostics.readerKey` | Diagnostic read-only key | Vazio | Mascarado |
| `diagnostics.readerSecret` | Diagnostic read-only Secret name | Vazio | For existing mode. The Secret must contain QDRANT_READ_ONLY_API_KEY. |
| `identity.uid` | Run as user (UID) | `10001` | UID sem root. Use 568 para a ACL TrueNAS apps. |
| `identity.gid` | Run as group (GID) | `10001` | GID sem root. Use 568 para a ACL TrueNAS apps. |

[Schema do formulário](../stable/rag-indexer/0.1.5/questions.yaml)

## rag-gateway 0.1.2

| Campo Helm | Campo no formulário | Padrão | Opções e observações |
| --- | --- | --- | --- |
| `image.ref` | Verified image reference | `ghcr.io/guigpm/charts-extras/rag-gateway:v0.1.3@sha256:d00a8d16458407e7daec34b31e5ba0a2bdd54a02f56401a1b175e1a4efb8df95` | Obrigatório |
| `image.pullPolicy` | Image pull policy | `IfNotPresent` | `Never`, `IfNotPresent`, `Always` |
| `image.pullSecret` | Registry pull Secret (optional) | Vazio |  |
| `endpoints.ollama` | Internal Ollama URL | `http://ollama-rag.ix-ollama-rag.svc.cluster.local:11434` | Obrigatório |
| `endpoints.qdrant` | Internal Qdrant URL | `http://qdrant.ix-qdrant.svc.cluster.local:6333` | Obrigatório |
| `endpoints.caSecret` | Optional trusted CA Secret (ca.crt) | Vazio |  |
| `endpoints.authSecret` | Existing application Secret | `rag-gateway-auth` | Legado. Oculto no formulário. Obrigatório |
| `settings.collection` | Versioned Qdrant collection | `mattioli_knowledge_v1` | Obrigatório |
| `settings.embedding` | Ollama embedding model | `bge-m3` | Obrigatório |
| `settings.dimensions` | Embedding dimensions | `1024` | mínimo 1 |
| `settings.candidates` | Retrieval candidates | `20` | mínimo 1 |
| `settings.topK` | Retrieved chunks | `5` | mínimo 1 |
| `settings.context` | Default context length (tokens) | `16384` | Qwen e rotas sem limite explícito |
| `settings.maxOutput` | Maximum output tokens | `2048` | mínimo 1 |
| `settings.routes` | Custom model routes | `[]` | Lista de aliases, nomes Ollama, URLs alternativas, contexto e saída |
| `settings.secondary` | Optional secondary Ollama endpoint | Vazio |  |
| `settings.models` | Optional model aliases (JSON object) | Vazio |  |
| `settings.retrieval` | Enable automatic retrieval for chat | Sim |  |
| `settings.secondaryMode` | Secondary backend | `auto` | `auto`, `enabled`, `disabled` |
| `settings.secondaryAlias` | Secondary model alias | `mattioli-reasoning` |  |
| `settings.secondaryModel` | Secondary Ollama model | `gpt-oss:20b` |  |
| `settings.secondaryContext` | Built-in reasoning or legacy secondary context length | `8192` | mínimo 512 |
| `settings.secondaryOutput` | Secondary output tokens | `2048` | mínimo 1 |
| `settings.secondaryConnectTimeout` | Secondary connect timeout (seconds) | `5` | mínimo 1 |
| `settings.secondaryInferenceTimeout` | Secondary inference timeout (seconds) | `120` | mínimo 1 |
| `resources.cpu` | CPU limit (cores) | `4` | mínimo 1 |
| `resources.memory` | Memory limit (GiB) | `4` | mínimo 1 |
| `policy.enabled` | Enable ingress NetworkPolicy | Não |  |
| `policy.namespace` | Allowed namespace | Vazio |  |
| `policy.labelKey` | Allowed pod label key | Vazio |  |
| `policy.labelValue` | Allowed pod label value | Vazio |  |
| `service.type` | Service type | `ClusterIP` | `ClusterIP`, `NodePort` |
| `service.nodePort` | Gateway NodePort | `31800` | mínimo 30000, máximo 32767 |
| `credentials.mode` | Credential management | `managed` | `managed`, `existing` |
| `credentials.existingSecret` | Existing Secret name | Vazio | Leave blank to retain the name configured in a previous chart version. |
| `credentials.qdrantKey` | Qdrant read-only API key | Vazio | Mascarado |
| `credentials.gatewayKey` | Gateway API key | Vazio | Mascarado |
| `credentials.scopes` | Authorized scopes | Vazio | Comma-separated list. Required on first managed install. Leave blank to keep the saved list. |
| `credentials.aliases` | Authorized model aliases | Vazio | Comma-separated list. Required on first managed install. Leave blank to keep the saved list. |
| `credentials.secondaryKey` | Optional secondary Ollama API key | Vazio | Mascarado |
| `credentials.additional` | Additional Gateway credentials | `[]` |  |
| `credentials.additional[].gatewayKey` | Gateway API key | Vazio | Mascarado. Obrigatório |
| `credentials.additional[].scopes` | Authorized scopes (comma-separated) | Vazio | Obrigatório |
| `credentials.additional[].aliases` | Authorized model aliases (comma-separated) | Vazio | Obrigatório |

[Schema do formulário](../stable/rag-gateway/0.1.2/questions.yaml)
