# Operação e diagnóstico do RAG

## Instalações existentes

Preserve o nome dos releases, a publicação LAN escolhida no Qdrant, o
ChromaDB da Open WebUI e os destinos de armazenamento. Para atualizar o
Qdrant, mantenha o tipo de serviço atualmente configurado no formulário e
confira as portas, os dois volumes e as credenciais antes de aplicar.
Em novas instalações, use a rede interna do cluster para os consumidores.

| Componente | URL interna com os nomes atuais |
| --- | --- |
| Ollama | `http://ollama-rag.ix-ollama-rag.svc.cluster.local:11434` |
| Qdrant | `http://qdrant.ix-qdrant.svc.cluster.local:6333` |

Em releases com nomes diferentes, consulte `k3s kubectl get svc -A` e
use `<service>.<namespace>.svc.cluster.local` com a porta interna. Os
campos de conexão da WebUI e os endpoints do Job são configuráveis.
Selecione HTTPS quando o Qdrant usar TLS nativo.

Use um Secret no namespace de cada consumidor. O Indexer receberá
credencial de escrita e o Gateway uma credencial de leitura, cada qual
com o nome de chave esperado pelo seu workload. A chave de acesso ao
Gateway e as futuras credenciais GitLab ficam em Secrets próprios. Use
seu gerenciador de segredos para provisioná-los. O Qdrant 1.0.3 aceita
múltiplos pares de namespace e etiqueta de pod na NetworkPolicy.
Acrescente uma regra para cada consumidor necessário e confirme que o
CNI aplica a política. Ela pode afetar o acesso LAN já configurado.

## Modelos do Ollama

No formulário de `ollama-rag`, em **Models to download**, inclua
`bge-m3`, `qwen3:8b`, `qwen2.5-coder:7b` e, opcionalmente,
`gpt-oss:20b`. Mantenha **Remove models outside the list** desligado.
O Job pula os modelos existentes. Para o NAS, use o perfil Vulkan
validado e o contexto inicial de 8192 tokens. Homologue `gpt-oss:20b`
primeiro na RTX 4090 CUDA, com o endpoint da estação configurado no
cliente. O pacote do modelo tem cerca de 14 GB. No NAS de 12 GB de
VRAM, trate a execução com offload como experimental e confira o
processador em `ollama ps`. [Modelo oficial](https://ollama.com/library/gpt-oss%3A20b)

Tags do registry são mutáveis. Registre o digest efetivo de cada modelo
consultando `GET /api/tags` e preserve os artefatos locais em backup
quando precisar reproduzir a versão exata. Compare o digest antes de
promover uma atualização planejada. Para embeddings, mantenha o
`bge-m3` atual e seu digest associados à versão das coleções. Teste
alterações em uma coleção nova e reindexe antes de trocar o consumidor.

## Job de diagnóstico sob demanda

Execute estes comandos com acesso ao k3s e a partir da raiz do
repositório, em um namespace de diagnóstico existente. Prepare um
Secret `rag-diagnostics-auth` nesse namespace com as chaves
`QDRANT_API_KEY` e `QDRANT_READ_ONLY_API_KEY`. Para criar o Secret a
partir de arquivos protegidos, use o seguinte comando com os caminhos
dos seus arquivos, mantendo-os fora do Git.

```sh
ns=rag-diagnostics
k3s kubectl -n "$ns" create secret generic rag-diagnostics-auth \
  --from-file=QDRANT_API_KEY=/caminho/seguro/qdrant-escrita \
  --from-file=QDRANT_READ_ONLY_API_KEY=/caminho/seguro/qdrant-leitura
```

Opcionalmente, crie um ConfigMap chamado `rag-diagnostics-endpoints` no
mesmo namespace com `OLLAMA_URL`, `QDRANT_URL` e `REQUIRED_MODELS` se
precisar substituir os endereços padrão ou a lista de geração. Informe
os modelos separados por vírgulas. Por padrão, são exigidos
`qwen3:8b` e `qwen2.5-coder:7b` no NAS. Para certificados privados,
monte a CA no Job e configure `SSL_CERT_FILE`. Com NetworkPolicy
habilitada, autorize o namespace escolhido e a etiqueta
`app.kubernetes.io/name=rag-diagnostics` no Qdrant.

```sh
k3s kubectl -n "$ns" create configmap rag-diagnostics-code \
  --from-file=diagnostics/rag_check.py --dry-run=client -o yaml |
  k3s kubectl -n "$ns" apply -f -
job=$(k3s kubectl -n "$ns" create -f diagnostics/rag-job.yaml -o name)
k3s kubectl -n "$ns" logs -f "$job"
k3s kubectl -n "$ns" get "$job"
```

As linhas `OK` identificam DNS, inventário de modelos, autenticação,
embeddings e busca semântica. `FAIL` indica a verificação que falhou
sem expor chaves ou corpos das respostas. O Job cria uma coleção com
prefixo `rag_diagnostic_`, insere dois documentos sintéticos, confirma
que a chave de leitura não escreve e remove a coleção ao terminar.
Se o pod for interrompido, revise a coleção de teste residual antes de
removê-la. O Job não é parte da instalação ou do upgrade de nenhum chart.

A disponibilidade da RTX 4090, a conexão a partir dos pods de produção
e os testes Gateway JSON/SSE, fontes e ferramentas exigem os respectivos
workloads e continuam na homologação da fase seguinte.
