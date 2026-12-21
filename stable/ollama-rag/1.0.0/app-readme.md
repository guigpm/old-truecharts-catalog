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

Depois que o pod subir, abra o shell do aplicativo e baixe os modelos escolhidos:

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
