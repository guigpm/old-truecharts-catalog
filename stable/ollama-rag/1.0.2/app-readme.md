# Ollama para RAG

Instância independente do Ollama para inferência e embeddings no TrueNAS SCALE
24.04. Instale como `ollama-rag` para usar o endereço padrão do Open WebUI.
O Service padrão é ClusterIP, com HTTP na porta 11434. A API do Ollama deve
ficar restrita a clientes confiáveis se você habilitar o NodePort.

O perfil padrão usa CPU. Se o NAS anunciar `amd.com/gpu`, selecione AMD
Vulkan ou, para testes, ROCm. CUDA solicita `nvidia.com/gpu`. Confirme que
o device plugin disponibiliza os nós DRM de renderização no pod. ROCm
também exige `/dev/kfd`. A RX 6700 XT precisa de teste real. Confira
`ollama ps` após uma inferência para confirmar a aceleração. O campo de
override GFX só se aplica a ROCm e vem vazio.

Os modelos ficam em `/root/.ollama`, num PVC ou dataset local existente
e gravável pelo UID da imagem (0). Defina o destino na primeira instalação
e mantenha-o nos upgrades. Mudar o destino não copia os modelos.

## Modelos gerenciados pelo catálogo

Em **Application → Models to download**, adicione um modelo por entrada,
por exemplo `bge-m3`, `qwen3:8b` e `qwen2.5-coder:7b`. O Job aguarda a API
interna, ignora modelos já instalados e baixa os demais em sequência no
volume do servidor. Consulte os logs do Job `<release>-models-<hash>`
para acompanhar o progresso. O servidor pode ficar pronto enquanto o Job
faz os downloads.

Ative **Remove models outside the list** para usar a lista como configuração
do acervo. O Job só inicia a remoção depois que todos os downloads solicitados
terminam e a lista do servidor confirma os modelos que devem ser mantidos.
Essa ordem exige espaço para baixar os modelos novos antes da limpeza.
**Se ativar a remoção com a lista vazia, o Job remove todos os modelos
instalados, inclusive os criados manualmente.** A opção vem desativada.

O Job é criado na instalação ou quando a configuração relevante muda.
Reiniciar o Ollama não dispara novos downloads. Alterações manuais feitas
depois que o Job termina permanecem até a próxima reconciliação da lista.

Para baixar e testar modelos manualmente, use o shell do aplicativo:

```sh
ollama pull qwen3:8b
ollama pull qwen2.5-coder:7b
ollama pull bge-m3
ollama run qwen3:8b "Responda apenas OK."
ollama ps
```

Este app usa o próprio armazenamento. Para aproveitar modelos da instalação
combinada, faça backup e copie-os para o novo volume com as duas instâncias
paradas.

## Configurações avançadas

| Campo | Variável | Padrão |
| --- | --- | --- |
| Flash Attention | `OLLAMA_FLASH_ATTENTION` | Desativado |
| Tipo de cache KV | `OLLAMA_KV_CACHE_TYPE` | Padrão do Ollama, com opções `f16`, `q8_0` e `q4_0` |
| Requisições concorrentes por modelo | `OLLAMA_NUM_PARALLEL` | `1`. Use `0` para delegar ao backend |
| Máximo de modelos carregados | `OLLAMA_MAX_LOADED_MODELS` | `0` para automático |
| Tempo de retenção do modelo | `OLLAMA_KEEP_ALIVE` | `5m`. `0` descarrega imediatamente e `-1` mantém carregado |
| Backend Vulkan | `OLLAMA_VULKAN` | Automático, ativado no perfil AMD Vulkan |
| Dispositivos Vulkan visíveis | `GGML_VK_VISIBLE_DEVICES` | Vazio. Informe índices separados por vírgula com Vulkan ativo |
| Diagnóstico | `OLLAMA_DEBUG` | Desativado |

A escolha manual do backend Vulkan controla a descoberta pelo Ollama.
A alocação de GPU no Kubernetes segue o perfil de processamento. Para cache
KV quantizado, habilite Flash Attention e confira o suporte do backend.

Em **Advanced → Custom environment variables**, adicione pares de nome e
valor, por exemplo `OLLAMA_MAX_QUEUE` com valor `128`. Os valores chegam
ao contêiner como texto. O chart rejeita nomes inválidos, repetidos e
variáveis que já têm configuração gerenciada pelo chart. Use os campos
dedicados para estas últimas. Evite informar credenciais em valores de
ambiente personalizados armazenados em texto.
