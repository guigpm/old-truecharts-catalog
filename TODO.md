# Pendências do catálogo

A lista acompanha o trabalho em aberto. Consulte [MEMORY.md](MEMORY.md) para decisões e verificações anteriores.

- [ ] Validar Harbor no TrueNAS SCALE 24.04. Instalar o [chart Harbor](stable/harbor/), confirmar que o registry consegue gravar no Host Path escolhido e testar login, push e pull.
- [ ] Validar o deploy completo do Immich v3 no TrueNAS. No [chart Immich v3](stable/immich-v3/), confirmar CloudNativePG, volumes, workers e ML, e fazer um upload de teste.
- [ ] Avaliar a atualização do Kasm com dados existentes. No [chart Kasm](stable/kasm/), verificar em uma cópia se a troca de imagem preserva a instalação e os dados do volume persistente.

- [ ] Validar o [Rundeck](stable/rundeck/) no TrueNAS SCALE 24.04. Instalar, fazer login e confirmar que um projeto e seu histórico sobrevivem ao reinício.
- [ ] Validar o [GitLab e seus runners](stable/gitlab/) no TrueNAS. Instalar com zero réplicas, cadastrar o runner, ativar duas réplicas e rodar pipelines de teste com Docker.
- [ ] Validar o [Qdrant](stable/qdrant/) no TrueNAS SCALE 24.04. Instalar pelo formulário, abrir o Web Portal em `/dashboard`, criar uma coleção com API key e confirmar que ela sobrevive ao reinício nos PVCs de dados e snapshots.
- [ ] Testar os dois charts do [RAG local](MAP.md#rag-local) no SCALE 24.04.2.5. Atualizar o train `stable`, confirmar o formulário, o portal e o acesso DNS entre os apps. Rodar inferência e embeddings no Ollama, conferir o backend da RX 6700 XT em `ollama ps` e validar recuperação com citação, isolamento entre bases e persistência após reinício e upgrade. No Ollama, confirmar que o grupo Advanced e a lista de variáveis extras preservam os valores após salvar e atualizar da versão 1.0.0.
- [ ] Validar integrações opcionais do RAG após o piloto. Testar o [Qdrant existente](stable/qdrant/) com chave e reindexação e configurar o Ollama da estação separadamente, verificando que os modelos do NAS funcionam com o desktop desligado. Indexador GitLab, servidor MCP e roteamento automático ficam para outra fase.
- [ ] Validar a lista de modelos do [Ollama para RAG](stable/ollama-rag/1.0.1/app-readme.md) em volume de teste. Usar dois modelos pequenos, confirmar que o Job pula um já instalado e ativar a limpeza para remover somente o modelo omitido. Conferir os logs e `ollama list`.
